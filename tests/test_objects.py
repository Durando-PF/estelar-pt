"""Cargo units (Unidade 0, Carga 2, Carga 3): the bubble stream, free popping, destroy -> write, grading,
keyboard / controller / touch writing, a full step, existing players unaffected."""
import sys

from helpers import PAGE, Checker, context, game_page, game_wait, pad_tap

E = "window.__estelar"
SPEEDUP = "(() => { const st = window.__estelar.ST; st.adv = 'auto'; st.gs = 3; st.readFull = 0; })()"
ACTIVE = f"{E}.G.phase === 'active' && !{E}.G.writeOpen"
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', id); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.q.type; }"""
# shoot an object: tell the game what was in the line of fire when the shot left
SHOOT = """([which, aimAt]) => { const E = window.__estelar, objs = E.G.objs;
  const o = which === 'target' ? objs.find(x => x.isT) : objs.find(x => !x.isT && !x.dead);
  const a = aimAt === 'same' ? o : objs.find(x => x !== o);
  E.G.lastBullet = {aim: a}; E.answer(o, 'shot', o.x); return o.word; }"""
REC = f"(k => {{ const r = {E}.save.forms[k]; return r ? [r.att, r.cor] : [0, 0]; }})"
# K1: turn the open order into a grab / shoot order for the same object (verbs tested)
ORDER = """(act) => { const E = window.__estelar, q = E.G.q, n = E.genObj(q.f, act, null);
  Object.assign(q, {act: n.act, verb: n.verb, verbs: true, parts: n.parts, en: n.en, key: n.key, scene: n.scene, col: null, colAns: null});
  E.G.objs.forEach(o => { if (o.kind === 'bubble') o.isT = o.fit === q.f; });
  q.full = q.parts[0] + q.ans + q.parts[1]; q.full = q.full[0].toUpperCase() + q.full.slice(1); E.renderPanel('ask'); return q.full; }"""


def main():
    c = Checker("objects")
    try:
        return run(c)
    except Exception:
        for f in c.fails:   # failures found before the crash, which would otherwise be hidden
            print("FAIL", f)
        print("objects: FAIL (crashed; traceback follows)")
        raise


