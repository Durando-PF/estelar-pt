"""Hub tests (H3a, choose your game): the hub is home; three places from content/hub.js (Atirador, Carga, Estação
"em breve"); each place opens the map showing only its game; every step card and run names its game; a finished or
quit run returns to its game's map; one tap on Jogar plays; a new place in the data shows without code changes;
keyboard, controller and touch; animations off in Leves / reduced motion; saves untouched."""
import json
import pathlib
import sys

from helpers import Checker, game_page, pad_tap, wait_until

KEY = "estelar_pt_v1"
E = "window.__estelar"
SPEEDUP = "(() => { const st = window.__estelar.ST; st.adv = 'auto'; st.gs = 3; st.readFull = 0; })()"
# units drawn on the open map, by game
# H2: one unit at a time; walk the open game's units and collect the games of every step shown
MAP_GAMES = f"""(() => {{ const E = {E}, g = new Set(); E.showUnit(E.UNITS.find(u => u.id === E.mapUnit).id);
  while (E.stepUnit(-1)); do {{ document.querySelectorAll('#path [data-step]').forEach(b => g.add(E.STEP[b.dataset.step].unit.game)); }} while (E.stepUnit(1));
  return [...g]; }})()"""
MAP_STEPS = f"""(() => {{ const E = {E}; let n = 0; while (E.stepUnit(-1));
  do {{ n += document.querySelectorAll('#path [data-step]').length; }} while (E.stepUnit(1)); return n; }})()"""


