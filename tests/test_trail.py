"""Trail tests (milestones A, H1, H3a, H2): each game's trail, one unit at a time (opened from the hub), step runs, stars, XP, rank, everything open, the recommendation
(Jogar), step settings, keyboard and gamepad navigation, export / import, v4 saves kept intact."""
import json
import pathlib
import sys
import tempfile

from helpers import Checker, game_page

KEY = "estelar_pt_v1"

# Answer the current question correctly (right target, right action) whenever it is active.
PLAY_STEP = """async (maxQ) => {
  const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms)), seen = [];
  for (let i = 0; i < 4000 && E.G.state === 'play'; i++) {
    const G = E.G, q = G.q;
    if (q && G.phase === 'active') {
      if (!seen.includes(q)) seen.push(q);
      const how = q.scene.act === 'shoot' ? 'shot' : 'touch';
      const t = G.objs.find(o => o.isT && !o.done && !o.dead);
      if (t) E.answer(t, how, t.x);
    }
    await s(20);
  }
  return {state: E.G.state, qs: seen.map(q => ({type: q.type, hint: q.hint, n: q.scene.objs.length}))};
}"""

# H2: the trail shows one unit at a time; walk every unit of the open game (‹ › / stepUnit) and collect what each shows
WALK = """(sel) => { const E = window.__estelar, out = [];
  E.showUnit(E.UNITS.find(u => u.game === E.mapGame).id);
  do { out.push(...[...document.querySelectorAll(sel)].map(b => b.dataset.step)); } while (E.stepUnit(1));
  return out; }"""

SPEEDUP = "(() => { const st = window.__estelar.ST; st.adv = 'auto'; st.gs = 3; st.readFull = 0; })()"


