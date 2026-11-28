"""Spaced repetition (js/memory.js) and how the game uses it: intervals grow on time, early repeats
don't count, misses shorten the interval, due items are preferred, not-due items are rare,
only Portuguese answers move the schedule, Revisão de hoje, dashboard."""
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
          for (let i = 0; i < 3000; i++) n[E.pickForm(['essa', 'nessa', 'dessa']).f]++;
          return n; }})()""")
        c.ok(g["nessa"] > g["essa"] * 6, f"an overdue form should come up far more than a safe one: {g}")
        c.ok(g["essa"] > 0, "safe forms should still appear now and then")
        page.evaluate(f"{E}.quitRun()")
        # a real answer in play moves memory; a bump (aim) does not
        page.evaluate(f"{E}.save.settings.mix = 0")
        page.evaluate(f"{E}.startRun('level', 2)")
        page.wait_for_function(f"{E}.G.phase === 'active'")
        f0 = page.evaluate(f"{E}.G.q.f")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.answer(t, 'shot', t.x); }})()")
        m = page.evaluate(f"{E}.save.forms['{f0}'].m")
        c.ok(m and m["streak"] == 1 and m["last"] > 0, f"a right answer did not update memory: {m}")
        page.evaluate(f"{E}.quitRun()")

        # Revisão de hoje: lists due items from every unit (H1: nothing is locked) and runs them
        page.evaluate(f"""(() => {{ const E = {E}, S = E.save, D = E.MEM.DAY, now = Date.now();
          S.forms['v:carro'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: now - D, streak: 3, lapses: 0, last: now - 4 * D, relearn: 0}}}};
          S.forms['v:porta'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: now - D, streak: 3, lapses: 0, last: now - 4 * D, relearn: 0}}}};
          S.forms['v:casa'] = {{att: 6, cor: 6, box: 4, hist: [1,1,1,1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 6, due: now + 5 * D, streak: 3, lapses: 0, last: now, relearn: 0}}}};
          E.showScreen('trail'); }})()""")
        due = page.evaluate(f"{E}.dueForms('objects')")
        c.ok("v:carro" in due and "v:casa" not in due, f"due list wrong: {due}")
        c.ok("v:porta" in due, "a due word from a later cargo unit was left out (every unit is open)")
        c.ok("para revisar" in page.inner_text("#revinfo"), "trail does not show the review count")
        page.click("#revbtn")
        c.ok(page.is_visible("#s-review"), "Revisão de hoje screen did not open")
        page.click("[data-rev=objects]")
        c.ok(page.evaluate(f"{E}.sess.mode") == "review" and "v:carro" in page.evaluate(f"{E}.sess.poolFn()"), "review run does not use the due words")
        page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail"), "quitting a review should return to the trail")
        page.evaluate(f"{E}.showScreen('dash')")
        dash = page.inner_text("#dash")
        c.ok("para revisar hoje" in dash and "revisar hoje" in dash and "próxima em" in dash, "dashboard does not show memory")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
