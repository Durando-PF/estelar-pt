"""Trail tests, part 2 (split from test_trail.py so the test runs stay balanced): export / import, the backup reminder,
the unit's picture / ship open the next step, the recommendation (Jogar: total due, units after the last one first,
known = memory), v4 saves kept intact. Part 1 (test_trail.py): the map, step runs, stars, XP, step settings, keyboard
and gamepad, the unit screen."""
import json
import pathlib
import sys
import tempfile

from helpers import Checker, game_page, wait_until
from test_trail import KEY, SPEEDUP, WALK


def main():
    c = Checker("trail_more")
    # 5. Export -> import round trip; bad files are refused; old-format files are upgraded.
    tmp = pathlib.Path(tempfile.mkdtemp())
    with game_page() as (page, errors):
        E = "window.__estelar"
        page.evaluate(f"""(() => {{ const E = {E}; for (const id of ['u1-aprender', 'u1-praticar']) E.completeStep(E.STEP[id], 9, 10);
          E.save.answered = 42; E.save.correct = 30; }})()""")
        page.click("#s-hub [data-go=settings]")   # H4: backups are in Configurações (and Painel)
        with page.expect_download() as dl:
            page.click("#s-settings [data-act=export]")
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
        page.click("#s-hub [data-go=settings]")   # H4: backups are in Configurações (and Painel)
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
            page.evaluate(f"{E}.showScreen('menu'); window.__toasts.length = 0")
            page.set_input_files("#impfile", str(f))
            c.ok(wait_until(page, "window.__toasts.length > 0"), f"{f.name}: nothing was said")
            page.evaluate("window.__toasts.length = 0")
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
        def back(side='u0'):   # CS: Carga units are side stations on the Atirador trail
            page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.openSide('{side}')"); page.wait_for_timeout(100)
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
        back('c2'); pt = centre('#upic'); page.mouse.click(pt["x"], pt["y"])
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
        c.ok(page.evaluate(f"{E}.recommend()")["kind"] == "step" and page.evaluate(f"{E}.recommend().step.id") == "u1-aprender",
             "a new player should be sent to Unidade 1, first step (CS3: Carga is the optional side game)")
        # the grammar order on its own: no side turns here (test_side.py checks them)
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, id = () => E.recommend().step.id, out = {{}};
          window.ESTELAR_CONTENT.trail.RECOMMEND.sideEvery = 99;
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
          out.after5 = id(); out.u6first = E.UNITS.slice(u5.i + 1).find(u => u.game !== 'objects').steps[0].id;  // the next grammar unit (Carga stations sit between)
          // the last unit finished -> wraps round to the first grammar unit with an unstarred step (Unidade 2)
          const lastU = E.UNITS[E.UNITS.length - 1]; for (const st of lastU.steps) {{ E.completeStep(st, 10, 10); S.trail.steps[st.id].last = Date.now() + 20000; }}
          out.wrapped = id();
          for (const k of Object.keys(S.trail.steps)) delete S.trail.steps[k];
          E.completeStep(E.STEP['u1-aprender'], 10, 10); E.completeStep(E.STEP['u1-praticar'], 6, 10);   // back to mid-unit 1
          window.ESTELAR_CONTENT.trail.RECOMMEND.sideEvery = 3;
          return out; }})()""")
        c.ok(r["mid"] == "u1-ouvir", f"mid-unit player should get the next unplayed step of unit 1: {r}")
        c.ok(r["logged"] == "u5-aprender-1", f"the unit answered in most recently should come first: {r}")
        c.ok(r["done"] == "u2-aprender", f"after finishing unit 1 the next unit should come, not an earlier one: {r}")
        c.ok(r["after5"] == r["u6first"], f"after finishing unit 5 the next unit should come before a 0-star step in unit 1: {r}")
        c.ok(r["wrapped"] == "u2-aprender", f"after the last unit the recommendation should wrap round to the start: {r}")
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
    #     a returning player who knows Unidade 1's forms is not sent back there; one unknown form keeps the unit,
    #     and neither a box-only "mastered" form nor a freshly graduated one (interval 1 day) counts as known.
    with game_page() as (page, errors):
        E = "window.__estelar"
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, t = Date.now(), out = {{}};
          const u1 = E.UNITS.find(u => u.id === 'u1'), u2 = E.UNITS.find(u => u.id === 'u2');
          const inMem = ivl => ({{att: 6, cor: 6, box: 4, hist: [1, 1, 1, 1, 1, 1], rtSum: 9, rtN: 6, m: {{ivl, due: t + 2 * 864e5, streak: 3, lapses: 0, last: t, relearn: 0}}}});
          // every form in memory after a real review (interval 3 days), nothing played on the trail, no log
          u1.forms.forEach(f => {{ S.forms[f] = inMem(3); }});
          out.known = E.recommend().step.id;
          const last = u1.forms[u1.forms.length - 1], keep = S.forms[last];
          S.forms[last] = {{att: 2, cor: 1, box: 1, hist: [0, 1], rtSum: 5, rtN: 2, m: {{ivl: 0, due: 0, streak: 1, lapses: 0, last: t, relearn: 0}}}};
          out.oneUnknown = E.recommend().step.id;
          S.forms[last] = {{att: 10, cor: 10, box: 5, hist: Array(10).fill(1), rtSum: 20, rtN: 10}};   // box-mastered, no memory
          out.boxOnly = E.recommend().step.id;
          S.forms[last] = inMem(1);                                                                    // just graduated
          out.justGraduated = E.recommend().step.id;
          S.forms[last] = keep;
          // units 1 and 2 known -> unit 3
          u2.forms.forEach(f => {{ S.forms[f] = inMem(2.5); }});
          out.both = E.recommend().step.id;
          return out; }})()""")
        c.ok(r["known"] == "u2-aprender", f"a unit whose forms are all known should be skipped: {r}")
        c.ok(r["oneUnknown"] == "u1-aprender", f"one form still being learned should keep the unit: {r}")
        c.ok(r["boxOnly"] == "u1-aprender", f"a box-mastered form without memory is not known (N2): {r}")
        c.ok(r["justGraduated"] == "u1-aprender", f"a form that only just graduated (1 day) is not known yet (N1): {r}")
        c.ok(r["both"] == "u3-aprender", f"known units 1 and 2 should both be skipped: {r}")
        page.evaluate(f"{E}.showScreen('hub')"); page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        c.ok(page.evaluate("document.querySelector('#path .node.cur').dataset.step") == "u3-aprender", "the glowing step does not skip known units")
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
        page.evaluate(f"{E}.openMap('shooter')")   # CS: Carga steps are inside the side stations
        done = page.evaluate(f"(() => {{ const E = {E}; let n = 0; for (const u of E.UNITS.filter(u => u.host)) {{ E.openSide(u.id); n += document.querySelectorAll('#path .node.done').length; }} E.closeSide(); return n; }})()")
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
        # CS2: the hub's Atirador counts every star, Carga's included (no Carga place)
        page.evaluate(f"{E}.showScreen('hub')")
        total = sum(r["stars"] for r in before["trail"]["steps"].values())
        c.ok(f"★ {total} /" in page.inner_text("[data-place=atirador]") and page.locator("[data-place=carga]").count() == 0,
             f"the hub's Atirador should count all {total} stars: {page.inner_text('[data-place=atirador]')}")
        c.ok("bloqueado" not in page.inner_text("#lvlgrid"), "level select still marks levels as locked")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
