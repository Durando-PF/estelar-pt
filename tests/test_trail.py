"""Trail tests (milestone A): home screen, step runs, stars, XP, rank, gating, step settings,
keyboard and gamepad navigation, export / import."""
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

SPEEDUP = "(() => { const st = window.__estelar.ST; st.adv = 'auto'; st.gs = 3; st.readFull = 0; })()"


def main():
    c = Checker("trail")

    # 1. New player: trail is home, only the first step is open; playing it earns stars and XP and opens step 2.
    with game_page() as (page, errors):
        E = "window.__estelar"
        c.ok(page.is_visible("#s-trail"), "trail is not the home screen")
        opened = page.evaluate(f"{E}.STEPS.filter({E}.stepOpen).map(s => s.id)")
        c.ok(opened == ["u0-aprender-1", "u1-aprender"], f"new player should have u0-aprender-1 and u1-aprender open, got {opened}")
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.step") == "u0-aprender-1",
             "the suggested step (Unidade 0) is not focused on the trail")
        c.ok("Cadete" in page.inner_text("#rankname"), "rank not shown")
        tops = page.evaluate("[...document.querySelectorAll('.thead > *')].map(e => e.getBoundingClientRect().bottom)")
        c.ok(max(tops) < 110, f"trail header wraps onto a second row on desktop: {tops}")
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
        c.ok(page.evaluate(f"{E}.stepOpen({E}.STEP['u1-praticar'])"), "Praticar did not open")
        page.click("#next")
        c.ok(page.evaluate(f"{E}.sess.step.id") == "u1-praticar" and page.evaluate(f"{E}.G.state") == "play", "next step did not start")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail"), "quitting a step does not return to the trail")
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

    # 3. Gating, stars and XP rules (via the same function the game uses at the end of a step).
    with game_page() as (page, errors):
        E = "window.__estelar"
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, out = {{}};
          for (const id of ['u1-aprender', 'u1-praticar', 'u1-ouvir', 'u1-revisar']) E.completeStep(E.STEP[id], 10, 10);
          out.bossOpen = E.stepOpen(E.STEP['u1-chefe']);
          out.fail = E.completeStep(E.STEP['u1-chefe'], 6, 10);
          out.u2AfterFail = E.unitOpen(E.STEP['u2-aprender'].unit);
          const xp0 = S.player.xp;
          out.pass = E.completeStep(E.STEP['u1-chefe'], 7, 10);
          out.u2 = E.unitOpen(E.STEP['u2-aprender'].unit); out.u2first = E.stepOpen(E.STEP['u2-aprender']); out.u2second = E.stepOpen(E.STEP['u2-praticar']);
          out.xpBoss = S.player.xp - xp0;
          const xp1 = S.player.xp;
          out.replay = E.completeStep(E.STEP['u1-aprender'], 5, 10);
          out.rec = S.trail.steps['u1-aprender']; out.xpReplay = S.player.xp - xp1;
          out.stars = [69, 70, 84, 85, 94, 95].map(a => E.completeStep(E.STEP['u1-ouvir'], a, 100).stars);
          out.ranks = [0, 249, 250, 600, 3200, 9999].map(x => E.rankOf(x).r.name);
          return out; }})()""")
        c.ok(r["bossOpen"], "boss did not open after the earlier steps")
        c.ok(r["fail"]["stars"] == 0 and not r["fail"]["passed"] and not r["u2AfterFail"], "a failed boss opened the next unit")
        c.ok(r["pass"]["opened"] and r["u2"] and r["u2first"] and not r["u2second"], f"passing the boss did not open unit 2 correctly: {r}")
        c.ok(r["xpBoss"] == 15, f"one new star should give 15 XP, got {r['xpBoss']}")
        c.ok(r["rec"]["stars"] == 3 and r["rec"]["best"] == 100 and r["rec"]["plays"] == 2 and r["xpReplay"] == 0,
             f"a worse replay changed the best result or gave XP: {r['rec']} {r['xpReplay']}")
        c.ok(r["stars"] == [0, 1, 1, 2, 2, 3], f"star thresholds wrong: {r['stars']}")
        c.ok(r["ranks"] == ["Cadete", "Cadete", "Aspirante", "Piloto", "Comandante", "Comandante"], f"ranks wrong: {r['ranks']}")
        # trail re-renders with stars and unit 2 open
        page.evaluate(f"{E}.showScreen('trail')")
        # open now: Unidade 0, 1, 2 and Carga 2 (cargo units hang off the grammar unit before them)
        c.ok(page.locator(".unit-h.lock").count() == page.evaluate(f"{E}.UNITS.length") - 4, "unit headers not updated")
        cargo = page.evaluate(f"""(() => {{ const E = {E}, U = id => E.UNITS.find(u => u.id === id);
          const o = {{c2: E.unitOpen(U('c2')), c3: E.unitOpen(U('c3')), cur: E.curStep().id}};
          for (const id of ['u2-aprender', 'u2-praticar', 'u2-ouvir', 'u2-revisar', 'u2-chefe']) E.completeStep(E.STEP[id], 10, 10);
          o.afterU2 = E.curStep().id; o.u3 = E.unitOpen(U('u3'));
          E.completeStep(E.STEP['c2-aprender-1'], 10, 10); o.inC2 = E.curStep().id;
          return o; }})()""")
        c.ok(cargo["c2"] and not cargo["c3"], f"cargo units should open with the grammar unit before them: {cargo}")
        c.ok(cargo["cur"] == "u2-aprender", f"after unit 1 the suggestion should be unit 2: {cargo}")
        c.ok(cargo["afterU2"] == "c2-aprender-1" and cargo["u3"], f"after unit 2 Carga 2 should be suggested, and unit 3 open: {cargo}")
        c.ok(cargo["inC2"] == "c2-aprender-2", f"suggestion should stay in Carga 2 while it has steps left: {cargo}")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. Keyboard and Xbox controller on the trail.
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.wait_for_function("document.activeElement && document.activeElement.dataset.step === 'u0-aprender-1'")
        page.keyboard.press("ArrowDown")
        c.ok(page.evaluate("document.activeElement.dataset.step") == "u0-aprender-2", "ArrowDown does not move along the trail")
        # the ship follows the focused step and the map keeps it in view
        page.wait_for_timeout(700)
        sh = page.evaluate("""(() => { const s = document.getElementById('ship').getBoundingClientRect(), n = document.activeElement.getBoundingClientRect(),
          m = document.getElementById('map').getBoundingClientRect();
          return {near: Math.abs((s.left + s.right) / 2 - (n.left + n.right) / 2) < 6 && s.bottom <= n.top + 12, inView: n.left >= m.left && n.right <= m.right}; })()""")
        c.ok(sh["near"] and sh["inView"], f"ship does not follow the focused step: {sh}")
        x0 = page.evaluate("document.getElementById('map').scrollLeft")
        page.mouse.move(640, 400)
        page.mouse.wheel(0, 600)
        page.wait_for_timeout(200)
        c.ok(page.evaluate("document.getElementById('map').scrollLeft") > x0 + 100, "the mouse wheel does not scroll the map sideways")
        page.wait_for_timeout(1600)  # the fog slides into place
        fog = page.evaluate(f"""(() => {{ const E = {E}, f = document.getElementById('fog'), u = E.UNITS.find(u => !E.unitOpen(u));
          return [parseFloat(f.style.left), u.id]; }})()""")
        lock_x = page.evaluate("document.querySelector('[data-step=u2-aprender]').offsetLeft")
        c.ok(fog[1] == "u2" and fog[0] < lock_x, f"hex fog should start before the first locked unit: {fog} {lock_x}")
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

    # 5. Export -> import round trip; bad files are refused; old-format files are upgraded.
    tmp = pathlib.Path(tempfile.mkdtemp())
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"""(() => {{ const E = {E}; for (const id of ['u1-aprender', 'u1-praticar']) E.completeStep(E.STEP[id], 9, 10);
          E.save.answered = 42; E.save.correct = 30; }})()""")
        page.click("#freebtn")
        before = page.evaluate(f"JSON.stringify({E}.save)")
        with page.expect_download() as dl:
            page.click("#s-menu [data-act=export]")
        path = tmp / dl.value.suggested_filename
        dl.value.save_as(path)
        c.ok(path.name.startswith("estelar-progresso-") and path.suffix == ".json", f"export file name: {path.name}")
        data = json.loads(path.read_text(encoding="utf-8"))
        c.ok(data.get("app") == "estelar-pt" and data["save"]["v"] == 4, "export file format wrong")
        # wipe, then import the file
        page.evaluate("localStorage.clear()")
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.evaluate(f"{E}.save.answered") == 0, "wipe failed")
        page.click("#freebtn")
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
        c.ok(page.evaluate(f"{E}.stepOpen({E}.STEP['u1-ouvir'])"), "imported trail progress not applied")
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

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
