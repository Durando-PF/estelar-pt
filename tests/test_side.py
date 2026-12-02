"""Side stations (CS, docs/plans/CS_CARGA_SIDE_PLAN.md): Carga is the Atirador's side game. Each cargo unit sits beside
a grammar unit on the Atirador trail (`side` in trail.js / trail-en.js): the station is drawn beside the step column
without covering a step, shows its own stars, opens the cargo unit's steps, and ◂ / Esc / B / ← / LB / a swipe go back.
← → between units skip stations; ↓ reaches the station right after the step it sits beside; a Carga run started there
returns there. Both courses; desktop, iPhone upright and landscape."""
import sys

from helpers import FAKE_PAD, Checker, game_page, pad_tap, wait_until

E = "window.__estelar"
PT_SIDES = {"u0": "u1", "c2": "u2", "c3": "u4", "c4": "u5", "c5": "u6", "c6": "u7",
            "c7": "v1", "c8": "v2", "c9": "v3", "c10": "v4", "c11": "v5",
            "c12": "v6", "c13": "v7"}
EN_SIDES = {"en-c1": "en-u1", "en-c2": "en-u2", "en-c3": "en-u3", "en-c4": "en-u4", "en-c5": "en-u5", "en-c6": "en-u6"}

# where the station is, and which step buttons (if any) it overlaps; whether it is inside the trail's box
PLACE = """() => { const b = document.querySelector('#path [data-side]'); if (!b) return null; const r = b.getBoundingClientRect();
  const hit = [...document.querySelectorAll('#path [data-step]')].filter(n => { const q = n.getBoundingClientRect();
    return !(q.right <= r.left || q.left >= r.right || q.bottom <= r.top || q.top >= r.bottom); }).map(n => n.dataset.step);
  const m = document.getElementById('path').getBoundingClientRect();
  return {side: b.dataset.side, hit, inside: r.left >= m.left - 1 && r.right <= m.right + 1, label: b.getAttribute('aria-label'),
    text: b.innerText, prev: b.previousElementSibling && b.previousElementSibling.dataset.step}; }"""


def data_checks(c, page, sides, course):
    got = page.evaluate(f"{E}.UNITS.filter(u => u.host).map(u => [u.id, u.host.id, u.game])")
    c.ok({a: b for a, b, _ in got} == sides, f"{course}: cargo units should sit beside {sides}: {got}")
    c.ok(all(g == "objects" for _, _, g in got), f"{course}: side stations should be cargo units: {got}")
    c.ok(page.evaluate(f"{E}.UNITS.filter(u => u.game === 'objects').every(u => u.host && u.host.game === 'shooter')"),
         f"{course}: every cargo unit should have a grammar unit beside it")
    c.ok(page.evaluate(f"{E}.UNITS.every(u => u.sides.length <= 1)"), f"{course}: at most one side station per unit")


def stations(c, page, sides, course, view):
    page.evaluate(f"{E}.openMap('shooter')")
    for side, host in sides.items():
        page.evaluate(f"{E}.showUnit('{host}')")
        p = page.evaluate(PLACE)
        c.ok(p and p["side"] == side, f"{course} {view}: {host} should show the station {side}: {p}")
        if p:
            c.ok(not p["hit"] and p["inside"], f"{course} {view}: the station {side} covers a step or leaves the trail: {p}")
            c.ok("0 / " in p["text"] and p["prev"], f"{course} {view}: the station should show its stars and come after a step: {p}")
    hosts = set(sides.values())
    for u in page.evaluate(f"{E}.UNITS.filter(u => u.game === 'shooter').map(u => u.id)"):
        if u not in hosts:
            page.evaluate(f"{E}.showUnit('{u}')")
            c.ok(page.evaluate(PLACE) is None, f"{course} {view}: {u} should have no station")
            break


