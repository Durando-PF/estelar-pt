"""UP2 (2026-12-01): every Atirador step type and screen upright (part 2 of test_upright.py).
1. iPhone 15 and SE upright: Aprender, Praticar, Ouvir, Chefe (4 words), Revisar, Prática livre (campanha, pontos
   fracos) and the English course (practice, boss) all play upright (no Gire o celular) with the word tiles laid out
   cleanly (no overlap with each other, the panel or the ship).
2. A whole step played upright by tapping words, start to finish, ends on the summary; the summary, the reward and
   Unidade completa fit the upright screen (nothing cut off at the sides; their buttons reachable).
3. Pause and Por quê? upright fit; a toast never covers the question; the pause screen has Tela cheia upright where the
   browser can go full screen (not sideways, where the ⛶ button is)."""
import sys

from helpers import Checker, game_page, wait_until
from test_upright import LAYOUT, SETTLED, check_layout

E = "window.__estelar"
PHONES = [("iPhone 15", 390, 844), ("iPhone SE", 375, 667)]
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.meta.touchHinted = true; if (id === 'campaign' || id === 'weak') E.startRun(id); else E.startRun('step', id);
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.phase; }"""
FIN = """(id) => { const E = window.__estelar; E.startRun('step', id); const s = E.sess; s.correct = s.N; s.answered = s.N; endRun(); }"""
# every element matching sel inside the box sideways (and, with bottom, above the screen's bottom edge once scrolled to)
FITS = """(sel) => { const b = document.getElementById('box').getBoundingClientRect(), els = [...document.querySelectorAll(sel)].filter(e => e.offsetParent !== null);
  return {n: els.length, out: els.filter(e => { const r = e.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1 || r.width < 20; }).map(e => e.id || e.className || e.textContent.slice(0, 20))}; }"""
REACH = """(sel) => { const e = document.querySelector(sel); e.scrollIntoView({block: 'nearest'}); const r = e.getBoundingClientRect();
  return r.top >= 0 && r.bottom <= innerHeight + 1 && r.left >= 0 && r.right <= innerWidth + 1; }"""
PLAY_TAPS = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms)); E.simSpeed = 8; let taps = 0;
  try { for (let i = 0; i < 1500 && E.G.state === 'play'; i++) {
    if (E.G.phase === 'resolved') document.getElementById('cont').click();
    else if ((E.G.phase === 'active' || E.G.phase === 'retry') && !E.G.bullets.some(b => b.to)) {
      const o = E.G.objs.find(o => o.rw && o.isT && !o.dead && !o.done && Math.abs(o.y - o.ty) < 3);
      if (o) { const x = STG.x + o.x * STG.s, y = STG.y + o.y * STG.s, el = document.getElementById('touch');
        el.dispatchEvent(new PointerEvent('pointerdown', {pointerId: 40 + taps, clientX: x, clientY: y, bubbles: true}));
        el.dispatchEvent(new PointerEvent('pointerup', {pointerId: 40 + taps, clientX: x, clientY: y, bubbles: true})); taps++; } }
    await s(20); } } finally { E.simSpeed = 1; }
  return {taps, state: E.G.state, summary: !document.getElementById('s-summary').classList.contains('hidden'), aim: E.save.events.aim}; }"""


