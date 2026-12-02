"""Phone tests: the stage fits iPhone/Android screens, portrait menus fit, and touch controls work (upright play: test_upright.py).
Part 1 (this file): iPhone / Android portrait and landscape. Part 2 (test_mobile_touch.py): desktop, Safari hint,
play mode, map taps."""
import sys

from helpers import PAGE, Checker, new_context, seed, wait_until

PHONES = [("iPhone", 390, 844, 3), ("Android", 412, 915, 2.625)]

E = "window.__estelar"
VIS = "(s => {{ const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; }})('{}')"  # = page.is_visible
WAIT_ACTIVE = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(25); return E.G.phase; }"""


def phone(w, h, dpr):
    ctx = new_context(viewport={"width": w, "height": h}, is_mobile=True,
                                          has_touch=True, device_scale_factor=dpr)
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    seed(page)   # localStorage cleared, estelar_dir = pt, before the game loads
    page.goto(PAGE)
    page.wait_for_function("window.__estelar !== undefined")
    return ctx, page, errors


def box_rect(page):
    return page.evaluate("(() => { const r = document.getElementById('box').getBoundingClientRect();"
                         " return {x: r.x, y: r.y, w: r.width, h: r.height, sw: document.documentElement.scrollWidth,"
                         " iw: innerWidth, ih: innerHeight}; })()")


def main():
    c = Checker("mobile")
    for name, w, h, dpr in PHONES:
        # --- portrait: menu fits the screen width, play asks to rotate ---
        ctx, page, errors = phone(w, h, dpr)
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
        c.ok(hub["n"] >= 2 and hub["inside"] and hub["side"], f"{name} portrait: the hub does not fit the screen {hub}")
        c.ok(hub["playFirst"], f"{name} portrait: Jogar should come before the places in the list")
        # the Atirador trail fits the narrow screen; inside Carga 1's station (a new player's next step is there)
        page.tap("[data-place=atirador]"); page.tap("#wlist .wcard.cur")
        page.tap("#path [data-side=u0] .sdot")
        c.ok(page.is_visible("#s-trail") and page.evaluate("window.__estelar.mapSide") == "u0", f"{name} portrait: tapping Carga 1's station did not open it")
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
        page.tap("#homebtn"); page.tap("#homebtn"); page.tap("#s-worlds [data-back]"); page.tap("#s-hub [data-go=dash]"); page.tap("#freebtn")
        c.ok(page.is_visible("#mobhint"), f"{name}: no full-screen hint on the menu")
        page.tap("#s-menu [data-go=weak]")
        # UP: the Atirador plays upright (no 'turn your phone'; Carga still asks: test_upright.py, test_side.py)
        c.ok(page.evaluate(WAIT_ACTIVE) == "active" and page.is_hidden("#rotate"), f"{name} portrait: the Atirador should play upright")
        # turn sideways mid-run: the run pauses (pause screen), continue works
        page.set_viewport_size({"width": h, "height": w})
        wait_until(page, f"{E}.G.state === 'paused' && {E}.W === 1280")
        c.ok(page.evaluate("window.__estelar.G.state") == "paused" and page.is_visible("#s-pause") and not page.is_visible("#rotate"),
             f"{name}: turning sideways mid-run should pause on the pause screen")
        page.tap("#resume")
        c.ok(page.evaluate("window.__estelar.G.state") == "play", f"{name}: could not resume after rotating")
        c.ok(not errors, f"{name} portrait: JS errors {errors}")
        ctx.close()

        # --- landscape: whole stage visible, drag steers, ATIRAR shoots ---
        ctx, page, errors = phone(h, w, dpr)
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
        page.tap("#s-menu [data-go=weak]")
        c.ok(page.evaluate(WAIT_ACTIVE) == "active", f"{name}: question never became active")
        c.ok(page.is_visible("#fire") and page.is_visible("#tb-pause"), f"{name}: touch buttons missing")
        c.ok(page.is_visible("#hint"), f"{name}: no 'drag to move' hint on first play")
        # drag from the middle-left of the screen 120px to the right: the ship should move right
        x0 = page.evaluate("window.__estelar.G.player.x")
        sx, sy = r["x"] + r["w"] * 0.3, r["y"] + r["h"] * 0.6
        page.dispatch_event("#touch", "pointerdown", {"pointerId": 7, "clientX": sx, "clientY": sy, "isPrimary": True})
        page.dispatch_event("#touch", "pointermove", {"pointerId": 7, "clientX": sx + 120, "clientY": sy, "isPrimary": True})
        wait_until(page, f"{E}.G.player.x > {x0 + 100}")   # the ship flies toward the finger (was a fixed 400 ms)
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
        # an empty spot on the left (a touch on a word tile shoots it instead: tap to shoot)
        sx, sy = page.evaluate("""(() => { for (const y of [360, 300, 420, 260, 460]) for (const x of [256, 200, 320, 150])
          if (!tileAt({x, y})) return [x, y]; return [256, 360]; })()""")
        fx, fy = r["x"] + r["w"] * sx / 1280, r["y"] + r["h"] * sy / 720
        page.dispatch_event("#touch", "pointerdown", {"pointerId": 8, "clientX": fx, "clientY": fy, "isPrimary": True})
        wait_until(page, f"{E}.G.player.x < 400 && {E}.G.player.y < {y0 - 100}")   # was a fixed 600 ms
        page.dispatch_event("#touch", "pointerup", {"pointerId": 8, "clientX": fx, "clientY": fy, "isPrimary": True})
        pos = page.evaluate("[window.__estelar.G.player.x, window.__estelar.G.player.y]")
        c.ok(pos[0] < 400 and pos[1] < y0 - 100, f"{name}: 'seguir o dedo' did not fly to the finger {pos}")
        page.evaluate("window.__estelar.save.settings.touch = 'drag'")
        # put the ship under the right pod and tap ATIRAR once: the answer resolves
        page.evaluate("(() => { const E = window.__estelar, t = E.G.objs.find(o => o.isT); E.G.player.x = t.x; E.G.player.y = 640; })()")
        page.tap("#fire")
        wait_until(page, f"{E}.G.phase === 'resolved'")
        c.ok(page.evaluate("window.__estelar.G.phase") == "resolved", f"{name}: a single tap on ATIRAR did not shoot")
        # tap to continue moves on to question 2
        wait_until(page, f"{E}.G.pt > 0.5 && " + VIS.format("#cont"))   # Continuar works once the result has shown 0.35 s
        page.tap("#cont")
        wait_until(page, f"{E}.sess.qi === 2")
        c.ok(page.evaluate("window.__estelar.sess.qi") == 2, f"{name}: tapping 'continuar' did not go to the next question")
        c.ok(not errors, f"{name} landscape: JS errors {errors}")
        ctx.close()

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