def run(c):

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

    # 2. The stream: bubbles keep flowing, junk pops for free, a bubble drifting into a shot is aim,
    #    destroying the target -> write -> a new target enters -> collect -> the next order follows at once.
    with game_page() as (page, errors):
        page.evaluate(SPEEDUP)
        c.ok(page.evaluate(START, "u0-aprender-1") == "obj", "Unidade 0 does not use bubble questions")
        # no hits while the test only watches the stream: a drifting target that meets the ship ends the question
        page.evaluate("() => { window.__answer = answer; answer = () => {}; }")
        game_wait(page, 1.5)   # 1.5 s of game time (was a 1.5 s sleep)
        # keep references to the live bubbles and their positions, so the flow check follows the same bubbles
        snap = page.evaluate(f"(() => {{ const o = {E}.G.objs.filter(o => !o.dead && !o.done); window.__flow = o.map(x => [x, x.y]); return {{n: o.length, t: o.filter(x => x.isT).length}}; }})()")
        c.ok(4 <= snap["n"] <= 8, f"Aprender stream should keep up to 8 bubbles on screen, got {snap['n']}")
        c.ok(snap["t"] >= 1, "no target bubble in the stream")
        game_wait(page, 0.8)
        flow = page.evaluate(f"""(() => {{ const live = {E}.G.objs.filter(o => !o.dead && !o.done);
          const kept = window.__flow.filter(([o]) => live.includes(o));
          return {{moved: kept.filter(([o, y]) => o.y > y).length, gone: window.__flow.length - kept.length,
                   added: live.filter(o => !window.__flow.some(([p]) => p === o)).length}}; }})()""")
        # flowing = bubbles still on screen moved down, or the stream replaced some (old ones left, new ones entered)
        c.ok(flow["moved"] > 0 or (flow["gone"] > 0 and flow["added"] > 0), f"bubbles are not flowing: {flow}")
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, ans: q.ans, hint: q.hint}}; }})()")
        c.ok(not q["hint"], "Aprender should not show the English before the answer (the picture is the help)")
        page.evaluate("() => { answer = window.__answer; window.__update = update; update = () => {}; }")   # the stream stands still for the shots
        # shot and read in one task: between test calls the stream flows on (a real miss could be logged on a busy machine)
        r = page.evaluate(f"""() => {{ const E = {E}, n = E.save.log.length, s = E.sess.score; ({SHOOT})(['junk', 'same']);
          return {{phase: E.G.phase, logged: E.save.log.length - n, score: E.sess.score - s}}; }}""")
        c.ok(r == {"phase": "active", "logged": 0, "score": 0}, f"shooting another bubble should be free: {r}")
        page.evaluate(SHOOT, ["target", "other"])
        c.ok(not page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "aim", "a bubble drifting into a shot should be aim")
        page.evaluate(SHOOT, ["target", "same"])
        c.ok(page.evaluate(f"{E}.G.writeOpen") and page.is_visible("#write"), "destroying the target did not open the write screen")
        c.ok(page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "destroy" and page.evaluate(f"{E}.save.events.destroy") == 1, "destroy not logged")
        c.ok(page.evaluate(REC, q["f"]) == [0, 0], "destroying should not touch the learning record")
        c.ok(q["ans"].split(" ")[1] not in page.inner_text("#qtext"), "the panel shows the answer while writing")
        page.evaluate("() => { update = window.__update; }")   # moving again: the pause below must be the game's own
        ys_frozen = page.evaluate(f"{E}.G.objs.map(o => o.y)")
        x0 = page.evaluate(f"{E}.G.player.x")
        page.focus("#wr-in")
        page.keyboard.type(q["ans"].replace("ó", "o").replace("é", "e").replace("ã", "a").upper() + "dd")
        for _ in range(2):
            page.keyboard.press("Backspace")
        page.wait_for_timeout(200)
        c.ok(page.evaluate(f"{E}.G.player.x") == x0 and not page.evaluate("!!document.fullscreenElement"), "typing moved the ship or toggled full screen")
        c.ok(page.evaluate(f"{E}.G.objs.map(o => o.y)") == ys_frozen, "the stream should pause while writing")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#wr-res") and "✔" in page.inner_text("#wr-res"), f"typed answer not accepted: {page.inner_text('#wr-res')}")
        c.ok(page.evaluate(REC, q["f"]) == [1, 1], "correct written answer not recorded")
        log = page.evaluate(f"{E}.save.log.slice(-1)[0]")
        c.ok(log["qt"] == "write" and log["mod"] == "typed" and log["r"] == "ok", f"write log wrong: {log}")
        c.ok(page.evaluate(f"{E}.save.forms['{q['f']}'].m.streak") == 1, "the written answer did not reach memory")
        # a held Enter (key repeat) must not skip the result; Enter must work wherever the focus is (it used to need
        # focus on the button, which arrived 20 ms late: a quick second Enter was lost, 3 runs in 9)
        page.evaluate("window.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', repeat: true}))")
        c.ok(page.evaluate(f"{E}.G.writeOpen"), "a held Enter should not skip the result")
        page.evaluate("document.activeElement && document.activeElement.blur()")
        # Reconstruir e pegar; pressed and read in one task: the new bubble drifts on screen while a busy machine looks
        rebuilt = page.evaluate(f"""(() => {{ window.dispatchEvent(new KeyboardEvent('keydown', {{key: 'Enter'}}));
          return {E}.G.objs.some(o => o.isT && !o.dead && o.y < 0); }})()""")
        c.ok(not page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"{E}.G.phase") == "retry", "not back to collecting")
        c.ok(rebuilt, "no rebuilt target entering the stream")
        ids = page.evaluate(f"{E}.G.objs.length")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT && !o.dead); E.answer(t, 'touch'); }})()")
        c.ok(page.evaluate(f"{E}.G.phase") == "resolved" and page.evaluate(REC, q["f"]) == [1, 1], "collecting after writing recorded twice")
        page.wait_for_function(f"{E}.sess.qi === 2", timeout=20000)
        c.ok(page.evaluate(f"{E}.G.objs.length") >= ids - 3, "the stream was rebuilt instead of continuing")
        c.ok(page.evaluate(f"{E}.G.objs.filter(o => o.isT).every(o => o.fit === {E}.G.q.f)"), "targets not updated for the new order")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. Flying at a wrong bubble is a Portuguese mistake; a bubble that drifts into a still ship just bounces.
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        page.evaluate(ORDER, "grab")
        game_wait(page, 2.5)
        c.ok(page.evaluate(f"{E}.G.objs.filter(o => !o.dead && !o.done).length") >= 8, "Praticar stream should be busy (up to 12)")
        n_log = page.evaluate(f"{E}.save.log.length")
        r = page.evaluate(f"""(() => {{ const E = {E}, w = E.G.objs.find(o => !o.isT && !o.dead && o.y > 100);
          E.G.trail = []; E.G.player.x = w.x; E.G.player.y = w.y + 10; E.answer(w, 'touch');
          return {{ghost: !!w.ghost, phase: E.G.phase}}; }})()""")
        c.ok(r["ghost"] and r["phase"] == "active" and page.evaluate(f"{E}.save.log.length") == n_log, f"a bump should bounce silently: {r}")
        r = page.evaluate(f"""(() => {{ const E = {E}, q = E.G.q, w = E.G.objs.find(o => !o.isT && !o.dead && !o.ghost && o.y > 100);
          const t = performance.now(); E.G.player.x = w.x; E.G.player.y = w.y + 120;
          E.G.trail = [{{x: w.x, y: w.y + 320, t: t - 200}}, {{x: w.x, y: w.y + 120, t}}];
          E.answer(w, 'touch'); return {{f: q.f, w: w.fit, phase: E.G.phase}}; }})()""")
        c.ok(r["phase"] == "retry" and page.evaluate(REC, r["f"]) == [1, 0], f"flying at a wrong bubble is not a language error: {r}")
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
            pad_tap(page, i)

        tap(13)  # any controller input: the write screen will use tiles
        page.evaluate(f"{E}.startRun('step', 'u0-escrever')")
        page.wait_for_function(f"{E}.G.writeOpen === true", timeout=20000)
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
        page.wait_for_function(f"{E}.G.objs.some(o => o.isT && !o.dead && o.y > 0)", timeout=20000)
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT && !o.dead && o.y > 0); E.answer(t, 'touch'); }})()")
        c.ok(page.evaluate(f"{E}.G.phase") == "resolved" and page.evaluate(REC, q["f"]) == [1, 0], "collecting after writing changed the record")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. A whole step: new player starts here, earns stars and XP; dashboard lists objects; light graphics OK.
    with game_page() as (page, errors):
        c.ok(page.evaluate(f"{E}.nextStep('objects').id") == "u0-aprender-1", "Carga's first step should be Carga 1's")
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")   # CS2: Carga 1 is a side station beside Unidade 1 on the Atirador trail
        page.click("#path [data-side=u0]")
        c.ok("CARGA 1" in page.inner_text("#utitle") and page.is_visible("#uback"),
             "Carga 1's station should open its steps")
        c.ok(page.locator("#path .node").count() == page.evaluate(f"{E}.STEP['u0-aprender-1'].unit.steps.length") and page.locator("#path .node.lock").count() == 0,
             "every Unidade 0 step should be open (nothing is locked)")
        page.evaluate(SPEEDUP)
        page.evaluate(f"{E}.ST.quality = 'low'")
        page.click(".node.cur")
        page.click("#sc-go")
        res = page.evaluate("""async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
          E.simSpeed = 8;  // test-only: game time passes 8x faster
          for (let i = 0; i < 4000 && E.G.state === 'play'; i++) {
            if (E.G.q && E.G.phase === 'active' && !E.G.writeOpen) { const t = E.G.objs.find(o => o.isT && !o.dead && o.y > -20); if (t) E.answer(t, 'touch'); }
            await s(20); } E.simSpeed = 1; return E.G.state; }""")
        c.ok(res == "summary", f"Unidade 0 step did not finish: {res}")
        st = page.evaluate(f"{E}.save")
        c.ok(st["trail"]["steps"]["u0-aprender-1"]["stars"] == 3 and st["player"]["xp"] == 8 * 10 + 3 * 15, f"stars/XP wrong: {st['trail']['steps']} {st['player']}")
        c.ok(all(e["m"] == "objects" and e["f"].startswith("v:") for e in st["log"]), "log entries not tagged as objects")
        c.ok("Próximo: Aprender" in page.text_content("#next"), "next step button missing")
        page.evaluate(f"{E}.showScreen('dash')")
        dash = page.inner_text("#dash")
        c.ok("Palavras das cargas" in dash and "o carro" in dash, "dashboard has no cargo words table")
        c.ok(not errors, f"JS errors: {errors}")

    # 6. Phone (landscape): the write screen uses tiles and fits the screen.
    with context(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3) as ctx:
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(f"{E}.startRun('step', 'u0-escrever')")
        page.wait_for_function(f"{E}.G.writeOpen === true", timeout=20000)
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

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
