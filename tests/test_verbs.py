"""K1 (2026-12-01): Carga orders mean something: grab orders (Pegue / Busque / Recupere / Colete) = fly into the bubble,
shoot orders (Destrua / Atire n- / Exploda) = ATIRAR at it.
1. Content: every order row is grab or shoot, both courses have both; Aprender and Escrever use grab orders only,
   Praticar / Revisão mix both; 'Atire n' + o / a contracts (na mochila).
2. Shoot order: shooting the target is right (noun and verb item cmd:shoot both right).
3. Shoot order, flying into the target = verb mistake: it bounces, the noun's record is untouched, cmd:shoot gets the
   miss, logged 'verb', the panel and Por quê? name the verb; shooting it then resolves (a miss for the run).
   A target drifting into a still ship just bounces; shooting a wrong bubble is a noun mistake (confusion counted).
4. Grab order with verbs: shooting the target = verb mistake (cmd:grab), the name is still written and recorded right
   for the noun, the run counts a miss; flying in records cmd:grab right. Aprender: no verb items at all.
5. The first shoot order shows a one-time line; English course: Shoot the backpack!, Portuguese help.
K2 colours: 6. orders agree (o carro vermelho, a casa vermelha, a casa azul, Atire na mochila amarela; en: the red
   car); Praticar fills every bubble with a colour and names one in about a third of orders, with the same object in
   another colour on screen; Aprender: no colours. 7. The wrong colour of the right object = colour mistake on
   cor:<colour> (noun and verb untouched), Por quê? explains the agreement; the right colour records noun, verb and
   colour right; a shoot order's wrong-colour shot too; en."""
import sys

from helpers import PAGE, Checker, game_page

