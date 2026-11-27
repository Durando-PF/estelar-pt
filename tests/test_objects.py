"""Unidade 0 "Carga perdida": bubble questions, free popping, destroy -> write, grading,
keyboard / controller / touch writing, a full step, existing players unaffected."""
import sys

from playwright.sync_api import sync_playwright

from helpers import PAGE, Checker, game_page

E = "window.__estelar"
SPEEDUP = "(() => { const st = window.__estelar.ST; st.adv = 'auto'; st.gs = 3; st.readFull = 0; })()"
ACTIVE = f"{E}.G.phase === 'active' && !{E}.G.writeOpen"
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', id); for (let i = 0; i < 200 && E.G.phase !== 'active'; i++) await s(20); return E.G.q.type; }"""
# shoot an object: tell the game what was in the line of fire when the shot left
SHOOT = """([which, aimAt]) => { const E = window.__estelar, objs = E.G.objs;
  const o = which === 'target' ? objs.find(x => x.isT) : objs.find(x => !x.isT && !x.dead);
  const a = aimAt === 'same' ? o : objs.find(x => x !== o);
  E.G.lastBullet = {aim: a}; E.answer(o, 'shot', o.x); return o.word; }"""
REC = f"(k => {{ const r = {E}.save.forms[k]; return r ? [r.att, r.cor] : [0, 0]; }})"