def main():
    c = Checker("trail")

    # 1. New player: the hub is home (H3a); each game's map shows only that game's steps, all open; playing one earns
    #    stars and XP; the next step of the same game is offered.
    with game_page() as (page, errors):
        E = "window.__estelar"
        c.ok(page.is_visible("#s-hub") and not page.is_visible("#s-trail"), "the hub is not the home screen")
        page.click("[data-place=carga]")
        n_obj = page.evaluate(f"{E}.STEPS.filter(s => s.unit.game === 'objects').length")
        c.ok(not page.locator("#s-trail #playbtn").count(), "the trail should have no Jogar (H2 slice 2: the glowing step is next; Jogar is on the hub)")
        # the map focuses its suggested step a moment after it opens (setTimeout in showScreen): wait for it, don't race it
        try:
            page.wait_for_function("document.activeElement && document.activeElement.dataset.step", timeout=2000)
        except Exception:
            pass
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.step") == "u0-aprender-1",
             "the suggested step (Unidade 0) is not focused on the trail")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u0" and page.locator("#path .node").count() == 7, "the Carga trail should open on Unidade 0")
        c.ok(page.locator("#path .node.lock").count() == 0 and page.locator("#fog").count() == 0 and "🔒" not in page.inner_text("#s-trail"),
             "a new player sees locked steps or fog")
        c.ok("bloqueado" not in page.inner_text("#s-trail"), "a step is labelled bloqueado")
        walked = page.evaluate(WALK, "#path [data-step]")
        c.ok(sorted(walked) == sorted(page.evaluate(f"{E}.STEPS.filter(s => s.unit.game === 'objects').map(s => s.id)")),
             f"the Carga trail's units should hold every Carga step and nothing else: {len(walked)} vs {n_obj}")
        c.ok("Cadete" in page.inner_text("#rankname"), "rank not shown")
        tops = page.evaluate("[...document.querySelectorAll('.thead > *')].map(e => e.getBoundingClientRect().bottom)")
        c.ok(max(tops) < 110, f"trail header wraps onto a second row on desktop: {tops}")
        page.click("#homebtn")
        page.click("[data-place=atirador]")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1", "a new player's Atirador trail should open on Unidade 1")
        walked = page.evaluate(WALK, "#path [data-step]")
        c.ok(sorted(walked) == sorted(page.evaluate(f"{E}.STEPS.filter(s => s.unit.game === 'shooter').map(s => s.id)")),
             "the Atirador trail's units should hold every grammar step and nothing else")
        page.evaluate(f"{E}.showUnit('u1')")
        tops = page.evaluate("[...document.querySelectorAll('.thead > *')].map(e => e.getBoundingClientRect().bottom)")
        c.ok(max(tops) < 110, f"Atirador's map header wraps onto a second row on desktop: {tops}")
        settings_before = page.evaluate(f"JSON.stringify({E}.save.settings)")
        page.click("[data-step=u1-aprender]")
        c.ok(page.is_visible("#s-step") and "Unidade 1 · Aprender" in page.inner_text("#sc-title"), "step card did not open")
        page.evaluate(SPEEDUP)
        settings_before = page.evaluate(f"JSON.stringify({E}.save.settings)")
        page.click("#sc-go")
        c.ok(page.evaluate(f"{E}.sess.step.id") == "u1-aprender" and page.evaluate(f"{E}.sess.N") == 8, "Aprender run not configured")
        res = page.evaluate(PLAY_STEP, 8)
        c.ok(res["state"] == "summary", f"step did not finish: {res['state']}")
        game_time = page.evaluate(f"{E}.sess.time") * 3  # time scaled by the 3x game speed used in the test
        c.ok(game_time < 180, f"first step takes too long: about {game_time:.0f}s at normal speed")
        comp = [q for q in res["qs"] if q["type"] == "comp"]
        c.ok(all(q["hint"] for q in comp), "Aprender fill-the-gap questions must show a hint")
        c.ok(all(q["n"] == 3 for q in comp), f"Aprender should offer 3 pods, got {[q['n'] for q in comp]}")
        st = page.evaluate(f"{E}.save")
        rec = st["trail"]["steps"].get("u1-aprender")
        c.ok(rec and rec["stars"] == 3 and rec["best"] == 100 and rec["plays"] == 1, f"stars not recorded: {rec}")
        c.ok(st["player"]["xp"] == 8 * 10 + 3 * 15, f"XP should be 125, got {st['player']['xp']}")
        c.ok(all(e.get("s") == "u1-aprender" for e in st["log"] if e["r"] == "ok"), "log entries lack the step id")
        c.ok(page.evaluate(f"JSON.stringify({E}.save.settings)") == settings_before, "a step changed the saved settings")
        c.ok(page.is_visible("#s-summary") and page.inner_text(".sumstars").count("★") == 3, "summary shows no stars")
        c.ok(page.is_visible("#next") and "Praticar" in page.inner_text("#next"), "no 'next step' button")
        page.click("#next")
        c.ok(page.evaluate(f"{E}.sess.step.id") == "u1-praticar" and page.evaluate(f"{E}.G.state") == "play", "next step did not start")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapGame") == "shooter" and page.locator("#path [data-step=u1-praticar]").count() == 1,
             "quitting a step does not return to its game's map")
        c.ok(page.evaluate(f"{E}.save.trail.steps['u1-praticar']") is None, "a quit step was recorded as played")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. Step settings: boss = no hints, 4 pods; Ouvir = listening only for the run, saved setting untouched.
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"{E}.startRun('step', 'u4-chefe')")
        qs = page.evaluate(f"(() => {{ const E = {E}, out = []; for (let i = 0; i < 60; i++) {{ const q = E.genComp(E.sess.poolFn()[i % E.sess.poolFn().length]); out.push([q.hint, q.scene.objs.length]); }} return out; }})()")
        c.ok(all(h is None for h, n in qs), "boss questions show hints")
        # 4 pods wherever the sentence allows it (frames like "Atire ___" have only 2 wrong forms)
        c.ok(all(n >= 3 for h, n in qs) and sum(n == 4 for h, n in qs) > len(qs) * 0.7, f"boss should offer 4 pods: {[n for h, n in qs]}")
        pool = page.evaluate(f"{E}.sess.poolFn()")
        c.ok(set(["esta", "este", "isto"]) <= set(pool), f"boss pool lacks unit forms: {pool}")
        page.evaluate(f"{E}.quitRun()")
        # with a Portuguese voice: listening only
        page.evaluate(f"{E}.TTS.voices.push({{name: 'Teste', lang: 'pt-BR'}})")
        mode_before = page.evaluate(f"{E}.save.settings.mode")
        page.evaluate(f"{E}.startRun('step', 'u1-ouvir')")
        c.ok(page.evaluate(f"{E}.sess.cfg.mode") == "audio", "Ouvir is not listening-only")
        page.wait_for_function(f"{E}.G.phase === 'active'")
        c.ok("Ouça" in page.inner_text("#qtext"), "Ouvir shows the sentence text")
        c.ok(page.evaluate(f"{E}.save.settings.mode") == mode_before, "Ouvir changed the saved setting")
        page.evaluate(f"{E}.quitRun()")
        # no voice: falls back to showing text, with a notice
        page.evaluate(f"{E}.TTS.voices.length = 0")
        page.evaluate(f"{E}.startRun('step', 'u1-ouvir')")
        c.ok(page.evaluate(f"{E}.sess.cfg.mode") is None, "Ouvir without a voice should show the text")
        page.wait_for_selector(".toast", timeout=3000)
        page.evaluate(f"{E}.quitRun()")
        # free practice still uses the player's own question count and no step
        page.evaluate(f"{E}.startRun('level', 2)")
        c.ok(page.evaluate(f"{E}.sess.cfg") is None and page.evaluate(f"{E}.sess.N") == page.evaluate(f"{E}.save.settings.len"),
             "free practice picked up step settings")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-menu"), "quitting free practice should return to Prática livre")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. Stars and XP rules (via the same function the game uses at the end of a step); bosses open nothing.
    with game_page() as (page, errors):
        E = "window.__estelar"
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, out = {{}};
          out.fail = E.completeStep(E.STEP['u1-chefe'], 6, 10);
          const xp0 = S.player.xp;
          out.pass = E.completeStep(E.STEP['u1-chefe'], 7, 10);
          out.xpBoss = S.player.xp - xp0;
          E.completeStep(E.STEP['u1-aprender'], 10, 10);
          const xp1 = S.player.xp;
          out.replay = E.completeStep(E.STEP['u1-aprender'], 5, 10);
          out.rec = S.trail.steps['u1-aprender']; out.xpReplay = S.player.xp - xp1;
          out.stars = [69, 70, 84, 85, 94, 95].map(a => E.completeStep(E.STEP['u1-ouvir'], a, 100).stars);
          out.ranks = [0, 249, 250, 600, 3200, 9999].map(x => E.rankOf(x).r.name);
          return out; }})()""")
        c.ok(r["fail"]["stars"] == 0 and not r["fail"]["passed"], f"a failed boss counted as passed: {r['fail']}")
        c.ok(r["pass"]["passed"] and "opened" not in r["pass"], f"a boss should give stars but open nothing: {r['pass']}")
        c.ok(r["xpBoss"] == 15, f"one new star should give 15 XP, got {r['xpBoss']}")
        c.ok(r["rec"]["stars"] == 3 and r["rec"]["best"] == 100 and r["rec"]["plays"] == 2 and r["xpReplay"] == 0,
             f"a worse replay changed the best result or gave XP: {r['rec']} {r['xpReplay']}")
        c.ok(r["stars"] == [0, 1, 1, 2, 2, 3], f"star thresholds wrong: {r['stars']}")
        c.ok(r["ranks"] == ["Cadete", "Cadete", "Aspirante", "Piloto", "Comandante", "Comandante"], f"ranks wrong: {r['ranks']}")
        # any step can be started straight away, even a late boss; the summary then offers the next step on the path
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u8')")
        page.click("[data-step=u8-chefe]")
        c.ok(page.is_visible("#s-step") and "Unidade 8 · Chefe" in page.inner_text("#sc-title"), "a late boss cannot be opened")
        page.evaluate(f"{E}.startRun('step', 'u4-chefe')")
        res = page.evaluate(PLAY_STEP, 12)
        c.ok(res["state"] == "summary", f"u4 boss did not finish: {res['state']}")
        c.ok(page.is_visible("#next"), "no next step after the last step of a unit")
        c.ok(page.evaluate("document.getElementById('next').dataset.step") == "u5-aprender-1",
             "the next step should be the next one of the same game (H3a: a Carga unit sits between u4 and u5 on the path)")
        c.ok("aberta" not in page.inner_text("#sumbody"), "the summary still says a unit was opened")
        page.evaluate(f"{E}.showScreen('trail')")
        c.ok(page.locator(".unit-h.lock").count() == 0, "unit headers marked locked")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. Keyboard and Xbox controller on the trail (the Carga map: a new player's next step is there).
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"{E}.openMap('objects')")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u0-aprender-1'")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate("document.activeElement.dataset.step") == "u0-aprender-2", "ArrowDown does not move along the trail")
        # the ship follows the focused step and the map keeps it in view
        page.wait_for_timeout(700)
        sh = page.evaluate("""(() => { const s = document.getElementById('ship').getBoundingClientRect(), n = document.activeElement.getBoundingClientRect(),
          m = document.getElementById('map').getBoundingClientRect();
          return {near: Math.abs((s.top + s.bottom) / 2 - (n.top + 32)) < 30 && Math.abs((s.left + s.right) / 2 - (n.left + n.right) / 2) < 120,
                  inView: n.top >= m.top && n.top + 64 <= m.bottom}; })()""")
        c.ok(sh["near"] and sh["inView"], f"ship does not follow the focused step: {sh}")
        y0 = page.evaluate("document.getElementById('map').scrollTop")
        page.mouse.move(800, 400)
        page.mouse.wheel(0, 300)
        page.wait_for_timeout(300)
        c.ok(page.evaluate("document.getElementById('map').scrollTop") > y0 + 100, "the mouse wheel does not scroll the steps")
        c.ok(page.locator("#fog").count() == 0, "the hex fog is still drawn")
        page.keyboard.press("ArrowUp")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#s-step"), "Enter does not open the step card")
        page.wait_for_function("document.activeElement && document.activeElement.id === 'sc-go'")
        page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-trail"), "Escape does not close the step card")
        # gamepad: A opens the focused step, A starts it, B on the card goes back
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")

        def tap(i):
            page.evaluate(f"window.__pad.b[{i}] = true")
            page.wait_for_timeout(120)
            page.evaluate(f"window.__pad.b[{i}] = false")
            page.wait_for_timeout(120)

        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u0-aprender-1'")
        tap(0)
        c.ok(page.is_visible("#s-step"), "controller A does not open the step card")
        tap(1)
        c.ok(page.is_visible("#s-trail"), "controller B does not close the step card")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u0-aprender-1'")
        tap(13)  # D-pad down
        c.ok(page.evaluate("document.activeElement.dataset.step") == "u0-aprender-2", "D-pad does not move along the trail")
        tap(12)
        tap(0)
        page.wait_for_function("document.activeElement && document.activeElement.id === 'sc-go'")
        tap(0)
        c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.step.id") == "u0-aprender-1", "controller cannot start a step")
        c.ok(not errors, f"JS errors: {errors}")

    # 4b. The unit screen (H2): one unit at a time; ‹ › / ← → / PageUp PageDown / LB RB / a sideways swipe / Próxima change
    #     unit; disabled at the ends; the card shows stars and progress; a vertical scroll never changes unit.
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['c2-aprender-1'], 10, 10); E.completeStep(E.STEP['c2-aprender-2'], 6, 10); }})()")
        page.evaluate(f"{E}.openMap('objects')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "the trail should open on the unit played most recently (the recommendation)")
        page.evaluate(f"{E}.showUnit('u0')")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u0-aprender-1'")
        c.ok(page.evaluate("document.getElementById('uprev').disabled") and not page.evaluate("document.getElementById('unext').disabled"),
             "‹ should be off on the first unit, › on")
        c.ok("PRÓXIMA" in page.inner_text("#nextunit") and "Carga 2".upper() in page.inner_text("#nextunit").upper(), "Próxima should name the next unit")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2" and page.evaluate("document.activeElement.dataset.step") == "c2-aprender-3",
             f"ArrowRight should show the next unit with its next step focused: {page.evaluate(f'{E}.mapUnit')}")
        c.ok(page.locator("#path .node.done").count() == 2 and page.locator("#path .node.done .ok").count() == 2, "played steps need ✓")
        c.ok(page.inner_text("#ustars").replace(" ", "") == "★" + str(page.evaluate(f"{E}.starsOf({E}.STEP['c2-aprender-1']) + {E}.starsOf({E}.STEP['c2-aprender-2'])")) + "/" + str(8 * 3),
             f"unit stars wrong: {page.inner_text('#ustars')}")
        c.ok(page.evaluate("document.getElementById('ubar').style.width") == "25%", f"progress bar should be 2 of 8 steps: {page.evaluate('document.getElementById(\'ubar\').style.width')}")
        page.keyboard.press("ArrowLeft")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u0", "ArrowLeft should go back a unit")
        page.keyboard.press("ArrowLeft")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u0", "ArrowLeft on the first unit should stay")
        page.keyboard.press("PageDown"); page.keyboard.press("PageDown")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3" and page.evaluate("document.getElementById('unext').disabled")
             and page.is_hidden("#nextunit"), "PageDown should reach the last unit; › and Próxima off there")
        page.click("#uprev")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "‹ should go back a unit")
        page.click("#nextunit")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3", "Próxima should show the next unit")
        # the unit's picture opens its next step; a step card's Voltar returns to the same unit
        page.click("#upic")
        c.ok(page.is_visible("#s-step") and "Carga 3" in page.inner_text("#sc-title"), "the unit picture should open the unit's next step")
        page.keyboard.press("Escape")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3", "back from a step card should keep the unit")
        # controller: RB / LB and D-pad ← → change unit; D-pad ↓ still walks the steps
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")
        def tap(i):
            page.evaluate(f"window.__pad.b[{i}] = true"); page.wait_for_timeout(120)
            page.evaluate(f"window.__pad.b[{i}] = false"); page.wait_for_timeout(450)
        tap(4)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "LB should go back a unit")
        tap(5)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3", "RB should go forward a unit")
        tap(14)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "D-pad left should go back a unit")
        first = page.evaluate("document.activeElement.dataset.step")
        tap(13)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2" and page.evaluate("document.activeElement.dataset.step") != first,
             "D-pad down should walk the steps, not change unit")
        # touch: a sideways swipe changes unit; a vertical one doesn't
        def swipe(dx, dy):
            page.evaluate(f"""(() => {{ const el = document.getElementById('tbody'), r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
              el.dispatchEvent(new PointerEvent('pointerdown', {{pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true}}));
              el.dispatchEvent(new PointerEvent('pointerup', {{pointerType: 'touch', pointerId: 7, clientX: x + {dx}, clientY: y + {dy}, bubbles: true}})); }})()""")
        swipe(-120, 10)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3", "a swipe left should show the next unit")
        swipe(120, -10)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "a swipe right should show the previous unit")
        swipe(30, 200)
        c.ok(page.evaluate(f"{E}.mapUnit") == "c2", "a vertical swipe should not change unit")
        # a run returns to its own unit; the hub opens a game on its recommended unit
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.startRun('step', 'c3-praticar')"); page.evaluate(f"{E}.quitRun()")
        page.evaluate(f"{E}.openMap('objects')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "c3", "after a run the trail should show that run's unit")
        page.evaluate(f"{E}.showScreen('hub')"); page.click("[data-place=carga]")
        c.ok(page.evaluate(f"{E}.mapUnit") == page.evaluate(f"{E}.recommend('objects').step.unit.id"),
             "the hub should open a game on its recommended unit")
        # Leves: no slide between units
        page.evaluate(f"(() => {{ {E}.ST.quality = 'low'; {E}.stepUnit(1); }})()")
        c.ok(page.evaluate("getComputedStyle(document.getElementById('path')).animationName") == "none", "Leves should turn off the unit slide")
        c.ok(not errors, f"JS errors: {errors}")

    # 4c. Finishing a unit (H2 slice 3): the run that plays a unit's last unplayed step says "Unidade completa!" on the
    #     summary (next button names the next unit) and the trail's card celebrates once; Leves / reduced motion: no burst.
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const E = {E}; for (const st of E.STEP['u1-aprender'].unit.steps) if (st.id !== 'u1-chefe') E.completeStep(st, 9, 10); }})()")
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.startRun('step', 'u1-praticar')")   # replaying a played step: no celebration
        page.evaluate(PLAY_STEP, 12)
        c.ok(page.locator("#sumbody .unitdone").count() == 0, "replaying a step of an unfinished unit should not celebrate")
        page.evaluate(f"{E}.startRun('step', 'u1-chefe')")
        res = page.evaluate(PLAY_STEP, 12)
        c.ok(res["state"] == "summary" and page.is_visible("#sumbody .unitdone") and "Unidade completa" in page.inner_text("#sumbody"),
             "finishing a unit's last step should say Unidade completa! on the summary")
        c.ok(page.inner_text("#next").startswith("Próxima unidade"), f"the next button should name the next unit: {page.inner_text('#next')}")
        page.click("#totrail")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1" and page.evaluate("document.getElementById('unitcard').classList.contains('party')")
             and page.evaluate("document.getElementById('unitcard').classList.contains('complete')"), "the trail card should celebrate the finished unit")
        c.ok("✓" in page.inner_text("#utitle") and page.evaluate("document.getElementById('nextunit').classList.contains('hl')"),
             "a finished unit should show a tick and point at Proxima")
        page.evaluate(f"{E}.showScreen('hub')"); page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u1')")
        c.ok(not page.evaluate("document.getElementById('unitcard').classList.contains('party')")
             and page.evaluate("document.getElementById('unitcard').classList.contains('complete')"), "the celebration should happen once; the card stays gold")
        page.evaluate(f"(() => {{ {E}.ST.quality = 'low'; document.getElementById('sumbody').innerHTML = {E}.celebrateHTML({E}.STEP['u1-chefe'].unit); {E}.showScreen('summary'); }})()")
        c.ok(not page.is_visible(".ud-burst"), "Leves should hide the star burst")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. Export -> import round trip; bad files are refused; old-format files are upgraded.
    tmp = pathlib.Path(tempfile.mkdtemp())
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"""(() => {{ const E = {E}; for (const id of ['u1-aprender', 'u1-praticar']) E.completeStep(E.STEP[id], 9, 10);
          E.save.answered = 42; E.save.correct = 30; }})()""")
        page.click("#s-hub [data-go=dash]"); page.click("#freebtn")   # H2 slice 2: Prática livre is in Painel
        with page.expect_download() as dl:
            page.click("#s-menu [data-act=export]")
        before = page.evaluate(f"JSON.stringify({E}.save)")   # after: exporting stamps meta.lastExport (N3)
        c.ok(page.evaluate(f"Date.now() - {E}.save.meta.lastExport") < 60000, "export did not record its date")
        path = tmp / dl.value.suggested_filename
        dl.value.save_as(path)
        c.ok(path.name.startswith("estelar-progresso-") and path.suffix == ".json", f"export file name: {path.name}")
        data = json.loads(path.read_text(encoding="utf-8"))
        c.ok(data.get("app") == "estelar-pt" and data["save"]["v"] == 4, "export file format wrong")
        c.ok(data["save"]["meta"].get("lastExport"), "the exported file should carry its own backup date")
        # wipe, then import the file
        page.evaluate("localStorage.clear(); localStorage.setItem('estelar_dir', 'pt')")
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.evaluate(f"{E}.save.answered") == 0, "wipe failed")
        page.click("#s-hub [data-go=dash]"); page.click("#freebtn")   # H2 slice 2: Prática livre is in Painel
        page.set_input_files("#impfile", str(path))
        page.wait_for_selector("#s-import:not(.hidden)")
        c.ok("42 respostas" in page.inner_text("#im-body"), "import screen does not describe the file")
        with page.expect_navigation():
            page.click("#im-go")
        page.wait_for_function("window.__estelar !== undefined")
        after = page.evaluate(f"JSON.stringify({E}.save)")
        b, a = json.loads(before), json.loads(after)
        for x in (a, b):
            x.pop("time", None)
            x["forms"] = {f: r for f, r in x["forms"].items() if r["att"]}  # the menus add empty entries lazily
        diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
        c.ok(not diff, f"import did not restore the exported progress exactly: {diff}")
        c.ok(any("_backup_beforeimport_" in k for k in page.evaluate("Object.keys(localStorage)")), "no backup kept before import")
        c.ok(page.evaluate(f"{E}.save.trail.steps['u1-praticar'].plays") == 1, "imported trail progress not applied")
        # refused files: garbage and newer version; nothing changes
        bad = tmp / "bad.json"
        bad.write_text("hello", encoding="utf-8")
        newer = tmp / "newer.json"
        newer.write_text(json.dumps({"app": "estelar-pt", "save": {"v": 99, "forms": {}}}), encoding="utf-8")
        for f in (bad, newer):
            page.evaluate(f"{E}.showScreen('menu')")
            page.set_input_files("#impfile", str(f))
            page.wait_for_selector(".toast")
            c.ok(not page.is_visible("#s-import"), f"{f.name} was offered for import")
        # a bare v2 save (no export wrapper) is upgraded on import
        sys.path.insert(0, str(pathlib.Path(__file__).parent))
        from test_save import V2
        ok = page.evaluate(f"{E}.importText({json.dumps(json.dumps(V2))})")
        c.ok(ok and page.is_visible("#s-import"), "a v2 save file was not accepted")
        page.click("#s-import [data-back]")
        c.ok(page.evaluate(f"{E}.save.answered") == 42, "cancelling the import changed the progress")
        c.ok(not errors, f"JS errors: {errors}")

    # 5b. Backup reminder (N3): the Painel shows the last export; the map nudges once per session when it is
    #     7+ days old (or never, after 30 answers); a fresh backup or a new player gets no nudge.
    def nudges(page):
        return page.evaluate("[...document.querySelectorAll('.toast')].filter(t => t.textContent.includes('Exportar progresso')).length")
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("Último backup: nunca" in page.inner_text("#bkline") and not page.evaluate("document.getElementById('bkline').classList.contains('bkdue')"),
             "a new player: backup line should say 'nunca' without the reminder")
        page.evaluate(f"{E}.showScreen('trail')")
        c.ok(nudges(page) == 0, "a new player should not be nudged to back up")
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const S = {E}.save; S.answered = 40; S.meta.lastExport = Date.now() - 8 * 864e5; }})()")
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("há 8 dias" in page.inner_text("#bkline") and page.evaluate("document.getElementById('bkline').classList.contains('bkdue')"),
             f"Painel backup line wrong: {page.inner_text('#bkline')}")
        page.evaluate(f"{E}.showScreen('trail')"); page.evaluate(f"{E}.showScreen('menu')"); page.evaluate(f"{E}.showScreen('trail')")
        c.ok(nudges(page) == 1, f"an 8-day-old backup should nudge exactly once per session, got {nudges(page)}")
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const S = {E}.save; S.answered = 40; S.meta.lastExport = Date.now() - 3 * 864e5; }})()")
        page.evaluate(f"{E}.showScreen('trail')")
        c.ok(nudges(page) == 0, "a 3-day-old backup should not nudge")
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("há 3 dias" in page.inner_text("#bkline"), "Painel should show a recent backup's age")
        page.evaluate(f"(() => {{ const S = {E}.save; delete S.meta.lastExport; S.answered = 40; }})()")   # an old save without the field
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("nunca" in page.inner_text("#bkline"), "a save without lastExport should read as 'never'")
        c.ok(not errors, f"JS errors: {errors}")

    # 5c. The unit's picture (satellite / planet) and its label card open the unit's next step; so does the ship
    #     marker. Owner tapped the Carga perdida satellite and nothing happened. Step circles are never covered.
    with game_page() as (page, errors):
        E = "window.__estelar"
        def centre(sel):
            return page.evaluate(f"""(() => {{ const el = document.querySelector('{sel}');
              const r = el.getBoundingClientRect();
              return {{x: r.left + r.width / 2, y: r.top + r.height / 2}}; }})()""")
        def opened():
            page.wait_for_timeout(150)
            return page.inner_text("#sc-title") if page.is_visible("#sc-go") else None
        def back():
            page.evaluate(f"{E}.openMap('objects')"); page.wait_for_timeout(100)
        back()
        pt = centre('#upic'); page.mouse.click(pt["x"], pt["y"])
        c.ok(opened() and "Aprender" in opened() and page.evaluate("document.getElementById('sc-title').textContent.startsWith(window.__estelar.STEP['u0-aprender-1'].unit.title)"),
             f"clicking the Carga perdida satellite should open its first step: {opened()}")
        back()
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u0-aprender-1'], 9, 10); E.completeStep(E.STEP['u0-aprender-2'], 9, 10); }})()")
        back()
        pt = centre('#upic'); page.mouse.click(pt["x"], pt["y"])
        want = page.evaluate(f"{E}.STEP['u0-aprender-3'].name")
        c.ok(opened() and opened().endswith(want) and page.evaluate("window.__estelar.G.state") != "play",
             f"clicking the unit picture should open the unit's next unplayed step ({want}) without starting it: {opened()}")
        back()
        page.evaluate(f"{E}.showUnit('c2')"); pt = centre('#upic'); page.mouse.click(pt["x"], pt["y"])
        c.ok(opened() and "Carga 2" in opened(), f"the Carga 2 picture should open a Carga 2 step: {opened()}")
        back()
        ship = page.evaluate(f"(() => {{ const r = document.getElementById('ship').getBoundingClientRect(); return {{x: r.left + r.width / 2, y: r.top + r.height / 2}}; }})()")
        page.mouse.click(ship["x"], ship["y"])
        c.ok(opened() is not None, "clicking the ship marker should open the step it sits on")
        back()
        covered = page.evaluate("""(() => { const out = [];
          const m = document.getElementById('map');
          for (const b of document.querySelectorAll('#path [data-step]')) { m.scrollTop = Math.max(0, document.getElementById('path').offsetTop + b.offsetTop + b.offsetHeight / 2 - m.clientHeight / 2);
            const r = b.getBoundingClientRect(), el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height * 0.3);
            if (!el || !b.contains(el)) out.push(b.dataset.step); }
          return out; })()""")
        c.ok(not covered, f"step circles covered by another element: {covered}")
        c.ok(not errors, f"JS errors: {errors}")

    # 6. The recommendation (Jogar): new player, mid-unit player, the most recent unit, due reviews, known units skipped.
    reco_due = None
    with game_page() as (page, errors):
        E = "window.__estelar"
        reco_due = page.evaluate("window.ESTELAR_CONTENT.trail.RECOMMEND.reviewDue")
        c.ok(page.evaluate(f"{E}.recommend()")["kind"] == "step" and page.evaluate(f"{E}.recommend().step.id") == "u0-aprender-1",
             "a new player should be sent to Unidade 0, first step")
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, id = () => E.recommend().step.id, out = {{}};
          // mid-unit: the next unplayed step of the unit just played
          E.completeStep(E.STEP['u1-aprender'], 10, 10); E.completeStep(E.STEP['u1-praticar'], 6, 10);
          out.mid = id();
          // the most recently played unit wins, also when it was only answered in (a step quit midway is in the log)
          S.log.push({{t: Date.now() + 5000, m: 'shooter', f: 'aquela', k: 'x', qt: 'comp', mod: 'both', r: 'ok', rt: 1, ch: null, s: 'u5-praticar'}});
          out.logged = id();
          S.log.pop();
          // unit 1 fully played -> rule 3: the next unit after it with a step without a star (N6): Unidade 2
          for (const st of E.STEP['u1-aprender'].unit.steps) E.completeStep(st, 10, 10);
          out.done = id();
          // a 0-star step left behind in unit 1, unit 5 then finished -> unit 6 comes before going back (N6)
          E.completeStep(E.STEP['u1-ouvir'], 2, 10);
          const u5 = E.UNITS.find(u => u.id === 'u5'); for (const st of u5.steps) {{ E.completeStep(st, 10, 10); S.trail.steps[st.id].last = Date.now() + 10000; }}
          out.after5 = id(); out.u6first = E.UNITS[u5.i + 1].steps[0].id;
          // the last unit finished -> wraps round to the first unit with an unstarred step (Unidade 0)
          const lastU = E.UNITS[E.UNITS.length - 1]; for (const st of lastU.steps) {{ E.completeStep(st, 10, 10); S.trail.steps[st.id].last = Date.now() + 20000; }}
          out.wrapped = id();
          for (const k of Object.keys(S.trail.steps)) delete S.trail.steps[k];
          E.completeStep(E.STEP['u1-aprender'], 10, 10); E.completeStep(E.STEP['u1-praticar'], 6, 10);   // back to mid-unit 1
          return out; }})()""")
        c.ok(r["mid"] == "u1-ouvir", f"mid-unit player should get the next unplayed step of unit 1: {r}")
        c.ok(r["logged"] == "u5-aprender-1", f"the unit answered in most recently should come first: {r}")
        c.ok(r["done"] == "u2-aprender", f"after finishing unit 1 the next unit should come, not an earlier one: {r}")
        c.ok(r["after5"] == r["u6first"], f"after finishing unit 5 the next unit should come before a 0-star step in unit 1: {r}")
        c.ok(r["wrapped"] == "u0-aprender-1", f"after the last unit the recommendation should wrap round to the start: {r}")
        # the trail's glowing step is the recommendation; tapping it and Começar starts it
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.openMap('shooter')")
        c.ok(page.evaluate("document.querySelector('#path .node.cur').dataset.step") == "u1-ouvir", "the glowing step does not follow the recommendation")
        page.click("#path .node.cur"); page.click("#sc-go")
        c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.step.id") == "u1-ouvir", "the glowing step did not start the recommended step")
        page.evaluate(f"{E}.quitRun()")
        # due reviews: one short of the threshold -> step; at the threshold -> Revisão de hoje for that game
        def make_due(n):
            page.evaluate(f"""(() => {{ const E = {E}, S = E.save, past = Date.now() - 2 * 864e5;
              const fs = ['essa', 'nessa', 'dessa', 'esse', 'nesse', 'desse', 'isso', 'nisso'];
              fs.forEach((f, i) => {{ const r = S.forms[f] || (S.forms[f] = {{att: 0, cor: 0, box: 0, hist: [], rtSum: 0, rtN: 0}});
                r.att = Math.max(r.att, 3); r.m = i < {n} ? {{ivl: 1, due: past, streak: 2, lapses: 0, last: past, relearn: 0}} : null; }}); }})()""")
        make_due(reco_due - 1)
        c.ok(page.evaluate(f"{E}.recommend()")["kind"] == "step", f"{reco_due - 1} due items should not make Jogar a review")
        make_due(reco_due)
        rv = page.evaluate(f"{E}.recommend()")
        c.ok(rv["kind"] == "review" and rv["game"] == "shooter" and rv["n"] == reco_due, f"{reco_due} due grammar forms should make Jogar a review: {rv}")
        page.evaluate(f"{E}.openMap('shooter')")
        c.ok(page.evaluate("document.getElementById('revbtn').classList.contains('reco')") and str(reco_due) in page.inner_text("#revinfo"),
             "the progress panel does not show that a review is due")
        page.click("#revbtn"); page.click("[data-rev=shooter]")
        c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.mode") == "review" and page.evaluate(f"{E}.sess.arg") == "shooter",
             "Revisar did not start Revisão de hoje")
        page.evaluate(f"{E}.quitRun()")
        # N6: the threshold is on the total due across both games; a tie goes to the game played most recently
        below = reco_due - 1
        make_due(below)
        def words_due(n):
            page.evaluate(f"""(() => {{ const S = {E}.save, past = Date.now() - 2 * 864e5;
              ['v:carro', 'v:casa', 'v:porta', 'v:cama', 'v:livro', 'v:bolsa'].forEach((f, i) => {{
                S.forms[f] = {{att: 3, cor: 3, box: 2, hist: [1,1,1], rtSum: 6, rtN: 3, m: i < {n} ? {{ivl: 1, due: past, streak: 2, lapses: 0, last: past, relearn: 0}} : null}}; }}); }})()""")
        words_due(below)
        rv = page.evaluate(f"{E}.recommend()")
        c.ok(rv["kind"] == "review" and rv["n"] == below, f"{below} grammar + {below} words due should make Jogar a review: {rv}")
        c.ok(rv.get("game") == "shooter", f"a tie should go to the game played most recently (unit 1, grammar): {rv}")
        words_due(below + 1 if below + 1 <= 6 else 6)
        c.ok(page.evaluate(f"{E}.recommend()")["game"] == "objects", "the game with more due items should be reviewed")
        words_due(0); make_due(0)
        c.ok(not errors, f"JS errors: {errors}")

    # 6b. Rule 3 skips units whose forms are all known (memory: survived a review a day or more later, N1/N2):
    #     a returning player who knows Unidade 0's words is not sent back there; one unknown word keeps the unit,
    #     and neither a box-only "mastered" form nor a freshly graduated one (interval 1 day) counts as known.
    with game_page() as (page, errors):
        E = "window.__estelar"
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, t = Date.now(), out = {{}};
          const u0 = E.UNITS.find(u => u.id === 'u0'), u1 = E.UNITS.find(u => u.id === 'u1');
          const inMem = ivl => ({{att: 6, cor: 6, box: 4, hist: [1, 1, 1, 1, 1, 1], rtSum: 9, rtN: 6, m: {{ivl, due: t + 2 * 864e5, streak: 3, lapses: 0, last: t, relearn: 0}}}});
          // every word in memory after a real review (interval 3 days), nothing played on the trail, no log
          u0.forms.forEach(f => {{ S.forms[f] = inMem(3); }});
          out.known = E.recommend().step.id;
          const last = u0.forms[u0.forms.length - 1], keep = S.forms[last];
          S.forms[last] = {{att: 2, cor: 1, box: 1, hist: [0, 1], rtSum: 5, rtN: 2, m: {{ivl: 0, due: 0, streak: 1, lapses: 0, last: t, relearn: 0}}}};
          out.oneUnknown = E.recommend().step.id;
          S.forms[last] = {{att: 10, cor: 10, box: 5, hist: Array(10).fill(1), rtSum: 20, rtN: 10}};   // box-mastered, no memory
          out.boxOnly = E.recommend().step.id;
          S.forms[last] = inMem(1);                                                                    // just graduated
          out.justGraduated = E.recommend().step.id;
          S.forms[last] = keep;
          // units 0 and 1 known -> unit 2 (Carga 2's words are new, but it comes after unit 2 in learning order)
          u1.forms.forEach(f => {{ S.forms[f] = inMem(2.5); }});
          out.both = E.recommend().step.id;
          return out; }})()""")
        c.ok(r["known"] == "u1-aprender", f"a unit whose words are all known should be skipped: {r}")
        c.ok(r["oneUnknown"] == "u0-aprender-1", f"one word still being learned should keep the unit: {r}")
        c.ok(r["boxOnly"] == "u0-aprender-1", f"a box-mastered word without memory is not known (N2): {r}")
        c.ok(r["justGraduated"] == "u0-aprender-1", f"a word that only just graduated (1 day) is not known yet (N1): {r}")
        c.ok(r["both"] == "u2-aprender", f"known units 0 and 1 should both be skipped: {r}")
        page.evaluate(f"{E}.showScreen('hub')"); page.click("[data-place=atirador]")
        c.ok(page.evaluate("document.querySelector('#path .node.cur').dataset.step") == "u2-aprender", "the glowing step does not skip known units")
        c.ok(not errors, f"JS errors: {errors}")

    # 7. An existing v4 save keeps every star, XP and memory value: loading it, drawing the map and asking for the
    #    recommendation write nothing new to it.
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from test_save import V3
    with game_page({KEY: json.dumps(V3)}) as (page, errors):
        v4 = page.evaluate(f"localStorage.getItem('{KEY}')")
    c.ok(json.loads(v4)["v"] == 4, "fixture did not become a v4 save")
    with game_page({KEY: v4}) as (page, errors):
        E = "window.__estelar"
        before = json.loads(v4)
        page.evaluate(f"{E}.showScreen('hub')")
        page.evaluate(f"{E}.openMap('objects')")
        done = len(page.evaluate(WALK, "#path .node.done"))
        page.evaluate(f"{E}.recommend()")
        page.evaluate(f"{E}.showScreen('levels')")
        page.evaluate(f"{E}.openMap('shooter')")
        done += len(page.evaluate(WALK, "#path .node.done"))
        after = page.evaluate(f"{E}.save")
        c.ok(after["trail"] == before["trail"], "trail stars changed")
        c.ok(after["player"] == before["player"], "XP changed")
        c.ok(after["unlocked"] == before["unlocked"], "campaign level changed")
        c.ok(all(after["forms"][f] == r for f, r in before["forms"].items()), "a form's stats or memory changed")
        c.ok(done == len(before["trail"]["steps"]), "played steps not shown as done on their game's map")
        c.ok("bloqueado" not in page.inner_text("#lvlgrid"), "level select still marks levels as locked")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
