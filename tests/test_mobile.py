"""Phone tests: the stage fits iPhone/Android screens, portrait menus fit, and touch controls work."""
import sys

from playwright.sync_api import sync_playwright

from helpers import PAGE, Checker

PHONES = [("iPhone", 390, 844, 3), ("Android", 412, 915, 2.625)]

WAIT_ACTIVE = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 100 && E.G.phase !== 'active'; i++) await s(25); return E.G.phase; }"""


def phone(p, w, h, dpr):
    ctx = p.chromium.launch().new_context(viewport={"width": w, "height": h}, is_mobile=True,
                                          has_touch=True, device_scale_factor=dpr)
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(PAGE)
    page.evaluate("localStorage.clear(); localStorage.setItem('estelar_dir', 'pt')")
    page.reload()
    page.wait_for_function("window.__estelar !== undefined")
    return ctx, page, errors


def box_rect(page):
    return page.evaluate("(() => { const r = document.getElementById('box').getBoundingClientRect();"
                         " return {x: r.x, y: r.y, w: r.width, h: r.height, sw: document.documentElement.scrollWidth,"
                         " iw: innerWidth, ih: innerHeight}; })()")


def main():
    c = Checker("mobile")
    with sync_playwright() as p:
        for name, w, h, dpr in PHONES:
            # --- portrait: menu fits the screen width, play asks to rotate ---
            ctx, page, errors = phone(p, w, h, dpr)
            r = box_rect(page)
            c.ok(r["sw"] <= r["iw"] + 1, f"{name} portrait: page wider than screen ({r['sw']} > {r['iw']})")
            c.ok(abs(r["w"] - r["iw"]) < 2 and r["x"] >= -1, f"{name} portrait: menu not full width {r}")
            c.ok(page.evaluate("document.body.classList.contains('touch')"), f"{name}: touch mode not detected")
            # H3a: the hub is the home screen; in portrait it is a list that fits the width (Jogar on top, every place
            # fully inside the stage, no sideways scroll)
            c.ok(page.is_visible("#s-hub"), f"{name} portrait: the hub is not the home screen")
            hub = page.evaluate("""(() => { const b = document.getElementById('box').getBoundingClientRect(), s = document.getElementById('s-hub');
              const els = [...s.querySelectorAll('.place, #hubplay, .hub-ico')].map(e => e.getBoundingClientRect());
              const play = document.getElementById('hubplay').getBoundingClientRect(), first = s.querySelector('.place').getBoundingClientRect();
              return {inside: els.every(r => r.left >= b.left - 1 && r.right <= b.right + 1), n: s.querySelectorAll('.place').length,
                      side: s.scrollWidth <= s.clientWidth + 1, playFirst: play.bottom <= first.top + 1}; })()""")
            c.ok(hub["n"] >= 3 and hub["inside"] and hub["side"], f"{name} portrait: the hub does not fit the screen {hub}")
            c.ok(hub["playFirst"], f"{name} portrait: Jogar should come before the places in the list")
            # a game's map (Carga: a new player's next step is there) fits the narrow screen
            page.tap("[data-place=carga]")
            c.ok(page.is_visible("#s-trail"), f"{name} portrait: tapping Carga did not open its map")
            # H2: one unit at a time; the steps scroll up and down inside their own frame: the frame and the unit
            # card fit the screen, the current step is fully in view, and no step is cut off at the sides
            fit = page.evaluate("""(() => { const b = document.getElementById('box').getBoundingClientRect(), m = document.getElementById('map').getBoundingClientRect();
              const cur = document.querySelector('.node.cur').getBoundingClientRect();
              const cut = [...document.querySelectorAll('.node')].filter(n => { const r = n.getBoundingClientRect(); return r.left < m.left - 1 || r.right > m.right + 1; }).length;
              const u = document.getElementById('unitcard').getBoundingClientRect();
              return {frame: m.left >= b.left - 1 && m.right <= b.right + 1 && m.bottom <= b.bottom + 1 && u.top >= b.top - 1 && u.right <= b.right + 1,
                      cur: cur.top >= m.top - 1 && cur.bottom <= m.bottom + 1 && cur.left >= m.left - 1 && cur.right <= m.right + 1, cut}; })()""")
            c.ok(fit["frame"], f"{name} portrait: the map does not fit the screen")
            c.ok(fit["cur"], f"{name} portrait: the current step is not in view")
            c.ok(fit["cut"] == 0, f"{name} portrait: {fit['cut']} steps cut off at the sides of the trail")
            c.ok(page.evaluate("document.getElementById('s-trail').scrollWidth <= document.getElementById('s-trail').clientWidth + 1"),
                 f"{name} portrait: trail scrolls sideways")
            # tap the first step: its card opens; Voltar goes back
            page.tap(".node.cur")
            c.ok(page.is_visible("#s-step"), f"{name}: tapping a step did not open its card")
            page.tap("#s-step [data-back]")
            c.ok(page.is_visible("#s-trail"), f"{name}: Voltar on the step card did not return to the trail")
            page.tap("#homebtn"); page.tap("#s-hub [data-go=dash]"); page.tap("#freebtn")
            c.ok(page.is_visible("#mobhint"), f"{name}: no full-screen hint on the menu")
            page.tap("[data-go=campaign]")
            page.wait_for_timeout(300)
            c.ok(page.is_visible("#rotate"), f"{name} portrait: no 'turn your phone' prompt during play")
            c.ok(page.evaluate("window.__estelar.G.state") == "paused", f"{name} portrait: game not paused")
            # rotate to landscape: prompt disappears, pause menu remains, continue works
            page.set_viewport_size({"width": h, "height": w})
            page.wait_for_timeout(300)
            c.ok(not page.is_visible("#rotate"), f"{name}: rotate prompt stays after turning sideways")
            page.tap("#resume")
            c.ok(page.evaluate("window.__estelar.G.state") == "play", f"{name}: could not resume after rotating")
            c.ok(not errors, f"{name} portrait: JS errors {errors}")
            ctx.browser.close()

            # --- landscape: whole stage visible, drag steers, ATIRAR shoots ---
            ctx, page, errors = phone(p, h, w, dpr)
            r = box_rect(page)
            c.ok(r["x"] >= -1 and r["y"] >= -1 and r["x"] + r["w"] <= r["iw"] + 1 and r["y"] + r["h"] <= r["ih"] + 1,
                 f"{name} landscape: stage does not fit the screen {r}")
            c.ok(r["sw"] <= r["iw"] + 1, f"{name} landscape: page scrolls sideways")
            page.evaluate("window.__estelar.save.settings.mix = 0")  # fill-the-gap questions
            # H3a: the hub fits the landscape stage (places and Jogar inside it, nothing cut off at the bottom)
            hub = page.evaluate("""(() => { const b = document.getElementById('box').getBoundingClientRect();
              return [...document.querySelectorAll('#s-hub .place, #hubplay, #s-hub .hub-ico')].every(e => { const r = e.getBoundingClientRect();
                return r.left >= b.left - 1 && r.right <= b.right + 1 && r.top >= b.top - 1 && r.bottom <= b.bottom + 1; }); })()""")
            c.ok(page.is_visible("#s-hub") and hub, f"{name} landscape: the hub does not fit the stage")
            page.tap("#s-hub [data-go=dash]")
            page.tap("#freebtn")
            page.tap("[data-go=campaign]")
            c.ok(page.evaluate(WAIT_ACTIVE) == "active", f"{name}: question never became active")
            c.ok(page.is_visible("#fire") and page.is_visible("#tb-pause"), f"{name}: touch buttons missing")
            c.ok(page.is_visible("#hint"), f"{name}: no 'drag to move' hint on first play")
            # drag from the middle-left of the screen 120px to the right: the ship should move right
            x0 = page.evaluate("window.__estelar.G.player.x")
            sx, sy = r["x"] + r["w"] * 0.3, r["y"] + r["h"] * 0.6
            page.dispatch_event("#touch", "pointerdown", {"pointerId": 7, "clientX": sx, "clientY": sy, "isPrimary": True})
            page.dispatch_event("#touch", "pointermove", {"pointerId": 7, "clientX": sx + 120, "clientY": sy, "isPrimary": True})
            page.wait_for_timeout(400)
            page.dispatch_event("#touch", "pointerup", {"pointerId": 7, "clientX": sx + 120, "clientY": sy, "isPrimary": True})
            x1 = page.evaluate("window.__estelar.G.player.x")
            c.ok(x1 > x0 + 100, f"{name}: dragging did not steer the ship ({x0:.0f} -> {x1:.0f})")
            c.ok(page.is_hidden("#hint"), f"{name}: drag hint did not disappear after dragging")
            # touch buttons sit on the right, clear of the LÁ/AÍ/AQUI labels on the left
            bx = page.evaluate("document.getElementById('tb-pause').getBoundingClientRect().x")
            c.ok(bx > r["x"] + r["w"] * 0.8, f"{name}: touch buttons overlap the zone labels")
            # 'Seguir o dedo': touching a spot sends the ship there
            page.evaluate("window.__estelar.save.settings.touch = 'follow'")
            y0 = page.evaluate("window.__estelar.G.player.y")
            fx, fy = r["x"] + r["w"] * 0.2, r["y"] + r["h"] * 0.5
            page.dispatch_event("#touch", "pointerdown", {"pointerId": 8, "clientX": fx, "clientY": fy, "isPrimary": True})
            page.wait_for_timeout(600)
            page.dispatch_event("#touch", "pointerup", {"pointerId": 8, "clientX": fx, "clientY": fy, "isPrimary": True})
            pos = page.evaluate("[window.__estelar.G.player.x, window.__estelar.G.player.y]")
            c.ok(pos[0] < 400 and pos[1] < y0 - 100, f"{name}: 'seguir o dedo' did not fly to the finger {pos}")
            page.evaluate("window.__estelar.save.settings.touch = 'drag'")
            # put the ship under the right pod and tap ATIRAR once: the answer resolves
            page.evaluate("(() => { const E = window.__estelar, t = E.G.objs.find(o => o.isT); E.G.player.x = t.x; E.G.player.y = 640; })()")
            page.tap("#fire")
            page.wait_for_timeout(900)
            c.ok(page.evaluate("window.__estelar.G.phase") == "resolved", f"{name}: a single tap on ATIRAR did not shoot")
            # tap to continue moves on to question 2
            page.wait_for_timeout(400)
            page.tap("#cont")
            page.wait_for_timeout(1000)
            c.ok(page.evaluate("window.__estelar.sess.qi") == 2, f"{name}: tapping 'continuar' did not go to the next question")
            c.ok(not errors, f"{name} landscape: JS errors {errors}")
            ctx.browser.close()

        # --- desktop is unchanged: no touch controls, keyboard hint shown ---
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1280, "height": 720})
        page.route("http*://**", lambda r: r.abort())
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate("window.__estelar.startRun('level', 1)")
        c.ok(not page.is_visible("#fire") and page.is_visible("#keys"), "desktop shows touch controls")
        b.close()
        # N3: in a Safari tab on iPhone, the hint says to play from the Home Screen icon and why (progress can be erased)
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3,
                            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate("window.__estelar.showScreen('menu')")
        hint = page.inner_text("#mobhint")
        c.ok("ícone" in hint and "7 dias" in hint and "Exportar" in hint, f"iPhone Safari hint should explain the Home Screen icon and backups: {hint}")
        b.close()

        # M3 stutter fix: during play the browser gets no gestures anywhere (black bars included), the page-wide
        # touchmove listener is off, the Por quê? box still scrolls, and a real finger drag from a black bar steers.
        # Screen size from the owner's ?perf report (Firefox on iPhone, landscape): 750x322 -> bars of ~89 px.
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 750, "height": 322}, is_mobile=True, has_touch=True, device_scale_factor=3)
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
        page.wait_for_timeout(500)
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
        b.close()

        # Map touch taps: a short tap near a step circle opens it (tap tolerance resolved by position). Added on a wrong
        # diagnosis (an "iPhone hit-test bug", DEVELOPMENT_LOG 2026-11-29); the cases still check the tolerance, swipes,
        # empty space, no ghost start, Jogar, and (below) the real fix: the unit's satellite opens its step.
        for vp in ({"width": 402, "height": 812}, {"width": 750, "height": 402}):
            b = p.chromium.launch()
            ctx = b.new_context(viewport=vp, is_mobile=True, has_touch=True, device_scale_factor=3)
            page = ctx.new_page()
            page.route("http*://**", lambda r: r.abort())
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(PAGE)
            page.wait_for_function("window.__estelar !== undefined")
            page.wait_for_timeout(300)
            def centre(step):
                page.evaluate(f"window.__estelar.showUnit(window.__estelar.STEP['{step}'].unit.id)")
                return page.evaluate(f"""(() => {{ const m = document.getElementById('map'), b = document.querySelector('[data-step="{step}"]');
                  m.scrollTop = Math.max(0, document.getElementById('path').offsetTop + b.offsetTop + b.offsetHeight / 2 - m.clientHeight / 2); const r = b.getBoundingClientRect();
                  return {{x: r.left + r.width / 2, y: r.top + r.height / 2}}; }})()""")
            def bug_tap(pt, dx=0, pid=11):   # a touch whose reported target is the map background, at a step's position
                page.dispatch_event("#path", "pointerdown", {"pointerType": "touch", "pointerId": pid, "clientX": pt["x"], "clientY": pt["y"], "bubbles": True})
                page.dispatch_event("#path", "pointerup", {"pointerType": "touch", "pointerId": pid, "clientX": pt["x"] + dx, "clientY": pt["y"], "bubbles": True})
                page.wait_for_timeout(150)
            card = lambda: page.is_visible("#sc-go")
            title = lambda: page.inner_text("#sc-title")
            tag = f"{vp['width']}x{vp['height']}"
            for step in ("u0-praticar", "c2-ouvir", "u1-aprender"):   # each on its own game's map (H3a)
                page.evaluate(f"window.__estelar.openMap(window.__estelar.STEP['{step}'].unit.game)"); page.wait_for_timeout(100)
                bug_tap(centre(step))
                want = page.evaluate(f"window.__estelar.STEP['{step}'].name")
                c.ok(card() and want in title(), f"{tag}: a tap delivered to the map background should open {step}: {card() and title()}")
            page.evaluate("window.__estelar.openMap('objects')"); page.wait_for_timeout(100)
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
            page.evaluate("window.__estelar.openMap('objects')"); page.wait_for_timeout(100)
            pt = centre("u0-praticar"); page.touchscreen.tap(pt["x"], pt["y"]); page.wait_for_timeout(900)
            c.ok(card() and page.evaluate("window.__estelar.G.state") != "play", f"{tag}: a real tap should open the card and not start the run by itself")
            r = page.evaluate("(() => { const r = document.getElementById('sc-go').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()")
            page.touchscreen.tap(r["x"], r["y"]); page.wait_for_timeout(400)
            c.ok(page.evaluate("window.__estelar.sess && window.__estelar.sess.step && window.__estelar.sess.step.id") == "u0-praticar", f"{tag}: Começar should start the step")
            page.evaluate("window.__estelar.quitRun()"); page.evaluate("window.__estelar.showScreen('hub')"); page.wait_for_timeout(900)
            r = page.evaluate("(() => { const r = document.getElementById('hubplay').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()")
            page.touchscreen.tap(r["x"], r["y"]); page.wait_for_timeout(400)
            c.ok(page.evaluate("!!window.__estelar.sess") and not card(), f"{tag}: Jogar should still start the recommended run (portrait: paused on 'Gire o celular')")
            # a finger tap on the Carga perdida satellite opens the unit's next step (owner's tap, screenshot 2026-11-29)
            page.evaluate("window.__estelar.quitRun()"); page.evaluate("window.__estelar.openMap('objects')"); page.wait_for_timeout(900)
            page.evaluate("window.__estelar.showUnit('u0')")
            pt = page.evaluate("""(() => { const r = document.getElementById('upic').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; })()""")
            page.touchscreen.tap(pt["x"], pt["y"]); page.wait_for_timeout(400)
            c.ok(card() and page.evaluate("window.__estelar.G.state") != "play", f"{tag}: tapping the Carga perdida satellite should open its step card")
            c.ok(not errors, f"{tag}: JS errors: {errors}")
            b.close()
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
