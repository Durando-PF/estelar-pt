"""Spaced repetition (js/memory.js) and how the game uses it: intervals grow on time, early repeats
don't count, misses shorten the interval, due items are preferred, not-due items are rare,
only Portuguese answers move the schedule, hinted right answers don't, "known" needs one real review,
the Dominado toast follows memory, Revisão de hoje, dashboard."""
import json
import sys

from helpers import Checker, game_page

E = "window.__estelar"

PURE = """() => { const M = window.EstelarMemory, D = M.DAY, out = {}; let m = null, t = 1e12;
  m = M.review(m, true, t); out.after1 = m.ivl;
  m = M.review(m, true, t); out.grad = [m.ivl, (m.due - t) / D];
  m = M.review(m, true, t + 3 * 3600e3); out.early = [m.ivl, (m.due - t) / D];
  t += D; m = M.review(m, true, t); out.r1 = m.ivl;
  t += m.ivl * D; m = M.review(m, true, t); out.r2 = m.ivl;
  t += m.ivl * D; m = M.review(m, true, t); out.r3 = m.ivl;
  t += m.ivl * D; m = M.review(m, false, t); out.lapse = [m.ivl, m.lapses, m.relearn];
  m = M.review(m, true, t); m = M.review(m, true, t); out.regrad = m.ivl;
  out.states = [M.state(null, 0), M.state({ivl: 0}, 3), M.state({ivl: 5}, 9), M.state({ivl: 30}, 20)];
  out.factor = [M.factor({ivl: 0}, t), M.factor({ivl: 3, due: t + D}, t), M.factor({ivl: 3, due: t - 3 * D}, t)];
  // N1: hinted right answers don't count; "known" needs one real review a day or more later
  let h = null, th = 1e12; for (let i = 0; i < 6; i++) h = M.review(h, true, th + i * 5000, true);
  out.hinted = [h.ivl, h.streak, h.last === th + 25000];
  h = M.review(h, false, th + 9e4, true); out.hintedMiss = [h.ivl, h.streak];
  let k = null, tk = 1e12; k = M.review(k, true, tk); k = M.review(k, true, tk + 5000);
  out.known = [M.known(k)];                                   // graduated (1 day): not known yet
  tk = k.due; k = M.review(k, true, tk); out.known.push(M.known(k), k.ivl); // first on-time review: 2.5 days -> known
  out.known.push(M.known(null), M.known({ivl: 0}));
  out.seed = [M.seed({att: 0}, t), M.seed({att: 9, box: 5, hist: [1,1,1,1,1,1,1,1,1]}, t).ivl,
              M.seed({att: 6, box: 3, hist: [1,0,1,1,1,1]}, t).ivl, M.seed({att: 3, box: 1, hist: [0,1,0]}, t).ivl];
  return out; }"""


