"""Phone tests, part 2 (split from test_mobile.py so the test runs stay balanced): desktop shows no touch controls,
the iPhone Safari hint (play from the icon, backups), play mode (no browser gestures during play, drag from the black
bars, Por quê? still scrolls), map taps (touch tolerance near step circles; the unit's picture opens its step).
Part 1 (test_mobile.py): iPhone / Android portrait and landscape fit, rotate prompt, drag, ATIRAR, tap to continue."""
import sys

from helpers import PAGE, Checker, new_context, wait_until
from test_mobile import E, VIS


def main():
    c = Checker("mobile_touch")
    # --- desktop is unchanged: no touch controls, keyboard hint shown ---
    b = new_context(viewport={"width": 1280, "height": 720})
    page = b.new_page()
    page.route("http*://**", lambda r: r.abort())
    page.goto(PAGE)
    page.wait_for_function("window.__estelar !== undefined")
    page.evaluate("window.__estelar.startRun('level', 1)")
    c.ok(not page.is_visible("#fire") and page.is_visible("#keys"), "desktop shows touch controls")
    b.close()
    # N3: in a Safari tab on iPhone, the hint says to play from the Home Screen icon and why (progress can be erased)
    ctx = new_context(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3,
                        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())
    page.goto(PAGE)
    page.wait_for_function("window.__estelar !== undefined")
    page.evaluate("window.__estelar.showScreen('menu')")
    hint = page.inner_text("#mobhint")
    c.ok("ícone" in hint and "7 dias" in hint and "Exportar" in hint, f"iPhone Safari hint should explain the Home Screen icon and backups: {hint}")
    ctx.close()

    # M3 stutter fix: during play the browser gets no gestures anywhere (black bars included), the page-wide
    # touchmove listener is off, the Por quê? box still scrolls, and a real finger drag from a black bar steers.
    # Screen size from the owner's ?perf report (Firefox on iPhone, landscape): 750x322 -> bars of ~89 px.
    ctx = new_context(viewport={"width": 750, "height": 322}, is_mobile=True, has_touch=True, device_scale_factor=3)
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(PAGE)
    page.wait_for_function("window.__estelar !== undefined")
    cdp = ctx.new_cdp_session(page)
    def doc_listeners():
        obj = cdp.send("Runtime.evaluate", {"expression": "document"})["result"]["objectId"]
        return [(l["type"], l["passive"]) for l in cdp.send("DOMDebugger.getEventListeners", {"objectId": obj})["listeners"]]
    ta = "getComputedStyle(document.documentElement).touchAction"
    c.ok(page.evaluate(ta) != "none" and ("touchmove", False) in doc_listeners(), "menus: normal touch handling and the pinch guard")
    page.evaluate("(() => { const E = window.__estelar; E.ST.adv = 'auto'; E.startRun('level', 1); })()")
    page.wait_for_function("window.__estelar.G.phase === 'active'")
    L = doc_listeners()
    c.ok(page.evaluate("document.documentElement.classList.contains('playing')") and page.evaluate(ta) == "none",
         f"during play the whole page should have touch-action none: {page.evaluate(ta)}")
    c.ok(("touchmove", False) not in L and ("gesturestart", False) in L, f"during play: no blocking touchmove listener, pinch still blocked: {L}")
    c.ok(page.evaluate("getComputedStyle(document.querySelector('.exbox')).touchAction") == "pan-y", "the Por quê? box should still scroll during play")
    # a real touch drag that starts in the left black bar steers the ship
    bar = page.evaluate("(() => { const r = document.getElementById('box').getBoundingClientRect(); return {left: r.left, cy: r.top + r.height * 0.7}; })()")
    c.ok(bar["left"] > 40, f"expected black bars at this size: {bar}")
    x0 = page.evaluate("window.__estelar.G.player.x")
    x, y = bar["left"] / 2, bar["cy"]
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    for i in range(1, 9):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + i * 12, "y": y}]})
        page.wait_for_timeout(30)
    wait_until(page, f"{E}.G.player.x > {x0 + 60}")   # was a fixed 500 ms
    x1 = page.evaluate("window.__estelar.G.player.x")
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    c.ok(x1 > x0 + 60, f"a drag starting in the black bar should steer the ship ({x0:.0f} -> {x1:.0f})")
    # pause / resume / quit switch play mode off and on again
    page.keyboard.press("Escape")
    page.wait_for_function("window.__estelar.G.state === 'paused'")
    c.ok(page.evaluate(ta) != "none", "the pause screen should get normal touch handling back")
    page.click("#resume")
    page.wait_for_function("window.__estelar.G.state === 'play'")
    c.ok(page.evaluate(ta) == "none", "resuming should switch play mode on again")
    page.evaluate("window.__estelar.quitRun()")
    c.ok(page.evaluate(ta) != "none" and ("touchmove", False) in doc_listeners(), "after quitting, menus should get normal touch handling and the pinch guard back")
    c.ok(not errors, f"JS errors: {errors}")
    ctx.close()

    # Map touch taps: a short tap near a step circle opens it (tap tolerance resolved by position). Added on a wrong
    # diagnosis (an "iPhone hit-test bug", DEVELOPMENT_LOG 2026-11-29); the cases still check the tolerance, swipes,
    # empty space, no ghost start, Jogar, and (below) the real fix: the unit's satellite opens its step.
    for vp in ({"width": 402, "height": 812}, {"width": 750, "height": 402}):
        ctx = new_context(viewport=vp, is_mobile=True, has_touch=True, device_scale_factor=3)
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        page.wait_for_timeout(300)
        page.evaluate("audioInit()")   # the first tap starts the sound: on a busy machine that alone can pass the 600 ms a tap may take
        def centre(step):
            page.evaluate(f"(E => {{ const u = E.STEP['{step}'].unit; if (u.host) E.openSide(u.id); else E.showUnit(u.id); }})(window.__estelar)")
            # the place to tap, once the map has stopped gliding (its own smooth scroll starts a moment after it opens)
            return page.evaluate(f"""(async () => {{ const m = document.getElementById('map');
              let b, r, still = 0, last = '';
              for (let i = 0; i < 2000 && still < 12; i++) {{
                b = document.querySelector('[data-step="{step}"]');   // looked up each time: the map can be drawn again meanwhile
                if (!b) {{ still = 0; await new Promise(f => setTimeout(f, 30)); continue; }}
                const want = Math.max(0, document.getElementById('path').offsetTop + b.offsetTop + b.offsetHeight / 2 - m.clientHeight / 2);
                if (!still) m.scrollTo({{top: want, behavior: 'instant'}});
                await new Promise(f => setTimeout(f, 30)); await new Promise(f => requestAnimationFrame(f));
                r = b.getBoundingClientRect(); const k = r.left + ',' + r.top; still = k === last ? still + 1 : 0; last = k; }}
              return {{x: r.left + r.width / 2, y: r.top + r.height / 2}}; }})()""")
        def bug_tap(pt, dx=0, pid=11):   # a touch whose reported target is the map background, at a step's position
            # down and up in one task: over 600 ms apart is a press, not a tap
            page.evaluate("""([x, y, dx, id]) => { const el = document.getElementById('path'), ev = (t, x) => el.dispatchEvent(new PointerEvent(t,
              {pointerType: 'touch', pointerId: id, clientX: x, clientY: y, bubbles: true})); ev('pointerdown', x); ev('pointerup', x + dx); }""", [pt["x"], pt["y"], dx, pid])
            page.wait_for_timeout(150)
        card = lambda: page.is_visible("#sc-go")
        title = lambda: page.inner_text("#sc-title")
        tag = f"{vp['width']}x{vp['height']}"
        for step in ("u0-praticar", "c2-ouvir", "u1-aprender"):   # each on its own game's map (H3a)
            page.evaluate(f"(E => {{{{ const u = E.STEP['{step}'].unit; E.openMap(u.host ? 'shooter' : u.game); if (u.host) E.openSide(u.id); else E.showUnit(u.id); }}}})(window.__estelar)"); page.wait_for_timeout(100)
            bug_tap(centre(step))
            want = page.evaluate(f"window.__estelar.STEP['{step}'].name")
            c.ok(card() and want in title(), f"{tag}: a tap delivered to the map background should open {step}: {card() and title()}")
        page.evaluate("window.__estelar.openMap('shooter'); window.__estelar.openSide('u0')"); page.wait_for_timeout(100)
        bug_tap(centre("u0-praticar"), dx=40)
        c.ok(not card(), f"{tag}: a swipe should not open a step")
        empty = page.evaluate("""(() => { const m = document.getElementById('map').getBoundingClientRect(), bs = [...document.querySelectorAll('#path [data-step]')].map(b => b.getBoundingClientRect());
          for (let y = m.top + 4; y < m.bottom; y += 6) for (let x = m.left + 4; x < m.right; x += 6)
            if (bs.every(r => Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)) > 60)) return {x, y};
          return null; })()""")
        if empty:
            bug_tap(empty)
            c.ok(not card(), f"{tag}: a tap on empty map space should not open a step")
        # a real finger tap: the card opens, the browser's follow-up click doesn't start the run by itself
        page.evaluate("window.__estelar.openMap('shooter'); window.__estelar.openSide('u0')"); page.wait_for_timeout(100)
        pt = centre("u0-praticar"); page.touchscreen.tap(pt["x"], pt["y"])
        wait_until(page, VIS.format("#sc-go")); page.wait_for_timeout(300)   # time for a stray follow-up click to start the run
        c.ok(card() and page.evaluate("window.__estelar.G.state") != "play", f"{tag}: a real tap should open the card and not start the run by itself")
        r = page.evaluate("(() => { const r = document.getElementById('sc-go').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()")
        page.touchscreen.tap(r["x"], r["y"]); wait_until(page, f"{E}.sess && {E}.sess.step && {E}.sess.step.id === 'u0-praticar'")
        c.ok(page.evaluate("window.__estelar.sess && window.__estelar.sess.step && window.__estelar.sess.step.id") == "u0-praticar", f"{tag}: Começar should start the step")
        page.evaluate("window.__estelar.quitRun()"); page.evaluate("window.__estelar.showScreen('hub')")
        page.locator("#hubplay").click(trial=True)   # waits until Jogar is visible and has stopped moving (was a fixed 900 ms)
        r = page.evaluate("(() => { const r = document.getElementById('hubplay').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()")
        page.touchscreen.tap(r["x"], r["y"]); wait_until(page, f"!!{E}.sess")
        c.ok(page.evaluate("!!window.__estelar.sess") and not card(), f"{tag}: Jogar should still start the recommended run (portrait: paused on 'Gire o celular')")
        # a finger tap on the Carga perdida satellite opens the unit's next step (owner's tap, screenshot 2026-11-29)
        page.evaluate("window.__estelar.quitRun()"); page.evaluate("window.__estelar.openMap('shooter')")
        page.evaluate("window.__estelar.openSide('u0')")
        page.locator("#upic").click(trial=True)   # visible and still (was a fixed 900 ms)
        pt = page.evaluate("""(() => { const r = document.getElementById('upic').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()""")
        page.touchscreen.tap(pt["x"], pt["y"]); wait_until(page, VIS.format("#sc-go"))
        c.ok(card() and page.evaluate("window.__estelar.G.state") != "play", f"{tag}: tapping the Carga perdida satellite should open its step card")
        c.ok(not errors, f"{tag}: JS errors: {errors}")
        ctx.close()
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
