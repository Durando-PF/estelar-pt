"""UP (2026-12-01): the Atirador with the phone upright.
1. iPhone 15 / SE / Pro Max and an Android phone upright: an Atirador run plays (no Gire o celular), the stage is 560
   wide x the screen's height; the word tiles stand in a column inside the stage, none over another, over the question
   panel (also after a wrong answer's feedback) or over the ship; ⏸ 🔊 🐢 inside the screen, apart, no ATIRAR; a tap on
   a wrong word -> retry (a language answer, never an aim miss), on the right one -> resolved; a drag doesn't move the
   ship; the tapped shot lands in about the same time as sideways (decision times stay comparable).
2. Keyboard and controller upright: ↓ / D-pad pick a word (highlight), Space / A shoot it.
3. Carga upright still waits behind Gire o celular.
4. Turning the phone mid-run: the Atirador run pauses, the tiles go back to their sideways places (and back into the
   column when upright again), the pause stays out of the decision time; Continuar goes on.
5. The backdrop is baked upright too (its own key; Leves half size)."""
import sys

from helpers import FAKE_PAD, Checker, game_page, pad_tap, wait_until

E = "window.__estelar"
PHONES = [("iPhone 15", 390, 844), ("iPhone SE", 375, 667), ("iPhone Pro Max", 430, 932), ("Android", 412, 915)]
START = """async (step) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.meta.touchHinted = true; if (step) E.startRun('step', step); else E.playRecommended('shooter');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.phase; }"""
# wait until the tiles have glided to their places
SETTLED = f"{E}.G.objs.filter(o => o.rw && !o.dead && !o.done).every(o => Math.abs(o.y - o.ty) < 2)"
# layout facts in stage px: tiles, panel, ship, HUD buttons (screen rects for the buttons)
LAYOUT = """(() => { const E = window.__estelar, G = E.G, W = E.W, H = E.H, S = E.SAFE;
  const ts = G.objs.filter(o => o.rw && !o.dead && !o.done).map(o => ({l: o.x - o.rw, r: o.x + o.rw, t: o.y - 36, b: o.y + 36, w: o.word}));
  const p = document.getElementById('panel'), pb = p.offsetTop + p.offsetHeight;
  const over = (a, b) => a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b;
  let pairs = 0; for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) if (over(ts[i], ts[j])) pairs++;
  const box = document.getElementById('box').getBoundingClientRect();
  const btns = ['tb-pause', 'tb-say', 'tb-slow'].map(id => document.getElementById(id).getBoundingClientRect());
  const hud = ['hl', 'hr'].map(id => document.getElementById(id).getBoundingClientRect());
  const ro = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  let bo = 0; const all = btns.concat(hud); for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) if (ro(all[i], all[j])) bo++;
  return {W, H, n: ts.length, pairs, inside: ts.every(t => t.l >= 0 && t.r <= W && t.t >= S.t && t.b <= H - S.b),
    belowPanel: ts.every(t => t.t >= pb + 4), aboveShip: ts.every(t => t.b <= G.player.y - 40), shipIn: G.player.y + 40 <= H - S.b,
    btnsIn: btns.every(r => r.left >= box.left - 1 && r.right <= box.right + 1 && r.top >= box.top - 1 && r.width > 30),
    hudApart: bo === 0, fire: getComputedStyle(document.getElementById('fire')).display,
    rot: !document.getElementById('rotate').classList.contains('hidden'), state: G.state, pb, ts}; })()"""
TILE = """(right) => { const o = window.__estelar.G.objs.find(o => o.rw && !o.done && !o.dead && !o.dim && (right ? o.isT : !o.isT));
  return o ? {x: STG.x + o.x * STG.s, y: STG.y + o.y * STG.s} : null; }"""