def main():
    c = Checker("side")

    # 1. pt data, the station on desktop, its stars, opening it and every way back.
    with game_page() as (page, errors):
        data_checks(c, page, PT_SIDES, "pt")
        stations(c, page, PT_SIDES, "pt", "desktop")
        c.ok(page.evaluate(f"{E}.STEPS.every(s => !s.unit.host || s.unit.game === 'objects')"), "step ids / games changed")
        # stars show on the station
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['c2-aprender-1'], 10, 10); E.completeStep(E.STEP['c2-aprender-2'], 9, 10); }})()")
        page.evaluate(f"{E}.showUnit('u2')")
        p = page.evaluate(PLACE)
        c.ok(p and "★ 5 / 24" in p["text"] and "5 de 24 estrelas" in p["label"], f"the station should count its stars: {p}")
        # keyboard: ↓ walks the steps and reaches the station right after its step
        page.evaluate(f"document.querySelector('#path [data-step=\"{p['prev']}\"]').focus()")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.side") == "c2", "↓ should reach the station after its step")
        page.keyboard.press("Enter")
        c.ok(page.evaluate(f"{E}.mapSide") == "c2" and page.evaluate("document.querySelectorAll('#path [data-step]').length") == 8,
             "Enter on the station should open Carga 2's steps")
        c.ok("CARGA 2" in page.inner_text("#utitle") and "ao lado da Unidade 2" in page.inner_text("#uname"),
             f"the card should name the station and its unit: {page.inner_text('#utitle')} / {page.inner_text('#uname')}")
        c.ok(page.is_visible("#uback") and not page.is_visible("#uprev") and not page.is_visible("#unext") and not page.is_visible("#nextunit"),
             "inside a station: one back button, no ‹ › and no Próxima")
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.step") == "c2-aprender-3",
             "inside a station the focus should start on its next step")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate(f"{E}.mapSide") == "c2", "→ inside a station should not leave it")
        page.keyboard.press("ArrowLeft")
        c.ok(page.evaluate(f"{E}.mapSide") is None and page.evaluate(f"{E}.mapUnit") == "u2", "← inside a station should go back to its unit")
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.side") == "c2", "back: the focus should be on the station")
        page.click("#path [data-side]")
        page.keyboard.press("Escape")
        c.ok(page.evaluate(f"{E}.mapSide") is None and page.is_visible("#s-trail"), "Esc inside a station should go back to its unit, not the hub")
        page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-worlds"), "Esc on the unit should go to the world picker (W2)")
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u2')"); page.click("#path [data-side]")
        page.click("#uback")
        c.ok(page.evaluate(f"{E}.mapSide") is None, "the ◂ button should go back")
        page.click("#path [data-side]"); page.click("#homebtn")
        c.ok(page.evaluate(f"{E}.mapSide") is None and page.is_visible("#s-trail"), "the header ◂ inside a station should go back to its unit")
        # → between units skips stations; the unit count counts grammar units
        page.evaluate(f"{E}.showUnit('u1')")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u2" and page.evaluate(f"{E}.mapSide") is None, "→ should go to the next grammar unit")
        c.ok(page.inner_text("#ucount").endswith("/ 8"), f"the unit count should count grammar units: {page.inner_text('#ucount')}")
        # controller: A opens, LB and B go back
        page.evaluate(FAKE_PAD)
        page.evaluate("document.querySelector('#path [data-side]').focus()")
        pad_tap(page, 0)
        c.ok(wait_until(page, f"{E}.mapSide === 'c2'"), "A on the station should open it")
        pad_tap(page, 4)
        c.ok(wait_until(page, f"{E}.mapSide === null"), "LB inside a station should go back")
        page.click("#path [data-side]")
        pad_tap(page, 1)
        c.ok(wait_until(page, f"{E}.mapSide === null") and page.is_visible("#s-trail"), "B inside a station should go back to its unit")
        # the unit picture inside a station opens the station's next step; a step opens the card naming Carga
        page.click("#path [data-side]")
        page.click("#upic")
        c.ok(page.is_visible("#s-step") and "Carga 2" in page.inner_text("#sc-title") and "Carga" in page.inner_text("#sc-game"),
             f"the picture should open the station's next step: {page.inner_text('#sc-title')}")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. A Carga run started from a station returns to it (quit and Mapa).
    with game_page() as (page, errors):
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u4')"); page.click("#path [data-side]")
        page.click("#path [data-step='c3-praticar']")
        page.click("#sc-go")
        c.ok(wait_until(page, f"{E}.G.state === 'play'"), "the Carga step should start")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapSide") == "c3" and page.evaluate(f"{E}.mapGame") == "shooter",
             f"quitting a Carga run should return to its station: {page.evaluate(f'[{E}.mapGame, {E}.mapUnit, {E}.mapSide]')}")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. iPhone upright and landscape: placement and a tap.
    for view, vp in (("upright", {"width": 390, "height": 844}), ("landscape", {"width": 844, "height": 390})):
        with game_page(viewport=vp, is_mobile=True, has_touch=True) as (page, errors):
            stations(c, page, PT_SIDES, "pt", view)
            page.evaluate(f"{E}.showUnit('u2')")
            page.evaluate("document.querySelector('#path [data-side]').scrollIntoView({block: 'center'})")
            page.tap("#path [data-side] .sdot")
            c.ok(wait_until(page, f"{E}.mapSide === 'c2'") and not page.is_visible("#s-step"),
                 f"{view}: a tap on the station should open it (not a step)")
            c.ok(not errors, f"{view}: JS errors: {errors}")

    # 4. English: the same stations beside Units 1-3, in English.
    with game_page(storage={"estelar_dir": "en"}) as (page, errors):
        c.ok(page.evaluate("window.ESTELAR_DIR") == "en", "the en course did not load")
        data_checks(c, page, EN_SIDES, "en")
        stations(c, page, EN_SIDES, "en", "desktop")
        page.evaluate(f"{E}.showUnit('en-u2')"); page.click("#path [data-side]")
        c.ok(page.evaluate(f"{E}.mapSide") == "en-c2" and "CARGO 2" in page.inner_text("#utitle") and "beside Unit 2" in page.inner_text("#uname"),
             f"en: the station should open in English: {page.inner_text('#utitle')} / {page.inner_text('#uname')}")
        page.click("#uback")
        p = page.evaluate(PLACE)
        c.ok(p and "side station" in p["label"], f"en: the station's label should be English: {p}")
        c.ok(not errors, f"en: JS errors: {errors}")

    # 5. CS2: no Carga place; the Atirador counts Carga stars; a Carga player lands beside their station; a Carga run
    #    started from the hub's Jogar returns into its station; an en save's Carga stars show the same way.
    with game_page() as (page, errors):
        c.ok(page.locator("[data-place=carga]").count() == 0 and page.locator("#s-hub [data-place]").count() == 3,
             "the hub should show Atirador, Estelar Vida and Estação only")
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['c2-aprender-1'], 10, 10); E.completeStep(E.STEP['c2-aprender-2'], 10, 10); E.showScreen('hub'); }})()")
        c.ok("★ 6 /" in page.inner_text("[data-place=atirador]"), f"the Atirador should count Carga stars: {page.inner_text('[data-place=atirador]')}")
        c.ok("Carga" in page.inner_text("#hubinfo") and "Carga 2" in page.inner_text("#hubinfo"), f"Jogar should name the Carga step: {page.inner_text('#hubinfo')}")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u2" and page.locator("#path [data-side=c2].cur").count() == 1,
             "a Carga player's Atirador should open beside their station, glowing")
        c.ok(wait_until(page, "document.activeElement && document.activeElement.dataset.side === 'c2'"), "the station should be focused")
        c.ok("6 / " in page.inner_text("#starsum"), f"the trail's star count should include Carga: {page.inner_text('#starsum')}")
        page.evaluate(f"{E}.showScreen('hub')")
        page.click("#hubplay")
        c.ok(page.evaluate(f"{E}.sess.step.id") == "c2-aprender-3", "Jogar should continue Carga 2")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.evaluate(f"[{E}.mapGame, {E}.mapUnit, {E}.mapSide]") == ["shooter", "u2", "c2"], "the run should return into its station")
        # openMap('objects') after a grammar run (old callers): beside the recommended Carga unit, not opened
        page.evaluate(f"{E}.startRun('step', 'u1-praticar')"); page.evaluate(f"{E}.quitRun()")
        page.evaluate(f"{E}.openMap('objects')")
        c.ok(page.evaluate(f"[{E}.mapGame, {E}.mapUnit, {E}.mapSide]") == ["shooter", "u2", None], "openMap('objects') should land beside the station")
        c.ok(not errors, f"JS errors: {errors}")
    with game_page(storage={"estelar_dir": "en"}) as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['en-c1-learn-1'], 10, 10); E.showScreen('hub'); }})()")
        c.ok(page.locator("[data-place=carga]").count() == 0 and "★ 3 /" in page.inner_text("[data-place=atirador]"),
             f"en: no Cargo place and the Shooter counts Cargo stars: {page.inner_text('#s-hub')[:200]}")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur"); page.evaluate(f"{E}.showUnit('en-u1')")
        p = page.evaluate(PLACE)
        c.ok(p and p["side"] == "en-c1" and "★ 3 / 21" in p["text"], f"en: the Cargo 1 station should show its stars: {p}")
        c.ok(not errors, f"en: JS errors: {errors}")

    # 6. CS3: Jogar's side turn. A new player starts with Unidade 1; once a unit is played (3+ grammar runs since the
    #    last Carga run) Jogar offers the station beside a unit already reached, continues it, then goes back to grammar.
    #    Revisão still comes first; sideEvery comes from the data.
    with game_page() as (page, errors):
        r = page.evaluate(f"""(() => {{ const E = {E}, id = () => E.recommend().step.id, out = {{}};
          // each run a second apart (runs in one millisecond would tie on "played last")
          let T = Date.now() - 864e5; const play = st => {{ E.completeStep(st, 10, 10); E.save.trail.steps[st.id].last = T += 1000; }};
          const done = u => E.STEP[u].unit.steps.forEach(play);
          out.fresh = id();
          ['u1-aprender', 'u1-praticar', 'u1-ouvir'].forEach(s => play(E.STEP[s]));
          out.midUnit = id();                       // continuing the unit comes first
          done('u1-aprender'); out.side = id();     // unit played, 5 grammar runs: Carga 1's station
          play(E.STEP['u0-aprender-1']); out.cont = id();   // a started station is continued
          done('u0-aprender-1'); out.back = id();   // station played: back to grammar, the unit after its own
          return out; }})()""")
        c.ok(r["fresh"] == "u1-aprender", f"a new player should start with Unidade 1: {r}")
        c.ok(r["midUnit"] == "u1-revisar", f"a half-played unit should be continued before a side turn: {r}")
        c.ok(r["side"] == "u0-aprender-1", f"after a played unit Jogar should offer the station beside it: {r}")
        c.ok(r["cont"] == "u0-aprender-2" and r["back"] == "u2-aprender", f"a station should be continued, then grammar again: {r}")
        page.evaluate(f"{E}.showScreen('hub')")
        c.ok("Unidade 2" in page.inner_text("#hubinfo"), f"Jogar should be back on grammar: {page.inner_text('#hubinfo')}")
        # the station beside a unit not reached yet is not offered; Carga 2 comes once Unidade 2 is played
        r = page.evaluate(f"""(() => {{ const E = {E}; E.STEP['u2-aprender'].unit.steps.forEach(st => E.completeStep(st, 10, 10));
          const a = E.recommend().step.id; window.ESTELAR_CONTENT.trail.RECOMMEND.sideEvery = 99; const b = E.recommend().step.id;
          window.ESTELAR_CONTENT.trail.RECOMMEND.sideEvery = 3; return [a, b]; }})()""")
        c.ok(r == ["c2-aprender-1", "u3-aprender"], f"after Unidade 2: Carga 2; with sideEvery 99: Unidade 3: {r}")
        page.evaluate(f"{E}.showScreen('hub')")
        c.ok("Carga" in page.inner_text("#hubinfo") and "Carga 2" in page.inner_text("#hubinfo"), f"Jogar should name the side turn: {page.inner_text('#hubinfo')}")
        # due words still come back first (Revisão), Carga words included
        rv = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, past = Date.now() - 2 * 864e5;
          ['v:carro', 'v:casa', 'v:porta', 'v:cama', 'v:livro', 'v:bolsa'].forEach(f => {{ S.forms[f] = {{att: 3, cor: 3, box: 2, hist: [1, 1, 1], rtSum: 6, rtN: 3,
            m: {{ivl: 1, due: past, streak: 2, lapses: 0, last: past, relearn: 0}}}}; }}); return E.recommend(); }})()""")
        c.ok(rv["kind"] == "review" and rv["game"] == "objects", f"due Carga words should still make Jogar a Carga review: {rv}")
        c.ok(not errors, f"JS errors: {errors}")

    # 7. CS3, upright phone: a Carga step card says Carga is played sideways; the run waits behind "Gire o celular",
    #    which now has Voltar (back into the station). Grammar cards don't show the line; landscape doesn't either.
    with game_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as (page, errors):
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u2')")
        page.evaluate("document.querySelector('#path [data-step=\"u2-aprender\"]').click()")
        c.ok(page.is_visible("#s-step") and not page.is_visible("#sc-turn"), "a grammar card should not ask to turn the phone")
        page.evaluate("document.querySelector('#s-step [data-back]').click()")
        page.evaluate(f"{E}.openSide('c2')")
        page.evaluate("document.querySelector('#path [data-step=\"c2-praticar\"]').click()")
        c.ok(page.is_visible("#sc-turn") and "deitado" in page.inner_text("#sc-turn"), "a Carga card upright should say it is played sideways")
        page.evaluate("document.getElementById('sc-go').click()")
        c.ok(wait_until(page, "!document.getElementById('rotate').classList.contains('hidden')") and page.is_visible("#rotback"),
             "upright, the Carga run should wait behind Gire o celular with Voltar")
        page.tap("#rotback")
        c.ok(wait_until(page, f"{E}.G.state !== 'play' && {E}.G.state !== 'paused'") and page.is_visible("#s-trail")
             and page.evaluate(f"{E}.mapSide") == "c2" and page.is_hidden("#rotate"), "Voltar should end the run and go back into the station")
        c.ok(not errors, f"upright: JS errors: {errors}")
    with game_page(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True) as (page, errors):
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.openSide('c2')")
        page.evaluate("document.querySelector('#path [data-step=\"c2-praticar\"]').click()")
        c.ok(page.is_visible("#s-step") and not page.is_visible("#sc-turn"), "landscape: no turn-the-phone line")
        c.ok(not errors, f"landscape: JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