def main():
    c = Checker("memory")
    with game_page() as (page, errors):
        r = page.evaluate(PURE)
        c.ok(r["after1"] == 0 and r["grad"] == [1, 1], f"should graduate to 1 day after 2 right in a row: {r['after1']} {r['grad']}")
        c.ok(r["early"] == [1, 1], f"a repeat before it is due should not grow the interval: {r['early']}")
        c.ok(r["r1"] == 2.5 and r["r2"] == 6.3 and r["r3"] == 15.8, f"intervals should grow about 2.5x: {r['r1']} {r['r2']} {r['r3']}")
        c.ok(r["lapse"][0] == 0 and r["lapse"][1] == 1 and 4 < r["lapse"][2] < 5, f"a miss should send it back to learning with a shorter interval: {r['lapse']}")
        c.ok(r["regrad"] == r["lapse"][2], f"relearned item should come back at the shortened interval, not 1 day: {r['regrad']}")
        c.ok(r["states"] == ["new", "learning", "memory", "long"], f"states wrong: {r['states']}")
        f = r["factor"]
        c.ok(f[0] == 1 and f[1] < 0.2 and f[2] > 2, f"due items preferred, not-due rare: {f}")
        c.ok(r["hinted"] == [0, 0, True], f"hinted right answers should not build a streak or graduate: {r['hinted']}")
        c.ok(r["hintedMiss"] == [0, 0], f"a hinted miss still counts as a miss: {r['hintedMiss']}")
        c.ok(r["known"] == [False, True, 2.5, False, False], f"known = survived one real review (interval > 1 day): {r['known']}")
        c.ok(r["seed"] == [None, 4, 1, 0], f"seeding from old progress wrong: {r['seed']}")

        # in the game: a right answer updates memory; aim / bumps don't; due items come up far more than safe ones
        g = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, D = E.MEM.DAY, now = Date.now();
          E.startRun('level', 1);
          const fs = f => S.forms[f] || (S.forms[f] = {{att: 0, cor: 0, box: 0, hist: [], rtSum: 0, rtN: 0}});
          // essa: safely in memory (due in 10 days); nessa: overdue; dessa: learning
          Object.assign(fs('essa'), {{att: 10, cor: 10, box: 5, hist: [1,1,1,1,1,1,1,1,1,1], m: {{ivl: 10, due: now + 10 * D, streak: 5, lapses: 0, last: now, relearn: 0}}}});
          Object.assign(fs('nessa'), {{att: 10, cor: 10, box: 5, hist: [1,1,1,1,1,1,1,1,1,1], m: {{ivl: 4, due: now - 2 * D, streak: 5, lapses: 0, last: now - 6 * D, relearn: 0}}}});
          Object.assign(fs('dessa'), {{att: 3, cor: 2, box: 2, hist: [1,0,1], m: {{ivl: 0, due: 0, streak: 1, lapses: 0, last: now, relearn: 0}}}});
          const n = {{essa: 0, nessa: 0, dessa: 0}};
          E.sess.lastF = null; E.sess.retest = [];
          for (let i = 0; i < 3000; i++) {{ E.sess.cnt = {{}}; n[E.pickForm(['essa', 'nessa', 'dessa']).f]++; }}  // weights alone (no round caps)
          return n; }})()""")
        c.ok(g["nessa"] > g["essa"] * 6, f"an overdue form should come up far more than a safe one: {g}")
        c.ok(g["essa"] > 0, "safe forms should still appear now and then")
        page.evaluate(f"{E}.quitRun()")
        # a real answer in play moves memory; a hinted one (tier 0: the hint shows the answer's parts) does not (N1)
        page.evaluate(f"{E}.save.settings.mix = 0")
        page.evaluate(f"{E}.startRun('level', 2)")
        page.wait_for_function(f"{E}.G.phase === 'active'")
        q0 = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, hinted: !!q.hinted, hint: q.hint}}; }})()")
        c.ok(q0["hinted"] and q0["hint"], f"a new form's first question shows its parts and should count as hinted: {q0}")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.answer(t, 'shot', t.x); }})()")
        m = page.evaluate(f"{E}.save.forms['{q0['f']}']")
        c.ok(m["m"]["streak"] == 0 and m["m"]["last"] > 0 and m["att"] == 1 and m["box"] == 1,
             f"a hinted right answer should update stats and box but not the memory streak: {m}")
        page.evaluate(f"{E}.quitRun()")
        # same form, box 2 (hint '? + base', tier 1): no longer hinted, so the right answer counts
        page.evaluate(f"(() => {{ const S = {E}.save; Object.keys({E}.FORMS).forEach(f => {{ (S.forms[f] = S.forms[f] || {{att: 0, cor: 0, box: 0, hist: [], rtSum: 0, rtN: 0}}).box = 2; }}); }})()")
        page.evaluate(f"{E}.startRun('level', 2)")
        page.wait_for_function(f"{E}.G.phase === 'active'")
        q1 = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, hinted: !!q.hinted}}; }})()")
        c.ok(not q1["hinted"], f"a tier-1 question should not count as hinted: {q1}")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.answer(t, 'shot', t.x); }})()")
        m = page.evaluate(f"{E}.save.forms['{q1['f']}'].m")
        c.ok(m and m["streak"] >= 1 and m["last"] > 0, f"an unhinted right answer did not update memory: {m}")
        page.evaluate(f"{E}.quitRun()")

        # Revisão de hoje: lists due items from every unit (H1: nothing is locked) and runs them
        page.evaluate(f"""(() => {{ const E = {E}, S = E.save, D = E.MEM.DAY, now = Date.now();
          S.forms['v:carro'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: now - D, streak: 3, lapses: 0, last: now - 4 * D, relearn: 0}}}};
          S.forms['v:porta'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: now - D, streak: 3, lapses: 0, last: now - 4 * D, relearn: 0}}}};
          S.forms['v:casa'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 6, due: now + 5 * D, streak: 3, lapses: 0, last: now, relearn: 0}}}};
          E.openMap('objects'); }})()""")
        due = page.evaluate(f"{E}.dueForms('objects')")
        c.ok("v:carro" in due and "v:casa" not in due, f"due list wrong: {due}")
        c.ok("v:porta" in due, "a due word from a later cargo unit was left out (every unit is open)")
        c.ok("para revisar" in page.inner_text("#revinfo"), "trail does not show the review count")
        page.click("#revbtn")
        c.ok(page.is_visible("#s-review"), "Revisão de hoje screen did not open")
        page.click("[data-rev=objects]")
        c.ok(page.evaluate(f"{E}.sess.mode") == "review" and "v:carro" in page.evaluate(f"{E}.sess.poolFn()"), "review run does not use the due words")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapGame") == "shooter", "quitting a Carga review should return to the Atirador trail (CS2)")
        page.evaluate(f"{E}.showScreen('dash')")
        dash = page.inner_text("#dash")
        c.ok("para revisar hoje" in dash and "revisar hoje" in dash and "próxima em" in dash, "dashboard does not show memory")
        # the Memória column agrees with "known" / Dominado: just graduated -> "1ª revisão"; after a real review -> "em memória"
        lab = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, D = E.MEM.DAY, now = Date.now();
          S.forms['essa'] = {{att: 3, cor: 3, box: 3, hist: [1,1,1], rtSum: 5, rtN: 3, m: {{ivl: 1, due: now + D, streak: 2, lapses: 0, last: now, relearn: 0}}}};
          S.forms['nessa'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: now + 2 * D, streak: 3, lapses: 0, last: now, relearn: 0}}}};
          const strip = h => h.replace(/<[^>]+>/g, ''); return [strip(E.memLabel('essa')), strip(E.memLabel('nessa'))]; }})()""")
        c.ok(lab[0].startswith("1ª revisão") and lab[1].startswith("em memória"), f"Memória column should follow the known rule: {lab}")
        page.evaluate(f"{E}.showScreen('dash')")
        doms = [w.strip() for w in page.inner_text("#dash").split("Dominadas", 1)[1].strip().split("\n")[0].split(",")]
        c.ok("nessa" in doms and "essa" not in doms, f"Dominadas list should match the column: {doms}")
        c.ok(not errors, f"JS errors: {errors}")

    # N1 (c): a whole Aprender run of right answers (hinted) never makes the unit known; Jogar keeps recommending it
    with game_page() as (page, errors):
        r = page.evaluate(f"""async () => {{ const E = {E}, G = E.G, s = ms => new Promise(r => setTimeout(r, ms));
          E.ST.adv = 'auto'; E.ST.gs = 3; E.ST.readFull = 0; E.simSpeed = 8;  // test-only: game time passes 8x faster
          E.startRun('step', 'u1-aprender'); let n = 0, hinted = 0;
          for (let k = 0; k < 4000 && n < 16 && E.sess && E.sess.mode === 'step' && G.state === 'play'; k++) {{
            if (G.phase === 'active' && G.q && !G.q.recorded) {{ const t = G.objs.find(o => o.isT && !o.done && !o.dead);
              if (t) {{ hinted += G.q.hinted ? 1 : 0; G.trail = []; E.answer(t, G.q.scene.act === 'shoot' ? 'shot' : 'touch', t.x); n++; }} }}
            await s(15); }}
          E.simSpeed = 1;
          const u1 = E.UNITS.find(u => u.id === 'u1'), S = E.save;
          return {{n, hinted, streaks: u1.forms.map(f => S.forms[f] && S.forms[f].m ? S.forms[f].m.streak : 0),
                   right: u1.forms.map(f => S.forms[f] ? S.forms[f].cor : 0), known: u1.forms.filter(f => S.forms[f] && E.MEM.known(S.forms[f].m)).length}}; }}""")
        c.ok(r["n"] >= 8 and r["hinted"] == r["n"], f"every Aprender question should count as hinted: {r}")
        c.ok(sum(r["right"]) >= 8 and max(r["streaks"]) == 0, f"hinted right answers should not move memory: {r}")
        c.ok(r["known"] == 0, f"an Aprender run of hinted answers made unit 1 forms 'known': {r}")
        # the Dominado toast follows memory: a box-mastered form without memory gets none; a real review does
        r = page.evaluate(f"""async () => {{ const E = {E}, S = E.save, G = E.G, D = E.MEM.DAY, now = Date.now(), s = ms => new Promise(r => setTimeout(r, ms));
          if (E.sess) E.quitRun();
          window.__dom = []; new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => n.textContent && n.textContent.includes('Dominado') && window.__dom.push(n.textContent))))
            .observe(document.getElementById('toasts'), {{childList: true}});
          E.save.settings.mix = 0;
          const play = async (f, rec) => {{ ['essa', 'nessa', 'dessa'].forEach(x => {{ S.forms[x] = JSON.parse(JSON.stringify(rec)); }});
            E.startRun('level', 1); for (let i = 0; i < 2000 && G.phase !== 'active'; i++) await s(10);
            const q = G.q, t = G.objs.find(o => o.isT); G.trail = []; E.answer(t, 'shot', t.x); const m = S.forms[q.f].m; E.quitRun(); return m; }};
          const boxOnly = await play('essa', {{att: 12, cor: 12, box: 5, hist: Array(12).fill(1), rtSum: 20, rtN: 12}});
          const before = window.__dom.length;
          const review = await play('essa', {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 1, due: now - D / 2, streak: 2, lapses: 0, last: now - 2 * D, relearn: 0}}}});
          return {{before, after: window.__dom.length, boxOnly, review}}; }}""")
        c.ok(r["before"] == 0, f"a box-mastered form without memory should not toast Dominado: {r}")
        c.ok(r["after"] == 1 and r["review"]["ivl"] > 1, f"passing the first real review should toast Dominado once: {r}")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