def main():
    c = Checker("hub")

    # 1. Home screen, places from data, Estação can't start, each place opens its game's map.
    with game_page() as (page, errors):
        c.ok(page.is_visible("#s-hub") and not page.is_visible("#s-trail"), "the hub is not the home screen")
        ids = page.evaluate("[...document.querySelectorAll('#s-hub [data-place]')].map(b => b.dataset.place)")
        want = page.evaluate("window.ESTELAR_CONTENT.hub.PLACES.filter(p => !p.side).map(p => p.id)")
        c.ok(ids == want == ["atirador", "vida", "estacao"], f"places should come from content/hub.js in order, no Carga (CS2): {ids} vs {want}")
        txt = page.inner_text("#s-hub")
        for p in page.evaluate("window.ESTELAR_CONTENT.hub.PLACES.filter(p => !p.side)"):
            c.ok(p["name"] in txt and p["rule"] in txt, f"place {p['id']} does not show its name and rule")
        c.ok(page.is_visible("#hubplay") and page.is_visible("#s-hub [data-go=dash]") and page.is_visible("#s-hub [data-go=settings]"),
             "Jogar, Painel or Configurações missing on the hub")
        c.ok("Em breve" in page.inner_text("[data-place=estacao]"), "Estação should say 'Em breve'")
        page.click("[data-place=estacao]")
        wait_until(page, "window.__toasts.length > 0")
        c.ok("em breve" in page.evaluate("window.__toasts.join()").lower() and page.is_visible("#s-hub") and page.evaluate(f"{E}.G.state") != "play",
             "Estação should say it is coming soon and start nothing")
        # Atirador: the world picker (W2); a world opens its trail: only grammar units; the header shows the game's icon and the world
        page.click("[data-place=atirador]")
        c.ok(page.is_visible("#s-worlds") and "ATIRADOR" in page.inner_text("#wname"), "Atirador should open the world picker")
        page.click("#wlist .wcard.cur")
        c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], f"Atirador's map shows other games: {page.evaluate(MAP_GAMES)}")
        c.ok("🎯" in page.inner_text("#mapname") and "PALAVRAS PEQUENAS" in page.inner_text("#mapname"), f"the map header should show the game's icon and the world (W): {page.inner_text('#mapname')}")
        c.ok(page.evaluate(MAP_STEPS) == page.evaluate(f"{E}.STEPS.filter(s => s.unit.game === 'shooter' && {E}.worldOf(s.unit).id === 'w-pequenas').length"),
             "the world's map should show every grammar step of the world")
        # ◂ goes back: the trail → the picker → the hub; Escape does too
        page.click("#homebtn")
        c.ok(page.is_visible("#s-worlds"), "the trail's ◂ should go back to the world picker")
        page.click("#s-worlds [data-back]")
        c.ok(page.is_visible("#s-hub"), "the picker's ◂ does not go back to the hub")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        page.keyboard.press("Escape"); page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-hub"), "Escape on the map, then on the picker, should go back to the hub")
        # Painel and Configurações open from the hub; Voltar comes back to the hub
        for go in ("dash", "settings"):
            page.click(f"#s-hub [data-go={go}]")
            c.ok(page.is_visible(f"#s-{go}"), f"{go} does not open from the hub")
            page.click(f"#s-{go} [data-back]")
            c.ok(page.is_visible("#s-hub"), f"Voltar from {go} does not return to the hub")
        # Prática livre stays reachable (H2 slice 2: from Painel), unchanged inside; Voltar goes Painel → hub (no loop)
        page.click("#s-hub [data-go=dash]"); page.click("#freebtn")
        c.ok(page.is_visible("#s-menu") and page.is_visible("[data-go=custom]") and page.is_visible("#s-menu [data-go=weak]"), "Prática livre not reachable from Painel")
        page.click("#s-menu [data-back]"); c.ok(page.is_visible("#s-dash"), "Prática livre's Voltar should return to Painel")
        page.click("#s-dash [data-back]"); c.ok(page.is_visible("#s-hub"), "Painel's Voltar should return to the hub")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. Jogar: one tap from opening to playing; it names the game; the run returns to its game's map.
    with game_page() as (page, errors):
        page.evaluate(SPEEDUP)
        info = page.inner_text("#hubinfo")
        c.ok("Atirador" in info and "Unidade 1 · Aprender" in info, f"hub Jogar should say a new player's game and step (CS3: Unidade 1): {info}")
        page.evaluate(f"{E}.startRun('step', 'u0-aprender-1')")   # a Carga run (from its side station)
        c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.step.id") == "u0-aprender-1", "the Carga step did not start")
        page.wait_for_function(f"{E}.G.phase === 'active' || {E}.G.writeOpen")
        c.ok(page.inner_text("#mlab").replace("\xa0", " ").startswith("Carga · "), f"the run does not name its game: {page.inner_text('#mlab')}")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapGame") == "shooter" and page.evaluate(f"{E}.mapSide") == "u0",
             "quitting a Carga run should return to its station on the Atirador trail (CS2)")
        # a grammar player: Jogar on the hub plays Atirador; finishing returns to Atirador's map
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u1-aprender'], 8, 8); }})()")
        page.evaluate(f"{E}.showScreen('hub')")
        c.ok("Atirador" in page.inner_text("#hubinfo"), f"hub Jogar should name Atirador for a grammar player: {page.inner_text('#hubinfo')}")
        page.click("#hubplay")
        sid = page.evaluate(f"{E}.sess.step.id")
        c.ok(sid == "u1-praticar", f"hub Jogar should continue unit 1: {sid}")
        c.ok(page.inner_text("#mlab").replace("\xa0", " ").startswith("Atirador · "), "an Atirador run does not name its game")
        page.evaluate(f"{E}.sess.N = {E}.sess.qi")   # end after this question
        res = page.evaluate("""async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
          E.simSpeed = 8;  // test-only: game time passes 8x faster
          for (let i = 0; i < 2000 && E.G.state === 'play'; i++) { const G = E.G, q = G.q;
            if (q && G.phase === 'active') { const t = G.objs.find(o => o.isT && !o.done && !o.dead); if (t) E.answer(t, q.scene.act === 'shoot' ? 'shot' : 'touch', t.x); }
            await s(20); } E.simSpeed = 1; return E.G.state; }""")
        c.ok(res == "summary", f"run did not finish: {res}")
        c.ok(page.inner_text("#totrail") == "Mapa · Atirador", f"the summary's map button should name the game: {page.inner_text('#totrail')}")
        nxt = page.evaluate("document.getElementById('next').dataset.step")
        c.ok(page.evaluate(f"{E}.STEP['{nxt}'].unit.game") == "shooter", f"the summary's next step should be the same game: {nxt}")
        page.click("#totrail")
        c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], "the summary's map button should open Atirador's map")
        # the map's own Jogar plays that game only: a new player's Carga step is never started from Atirador's map
        c.ok(page.evaluate(f"{E}.recommend('shooter').step.unit.game") == "shooter" and page.evaluate(f"{E}.recommend('objects').step.unit.game") == "objects",
             "a game's recommendation left its game")
        c.ok(not errors, f"JS errors: {errors}")
    with game_page() as (page, errors):   # a brand-new player on Atirador's map: Unidade 1's first step glows (CS3)
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(page.evaluate("document.querySelector('#path .node.cur').dataset.step") == "u1-aprender", "Atirador's trail should glow its first step")
        page.click("#path .node.cur"); page.click("#sc-go")
        c.ok(page.evaluate(f"{E}.sess.step.unit.game") == "shooter", "Atirador's next step started another game")
        page.evaluate(f"{E}.quitRun()")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. Every step card names its game (icon, name, rule).
    with game_page() as (page, errors):
        for game, place, step in (("objects", "carga", "c2-ouvir"), ("shooter", "atirador", "u3-chefe")):
            p = page.evaluate(f"window.ESTELAR_CONTENT.hub.PLACES.find(p => p.id === '{place}')")
            page.click("#homebtn") if page.is_visible("#s-trail") else None
            page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")   # CS2: Carga steps are in the side stations
            page.evaluate(f"(u => u.host ? window.__estelar.openSide(u.id) : window.__estelar.showUnit(u.id))(window.__estelar.STEP['{step}'].unit)")
            page.click(f"#path [data-step={step}]")
            g = page.inner_text("#sc-game")
            c.ok(page.is_visible("#s-step") and p["name"] in g and p["rule"] in g and p["icon"] in g, f"the {step} card does not name its game: {g}")
            page.click("#s-step [data-back]")
            page.click("#homebtn")
            if page.is_visible("#s-trail"):
                page.click("#homebtn")   # inside a station the first ◂ goes back to its unit
            page.click("#s-worlds [data-back]")   # W2: the trail's ◂ goes to the world picker, its ◂ to the hub
        c.ok(not errors, f"JS errors: {errors}")

    # 4. A new place added to content/hub.js shows without code changes (a playable one opens its game's map; one
    #    with no units yet says it is coming).
    with game_page() as (page, errors):
        page.evaluate("""(() => { const P = window.ESTELAR_CONTENT.hub.PLACES;
          P.push({id: 'teste', game: 'shooter', icon: '🧪', name: 'Teste', rule: 'Um lugar novo.', art: 'nenhuma'});
          P.push({id: 'futuro', game: 'futuro', icon: '🚀', name: 'Futuro', rule: 'Ainda sem passos.'});
          window.__estelar.showScreen('hub'); })()""")
        c.ok(page.locator("#s-hub [data-place]").count() == 5 and "Teste" in page.inner_text("#s-hub") and page.locator("[data-place=teste] svg").count() == 1,
             "a new place in the data is not drawn")
        page.evaluate("window.__toasts.length = 0")
        page.click("[data-place=futuro]")
        wait_until(page, "window.__toasts.length > 0")
        c.ok(page.is_visible("#s-hub") and page.evaluate(f"{E}.G.state") != "play", "a place without units should start nothing")
        page.click("[data-place=teste]")
        c.ok(page.is_visible("#s-worlds"), "a new Atirador place should open the world picker")
        page.click("#wlist .wcard.cur")
        c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], "a new playable place should open its game's map")
        c.ok(not errors, f"JS errors: {errors}")

    # 4b. Estelar Vida (a separate game, `url`): its place shows "Beta" and goes to its page; not in direction en.
    with game_page() as (page, errors):
        page.route("**/estelar-vida/**", lambda r: r.fulfill(body="<title>vida</title>", content_type="text/html"))
        c.ok("Beta" in page.inner_text("[data-place=vida]"), "Estelar Vida should say 'Beta'")
        c.ok(page.evaluate("window.ESTELAR_PACKS.en.hub.PLACES.every(p => p.id !== 'vida')"), "Estelar Vida should not be in the English course")
        page.click("[data-place=vida]")
        page.wait_for_url("**/estelar-vida/", timeout=20000)

    # 5. Keyboard and Xbox controller on the hub.
    with game_page() as (page, errors):
        page.wait_for_function("document.activeElement && document.activeElement.id === 'hubplay'")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate("document.activeElement.dataset.place") == "atirador", "ArrowDown from Jogar should reach the first place")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate("document.activeElement.dataset.place") == "vida", "ArrowRight should move to the next place")
        page.keyboard.press("ArrowLeft")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#s-worlds"), "Enter on Atirador should open the world picker")
        c.ok(wait_until(page, "document.activeElement && document.activeElement.classList.contains('cur')"), "the picker should focus the current world")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], "Enter on a world should open its map")
        page.keyboard.press("Escape"); page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-hub"), "Escape (twice: map, picker) should go back to the hub")
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")

        def tap(i):
            pad_tap(page, i)

        page.wait_for_function("document.activeElement && document.activeElement.id === 'hubplay'")
        tap(13)  # D-pad down → Atirador
        c.ok(page.evaluate("document.activeElement.dataset.place") == "atirador", "D-pad does not move to the places")
        tap(0)
        c.ok(page.is_visible("#s-worlds") and wait_until(page, "document.activeElement && document.activeElement.classList.contains('cur')"),
             "controller A on Atirador should open the world picker, focused on the current world")
        tap(0)
        c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], "controller A on a world should open its map")
        tap(1)
        c.ok(page.is_visible("#s-worlds"), "controller B on a map should go back to the world picker")
        tap(1)
        c.ok(page.is_visible("#s-hub"), "controller B on the picker should go back to the hub")
        page.wait_for_function("document.activeElement && document.activeElement.id === 'hubplay'")
        tap(0)
        c.ok(page.evaluate(f"{E}.G.state") == "play", "controller A on Jogar should start playing")
        c.ok(not errors, f"JS errors: {errors}")

    # 6. Touch (iPhone landscape and portrait): places, Estação and Jogar by finger; the hub fits with nothing cut off.
    for vp in ({"width": 844, "height": 390}, {"width": 390, "height": 844}):
        with game_page(viewport=vp, is_mobile=True, has_touch=True, device_scale_factor=3) as (page, errors):
            tag = f"{vp['width']}x{vp['height']}"
            fit = page.evaluate("""(() => { const b = document.getElementById('box').getBoundingClientRect(), s = document.getElementById('s-hub');
              const cut = [...s.querySelectorAll('.place, #hubplay, .hub-ico, h1')].filter(e => { const r = e.getBoundingClientRect();
                return r.left < b.left - 1 || r.right > b.right + 1 || r.top < b.top - 1 || r.bottom > b.bottom + 1; }).length;
              return {cut, side: s.scrollWidth <= s.clientWidth + 1}; })()""")
            c.ok(fit["cut"] == 0 and fit["side"], f"{tag}: hub cut off or scrolls sideways: {fit}")
            page.tap("[data-place=estacao]")
            wait_until(page, "window.__toasts.join().toLowerCase().includes('em breve')", timeout=20000)
            c.ok(page.is_visible("#s-hub") and "em breve" in page.evaluate("window.__toasts.join()").lower(), f"{tag}: tapping Estação should say 'em breve'")
            page.tap("[data-place=atirador]"); page.tap("#wlist .wcard.cur")
            c.ok(page.is_visible("#s-trail") and page.evaluate(MAP_GAMES) == ["shooter"], f"{tag}: tapping Atirador, then its world, should open its map")
            page.tap("#homebtn"); page.tap("#s-worlds [data-back]")
            page.tap("#hubplay")
            wait_until(page, "!!window.__estelar.sess", timeout=20000)
            c.ok(page.evaluate("!!window.__estelar.sess") and page.evaluate(f"{E}.G.state") in ("play", "paused"),
                 f"{tag}: tapping Jogar should start the run (portrait: paused on 'Gire o celular')")
            c.ok(not errors, f"{tag}: JS errors: {errors}")

    # 7. Gentle animation, off in Gráficos: Leves and with reduced motion.
    anim = "getComputedStyle(document.getElementById('hubplay')).animationName + '|' + getComputedStyle(document.querySelector('#s-hub .hub-float')).animationName"
    with game_page() as (page, errors):
        c.ok("none" not in page.evaluate(anim), f"the hub should animate by default: {page.evaluate(anim)}")
        page.evaluate(f"{E}.ST.quality = 'low'"); page.evaluate(f"{E}.showScreen('hub')")
        c.ok(page.evaluate(anim) == "none|none", f"Leves should switch the hub's animation off: {page.evaluate(anim)}")
        page.evaluate(f"{E}.ST.quality = 'high'"); page.evaluate(f"{E}.showScreen('hub')")
        page.emulate_media(reduced_motion="reduce")
        c.ok(page.evaluate(anim) == "none|none", f"reduced motion should switch the hub's animation off: {page.evaluate(anim)}")
        c.ok(not errors, f"JS errors: {errors}")

    # 8. An existing v4 save: the hub and both maps read it and write nothing to it.
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from test_save import V3
    with game_page({KEY: json.dumps(V3)}) as (page, errors):
        v4 = page.evaluate(f"localStorage.getItem('{KEY}')")
    with game_page({KEY: v4}) as (page, errors):
        before = json.loads(v4)
        stars = page.inner_text("[data-place=atirador]")
        c.ok("★" in stars, "the places should show their stars")
        for g in ("shooter", "objects"):
            page.evaluate(f"{E}.openMap('{g}')"); page.evaluate(f"{E}.showScreen('hub')")
        after = json.loads(page.evaluate(f"localStorage.getItem('{KEY}')"))
        c.ok(after["v"] == 4 and after["trail"] == before["trail"] and after["player"] == before["player"] and after["forms"] == before["forms"],
             "visiting the hub and maps changed the save")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
