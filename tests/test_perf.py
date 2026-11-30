"""Stutter probe (js/perf.js): inert without ?perf (nothing wrapped, no overlay); with ?perf it shows an overlay,
times frames, attributes a slow frame to game script time and a save to the save column, and builds a report;
the hidden switch (5 taps on the Configurações title) turns it on and off for the Home Screen app;
on touch screens it lists the last taps and any JavaScript errors."""
import sys

from helpers import Checker, PAGE, game_page
from playwright.sync_api import sync_playwright

NATIVE = """() => ({
  stringify: /\\[native code\\]/.test(JSON.stringify.toString()),
  setItem: /\\[native code\\]/.test(Storage.prototype.setItem.toString()),
  raf: /\\[native code\\]/.test(window.requestAnimationFrame.toString()),
  createElement: /\\[native code\\]/.test(document.createElement.toString()),
  drawImage: /\\[native code\\]/.test(CanvasRenderingContext2D.prototype.drawImage.toString()),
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
        # a long game-script frame (the game loop runs inside the wrapped requestAnimationFrame).
        # Forget slow frames from page load first: on a slow PC they can be as long as the test frame.
        page.evaluate("window.__perf.worst = []")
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
        c.ok("frames" in r and "save" in r and "app (ícone)" in r and "ms @" in r and "scroll" in r and "toque" in r and "?perf" in r,
             f"report text incomplete: {r[:400]}")
        page.click("text=Zerar")
        c.ok(page.evaluate("window.__perf.worst.length") == 0, "Zerar should clear the list")
        # the game still plays normally with the probe on
        page.evaluate("window.__estelar.startRun('level', 1)")
        page.wait_for_function("window.__estelar.G.phase === 'active'")
        page.evaluate("(() => { const E = window.__estelar, t = E.G.objs.find(o => o.isT); E.answer(t, 'shot', t.x); })()")
        c.ok(page.evaluate("window.__estelar.save.answered") == 1, "the game did not record an answer with the probe on")
        # Carga: a slow frame right after a new bubble with a never-drawn picture shows bubbles / new / 1ª imagem / voz
        page.evaluate("window.__estelar.quitRun()")
        page.evaluate("window.__estelar.startRun('step', 'u0-praticar')")
        page.wait_for_function("window.__estelar.G.phase === 'active' && window.__estelar.G.objs.length > 2")
        page.click("text=Zerar")
        page.evaluate("""() => new Promise(res => requestAnimationFrame(() => { const E = window.__estelar, o = E.G.objs.find(o => o.kind === 'bubble');
          E.G.objs.push(Object.assign({}, o, {y: 200, dead: false, done: false}));
          const c = document.createElement('canvas'); c.width = c.height = 8; document.getElementById('cv').getContext('2d').drawImage(c, 0, 0);
          const t = performance.now(); while (performance.now() - t < 120) {} res(); }))""")
        page.wait_for_timeout(300)
        w = page.evaluate("window.__perf.worst")
        h = max(w, key=lambda x: x["gap"]) if w else {}
        c.ok(h.get("newObj", 0) >= 1 and h.get("first", 0) >= 1 and h.get("newCv", 0) >= 1 and h.get("objs", 0) > 2 and h.get("sinceNew") == 0,
             f"new bubble / first picture / canvas not attributed to the slow frame: {h}")
        r = page.evaluate("window.__perf.report()")
        c.ok("bolhas" in r and "1ª imagem" in r and "canvas novo" in r and "voz" in r and " há " in r, f"report misses the new fields: {r[-600:]}")
        c.ok(not errors, f"JS errors with ?perf: {errors}")
        b.close()

    # 2b. touch screen: the report lists the last taps (where, what was under the finger, did a card open) and errors
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_context(viewport={"width": 750, "height": 402}, is_mobile=True, has_touch=True, device_scale_factor=3).new_page()
        page.route("http*://**", lambda r: r.abort())
        page.goto(PAGE + "?perf")
        page.wait_for_function("window.__estelar !== undefined && window.__perf && window.__perf.frames > 5")
        page.evaluate("window.__estelar.openMap('objects')")   # H3a: the hub is home; u0 is on the Carga map
        pt = page.evaluate("""(() => { const m = document.getElementById('map'), b = document.querySelector('[data-step="u0-praticar"]');
          m.scrollLeft = Math.max(0, b.offsetLeft - m.clientWidth / 2); const r = b.getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()""")
        page.touchscreen.tap(pt["x"], pt["y"])
        page.wait_for_timeout(400)
        page.evaluate("setTimeout(() => { throw new Error('probe test error'); }, 0)")
        page.wait_for_timeout(200)
        r = page.evaluate("window.__perf.report()")
        c.ok("toques:" in r and "passo u0-praticar" in r and "abriu:" in r, f"tap trace missing or wrong: {r[-500:]}")
        c.ok("erros:" in r and "probe test error" in r, f"errors not captured: {r[-300:]}")
        try:   # the overlay redraws once a second
            page.wait_for_function("document.body.innerText.includes('ERROS')", timeout=3000); flagged = True
        except Exception:
            flagged = False
        c.ok(flagged, "the overlay should flag errors")
        b.close()

    # 3. the hidden switch (Home Screen app: no ?perf): 5 taps on the Configurações title turn the probe on for the
    #    next launch, 5 more turn it off; 4 taps do nothing
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_context(viewport={"width": 1280, "height": 720}).new_page()
        page.route("http*://**", lambda r: r.abort())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE); page.evaluate("localStorage.clear(); localStorage.setItem('estelar_dir', 'pt')"); page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate("window.__estelar.save.answered = 7; window.__estelar.showScreen('settings')")
        snap = "JSON.stringify(Object.keys(localStorage).filter(k => k !== 'estelar_perf').sort().map(k => [k, localStorage.getItem(k)]))"
        before = page.evaluate(snap)
        for _ in range(4): page.click("#settitle")
        c.ok(page.evaluate("localStorage.getItem('estelar_perf')") is None, "4 taps should not switch the probe")
        page.click("#settitle")
        c.ok(page.evaluate("localStorage.getItem('estelar_perf')") == "1" and page.is_visible("text=LIGADA"), "5 taps should switch the probe on, with a toast")
        c.ok(page.evaluate(snap) == before, "the switch must touch nothing but its own flag")
        page.reload(); page.wait_for_function("window.__estelar !== undefined && window.__perf && window.__perf.frames > 5")
        c.ok(page.is_visible("text=Copiar") and "botão escondido" in page.evaluate("window.__perf.report()"), "after reopening, the probe should run without ?perf")
        page.evaluate("window.__estelar.showScreen('settings')")
        for _ in range(5): page.click("#settitle")
        c.ok(page.evaluate("localStorage.getItem('estelar_perf')") is None, "5 more taps should switch it off")
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        n = page.evaluate(NATIVE)
        c.ok(all(n.values()), f"switched off: nothing wrapped or shown after reopening: {n}")
        c.ok(not errors, f"JS errors: {errors}")
        b.close()
    # 5. iPhone audio: the game leaves the audio mode alone ('playback' was tried 2026-11-29 and undone), the probe
    #    shows it, and a voice that ends is timed ("terminou")
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 720})
        ctx.add_init_script("navigator.audioSession = {type: 'auto'};")
        page = ctx.new_page(); page.route("http*://**", lambda r: r.abort()); errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE + "?perf")
        page.wait_for_function("window.__estelar !== undefined && window.__perf && window.__perf.frames > 10")
        c.ok(page.evaluate("navigator.audioSession.type") == "auto", "audio mode changed before any tap")
        page.mouse.click(640, 200)
        c.ok(page.evaluate("navigator.audioSession.type") == "auto", "the game should no longer change the audio mode")
        page.evaluate("window.__perf.worst = []")  # only the frame below, not slow frames from page load
        page.evaluate("""() => new Promise(res => { const u = new SpeechSynthesisUtterance('oi');
          speechSynthesis.speak(u);
          u.dispatchEvent(new Event('start')); u.dispatchEvent(new Event('end'));
          requestAnimationFrame(() => { const t = performance.now(); while (performance.now() - t < 120) {} res(); }); })""")
        page.wait_for_timeout(300)
        w = page.evaluate("window.__perf.worst")
        h = max(w, key=lambda x: x["gap"]) if w else {}
        c.ok(h.get("sinceVoiceEnd", 1e9) < 1000, f"voice end not timed: {h}")
        r = page.evaluate("window.__perf.report()")
        c.ok("sessão de áudio auto" in r and "terminou" in r, f"report misses the audio session / voice end: {r[:600]}")
        c.ok(not errors, f"JS errors: {errors}")
        b.close()
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