def main():
    c = Checker("upright_more")
    for name, w, h in PHONES:
        ph = dict(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=3)
        # 1. every step type
        with game_page(**ph) as (page, errors):
            for st in ["u1-aprender", "u1-praticar", "u1-ouvir", "u1-chefe", "u1-revisar", "campaign", "weak"]:
                c.ok(page.evaluate(START, st) == "active", f"{name} {st}: the run did not start upright")
                L = check_layout(c, page, f"{name} {st}")
                c.ok(not L["rot"] and L["state"] == "play", f"{name} {st}: should play upright, not ask to turn the phone")
                if st == "u1-chefe":
                    c.ok(L["n"] >= 3, f"{name}: the boss's words upright: {L['n']}")   # 4 when the unit has enough wrong options
                if st == "u1-ouvir":
                    c.ok(page.evaluate(f"{E}.sess.step.type") == "ouvir", f"{name}: the Ouvir step should be the listening step")
                page.evaluate(f"{E}.quitRun()")
            c.ok(not errors, f"{name} step types: JS errors {errors}")
        if name == "iPhone SE":   # the English course and the pause / Por quê? / toast checks: the smaller phone only
            with game_page(storage={"estelar_dir": "en"}, **ph) as (page, errors):
                for st in ["en-u1-practice", "en-u1-boss"]:
                    c.ok(page.evaluate(START, st) == "active", f"{name} {st}: the English run did not start upright")
                    L = check_layout(c, page, f"{name} {st}")
                    c.ok(not L["rot"], f"{name} {st}: English should play upright")
                    page.evaluate(f"{E}.quitRun()")
                c.ok(not errors, f"{name} English: JS errors {errors}")

        # 2. a whole step by tapping words, then the end screens
        with game_page(**ph) as (page, errors):
            c.ok(page.evaluate(START, "u1-aprender") == "active", f"{name}: Aprender did not start")
            aim0 = page.evaluate(f"{E}.save.events.aim")
            r = page.evaluate(PLAY_TAPS)
            c.ok(r["summary"] and r["taps"] >= 8, f"{name}: a whole step played upright by taps should end on the summary: {r}")
            c.ok(r["aim"] == aim0, f"{name}: tapping words must never log aim misses: {r}")
            c.ok(page.evaluate(f"!!{E}.save.trail.steps['u1-aprender']"), f"{name}: the upright run should count for the step")
            f = page.evaluate(FITS, "#s-summary button, #sumbody .sumstars, #sumbody .xpgain")
            c.ok(f["n"] >= 3 and not f["out"], f"{name}: summary cut off at the sides: {f}")
            c.ok(page.evaluate(REACH, "#sumgo") and page.evaluate(REACH, "#totrail"), f"{name}: the summary's buttons should be reachable")
            for sid in ["u1-praticar", "u1-ouvir", "u1-revisar", "u1-chefe"]:
                page.evaluate(f"({FIN})('{sid}')")
            c.ok(page.inner_text("#sumbody h2") == "Unidade completa!", f"{name}: finishing the unit should show Unidade completa")
            f = page.evaluate(FITS, "#sumfoot button, #sumbody h2, #sumbody .sumpic")
            c.ok(f["n"] == 5 and not f["out"] and page.evaluate(REACH, "#sumgo"), f"{name}: Unidade completa's Continuar should fit: {f}")
            page.tap("#sumgo")
            c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.step.unit.id") == "u2", f"{name}: Continuar on Unidade completa should start the next unit")
            c.ok(not errors, f"{name} end screens: JS errors {errors}")

        if name != "iPhone SE":
            continue
        # 3. pause, Por quê?, toasts upright
        with game_page(**ph) as (page, errors):
            page.evaluate(START, "u1-praticar")
            wait_until(page, SETTLED)
            t = page.evaluate("(() => { const o = window.__estelar.G.objs.find(o => o.rw && !o.isT); return {x: STG.x + o.x * STG.s, y: STG.y + o.y * STG.s}; })()")
            page.touchscreen.tap(t["x"], t["y"])
            c.ok(wait_until(page, f"{E}.G.phase === 'retry'"), f"{name}: wrong word did not answer")
            page.tap("#whyb")
            c.ok(page.is_visible("#explain"), f"{name}: Por quê? should open upright")
            f = page.evaluate(FITS, "#explain .exbox, #exclose")
            c.ok(f["n"] == 2 and not f["out"] and page.evaluate(REACH, "#exclose"), f"{name}: the Por quê? box should fit upright: {f}")
            page.tap("#exclose")
            page.evaluate("toast('Um aviso de teste para ver onde ele fica na tela.')")
            ov = page.evaluate("""(() => { const a = document.querySelector('#toasts .toast').getBoundingClientRect(), b = document.getElementById('panel').getBoundingClientRect();
              return a.top < b.bottom && b.top < a.bottom; })()""")
            c.ok(not ov, f"{name}: a toast upright should not cover the question panel")
            page.evaluate(f"{E}.pauseGame()")
            f = page.evaluate(FITS, "#s-pause button")
            c.ok(f["n"] >= 5 and not f["out"], f"{name}: the pause screen should fit upright, with Tela cheia: {f}")
            c.ok(page.is_visible("#pfs"), f"{name}: Tela cheia should be on the pause screen upright")
            page.set_viewport_size({"width": h, "height": w})
            c.ok(wait_until(page, f"{E}.W === 1280") and page.is_hidden("#pfs"), f"{name}: sideways the pause screen stays as it was (full screen is a button in play)")
            c.ok(not errors, f"{name} pause / Por quê?: JS errors {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