E = "window.__estelar"
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.ST.adv = 'auto'; E.ST.readFull = 0;
  E.startRun('step', id); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.q.type; }"""
# turn the open order into a grab / shoot order for the same object (as genObj would make it)
ORDER = """(act) => { const E = window.__estelar, q = E.G.q, n = E.genObj(q.f, act, null);
  Object.assign(q, {act: n.act, verb: n.verb, verbs: E.sess.cfg.verbs, parts: n.parts, en: n.en, key: n.key, scene: n.scene, col: null, colAns: null});
  E.G.objs.forEach(o => { if (o.kind === 'bubble') o.isT = o.fit === q.f; });
  q.full = q.parts[0] + q.ans + q.parts[1]; q.full = q.full[0].toUpperCase() + q.full.slice(1); E.renderPanel('ask'); return q.full; }"""
TARGET = f"""(() => {{ const E = {E}; let t = E.G.objs.find(o => o.isT && !o.dead && !o.done);
  if (!t) {{ t = E.G.objs.find(o => !o.dead); t.fit = E.G.q.f; t.isT = true; }} t.y = 300; t.ghost = false; return E.G.objs.indexOf(t); }})()"""
REC = f"(k => {{ const r = {E}.save.forms[k]; return r ? [r.att, r.cor] : [0, 0]; }})"
# K2: make the open order a colour order; the first bubble = the target (that colour), the second = the same object in
# another colour; other bubbles of that object are removed. Returns [full, target index, decoy index, help line].
COLQ = """([act, col, other]) => { const E = window.__estelar, q = E.G.q, n = E.genObj(q.f, act, col), C = E.OBJC.COLORS;
  Object.assign(q, {act: n.act, verb: n.verb, verbs: true, parts: n.parts, en: n.en, key: n.key, scene: n.scene, col: n.col, colAns: n.colAns});
  q.full = q.parts[0] + q.ans + q.parts[1]; q.full = q.full[0].toUpperCase() + q.full.slice(1);
  const away = Object.keys(E.OBJ).find(k => k !== q.f);  // other bubbles of this object become another object
  E.G.objs.forEach(o => { if (o.kind === 'bubble' && o.fit === q.f) { o.fit = away; o.icon = E.OBJ[away].icon; } });
  const bs = E.G.objs.filter(o => o.kind === 'bubble' && !o.dead && !o.done).slice(0, 2);
  bs.forEach((o, k) => { const c = k ? other : col; Object.assign(o, {fit: q.f, icon: E.OBJ[q.f].icon, cname: c, color: C[c].hex, ghost: false, dim: false,
    touch: true, y: 300, x: k ? 900 : 300, x0: k ? 900 : 300, desc: E.genObj(q.f, act, c).colAns}); });
  E.G.objs.forEach(o => { if (o.kind === 'bubble') o.isT = o.fit === q.f && o.cname === col; });
  window.__colq = {T: bs[0], D: bs[1]};  // by reference: the stream drops dead bubbles, so indices shift
  E.renderPanel('ask'); return [q.full, 'T', 'D', q.en]; }"""
FLY_INTO = """(i) => { const E = window.__estelar, t = typeof i === 'number' ? E.G.objs[i] : window.__colq[i], now = performance.now();
  E.G.player.x = t.x; E.G.player.y = t.y + 120; E.G.trail = [{x: t.x, y: t.y + 320, t: now - 200}, {x: t.x, y: t.y + 120, t: now}];
  E.answer(t, 'touch'); return E.G.phase; }"""
SHOOT_T = """(i) => { const E = window.__estelar, t = typeof i === 'number' ? E.G.objs[i] : window.__colq[i]; E.G.lastBullet = {aim: t}; E.answer(t, 'shot', t.x); return E.G.phase; }"""


def main():
    c = Checker("verbs")
    try:
        return run(c)
    except Exception:
        import traceback
        print("verbs: FAIL (crashed; traceback follows)")
        traceback.print_exc()
        return 1


def run(c):
    # 1. content and which steps test verbs
    with game_page() as (page, errors):
        rows = page.evaluate(f"{E}.OBJC.ORDERS.map(r => [r.act, r.v, r.t])")
        c.ok(all(a in ("grab", "shoot") and v and "{X}" in t for a, v, t in rows), f"order rows need act / v / {{X}}: {rows}")
        c.ok(sum(a == "grab" for a, _, _ in rows) >= 3 and sum(a == "shoot" for a, _, _ in rows) >= 3, f"both verbs needed: {rows}")
        page.evaluate(START, "u0-aprender-1")
        acts = page.evaluate(f"(() => {{ const E = {E}; return [E.sess.cfg.verbs, [...new Set(Array.from({{length: 200}}, () => E.genObj('v:casa').act))]]; }})()")
        c.ok(acts == [False, ["grab"]], f"Aprender should only give grab orders: {acts}")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-escrever")
        c.ok(page.evaluate(f"{E}.sess.cfg.verbs") is False, "Escrever (write, then grab) should not test verbs")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-praticar")
        mix = page.evaluate(f"(() => {{ const E = {E}; let s = 0; for (let i = 0; i < 400; i++) s += E.genObj('v:casa').act === 'shoot'; return [E.sess.cfg.verbs, s]; }})()")
        c.ok(mix[0] is True and 140 < mix[1] < 260, f"Praticar should mix grab and shoot about half and half: {mix}")
        fulls = page.evaluate(f"(() => {{ const E = {E}, out = new Set(); for (let i = 0; i < 300; i++) {{ const q = E.makeQuestion('v:mochila', ['v:mochila'], null); out.add(q.full); }} return [...out]; }})()")
        c.ok("Atire na mochila!" in fulls and "Destrua a mochila!" in fulls and "Pegue a mochila!" in fulls, f"orders for a mochila: {fulls}")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(f"(() => {{ const E = {E}; E.save.forms['v:casa'] = {{att: 1, cor: 1, box: 1, hist: [1], rtSum: 1, rtN: 1, m: {{ivl: 1, due: 0, streak: 1, lapses: 0, last: 0}}}}; E.startRun('review', 'objects'); }})()")
        c.ok(page.evaluate(f"{E}.sess.cfg.verbs") is True, "Carga Revisão should test verbs")
        c.ok(not errors, f"JS errors: {errors}")

    # 2-3. shoot orders
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        full = page.evaluate(ORDER, "shoot")
        f = page.evaluate(f"{E}.G.q.f")
        i = page.evaluate(TARGET)
        c.ok(page.evaluate(SHOOT_T, i) == "resolved", f"shooting the target on a shoot order should be right ({full})")
        c.ok(page.evaluate(REC, f) == [1, 1] and page.evaluate(REC, "cmd:shoot") == [1, 1], f"noun / verb not recorded right: {page.evaluate(REC, f)} {page.evaluate(REC, 'cmd:shoot')}")
        c.ok(page.evaluate(f"{E}.save.forms['cmd:shoot'].m.streak") == 1, "the verb should reach memory")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        page.evaluate(ORDER, "shoot")
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, verb: q.verb, ans: q.ans}}; }})()")
        i = page.evaluate(TARGET)
        # a target that drifts into a still ship: bounce, nothing counted
        n_log = page.evaluate(f"{E}.save.log.length")
        r = page.evaluate(f"""(i) => {{ const E = {E}, t = E.G.objs[i]; E.G.trail = []; E.G.player.x = t.x; E.G.player.y = t.y + 10;
          E.answer(t, 'touch'); const out = [E.G.phase, !!t.ghost]; t.ghost = false; return out; }}""", i)
        c.ok(r == ["active", True] and page.evaluate(f"{E}.save.log.length") == n_log, f"a drifting target should bounce silently: {r}")
        # flying at it on purpose: the wrong verb
        c.ok(page.evaluate(FLY_INTO, i) == "retry", "flying into the target on a shoot order should be a verb mistake")
        c.ok(page.evaluate(REC, q["f"]) == [0, 0], f"a verb mistake must not touch the noun: {page.evaluate(REC, q['f'])}")
        c.ok(page.evaluate(REC, "cmd:shoot") == [1, 0], f"the verb miss should be on cmd:shoot: {page.evaluate(REC, 'cmd:shoot')}")
        c.ok(page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "verb" and page.evaluate(f"{E}.save.events.verb") == 1, "verb miss not logged")
        c.ok(page.evaluate(f"!{E}.G.objs[{i}].done && !{E}.G.objs[{i}].dead"), "the target should bounce off, not be collected")
        fb = page.inner_text("#fb")
        c.ok("✘" in fb and q["verb"] in fb and "shoot" in fb, f"the miss line should name the verb: {fb}")
        page.keyboard.press("e")
        ex = page.inner_text("#exbody")
        c.ok("Right object, wrong action" in ex and q["verb"] in ex, f"Por quê? should explain the verb: {ex[:300]}")
        page.evaluate(f"{E}.G.explainOpen && document.querySelector('#exclose') && document.querySelector('#exclose').click()")
        # flying in again during the retry: just a bounce; shooting it resolves
        c.ok(page.evaluate(FLY_INTO, i) == "retry" and page.evaluate(REC, "cmd:shoot") == [1, 0], "a second fly-in should only bounce")
        page.evaluate(f"{E}.G.objs[{i}].ghost = false")
        c.ok(page.evaluate(SHOOT_T, i) == "resolved", "shooting the target after the verb miss should resolve")
        c.ok(page.evaluate(f"[{E}.sess.correct, {E}.sess.answered]") == [0, 1], "a verb miss is a miss for the run")
        c.ok(page.evaluate(REC, q["f"]) == [0, 0] and page.evaluate(REC, "cmd:shoot") == [1, 0], "the retry must not record again")
        c.ok(not page.evaluate(f"{E}.sess.missed['{q['f']}']"), "the word itself was right: not in the run's missed words")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        page.evaluate(ORDER, "shoot")
        f = page.evaluate(f"{E}.G.q.f")
        w = page.evaluate(f"""(() => {{ const E = {E}, w = E.G.objs.find(o => !o.isT && !o.dead && o.fit !== E.G.q.f); w.y = 300;
          E.G.objs.filter(o => o.isT).forEach(t => {{ t.x = w.x > 640 ? 120 : 1160; t.y = 100; }}); return [E.G.objs.indexOf(w), w.fit]; }})()""")
        c.ok(page.evaluate(SHOOT_T, w[0]) == "retry", "shooting a wrong bubble on a shoot order should be a noun mistake")
        c.ok(page.evaluate(REC, f) == [1, 0] and page.evaluate(f"{E}.save.conf['{f}>{w[1]}']") == 1, "noun miss / confusion not recorded")
        c.ok(page.evaluate(REC, "cmd:shoot") == [0, 0], "a noun mistake must not touch the verb")
        # during the retry, other bubbles can be cleared freely
        n_log = page.evaluate(f"{E}.save.log.length")
        o = page.evaluate(f"(() => {{ const E = {E}, o = E.G.objs.find(o => !o.isT && !o.dead); o.y = 300; return E.G.objs.indexOf(o); }})()")
        c.ok(page.evaluate(SHOOT_T, o) == "retry" and page.evaluate(f"{E}.save.log.length") == n_log, "clearing bubbles in the retry should be free")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. grab orders with verbs; Aprender without
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        page.evaluate(ORDER, "grab")
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, verb: q.verb, ans: q.ans}}; }})()")
        i = page.evaluate(TARGET)
        page.evaluate(SHOOT_T, i)
        c.ok(page.evaluate(f"{E}.G.writeOpen"), "shooting the target on a grab order should still open the write screen")
        c.ok(page.evaluate(REC, "cmd:grab") == [1, 0] and page.evaluate(REC, q["f"]) == [0, 0], "the shot should be a verb miss on cmd:grab")
        sub = page.inner_text("#wr-sub")
        c.ok(q["verb"] in sub and "fly into it" in sub, f"the write screen should say what the verb meant: {sub}")
        page.evaluate(f"(a => {{ document.querySelector('#wr-in') ? document.querySelector('#wr-in').value = a : {E}.G.write.typed = a.split(' '); }})", q["ans"])
        page.evaluate(f"{E}.writeSubmit()")
        c.ok(page.evaluate(REC, q["f"]) == [1, 1], "the written name is still right for the noun")
        c.ok(page.evaluate(f"[{E}.sess.correct, {E}.sess.answered]") == [0, 1], "after the wrong verb the order is a miss for the run")
        page.evaluate(f"{E}.closeWrite()")
        page.keyboard.press("e")
        c.ok("Right object, wrong action" in page.inner_text("#exbody"), "Por quê? should explain the grab verb")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        page.evaluate(ORDER, "grab")
        i = page.evaluate(TARGET)
        c.ok(page.evaluate(FLY_INTO, i) == "resolved" and page.evaluate(REC, "cmd:grab") == [1, 1], "flying in on a grab order: verb right")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-aprender-1")
        i = page.evaluate(TARGET)
        page.evaluate(SHOOT_T, i)
        c.ok(page.evaluate(f"{E}.G.writeOpen") and page.evaluate(f"Object.keys({E}.save.forms).filter(k => k.startsWith('cmd:')).length") == 1,
             "Aprender should add no verb records")
        c.ok(not page.evaluate(f"{E}.G.q.verbMiss"), "Aprender: shooting the target is not a verb mistake")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. first shoot order line; English course
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        r = page.evaluate(f"""(() => {{ const E = {E}; for (let i = 0; i < 40; i++) {{ if (E.G.q.act === 'shoot') break; E.quitRun(); E.startRun('step', 'u0-praticar'); }}
          return [E.G.q.act, !!E.G.q.cue, document.getElementById('qhint').textContent, E.save.meta.shootTold]; }})()""")
        c.ok(r[0] == "shoot" and r[1] and "ATIRAR" in r[2] and r[3] == 1, f"the first shoot order should explain itself once: {r}")
        r = page.evaluate(f"""(() => {{ const E = {E}; for (let i = 0; i < 40; i++) {{ E.quitRun(); E.startRun('step', 'u0-praticar'); if (E.G.q.act === 'shoot') break; }}
          return [E.G.q.act, !!E.G.q.cue]; }})()""")
        c.ok(r == ["shoot", False], f"the shoot line should show only once: {r}")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        step = page.evaluate(f"{E}.STEPS.find(s => s.unit.game === 'objects' && s.type === 'praticar').id")
        page.evaluate(START, step)
        full = page.evaluate(ORDER, "shoot")
        c.ok(full.startswith(("Destroy the", "Shoot the", "Blast the")), f"English shoot order: {full}")
        i = page.evaluate(TARGET)
        page.evaluate(FLY_INTO, i)
        page.keyboard.press("e")
        ex = page.inner_text("#exbody")
        c.ok("Objeto certo, ação errada" in ex and "O que fazer" in ex, f"English course: Portuguese verb help: {ex[:300]}")
        fulls = page.evaluate(f"(() => {{ const E = {E}, out = new Set(); for (let i = 0; i < 200; i++) out.add(E.genObj('v:backpack', 'shoot').en); return [...out]; }})()")
        c.ok("Atire na mochila!" in fulls, f"English course Portuguese help for Shoot: {fulls}")
        c.ok(not errors, f"JS errors: {errors}")

    # 6. K2 colour orders: agreement, which steps, coloured bubbles, a decoy on screen
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        r = page.evaluate(f"""(() => {{ const E = {E}, g = (f, a, c) => {{ const q = E.genObj(f, a, c); return (q.parts[0] + q.ans + q.parts[1]); }};
          return [g('v:carro', 'grab', 'vermelho'), g('v:casa', 'grab', 'vermelho'), g('v:casa', 'grab', 'azul'), g('v:mochila', 'shoot', 'amarelo'),
                  E.genObj('v:carro', 'grab', 'roxo').en, E.genObj('v:carro', 'grab', 'roxo').colAns]; }})()""")
        c.ok(r[:4] == ["Pegue o carro vermelho!", "Pegue a casa vermelha!", "Pegue a casa azul!", "Atire na mochila amarela!"], f"colour orders should agree: {r}")
        c.ok(r[4] == "Grab the purple car!" and r[5] == "o carro roxo", f"colour order English / phrase: {r[4:]}")
        n = page.evaluate(f"(() => {{ const E = {E}; let s = 0; for (let i = 0; i < 600; i++) s += !!E.genObj('v:casa').col; return s; }})()")
        c.ok(120 < n < 290, f"about one Praticar order in three should name a colour: {n}/600")
        c.ok(page.evaluate(f"{E}.G.objs.filter(o => o.kind === 'bubble' && !o.dead).every(o => o.cname && o.color === {E}.OBJC.COLORS[o.cname].hex)"),
             "Praticar bubbles should all have a colour")
        r = page.evaluate(f"""(() => {{ const E = {E}; for (let i = 0; i < 80 && !E.G.q.col; i++) {{ E.quitRun(); E.startRun('step', 'u0-praticar'); }}
          const q = E.G.q, same = E.G.objs.filter(o => o.fit === q.f && !o.dead);
          return [q.col, same.filter(o => o.isT && o.cname === q.col).length, same.filter(o => !o.isT && o.cname !== q.col).length,
                  same.every(o => o.isT === (o.cname === q.col))]; }})()""")
        c.ok(r[0] and r[1] >= 1 and r[2] >= 1 and r[3], f"a colour order needs its target and the same object in another colour: {r}")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-aprender-1")
        r = page.evaluate(f"(() => {{ const E = {E}; let s = 0; for (let i = 0; i < 200; i++) s += !!E.genObj('v:casa').col; return [s, E.G.objs.some(o => o.cname)]; }})()")
        c.ok(r == [0, False], f"Aprender: no colours: {r}")
        c.ok(not errors, f"JS errors: {errors}")

    # 7. colour mistakes
    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        full, i, j, _ = page.evaluate(COLQ, ["grab", "vermelho", "azul"])
        f = page.evaluate(f"{E}.G.q.f")
        c.ok(page.evaluate(FLY_INTO, j) == "retry", f"flying into the wrong colour should be a mistake ({full})")
        c.ok(page.evaluate(REC, f) == [0, 0] and page.evaluate(REC, "cmd:grab") == [0, 0], "a colour mistake must not touch the noun or the verb")
        c.ok(page.evaluate(REC, "cor:vermelho") == [1, 0] and page.evaluate(f"{E}.save.log.slice(-1)[0].r") == "color", "the colour miss should be on cor:vermelho")
        fb = page.inner_text("#fb")
        phrase = page.evaluate(f"{E}.G.q.colAns")
        c.ok("azul" in fb and phrase in fb, f"the miss line should show both colours: {fb}")
        page.keyboard.press("e")
        ex = page.inner_text("#exbody")
        c.ok("Right object, wrong colour" in ex and "agree" in ex, f"Por quê? should explain the colour: {ex[:400]}")
        page.evaluate("document.querySelector('#exclose') && document.querySelector('#exclose').click()")
        c.ok(page.evaluate(FLY_INTO, i) == "resolved" and page.evaluate(REC, "cor:vermelho") == [1, 0], "the retry must not record again")
        c.ok(not page.evaluate(f"{E}.sess.missed['{f}']"), "a colour miss is not a missed word")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.evaluate(START, "u0-praticar")
        _, i, j, _ = page.evaluate(COLQ, ["grab", "roxo", "amarelo"])
        f = page.evaluate(f"{E}.G.q.f")
        c.ok(page.evaluate(FLY_INTO, i) == "resolved", "the right colour should be right")
        c.ok(page.evaluate(REC, f) == [1, 1] and page.evaluate(REC, "cmd:grab") == [1, 1] and page.evaluate(REC, "cor:roxo") == [1, 1],
             "noun, verb and colour should all be right")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-praticar")
        _, i, j, _ = page.evaluate(COLQ, ["shoot", "amarelo", "vermelho"])
        f = page.evaluate(f"{E}.G.q.f")
        page.evaluate(f"{E}.G.objs.forEach(o => {{ if (o.isT) o.x = 1160; }})")
        c.ok(page.evaluate(SHOOT_T, j) == "retry" and page.evaluate(REC, "cor:amarelo") == [1, 0] and page.evaluate(REC, f) == [0, 0],
             "shooting the wrong colour on a shoot order: colour mistake")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        step = page.evaluate(f"{E}.STEPS.find(s => s.unit.game === 'objects' && s.type === 'praticar').id")
        page.evaluate(START, step)
        full, i, j, pt = page.evaluate(COLQ, ["grab", "red", "blue"])
        c.ok(full.startswith("Grab the red ") and pt.startswith("Pegue ") and ("vermelho" in pt or "vermelha" in pt), f"English colour order: {full} / {pt}")
        page.evaluate(FLY_INTO, j)
        page.keyboard.press("e")
        ex = page.inner_text("#exbody")
        c.ok("cor errada" in ex and "antes" in ex, f"English course: Portuguese colour help: {ex[:400]}")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
