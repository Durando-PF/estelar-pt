"""Play-screen pictures (owner, 2026-11-30: the play screen should look like the painted hub and trail).
1. Every play picture named in the code (PLAYART) or the content (a noun's `img`) exists in art/; every object kind
   has one; kinds that can share a scene have different pictures.
2. With the pictures loaded, every kind (and the player ship) is drawn from its picture, nouns use their own picture.
3. A missing picture falls back to the vector drawing; with every play picture missing a run still plays.
4. Hit radii are unchanged: BASER is the same table and every object's r = BASER[kind] × scale.
5. Colour words keep their colour: the four colours give four different sprites whose colour is right; other
   objects (neutral, energy) are not tinted. (Served over http so the sprites can be read.)
6. Gráficos: Leves: smaller sprites, no glow; no shadow or filter on the game canvas in either quality.
7. Direction en: the English Shooter draws pictures too. No JavaScript errors."""
import mimetypes
import re
import sys

from playwright.sync_api import sync_playwright

from helpers import PAGE, ROOT, Checker, game_page

E = "window.__estelar"
HOST = "http://estelar.test/"
BASER = {"bubble": 42, "ship": 34, "asteroid": 34, "station": 44, "base": 44, "box": 30, "container": 34, "sat": 30, "ring": 40,
         "portal": 42, "nebula": 50, "planet": 44, "anomaly": 32, "orb": 13, "pod": 38}
COLS = {"red": "#ff4a4a", "blue": "#3f8cff", "green": "#3dff7a", "yellow": "#ffd93d"}
QUIET = f"() => {{ const E = {E}; E.ST.rec = 0; E.ST.adv = 'manual'; speechSynthesis.speak = () => {{}}; }}"
LOAD = f"""async () => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms)); E.loadPlayArt();
  for (let i = 0; i < 200 && !Object.values(E.PICS).every(p => p.ok || p.bad); i++) await s(25);
  return Object.entries(E.PICS).filter(([k, p]) => !p.ok).map(([k]) => k); }}"""
START = f"""async (id) => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', id); for (let i = 0; i < 200 && E.G.phase !== 'active'; i++) await s(20); return E.G.phase; }}"""
# draw one object with a spy on the canvas: what drawObj drew it with
DRAW = f"""(o) => {{ const E = {E}, P = CanvasRenderingContext2D.prototype, di = P.drawImage, st = P.stroke, out = {{pics: [], strokes: 0}};
  P.drawImage = function (src) {{ if (src && src.box) out.pics.push(src.box); return di.apply(this, arguments); }};
  P.stroke = function () {{ out.strokes++; return st.apply(this, arguments); }};
  try {{ E.drawObj(Object.assign({{x: 640, y: 360, sc: 1, ang: 0, bob: 0, alpha: 1, flash: 0, dim: false, color: '#c9c4ee'}}, o), 1); }}
  finally {{ P.drawImage = di; P.stroke = st; }}
  out.src = E.picSrc(o.pic ? o : Object.assign({{}}, o)); return out; }}"""


def serve(route):
    path = route.request.url[len(HOST):].split("?")[0].split("#")[0] or "index.html"
    f = ROOT / path
    if not f.is_file():
        return route.fulfill(status=404, body="")
    route.fulfill(status=200, body=f.read_bytes(), headers={"content-type": mimetypes.guess_type(f.name)[0] or "application/octet-stream"})


def static(c):
    src = (ROOT / "js/game/render.js").read_text(encoding="utf-8")
    c.ok("const PA='art/play/',AM='art/map/'" in src, "render.js should name the play picture folders PA / AM")
    pre = {"PA": "art/play/", "AM": "art/map/"}
    paths = {pre[a] + n for a, n in re.findall(r"(PA|AM)\+'([A-Za-z0-9_]+\.webp)'", src)}
    paths |= set(re.findall(r"img:'(art/[A-Za-z0-9_/]+\.webp)'", (ROOT / "content/shooter-pt.js").read_text(encoding="utf-8")))
    c.ok(len(paths) >= 25, f"expected the play pictures to be named, found {len(paths)}")
    missing = sorted(p for p in paths if not (ROOT / p).is_file())
    c.ok(not missing, f"missing play pictures: {missing}")