def main():
    c = Checker("objects")

    # 1. Grading rules (pure).
    with game_page() as (page, errors):
        g = page.evaluate(f"""(() => {{ const G = {E}.gradeWrite; return {{
          exact: G('o carro', 'v:carro'), caps: G('  O Carro! ', 'v:carro'), accent: G('o relogio', 'v:relógio'),
          art: G('o casa', 'v:casa'), noart: G('casa', 'v:casa'), other: G('o livro', 'v:carro'), junk: G('xyz', 'v:carro') }}; }})()""")
        c.ok(g["exact"]["ok"] and g["caps"]["ok"], f"exact / capitalised answer refused: {g}")
        c.ok(g["accent"]["ok"] and g["accent"].get("accent"), f"missing accent should pass with a note: {g['accent']}")
        c.ok(not g["art"]["ok"] and "feminine" in g["art"]["why"], f"wrong article not caught: {g['art']}")
        c.ok(not g["noart"]["ok"] and "article" in g["noart"]["why"], f"missing article not caught: {g['noart']}")
        c.ok(not g["other"]["ok"] and g["other"]["chosen"] == "v:livro", f"other object not identified: {g['other']}")
        c.ok(not g["junk"]["ok"], "nonsense accepted")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. Bubbles: junk pops for free; a bubble that drifted into a shot is aim; destroying the target -> write -> rebuild -> collect.
    with game_page() as (page, errors):
        page.evaluate(SPEEDUP)
        c.ok(page.evaluate(START, "u0-aprender-1") == "obj", "Unidade 0 does not use bubble questions")
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, ans: q.ans, n: q.scene.objs.length, hint: q.hint, full: q.full}}; }})()")
        c.ok(q["n"] == 3 and q["hint"], f"Aprender should show 3 bubbles and the English: {q}")
        log0 = page.evaluate(f"{E}.save.log.length")
        page.evaluate(SHOOT, ["junk", "same"])
        c.ok(page.evaluate(f"{E}.G.phase") == "active" and page.evaluate(f"{E}.save.log.length") == log0 and page.evaluate(f"{E}.sess.score") == 0,
             "shooting another bubble should be free")
        page.evaluate(SHOOT, ["target", "other"])
        c.ok(not page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "aim", "a bubble drifting into a shot should be aim")
        page.evaluate(SHOOT, ["target", "same"])
        c.ok(page.evaluate(f"{E}.G.writeOpen") and page.is_visible("#write"), "destroying the target did not open the write screen")
        c.ok(page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "destroy" and page.evaluate(f"{E}.save.events.destroy") == 1, "destroy not logged")
        c.ok(page.evaluate(REC, q["f"]) == [0, 0], "destroying should not touch the learning record")
        c.ok(q["ans"].split(" ")[1] not in page.inner_text("#qtext"), "the panel shows the answer while writing")
        # keyboard: letters go to the text box, not to the ship / full screen
        x0 = page.evaluate(f"{E}.G.player.x")
        page.focus("#wr-in")
        page.keyboard.type(q["ans"].replace("ó", "o").replace("é", "e").upper() + "dd")
        for _ in range(2):
            page.keyboard.press("Backspace")
        page.wait_for_timeout(200)
        c.ok(page.evaluate(f"{E}.G.player.x") == x0 and not page.evaluate("!!document.fullscreenElement"), "typing moved the ship or toggled full screen")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#wr-res") and "✔" in page.inner_text("#wr-res"), f"typed answer not accepted: {page.inner_text('#wr-res')}")
        c.ok(page.evaluate(REC, q["f"]) == [1, 1], "correct written answer not recorded")
        log = page.evaluate(f"{E}.save.log.slice(-1)[0]")
        c.ok(log["qt"] == "write" and log["mod"] == "typed" and log["r"] == "ok", f"write log wrong: {log}")
        page.keyboard.press("Enter")  # Reconstruir e pegar
        c.ok(not page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"{E}.G.phase") == "retry", "target not rebuilt for collecting")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.answer(t, 'touch'); }})()")
        c.ok(page.evaluate(f"{E}.G.phase") == "resolved" and page.evaluate(REC, q["f"]) == [1, 1], "collecting after writing recorded twice")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. Flying into a wrong bubble is a Portuguese mistake (with the confusion recorded).
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        r = page.evaluate(f"""(() => {{ const E = {E}, q = E.G.q, w = E.G.objs.find(o => !o.isT);
          E.G.trail = [{{x: E.G.player.x, y: E.G.player.y + 0, t: performance.now() - 200}}];
          E.G.player.x = w.x; E.G.player.y = w.y + 120; E.G.trail.unshift({{x: w.x, y: w.y + 300, t: performance.now() - 200}});
          E.answer(w, 'touch'); return {{f: q.f, w: w.fit, phase: E.G.phase, n: q.scene.objs.length}}; }})()""")
        c.ok(r["n"] == 4, f"Praticar should show 4 bubbles, got {r['n']}")
        c.ok(r["phase"] == "retry" and page.evaluate(REC, r["f"]) == [1, 0], f"wrong bubble not a language error: {r}")
        c.ok(page.evaluate(f"{E}.save.conf['{r['f']}>{r['w']}']") == 1, "confusion not recorded")
        c.ok("✘" in page.inner_text("#fb") and "✔" in page.inner_text("#fb"), "miss panel missing")
        page.keyboard.press("e")
        c.ok(page.is_visible("#explain") and ("masculine" in page.inner_text("#exbody") or "feminine" in page.inner_text("#exbody")), "Por quê? has no object explanation")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. Escrever: write first (order hidden), tiles with a controller, wrong article, then collect.
    with game_page() as (page, errors):
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")

        def tap(i):
            page.evaluate(f"window.__pad.b[{i}] = true")
            page.wait_for_timeout(110)
            page.evaluate(f"window.__pad.b[{i}] = false")
            page.wait_for_timeout(110)

        tap(13)  # any controller input: the write screen will use tiles
        page.evaluate(f"{E}.startRun('step', 'u0-escrever')")
        page.wait_for_function(f"{E}.G.writeOpen === true", timeout=8000)
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, ans: q.ans}}; }})()")
        c.ok("✍️" in page.inner_text("#qtext") and q["ans"].split(" ")[1] not in page.inner_text("#qtext"), "Escrever shows the answer before writing")
        c.ok(page.locator("#wr-area .tile").count() == 6 and not page.locator("#wr-in").count(), "controller should get tiles")
        art, noun = q["ans"].split(" ")
        wrong_art = "a" if art == "o" else "o"
        # navigate with the D-pad: tiles are focused in order o, a, nouns...
        page.wait_for_function("document.activeElement && document.activeElement.dataset.tile === 'o'")
        if wrong_art == "a":
            tap(15)
        tap(0)
        tiles = page.evaluate("[...document.querySelectorAll('#wr-area [data-tile]')].map(b => b.dataset.tile)")
        steps = tiles.index(noun) - tiles.index(wrong_art)
        for _ in range(steps):
            tap(15)
        tap(0)
        c.ok(page.inner_text("#wr-shown") == f"{wrong_art} {noun}", f"tiles did not build the answer: {page.inner_text('#wr-shown')}")
        tap(1)  # B = erase last tile
        c.ok(page.inner_text("#wr-shown") == wrong_art, "B did not erase the last tile")
        page.click(f"#wr-area [data-tile='{noun}']")
        page.click("#wr-ok")
        res = page.inner_text("#wr-res")
        c.ok("✘" in res and q["ans"] in res and ("feminine" in res or "masculine" in res), f"wrong article not explained: {res}")
        c.ok(page.evaluate(REC, q["f"]) == [1, 0], "wrong article not recorded as a mistake")
        c.ok(page.evaluate(f"{E}.save.log.slice(-1)[0].mod") == "tiles", "tiles not logged")
        page.wait_for_function("document.activeElement && document.activeElement.id === 'wr-cont'")
        tap(0)
        c.ok(not page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"{E}.G.phase") == "active", "did not return to collecting")
        c.ok(q["ans"] in page.inner_text("#qtext").lower(), "order not shown after writing")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.answer(t, 'touch'); }})()")
        c.ok(page.evaluate(f"{E}.G.phase") == "resolved" and page.evaluate(REC, q["f"]) == [1, 0], "collecting after writing changed the record")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. A whole step: new player starts here, earns stars and XP; dashboard lists objects; light graphics OK.
    with game_page() as (page, errors):
        c.ok(page.evaluate(f"{E}.curStep().id") == "u0-aprender-1", "new players should start at Unidade 0")
        c.ok(page.inner_text("#path").startswith("UNIDADE 0"), "Unidade 0 is not first on the trail")
        c.ok(page.evaluate(f"{E}.stepOpen({E}.STEP['u1-aprender'])"), "Unidade 0 must not lock unit 1")
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.ST.quality = 'low'")
        page.click(".node.cur")
        page.click("#sc-go")
        res = page.evaluate("""async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
          for (let i = 0; i < 4000 && E.G.state === 'play'; i++) {
            if (E.G.q && E.G.phase === 'active' && !E.G.writeOpen) { const t = E.G.objs.find(o => o.isT); E.answer(t, 'touch'); }
            await s(20); } return E.G.state; }""")
        c.ok(res == "summary", f"Unidade 0 step did not finish: {res}")
        st = page.evaluate(f"{E}.save")
        c.ok(st["trail"]["steps"]["u0-aprender-1"]["stars"] == 3 and st["player"]["xp"] == 8 * 10 + 3 * 15, f"stars/XP wrong: {st['trail']['steps']} {st['player']}")
        c.ok(all(e["m"] == "objects" and e["f"].startswith("v:") for e in st["log"]), "log entries not tagged as objects")
        c.ok("Próximo: Aprender" in page.inner_text("#next"), "next step button missing")
        page.evaluate(f"{E}.showScreen('dash')")
        dash = page.inner_text("#dash")
        c.ok("Objetos" in dash and "o carro" in dash, "dashboard has no objects table")
        c.ok(not errors, f"JS errors: {errors}")

    # 6. Phone (landscape): the write screen uses tiles and fits the screen.
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3)
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(f"{E}.startRun('step', 'u0-escrever')")
        page.wait_for_function(f"{E}.G.writeOpen === true", timeout=8000)
        c.ok(page.locator("#wr-area .tile").count() == 6 and not page.locator("#wr-in").count(), "phone should get tiles")
        box = page.evaluate("(() => { const b = document.querySelector('#write .wrbox').getBoundingClientRect(); return [b.top, b.bottom, innerHeight]; })()")
        c.ok(box[0] >= -1 and box[1] <= box[2] + 1, f"write screen does not fit the phone: {box}")
        ans = page.evaluate(f"{E}.G.q.ans").split(" ")
        page.tap(f"#wr-area [data-tile='{ans[0]}']")
        page.tap(f"#wr-area [data-tile='{ans[1]}']")
        page.tap("#wr-ok")
        c.ok("✔" in page.inner_text("#wr-res"), "tapping tiles did not answer")
        page.tap("#wr-cont")
        c.ok(not page.evaluate(f"{E}.G.writeOpen"), "could not continue on the phone")
        c.ok(not errs, f"phone JS errors: {errs}")
        b.close()

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
