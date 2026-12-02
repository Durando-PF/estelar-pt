"""Tap to shoot (2026-12-01): on a touch phone (landscape) a tap on a word tile fires a shot at that tile and answers
with it: a wrong word is a wrong answer (retry), the marked word in retry resolves; a tap just beside a tile's plate
still counts; two quick taps make one shot; a touch away from the tiles still steers (drag), and before the question
can be answered a tap on a tile shoots nothing. Atirador only: Carga's bubbles are never tap-shot."""
import sys

from helpers import Checker, game_page, wait_until

PHONE = dict(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3)
# a tap aims at a place read a moment before: wait until the tiles have glided to theirs
GLIDE = """() => { window.settled = async () => { const E = window.__estelar;
  for (let i = 0; i < 2000 && !E.G.objs.filter(o => o.rw && !o.dead && !o.done).every(o => Math.abs(o.y - o.ty) < 2); i++) await new Promise(r => setTimeout(r, 20)); }; }"""
START = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.settings.mix = 0; E.save.meta.touchHinted = true; E.playRecommended('shooter');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); await settled(); return E.G.phase; }"""
NEXT = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 2000 && !(E.G.state === 'play' && E.G.phase === 'active'); i++) {
    if (E.G.phase === 'resolved') { E.G.pt = 9; document.getElementById('cont').click(); } await s(20); }
  await settled(); return E.G.phase; }"""
# a tile's screen point: right = the answer or not; dx = stage px right of the tile's centre
TILE = """([right, dx]) => { const G = window.__estelar.G;
  const o = G.objs.find(o => o.rw && !o.done && !o.dead && (right ? o.isT : !o.isT));
  if (!o) return null; return {x: STG.x + (o.x + dx) * STG.s, y: STG.y + o.y * STG.s, word: o.word, rw: o.rw}; }"""
STATE = "({phase: window.__estelar.G.phase, tapped: window.__estelar.G.bullets.filter(b => b.to).length, aim: window.__estelar.save.events.aim})"


def main():
    c = Checker("tap_words")
    with game_page(**PHONE) as (page, errors):
        page.evaluate(GLIDE)
        c.ok(page.evaluate(START) == "active", "run did not start")
        aim0 = page.evaluate(STATE)["aim"]
        # wrong word: tapped -> one homing shot -> retry, a language answer (not an aim miss)
        t = page.evaluate(TILE, [False, 0])
        c.ok(t is not None, "no wrong word tile")
        if t:
            page.touchscreen.tap(t["x"], t["y"])
            page.touchscreen.tap(t["x"], t["y"])  # a quick second tap: still one shot
            c.ok(page.evaluate(STATE)["tapped"] <= 1, "two quick taps made two shots")
            c.ok(wait_until(page, "window.__estelar.G.phase === 'retry'"), f"tapping a wrong word did not answer it: {page.evaluate(STATE)}")
            c.ok(page.evaluate(STATE)["aim"] == aim0, "a tapped wrong word was logged as an aim miss")
        # retry: tap just beside the right word's plate -> resolved
        r = page.evaluate(TILE, [True, 0])
        if r:
            r = page.evaluate(TILE, [True, r["rw"] + 8])
            page.touchscreen.tap(r["x"], r["y"])
            c.ok(wait_until(page, "window.__estelar.G.phase === 'resolved'"), f"tapping beside the right word did not resolve: {page.evaluate(STATE)}")
        # next question: right word straight away
        c.ok(page.evaluate(NEXT) == "active", "no next question")
        r = page.evaluate(TILE, [True, 0])
        if r:
            page.touchscreen.tap(r["x"], r["y"])
            c.ok(wait_until(page, "window.__estelar.G.phase === 'resolved'"), "tapping the right word did not resolve")
        # a touch away from the tiles steers, shoots nothing
        c.ok(page.evaluate(NEXT) == "active", "no third question")
        x0 = page.evaluate("window.__estelar.G.player.x")
        sx, sy = page.evaluate("[STG.x + 200 * STG.s, STG.y + 650 * STG.s]")
        page.evaluate("""([x, y]) => { const t = document.getElementById('touch'), o = {pointerId: 7, isPrimary: true, pointerType: 'touch', bubbles: true, cancelable: true};
          t.dispatchEvent(new PointerEvent('pointerdown', {...o, clientX: x, clientY: y}));
          t.dispatchEvent(new PointerEvent('pointermove', {...o, clientX: x - 60, clientY: y})); }""", [sx, sy])
        c.ok(wait_until(page, f"window.__estelar.G.player.x < {x0} - 20"), "a drag away from the words no longer steers")
        page.evaluate("""([x, y]) => document.getElementById('touch').dispatchEvent(new PointerEvent('pointerup', {pointerId: 7, pointerType: 'touch', bubbles: true, clientX: x, clientY: y}))""", [sx, sy])
        s = page.evaluate(STATE)
        c.ok(s["tapped"] == 0 and s["phase"] == "active", f"a drag shot something: {s}")
        # before the question can be answered (arrive), a tap on a tile does nothing
        page.evaluate("window.__estelar.G.phase = 'arrive'")
        r = page.evaluate(TILE, [True, 0])
        if r:
            page.touchscreen.tap(r["x"], r["y"])
            c.ok(page.evaluate(STATE)["tapped"] == 0, "a tap shot a word before the question could be answered")
        # Carga (objects) is left out: a tap on its bubbles steers as before and shoots nothing
        page.evaluate("window.__estelar.quitRun()")
        ty = page.evaluate("""async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
          E.startRun('step', 'u0-escrever'); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.q && E.G.q.type; }""")
        c.ok(ty == "obj", f"no Carga question: {ty}")
        hits = page.evaluate("""() => { const G = window.__estelar.G; let n = 0;
          for (const o of G.objs) { if (tileAt({x: o.x, y: o.y})) n++; } return [n, G.objs.length]; }""")
        c.ok(hits[0] == 0 and hits[1] > 0, f"Carga objects can be tap-shot: {hits}")
        b = page.evaluate("(() => { const o = window.__estelar.G.objs.find(o => !o.dead); return o && [STG.x + o.x * STG.s, STG.y + o.y * STG.s]; })()")
        if b:
            page.touchscreen.tap(b[0], b[1])
            c.ok(page.evaluate(STATE)["tapped"] == 0, "a tap on a Carga bubble fired a tapped shot")
        c.ok(not errors, f"page errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