def run(c):
    with game_page() as (page, errors):
        page.evaluate(QUIET)
        bad = page.evaluate(LOAD)
        c.ok(not bad, f"play pictures failed to load: {bad}")
        info = page.evaluate(f"""() => {{ const E = {E}; return {{baser: E.BASER, art: E.PLAYART}}; }}""")
        # 1. a picture for every kind; kinds that can share a scene look different
        c.ok(info["baser"] == BASER, f"hit radii (BASER) changed: {info['baser']}")
        kinds = [k for k in BASER if k not in ("bubble", "pod")]  # pods are word tiles (below)
        c.ok(not [k for k in kinds if k not in info["art"]], f"kinds without a picture: {[k for k in kinds if k not in info['art']]}")
        single = [info["art"][k] for k in ["ship", "station", "base", "box", "container", "sat", "ring", "portal", "nebula", "anomaly"]]
        c.ok(len(set(single)) == len(single), f"two kinds share a picture: {single}")

        # 2. every kind is drawn from its picture; nouns use their own; the player ship too
        for k in kinds:
            d = page.evaluate(DRAW, {"kind": k, "r": BASER[k]})
            c.ok(d["pics"] and not d["strokes"], f"{k} should be drawn from its picture, not lines: {d}")
        for noun, pic in [("foguete", "rocket"), ("cometa", "comet"), ("cápsula", "crate_tech"), ("sonda", "probe"), ("túnel", "tunnel"), ("lua", "planet_moon")]:
            kind = page.evaluate(f"window.ESTELAR_CONTENT.shooter.NOUNS[{noun!r}].k")
            d = page.evaluate(DRAW, {"kind": kind, "noun": noun})
            c.ok(pic in d["src"] and d["pics"], f"{noun} should use its own picture {pic}: {d}")
        d = page.evaluate(DRAW, {"kind": "box", "cargo": "crystal"})
        c.ok(len(d["pics"]) == 2, f"a box with cargo should show the cargo picture on it: {d}")

        # 2b. gap answers are word tiles: the word on a painted frame (no object picture), hit box as wide as the tile
        d = page.evaluate(f"""() => {{ const E = {E}, P = CanvasRenderingContext2D.prototype, di = P.drawImage, ft = P.fillText, out = {{pics: 0, frames: 0, text: []}};
          P.drawImage = function (src) {{ if (src && src.box) out.pics++; if (src && src.key) out.frames++; return di.apply(this, arguments); }};
          P.fillText = function (t) {{ out.text.push(t); return ft.apply(this, arguments); }};
          try {{ E.drawObj({{kind: 'pod', label: 'naquela', x: 640, y: 360, r: 38, sc: 1, ang: 0, bob: 0, alpha: 1, flash: 0, color: '#c9c4ee'}}, 1); }}
          finally {{ P.drawImage = di; P.fillText = ft; }} return out; }}""")
        c.ok(d["pics"] == 0 and d["frames"] == 1 and d["text"] == ["naquela"], f"a word pod should be a painted frame with its word, no object picture: {d}")
        # the backdrop has the painted nebula and planet baked in
        c.ok(page.evaluate("(bakeBg(), bgKey)") == "H11", f"the painted backdrop should be baked: {page.evaluate('bgKey')}")
        c.ok(not page.evaluate(f"'pod' in {E}.PLAYART"), "pods should have no picture")

        # 3. a missing picture: the vector drawing
        d = page.evaluate(f"""async () => {{ const E = {E}; E.pic('art/play/nao_existe.webp');
          await new Promise(r => setTimeout(r, 300)); return ({DRAW})({{kind: 'ship', pic: 'art/play/nao_existe.webp'}}); }}""")
        c.ok(not d["pics"] and d["strokes"] > 0, f"a missing picture should fall back to the vector drawing: {d}")

        # 4. real runs: r = BASER × scale for every object; pictures baked before the objects arrive; the player picture
        c.ok(page.evaluate(START, "u1-praticar") == "active", "u1-praticar did not start")
        r = page.evaluate(f"""async () => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms)), out = {{bad: [], n: 0, unbaked: []}};
          for (let q = 0; q < 6; q++) {{
            for (const o of E.G.objs) {{ out.n++; if (Math.abs(o.r - E.BASER[o.kind] * o.sc) > 1e-9) out.bad.push(o.kind + ' ' + o.r);
              const p = E.PICS[E.picSrc(o)]; if (o.kind !== 'bubble' && o.kind !== 'pod' && !(p && Object.keys(p.spr).length)) out.unbaked.push(o.kind); }}
            E.G.phase = 'leave'; E.G.pt = 1; await s(60); for (let i = 0; i < 200 && E.G.phase !== 'active'; i++) await s(20); }}
          return out; }}""")
        c.ok(r["n"] > 6 and not r["bad"], f"hit radii changed in play: {r['bad'][:4]}")
        c.ok(not r["unbaked"], f"pictures should be baked when the question is built: {r['unbaked'][:4]}")
        # word tiles in a real gap question: hit box covers the whole tile; a shot near its edge hits that word
        t = page.evaluate(f"""async () => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
          const pods = E.G.objs.filter(o => o.kind === 'pod'); if (!pods.length) return null;
          const ok = pods.every(o => o.rw >= o.r && o.rw >= (o.label.length * 8) && o.tcv) && new Set(pods.map(o => o.tf)).size === pods.length;
          const t = pods.find(o => o.isT);
          for (let i = 0; i < 100 && Math.abs(t.y - t.ty) > 2; i++) await s(20);
          E.G.player.x = t.x + t.rw - 6; E.G.fireTap = true;
          for (let i = 0; i < 100 && E.G.phase === 'active'; i++) await s(20);
          return {{ok, phase: E.G.phase, last: E.save.log[E.save.log.length - 1].r}}; }}""")
        c.ok(t and t["ok"] and t["phase"] == "resolved" and t["last"] == "ok", f"each word should get its own frame colour, and a shot near the tile's edge should hit the word: {t}")
        ship = page.evaluate(f"Object.keys({E}.PICS[{E}.PLAYART.player].spr).length")
        c.ok(ship > 0, "the player ship should be the painted ship")
        page.evaluate(f"{E}.quitRun()")
        c.ok(not [e for e in errors if "ERR_FILE_NOT_FOUND" not in e], f"JS errors: {errors}")  # the deliberately missing picture in 3

    # 3b. every play picture missing: the game still plays (vector drawings), no errors
    with game_page() as (page, errors):
        page.evaluate(QUIET)
        page.evaluate(f"""() => {{ const E = {E}; for (const k in E.PICS) delete E.PICS[k];
          for (const k in E.PLAYART) E.PLAYART[k] = Array.isArray(E.PLAYART[k]) ? E.PLAYART[k].map(() => 'art/play/nao_existe.webp') : 'art/play/nao_existe.webp';
          for (const n of Object.values(window.ESTELAR_CONTENT.shooter.NOUNS)) if (n.img) n.img = 'art/play/nao_existe.webp'; }}""")
        c.ok(page.evaluate(START, "u1-praticar") == "active", "a run should start with every play picture missing")
        ok = page.evaluate(f"""async () => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
          for (let i = 0; i < 200 && E.G.phase !== 'active'; i++) await s(20);
          const touch = E.G.q.scene.act === 'touch', ts = E.G.objs.filter(o => o.isT);
          const t = touch ? (ts.find(o => o.kind === 'orb') || ts.find(o => o.touch) || ts[0]) : (ts.find(o => o.kind !== 'orb') || ts[0]);
          E.answer(t, touch ? 'touch' : 'shot', t.x);
          for (let i = 0; i < 100 && !E.G.q.recorded; i++) await s(20); return [!!E.G.q.recorded, E.G.phase, t.kind, E.G.q.type]; }}""")
        c.ok(ok[0], f"answering with the vector drawings should work: {ok}")
        c.ok(not [e for e in errors if "ERR_FILE_NOT_FOUND" not in e], f"JS errors: {errors}")

    # 7. direction en: pictures in the English Shooter
    with game_page({"estelar_dir": "en"}) as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(QUIET)
        page.evaluate(LOAD)
        c.ok(page.evaluate(START, "en-u1-practice") == "active", "en-u1-practice did not start")
        d = page.evaluate(f"""() => {{ const E = {E}; for (const o of E.G.objs) E.drawObj(o, 1);
          return [E.G.objs.length, E.G.objs.every(o => o.kind === 'pod' && o.rw >= o.r), E.PICS[E.PLAYART.ship].ok]; }}""")
        c.ok(d[0] > 0 and d[1] and d[2], f"the English Shooter should show word tiles and have the pictures loaded: {d}")
        c.ok(not errors, f"en JS errors: {errors}")


