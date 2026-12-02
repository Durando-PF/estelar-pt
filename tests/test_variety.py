"""Variety in a round (owner, iPhone, 2026-12-01: "a whole round ... just variations of get the car and get the house").
Cause: weights alone. A missed word (box 0, recent wrongs: weight ~10) crowded out words already in memory and not due
(~0.05-0.35), the retest queue added it again, and the same word twice in a row was only made rarer (x0.12).
Rule now (pickForm, learner.js), for every run: never the same item twice in a row; an item at most
roundCap(pool, N) times (2-3 in 8; a retest counts); in a step whose pool fits in the run, every item at least once.
1. Many simulated rounds (the run's own pool, picks as nextQuestion makes them, answers recorded, retests queued) with
   a fresh save and with carro / casa missed most of the time: Carga Aprender / Praticar / Chefe, the Atirador's
   Praticar / Revisar / Chefe, English Carga.
2. A real Carga Aprender round played through answer(): every word, no repeats in a row, at most 3 each.
3. No English meaning before the answer in any Carga step (Aprender included), both courses."""
import sys

from helpers import PAGE, Checker, game_page, wait_until

E = "window.__estelar"
SIM = """async ([step, missWords, pMiss, rounds]) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', step); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20);
  const sess = E.sess, out = [];
  for (let r = 0; r < rounds; r++) {
    const pool = sess.poolFn(); sess.qi = 0; sess.retest = []; sess.lastF = null; sess.cnt = {}; const seq = [];
    while (sess.qi < sess.N) { sess.qi++; const pk = E.pickForm(pool); sess.lastF = pk.f; seq.push(pk.f);
      const miss = missWords.includes(pk.f) && Math.random() < pMiss;
      E.record(pk.f, !miss, 3, null, false);
      if (miss) sess.retest.push({f: pk.f, due: sess.qi + 2 + Math.floor(Math.random() * 3)}); }
    out.push({pool, seq, N: sess.N}); }
  E.quitRun(); return out; }"""


def check(c, rounds, label):
    for r in rounds:
        seq, pool, n = r["seq"], r["pool"], r["N"]
        counts = {f: seq.count(f) for f in set(seq)}
        cap = max(2, -(-n // len(pool)) + 1) if len(pool) > 1 else n
        bad = [f"{a} twice in a row" for a, b in zip(seq, seq[1:]) if a == b and len(pool) > 1]
        bad += [f"{f} x{k} (cap {cap})" for f, k in counts.items() if k > cap]
        if len(pool) <= n:
            bad += [f"{f} never asked" for f in pool if f not in counts]
        if bad:
            c.ok(False, f"{label}: {bad} in {seq}")
            return
    c.ok(True, label)


def main():
    c = Checker("variety")
    try:
        return run(c)
    except Exception:
        import traceback
        print("variety: FAIL (crashed; traceback follows)")
        traceback.print_exc()
        return 1


def run(c):
    # 1. simulated rounds
    for step in ("u0-aprender-1", "u0-praticar", "u0-chefe", "u1-praticar", "u1-revisar", "u1-chefe", "v1-aprender-1", "v1-praticar", "v1-chefe", "v7-praticar", "v8-chefe"):
        for miss in ([], ["v:carro", "v:casa", "essa", "nessa"]):
            with game_page() as (page, errors):
                rs = page.evaluate(SIM, [step, miss, 0.7, 150])
                check(c, rs, f"{step} {'missed words' if miss else 'fresh save'}: 150 rounds")
                if step == "u0-aprender-1" and miss:
                    worst = max(max(r["seq"].count(f) for f in ("v:carro", "v:casa")) for r in rs)
                    c.ok(worst <= 3, f"carro / casa missed: at most 3 times in 8, got {worst}")
                c.ok(not errors, f"JS errors: {errors}")
    with game_page() as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        check(c, page.evaluate(SIM, ["en-c1-learn-1", ["car", "house"], 0.7, 150]), "en Carga Learn: 150 rounds")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. a real round, played
    with game_page() as (page, errors):
        page.evaluate(f"{E}.simSpeed = 8")
        page.evaluate(f"{E}.startRun('step', 'u0-aprender-1')")
        seq = []
        for _ in range(8):
            if not wait_until(page, f"{E}.G.phase === 'active' && {E}.G.objs.some(o => o.isT && !o.dead && !o.done)"):
                break
            q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{f: q.f, hint: q.hint, qh: document.querySelector('#qhint').innerText}}; }})()")
            seq.append(q["f"])
            c.ok(not q["hint"] and "(" not in q["qh"], f"Aprender: no English before the answer: {q}")
            qi = page.evaluate(f"{E}.sess.qi")
            page.evaluate(f"""(() => {{ const E = {E}, q = E.G.q, t = E.G.objs.find(o => o.isT && !o.dead && !o.done);
              t.y = 300; t.ghost = false; E.G.lastBullet = {{aim: t}}; E.answer(t, q.act === 'shoot' ? 'shot' : 'touch'); }})()""")
            wait_until(page, f"{E}.sess.qi > {qi} || {E}.G.state !== 'play'")
        page.evaluate(f"{E}.simSpeed = 1")
        c.ok(len(seq) == 8 and set(seq) == {"v:carro", "v:casa", "v:dinheiro", "v:roupa", "v:celular"}
             and all(a != b for a, b in zip(seq, seq[1:])) and max(seq.count(f) for f in seq) <= 3,
             f"a played Aprender round: every word, no repeats in a row, at most 3 each: {seq}")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. no meaning before the answer in any Carga step
    for lang in ("pt", "en"):
        with game_page() as (page, errors):
            if lang == "en":
                page.goto(PAGE + "?lang=en")
                page.wait_for_function("window.__estelar !== undefined")
            n = page.evaluate(f"""async () => {{ const E = {E}; let n = 0, k = 0;
              for (const st of E.STEPS.filter(s => s.unit.game === 'objects')) {{
                E.startRun('step', st.id);  // the panel is filled at once (nextQuestion)
                for (const f of E.sess.poolFn()) {{ k++; n += E.genObj(f).hint ? 1 : 0; }}
                n += /\\(/.test(document.querySelector('#qhint').innerText) ? 1 : 0; E.quitRun(); }}
              return [n, k]; }}""")
            c.ok(n[0] == 0 and n[1] > 50, f"{lang}: no Carga step shows the meaning before the answer: {n}")
            c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