def check_layout(c, page, tag):
    wait_until(page, SETTLED, timeout=20000)
    L = page.evaluate(LAYOUT)
    c.ok(L["W"] == 560 and L["H"] >= 900, f"{tag}: the upright stage should be 560 x the screen height: {L['W']}x{L['H']}")
    c.ok(L["n"] >= 2 and L["inside"], f"{tag}: tiles should be inside the stage and the safe area: {L['ts']}")
    c.ok(L["pairs"] == 0, f"{tag}: tiles overlap each other: {L['ts']}")
    c.ok(L["belowPanel"], f"{tag}: a tile is under the question panel (panel bottom {L['pb']}): {L['ts']}")
    c.ok(L["aboveShip"] and L["shipIn"], f"{tag}: tiles over the ship, or the ship off the stage")
    return L


def main():
    c = Checker("upright")
    # 1. phones upright: layout, tap to answer
    for name, w, h in PHONES:
        with game_page(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=3) as (page, errors):
            c.ok(page.evaluate(START, None) == "active", f"{name}: the Atirador run did not start upright")
            L = check_layout(c, page, f"{name} upright")
            c.ok(not L["rot"] and L["state"] == "play", f"{name}: an Atirador run upright should play, not ask to turn the phone")
            c.ok(L["btnsIn"] and L["hudApart"], f"{name}: pause, replay and slow buttons should be inside the screen and apart from the score")
            c.ok(L["fire"] == "none", f"{name}: no ATIRAR button upright")
            if name == "iPhone 15":
                # a drag doesn't move the ship
                p0 = page.evaluate(f"[{E}.G.player.x, {E}.G.player.y]")
                page.dispatch_event("#touch", "pointerdown", {"pointerId": 5, "clientX": 30, "clientY": 780, "isPrimary": True})
                page.dispatch_event("#touch", "pointermove", {"pointerId": 5, "clientX": 200, "clientY": 600, "isPrimary": True})
                page.wait_for_timeout(200)
                page.dispatch_event("#touch", "pointerup", {"pointerId": 5, "clientX": 200, "clientY": 600, "isPrimary": True})
                c.ok(page.evaluate(f"[{E}.G.player.x, {E}.G.player.y]") == p0, "upright: a drag should not move the ship")
            aim0 = page.evaluate(f"{E}.save.events.aim")
            t = page.evaluate(TILE, False)
            # read the shot as it is fired: on a busy machine it has landed before a later read
            page.evaluate("""() => { window.__fl = null; const f = shootAt; shootAt = o => { f(o);
              const b = window.__estelar.G.bullets.find(b => b.to); if (b && window.__fl === null) window.__fl = Math.hypot(b.to.x - b.x, b.to.y - b.y) / b.v; }; }""")
            page.touchscreen.tap(t["x"], t["y"])
            wait_until(page, "window.__fl !== null")
            fl = page.evaluate("window.__fl")
            c.ok(fl is not None and fl <= 0.23, f"{name}: the tapped shot should land in ~0.2 s like sideways: {fl}")
            c.ok(wait_until(page, f"{E}.G.phase === 'retry'"), f"{name}: tapping a wrong word should answer it (retry)")
            c.ok(page.evaluate(f"{E}.save.events.aim") == aim0, f"{name}: a tapped wrong word must not be an aim miss")
            check_layout(c, page, f"{name} after a wrong answer")
            r = page.evaluate(TILE, True)
            page.touchscreen.tap(r["x"], r["y"])
            c.ok(wait_until(page, f"{E}.G.phase === 'resolved'"), f"{name}: tapping the right word should resolve the question")
            c.ok(not errors, f"{name}: JS errors {errors}")

    # 2. keyboard and controller upright (a tall desktop window)
    with game_page(viewport={"width": 600, "height": 1000}) as (page, errors):
        page.add_init_script(FAKE_PAD)
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.evaluate(START, None) == "active", "keyboard upright: the run did not start")
        c.ok(page.evaluate(f"{E}.UP()") and page.evaluate(f"{E}.W") == 560, "a tall desktop window should play upright")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate(f"!!{E}.G.sel"), "ArrowDown upright should pick a word")
        page.evaluate(f"(() => {{ const G = {E}.G; G.sel = G.objs.find(o => o.rw && o.isT); }})()")   # the right word
        page.keyboard.down(" "); page.wait_for_timeout(80); page.keyboard.up(" ")
        c.ok(wait_until(page, f"{E}.G.phase === 'resolved'"), "Space upright should shoot the highlighted word")
        # controller: next question, D-pad down picks, A shoots
        page.evaluate(f"(() => {{ {E}.G.pt = 9; }})()"); page.keyboard.press("Enter")
        c.ok(wait_until(page, f"{E}.G.phase === 'active'"), "keyboard upright: the next question did not come")
        page.evaluate(f"{E}.G.sel = null")
        pad_tap(page, 13)
        c.ok(page.evaluate(f"!!{E}.G.sel"), "D-pad down upright should pick a word")
        page.evaluate(f"(() => {{ const G = {E}.G; G.sel = G.objs.find(o => o.rw && o.isT); }})()")
        pad_tap(page, 0)
        c.ok(wait_until(page, f"{E}.G.phase === 'resolved'"), "A upright should shoot the highlighted word")
        c.ok(not errors, f"keyboard / controller upright: JS errors {errors}")

    # 3. Carga upright: still Gire o celular
    with game_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as (page, errors):
        page.evaluate(f"{E}.startRun('step', 'u0-praticar')")
        c.ok(wait_until(page, "!document.getElementById('rotate').classList.contains('hidden')") and page.evaluate(f"{E}.G.state") == "paused",
             "a Carga run upright should wait behind Gire o celular")
        c.ok(not errors, f"Carga upright: JS errors {errors}")

    # 4. turning the phone mid-run
    with game_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as (page, errors):
        c.ok(page.evaluate(START, None) == "active", "turning: the run did not start")
        wait_until(page, SETTLED, timeout=20000)
        t0 = page.evaluate(f"{E}.G.q.t0")
        page.set_viewport_size({"width": 844, "height": 390})
        c.ok(wait_until(page, f"{E}.G.state === 'paused' && {E}.W === 1280"), "turning sideways mid-run should pause on the 1280x720 stage")
        c.ok(page.is_visible("#s-pause") and page.is_hidden("#rotate"), "turning an Atirador run: the pause screen, no Gire o celular")
        side = page.evaluate(f"{E}.G.objs.filter(o => o.rw).every(o => o.x === o.lx && o.ty === o.lty)")
        c.ok(side, "sideways again, the tiles should go back to their sideways places")
        page.wait_for_timeout(300)
        page.tap("#resume")
        c.ok(page.evaluate(f"{E}.G.state") == "play", "Continuar after turning should resume")
        c.ok(page.evaluate(f"{E}.G.q.t0") >= t0 + 250, "the pause should stay out of the decision time")
        page.set_viewport_size({"width": 390, "height": 844})
        c.ok(wait_until(page, f"{E}.G.state === 'paused' && {E}.W === 560"), "turning upright mid-run should pause on the upright stage")
        page.tap("#resume")
        check_layout(c, page, "turned upright again")
        c.ok(not errors, f"turning: JS errors {errors}")

    # 5. the backdrop upright: baked under its own key, Leves half size
    with game_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as (page, errors):
        page.evaluate(f"{E}.loadPlayArt()")
        ok = wait_until(page, f"{E}.PICS[{E}.PLAYART.bgNebula].ok && {E}.PICS[{E}.PLAYART.bgPlanet].ok", timeout=20000)
        c.ok(ok, "backdrop pictures did not load")
        c.ok(page.evaluate("(bakeBg(), [bgKey, bgCanvas.width, bgCanvas.height])") == ["H11P", 720, 1280], f"upright backdrop (high): {page.evaluate('[bgKey, bgCanvas.width]')}")
        page.evaluate(f"{E}.save.settings.quality = 'low'")
        c.ok(page.evaluate("(bakeBg(), [bgKey, bgCanvas.width, bgCanvas.height])") == ["L11P", 360, 640], f"upright backdrop (Leves): {page.evaluate('[bgKey, bgCanvas.width]')}")
        c.ok(not errors, f"backdrop: JS errors {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