def colour(c):
    # 5 + 6 over http (same origin, so the baked sprites can be read)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_context(viewport={"width": 1280, "height": 720}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("http*://estelar.test/**", serve)
        page.route("http*://fonts.*/**", lambda r: r.abort())
        page.goto(HOST + "index.html")
        page.evaluate("localStorage.clear(); localStorage.setItem('estelar_dir', 'pt')")
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(not page.evaluate(LOAD), "play pictures should load over http")
        MEAN = f"""([kind, col, low]) => {{ const E = {E}; E.ST.quality = low ? 'low' : 'high';
          const p = E.pic([].concat(E.PLAYART[kind])[0]), s = E.sprite(p, col, false), d = s.getContext('2d').getImageData(0, 0, s.width, s.height).data;
          let r = 0, g = 0, b = 0, n = 0, edge = 0;
          for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) {{ r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }}
          for (let x = 0; x < s.width; x++) if (d[(Math.floor(s.height / 2) * s.width + x) * 4 + 3] > 0) {{ edge = x; break; }}
          return {{r: r / n, g: g / n, b: b / n, w: s.width, box: s.box, edge}}; }}"""
        for kind in ["box", "ship", "asteroid", "nebula"]:
            plain = page.evaluate(MEAN, [kind, None, False])
            m = {name: page.evaluate(MEAN, [kind, hexc, False]) for name, hexc in COLS.items()}
            c.ok(m["red"]["r"] > max(m["red"]["g"], m["red"]["b"]), f"{kind} red not red: {m['red']}")
            c.ok(m["blue"]["b"] > max(m["blue"]["r"], m["blue"]["g"]), f"{kind} blue not blue: {m['blue']}")
            c.ok(m["green"]["g"] > max(m["green"]["r"], m["green"]["b"]), f"{kind} green not green: {m['green']}")
            c.ok(min(m["yellow"]["r"], m["yellow"]["g"]) > m["yellow"]["b"], f"{kind} yellow not yellow: {m['yellow']}")
            c.ok(len({round(v["r"]) * 1000000 + round(v["g"]) * 1000 + round(v["b"]) for v in m.values()}) == 4, f"{kind}: colours not distinct")
            c.ok(m["red"]["w"] > plain["w"], f"{kind}: a colour-word sprite should have room for its glow")
            low = page.evaluate(MEAN, [kind, COLS["red"], True])
            c.ok(low["box"] < m["red"]["box"] and low["r"] > max(low["g"], low["b"]), f"{kind}: Leves sprite should be smaller and still red: {low}")
        # neutral and energy colours are not tinted
        keys = page.evaluate(f"""() => {{ const E = {E}; E.ST.quality = 'high';
          for (const [kind, color] of [['box', '#c9c4ee'], ['orb', '#7dffb0'], ['anomaly', '#c9c4ee']])
            E.drawObj({{kind, color, x: 640, y: 360, sc: 1, ang: 0, bob: 0, alpha: 1, flash: 0}}, 1);
          return Object.values(E.PICS).flatMap(p => Object.keys(p.spr)); }}""")
        c.ok(keys and not [k for k in keys if k.startswith("#c9c4ee") or k.startswith("#7dffb0")], f"neutral / energy objects should not be tinted: {keys}")

        # 6. no shadow or filter on the game canvas during frames (both qualities)
        page.evaluate(f"() => {{ const E = {E}; E.ST.rec = 0; E.ST.adv = 'manual'; speechSynthesis.speak = () => {{}}; }}")
        for q in ["high", "low"]:
            page.evaluate(f"{E}.ST.quality = '{q}'")
            c.ok(page.evaluate(START, "u1-praticar") == "active", f"run did not start ({q})")
            r = page.evaluate(f"""async () => {{ const E = {E}, x = E.ctx; let bad = [];
              for (let i = 0; i < 20; i++) {{ await new Promise(r => requestAnimationFrame(r));
                if (x.shadowBlur || (x.filter && x.filter !== 'none')) bad.push([x.shadowBlur, x.filter]); }}
              const sizes = ['ship', 'box', 'station'].map(k => E.sprite(E.pic(E.PLAYART[k]), '#ff4a4a', false).box);
              return {{bad, sizes}}; }}""")
            c.ok(not r["bad"], f"{q}: shadow / filter on the game canvas: {r['bad'][:3]}")
            bg = page.evaluate("[bgKey, bgCanvas.width]")
            c.ok(bg == (["L11", 640] if q == "low" else ["H11", 1280]), f"{q}: backdrop baked at the wrong size: {bg}")
            c.ok(r["sizes"] and all(s == (96 if q == "low" else 192) for s in r["sizes"]), f"{q}: sprite sizes {r['sizes']}")
            page.evaluate(f"{E}.quitRun()")
        c.ok(not errors, f"JS errors over http: {errors}")
        b.close()


def main():
    c = Checker("play_art")
    static(c)
    run(c)
    colour(c)
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
