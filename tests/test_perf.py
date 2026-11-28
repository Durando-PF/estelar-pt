"""Stutter probe (js/perf.js): inert without ?perf (nothing wrapped, no overlay); with ?perf it shows an overlay,
times frames, attributes a slow frame to game script time and a save to the save column, and builds a report."""
import sys

from helpers import Checker, PAGE, game_page
from playwright.sync_api import sync_playwright

NATIVE = """() => ({
  stringify: /\\[native code\\]/.test(JSON.stringify.toString()),
  setItem: /\\[native code\\]/.test(Storage.prototype.setItem.toString()),
  raf: /\\[native code\\]/.test(window.requestAnimationFrame.toString()),
  perf: window.__perf === undefined,
  overlay: !document.querySelector('div[style*="99999"]') })"""


def main():
    c = Checker("perf")
    # 1. without ?perf: the probe does nothing at all
    with game_page() as (page, errors):
        n = page.evaluate(NATIVE)
        c.ok(all(n.values()), f"without ?perf nothing should be wrapped or shown: {n}")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. with ?perf: overlay, frame timing, a slow frame and a save are attributed
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_context(viewport={"width": 1280, "height": 720}).new_page()
        page.route("http*://**", lambda r: r.abort())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE + "?perf")
        page.wait_for_function("window.__estelar !== undefined && window.__perf && window.__perf.frames > 30")
        c.ok(page.is_visible("text=Copiar") and page.is_visible("text=Zerar"), "with ?perf the overlay should show")
        # a long game-script frame (the game loop runs inside the wrapped requestAnimationFrame)
        page.evaluate("""() => new Promise(res => requestAnimationFrame(() => { const t = performance.now(); while (performance.now() - t < 140) {} res(); }))""")
        page.wait_for_timeout(300)
        w = page.evaluate("window.__perf.worst")
        c.ok(w and w[0]["gap"] >= 130 and w[0]["js"] >= 130, f"a 140 ms script frame should be caught with its script time: {w[:1]}")
        # a save inside a frame shows up in that frame's save column
        page.evaluate("""() => new Promise(res => requestAnimationFrame(() => { const E = window.__estelar;
          for (let i = 0; i < 3000; i++) E.SV.pushLog(E.save, {t: i, m: 'objects', f: 'v:carro', k: 'x', qt: 'obj', mod: 'both', r: 'ok', rt: 1, ch: 'carro'});
          const t = performance.now(); while (performance.now() - t < 60) {} localStorage.setItem('estelar_perf_probe', JSON.stringify(E.save)); res(); }))""")
        page.wait_for_timeout(300)
        w = page.evaluate("window.__perf.worst")
        c.ok(any(h["saves"] >= 1 and h["saveKB"] > 100 for h in w), f"a large save inside a slow frame should be attributed: {w[:3]}")
        r = page.evaluate("window.__perf.report()")
        c.ok("frames" in r and "save" in r and "app (ícone)" in r and "ms @" in r, f"report text incomplete: {r[:300]}")
        page.click("text=Zerar")
        c.ok(page.evaluate("window.__perf.worst.length") == 0, "Zerar should clear the list")
        # the game still plays normally with the probe on
        page.evaluate("window.__estelar.startRun('level', 1)")
        page.wait_for_function("window.__estelar.G.phase === 'active'")
        page.evaluate("(() => { const E = window.__estelar, t = E.G.objs.find(o => o.isT); E.answer(t, 'shot', t.x); })()")
        c.ok(page.evaluate("window.__estelar.save.answered") == 1, "the game did not record an answer with the probe on")
        c.ok(not errors, f"JS errors with ?perf: {errors}")
        b.close()
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
