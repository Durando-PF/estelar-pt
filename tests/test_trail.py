"""Trail tests (milestones A, H1, H3a, H2): each game's trail, one unit at a time (opened from the hub), step runs, stars, XP, rank, everything open, the recommendation
(Jogar), step settings, keyboard and gamepad navigation, export / import, v4 saves kept intact.
Part 1 (this file): the map, step runs, stars, XP, step settings, keyboard and gamepad, the unit screen.
Part 2 (test_trail_more.py): export / import, backup reminder, unit picture / ship, the recommendation, v4 saves."""
import sys

from helpers import Checker, game_page, pad_tap, wait_until

KEY = "estelar_pt_v1"

# Answer the current question correctly (at 8x game speed: E.simSpeed) (right target, right action) whenever it is active.
PLAY_STEP = """async (maxQ) => {
  const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms)), seen = [];
  E.simSpeed = 8;  // test-only: 8 game steps per frame, same game time, ~8x less waiting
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
  E.simSpeed = 1;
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
        c.ok(page.locator("[data-place=carga]").count() == 0, "CS2: the hub should have no Carga place")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(not page.locator("#s-trail #playbtn").count(), "the trail should have no Jogar (H2 slice 2: the glowing step is next; Jogar is on the hub)")
        # the map focuses its suggested step a moment after it opens (setTimeout in showScreen): wait for it, don't race it
        try:
            page.wait_for_function("document.activeElement && document.activeElement.dataset.step", timeout=20000)
        except Exception:
            pass
        # a new player's suggestion is Unidade 1's first step (CS3); Carga 1 waits beside it, not glowing
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.step") == "u1-aprender",
             "the suggested step (Unidade 1) is not focused on the trail")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1" and page.locator("#path [data-side=u0]").count() == 1
             and page.locator("#path [data-side=u0].cur").count() == 0, "the trail should open on Unidade 1 with Carga 1 beside it")
        c.ok(page.locator("#path .node.lock").count() == 0 and page.locator("#fog").count() == 0 and "🔒" not in page.inner_text("#s-trail"),
             "a new player sees locked steps or fog")
        c.ok("bloqueado" not in page.inner_text("#s-trail"), "a step is labelled bloqueado")
        sides = page.evaluate(f"""(() => {{ const E = {E}, out = [];  // every world (the unit arrows stay in one world)
          for (const w of E.WORLDS.filter(w => w.units.length)) {{ E.showUnit(w.units[0].id);
            do {{ out.push(...[...document.querySelectorAll('#path [data-side]')].map(b => b.dataset.side)); }} while (E.stepUnit(1)); }}
          E.showUnit('u1'); return out; }})()""")
        c.ok(sorted(sides) == sorted(page.evaluate(f"{E}.UNITS.filter(u => u.game === 'objects').map(u => u.id)")),
             f"every Carga unit should be a station on the Atirador trail: {sides}")
        c.ok("Cadete" in page.inner_text("#rankname"), "rank not shown")
        tops = page.evaluate("[...document.querySelectorAll('.thead > *')].map(e => e.getBoundingClientRect().bottom)")
        c.ok(max(tops) < 110, f"trail header wraps onto a second row on desktop: {tops}")
        page.click("#homebtn"); page.click("#s-worlds [data-back]")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1", "a new player's Atirador trail should open on Unidade 1")
        walked = page.evaluate(WALK, "#path [data-step]")
        c.ok(sorted(walked) == sorted(page.evaluate(f"{E}.STEPS.filter(s => s.unit.game === 'shooter' && {E}.worldOf(s.unit).id === 'w-pequenas').map(s => s.id)")),
             "the world's units should hold every grammar step of the world and nothing else")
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
        page.evaluate(f"{E}.TTS.silenceMs = 1e7")   # no "Sem som?" text: on a busy machine its 2 s can pass before the check
        mode_before = page.evaluate(f"{E}.save.settings.mode")
        page.evaluate(f"{E}.startRun('step', 'u1-ouvir')")
        c.ok(page.evaluate(f"{E}.sess.cfg.mode") == "audio", "Ouvir is not listening-only")
        page.wait_for_function(f"{E}.G.phase === 'active'")
        c.ok("Ouça" in page.inner_text("#qtext"), "Ouvir shows the sentence text")
        c.ok(page.evaluate(f"{E}.save.settings.mode") == mode_before, "Ouvir changed the saved setting")
        page.evaluate(f"{E}.quitRun()")
        # no device voice but recordings on (B1, AUDIT_2026-12-02): still listening only, no notice
        page.evaluate(f"{E}.TTS.voices.length = 0")
        c.ok(page.evaluate(f"{E}.REC.files.size") > 0 and page.evaluate(f"{E}.ST.rec") == 1, "recordings should be on by default")
        page.evaluate(f"{E}.startRun('step', 'u1-ouvir')")
        c.ok(page.evaluate(f"{E}.sess.cfg.mode") == "audio", "Ouvir with recordings but no device voice should stay listening-only")
        page.wait_for_timeout(400)
        c.ok(not page.evaluate("[...document.querySelectorAll('.toast')].some(t => t.textContent.includes('Sem voz'))"),
             "no 'Sem voz' notice when the recordings speak")
        page.evaluate(f"{E}.quitRun()")
        # no voice at all (recordings off, no device voice): falls back to showing text, with a notice
        page.evaluate(f"{E}.ST.rec = 0")
        page.evaluate(f"{E}.startRun('step', 'u1-ouvir')")
        c.ok(page.evaluate(f"{E}.sess.cfg.mode") is None, "Ouvir without a voice should show the text")
        c.ok(wait_until(page, "window.__toasts.some(t => t.includes('Sem voz'))"), "no notice that there is no voice")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(f"{E}.ST.rec = 1")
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

    # 4. Keyboard and Xbox controller on the trail (CS2: Carga has no map of its own; Carga 1 is played, so the
    #    Atirador trail's next step is Unidade 1's first).
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const E = {E}; for (const st of E.STEP['u0-aprender-1'].unit.steps) E.completeStep(st, 10, 10); }})()")
        page.evaluate(f"{E}.openMap('shooter')")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u1-aprender'")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate("document.activeElement.dataset.step") == "u1-praticar", "ArrowDown does not move along the trail")
        # the ship follows the focused step and the map keeps it in view
        SHIP = """(() => { const s = document.getElementById('ship').getBoundingClientRect(), n = document.activeElement.getBoundingClientRect(),
          m = document.getElementById('map').getBoundingClientRect();
          return {near: Math.abs((s.top + s.bottom) / 2 - (n.top + 32)) < 30 && Math.abs((s.left + s.right) / 2 - (n.left + n.right) / 2) < 120,
                  inView: n.top >= m.top && n.top + 64 <= m.bottom}; })()"""
        wait_until(page, f"(s => s.near && s.inView)({SHIP})", timeout=20000)   # the ship glides there (was a fixed 700 ms)
        sh = page.evaluate(SHIP)
        c.ok(sh["near"] and sh["inView"], f"ship does not follow the focused step: {sh}")
        y0 = page.evaluate("document.getElementById('map').scrollTop")
        page.mouse.move(800, 400)
        page.mouse.wheel(0, 300)
        wait_until(page, f"document.getElementById('map').scrollTop > {y0 + 100}", timeout=20000)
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
            pad_tap(page, i)

        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u1-aprender'")
        tap(0)
        c.ok(page.is_visible("#s-step"), "controller A does not open the step card")
        tap(1)
        c.ok(page.is_visible("#s-trail"), "controller B does not close the step card")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u1-aprender'")
        tap(13)  # D-pad down
        c.ok(page.evaluate("document.activeElement.dataset.step") == "u1-praticar", "D-pad does not move along the trail")
        tap(12)
        tap(0)
        page.wait_for_function("document.activeElement && document.activeElement.id === 'sc-go'")
        tap(0)
        c.ok(page.evaluate(f"{E}.G.state") == "play" and page.evaluate(f"{E}.sess.step.id") == "u1-aprender", "controller cannot start a step")
        c.ok(not errors, f"JS errors: {errors}")

    # 4b. The unit screen (H2): one unit at a time; ‹ › / ← → / PageUp PageDown / LB RB / a sideways swipe / Próxima change
    #     unit; disabled at the ends; the card shows stars and progress; a vertical scroll never changes unit.
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-aprender'], 10, 10); E.completeStep(E.STEP['u2-praticar'], 6, 10); }})()")
        page.evaluate(f"{E}.openMap('shooter')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u2", "the trail should open on the unit played most recently (the recommendation)")
        page.evaluate(f"{E}.showUnit('u1')")
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u1-aprender'")
        c.ok(page.evaluate("document.getElementById('uprev').disabled") and not page.evaluate("document.getElementById('unext').disabled"),
             "‹ should be off on the first unit, › on")
        c.ok("PRÓXIMA" in page.inner_text("#nextunit") and "UNIDADE 2" in page.inner_text("#nextunit").upper(), "Próxima should name the next unit")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u2" and page.evaluate("document.activeElement.dataset.step") == "u2-ouvir",
             f"ArrowRight should show the next unit with its next step focused: {page.evaluate(f'{E}.mapUnit')}")
        c.ok(page.locator("#path .node.done").count() == 2 and page.locator("#path .node.done .ok").count() == 2, "played steps need ✓")
        c.ok(page.inner_text("#ustars").replace(" ", "") == "★" + str(page.evaluate(f"{E}.starsOf({E}.STEP['u2-aprender']) + {E}.starsOf({E}.STEP['u2-praticar'])")) + "/" + str(5 * 3),
             f"unit stars wrong: {page.inner_text('#ustars')}")
        c.ok(page.evaluate("document.getElementById('ubar').style.width") == "40%", f"progress bar should be 2 of 5 steps: {page.evaluate('document.getElementById(\'ubar\').style.width')}")
        page.keyboard.press("ArrowLeft")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1", "ArrowLeft should go back a unit")
        page.keyboard.press("ArrowLeft")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u1", "ArrowLeft on the first unit should stay")
        page.evaluate(f"{E}.showUnit('u6')")
        page.keyboard.press("PageDown"); page.keyboard.press("PageDown"); page.keyboard.press("PageDown")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8" and page.evaluate("document.getElementById('unext').disabled")
             and "Verbos" in page.inner_text("#nextunit"), "PageDown should reach the world's last unit; › off, Próxima offers the next world")
        page.click("#uprev")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7", "‹ should go back a unit")
        page.click("#nextunit")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8", "Próxima should show the next unit")
        # the unit's picture opens its next step; a step card's Voltar returns to the same unit
        page.click("#upic")
        c.ok(page.is_visible("#s-step") and "Unidade 8" in page.inner_text("#sc-title"), "the unit picture should open the unit's next step")
        page.keyboard.press("Escape")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8", "back from a step card should keep the unit")
        # controller: RB / LB and D-pad ← → change unit; D-pad ↓ still walks the steps
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")
        def tap(i):
            pad_tap(page, i)
        tap(4)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7", "LB should go back a unit")
        tap(5)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8", "RB should go forward a unit")
        tap(14)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7", "D-pad left should go back a unit")
        first = page.evaluate("document.activeElement.dataset.step")
        tap(13)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7" and page.evaluate("document.activeElement.dataset.step") != first,
             "D-pad down should walk the steps, not change unit")
        # touch: a sideways swipe changes unit; a vertical one doesn't
        def swipe(dx, dy):
            page.evaluate(f"""(() => {{ const el = document.getElementById('tbody'), r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
              el.dispatchEvent(new PointerEvent('pointerdown', {{pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true}}));
              el.dispatchEvent(new PointerEvent('pointerup', {{pointerType: 'touch', pointerId: 7, clientX: x + {dx}, clientY: y + {dy}, bubbles: true}})); }})()""")
        swipe(-120, 10)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8", "a swipe left should show the next unit")
        swipe(120, -10)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7", "a swipe right should show the previous unit")
        swipe(30, 200)
        c.ok(page.evaluate(f"{E}.mapUnit") == "u7", "a vertical swipe should not change unit")
        # a run returns to its own unit; the hub opens a game on its recommended unit
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.startRun('step', 'u8-praticar')"); page.evaluate(f"{E}.quitRun()")
        c.ok(page.evaluate(f"{E}.mapUnit") == "u8", "after a run the trail should show that run's unit")
        page.evaluate(f"{E}.showScreen('hub')"); page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(page.evaluate(f"{E}.mapUnit") == page.evaluate(f"(u => (u.host || u).id)({E}.recommend().step.unit)"),
             "the hub should open the Atirador on its recommended unit")
        # Leves: no slide between units
        page.evaluate(f"(() => {{ {E}.ST.quality = 'low'; {E}.stepUnit(-1); }})()")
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
        # P3: the full-screen Unidade completa comes first; Continuar goes on to the summary
        c.ok(res["state"] == "summary" and page.is_visible("#s-unitdone") and "Unidade completa" in page.inner_text("#udbody"),
             "finishing a unit's last step should first show Unidade completa! full screen")
        page.click("#udgo")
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

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
