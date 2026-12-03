"""N: the Coisas world (Portuguese nouns you can't picture). Plan: docs/plans/N_NOUNS_PLAN.md.
1. Content (content/nouns-pt.js): every noun has a gender (m / f / c) and English and is not also a Carga word; every
   sentence has one {_}, a unique id, English, at most one [gender word] that has a twin (none for o / a nouns), and
   three wrong nouns of the same gender; no word next to the gap of a gender sentence shows the gender; every noun has
   at least 2 sentences and a gender sentence (unless o / a); the Coisas world lists its units and its steps use only
   noun forms, and no other world uses them.
2. Generator: hundreds of questions per step are well formed: word tiles with one right tile; meaning = the noun and
   its wrong nouns (3 tiles in Aprender, 4 in the boss); gender = the gender word and its twin (2 tiles); the sentence
   with the answer; both kinds occur; Aprender hinted, the boss no hints; never the same sentence twice in a row;
   Por quê? names the meaning, the gender and the other tiles.
3. Memory: a right answer records on its noun only; a wrong tile is a language error with the confusion saved;
   Revisar / Chefe pools stay in their world. Jogar: after the A1 units of the other worlds comes Coisas 1.
4. Play: a Coisas step by taps upright (iPhone 15) and sideways; the dashboard lists the nouns; opening the world
   leaves a save unchanged."""
import json
import sys

from helpers import Checker, game_page
from test_upright import check_layout
from test_upright_more import PLAY_TAPS, START

E = "window.__estelar"

CONTENT = f"""() => {{ const E = {E}, N = E.NOUNDATA, O = E.OBJC.OBJECTS, P = [], ids = new Set(), per = {{}}, perG = {{}};
  const twin = w => E.twinOf(w);
  const ADJ = ['próximo','próxima','outro','outra','primeiro','primeira','mesmo','mesma','bom','boa','novo','nova','passado','passada',
    'último','última','inteiro','inteira','lindo','linda','todos','todas'];
  const BEFORE = new Set(N.TWINS.flat().filter(w => !/[ +:]/.test(w)).concat(ADJ)), AFTER = new Set(ADJ);  // after the noun, do / da start the next noun
  for (const [n, x] of Object.entries(N.NOUNS)) {{
    if (!['m','f','c'].includes(x.g)) P.push(n + ': gender must be m, f or c');
    if (!x.en) P.push(n + ': no English');
    if (O[n]) P.push(n + ': also a Carga word (a noun goes in one place)'); }}
  for (const it of N.ITEMS) {{
    const tag = it.id || JSON.stringify(it).slice(0, 40), X = N.NOUNS[it.n];
    if (!it.id || ids.has(it.id)) P.push(tag + ': missing or repeated id'); ids.add(it.id);
    if (!X) {{ P.push(tag + ': unknown noun ' + it.n); continue; }}
    if ((it.s.match(/\\{{_\\}}/g) || []).length !== 1) P.push(tag + ': needs exactly one {{_}}');
    if (!it.en || !it.en.trim()) P.push(tag + ': no English');
    const br = it.s.match(/\\[[^\\]]+\\]/g) || [];
    if (br.length > 1) P.push(tag + ': at most one [gender word]');
    if (br.length) {{ const w = br[0].slice(1, -1);
      if (!twin(w)) P.push(tag + ': [' + w + '] has no twin in TWINS');
      if (X.g === 'c') P.push(tag + ': no gender question for an o / a noun');
      const gm = (X.g === 'm' ? 0 : 1), row = twin(w) && twin(w).row;
      if (row && row[gm] !== w.toLowerCase()) P.push(tag + ': [' + w + '] does not match the gender of ' + it.n);
      const plain = it.s.replace(br[0], '#').split('{{_}}'), words = s => s.toLowerCase().split(/[^\\p{{L}}#]+/u).filter(Boolean);
      const b = words(plain[0]).pop(), a = words(plain[1])[0];
      if (b && b !== '#' && BEFORE.has(b)) P.push(tag + ': "' + b + '" before the gap shows the gender');
      if (a && a !== '#' && AFTER.has(a)) P.push(tag + ': "' + a + '" after the gap shows the gender');
      perG[it.n] = (perG[it.n] || 0) + 1; }}
    if (!Array.isArray(it.x) || it.x.length !== 3 || new Set(it.x).size !== 3) P.push(tag + ': needs 3 different wrong nouns');
    for (const w of it.x || []) {{ const W = N.NOUNS[w];
      if (!W) P.push(tag + ': wrong noun ' + w + ' is not in NOUNS');
      else if (X.g !== 'c' && W.g !== X.g) P.push(tag + ': wrong noun ' + w + ' has another gender (the article would give it away)');
      if (w === it.n) P.push(tag + ': the answer is among the wrong nouns'); }}
    per[it.n] = (per[it.n] || 0) + 1;
    const u = E.UNITS.find(x => x.id === it.u); if (!u) P.push(tag + ': unknown unit ' + it.u);
    else if (!u.forms.includes('sb:' + it.n)) P.push(tag + ': unit ' + it.u + ' does not teach ' + it.n); }}
  for (const n of Object.keys(per)) {{
    if (per[n] < 2) P.push(n + ': needs at least 2 sentences');
    if (N.NOUNS[n].g !== 'c' && !perG[n]) P.push(n + ': needs a sentence with its [gender word]'); }}
  const w = E.WORLDS.find(x => x.id === 'w-coisas');
  for (const u of w.units) for (const st of u.steps) for (const f of st.forms)
    if (!E.FORMS[f] || E.FORMS[f].kind !== 'noun') P.push(st.id + ': not a noun form ' + f);
  for (const st of E.STEPS) if (E.worldOf(st.unit) !== w && st.forms.some(f => E.FORMS[f] && E.FORMS[f].kind === 'noun'))
    P.push(st.id + ': a noun form outside the Coisas world');
  return {{P, n: N.ITEMS.length, nouns: Object.keys(per).length, units: w.units.map(u => u.id), soon: w.soon}}; }}"""

GEN = f"""(stepId) => {{ const E = {E}, N = E.NOUNDATA, bad = [], kinds = {{}}; E.startRun('step', stepId);
  const pool = E.sess.poolFn(); let n = 0, rep = 0, hinted = 0, noHint = 0, g = 0, can = 0, last = null, keys = new Set(), seen = new Set();
  for (let i = 0; i < 600; i++) {{ const f = pool[i % pool.length], q = E.makeQuestion(f, pool, null); n++; keys.add(q.key); seen.add(q.nb.it.id);
    const tiles = q.scene.objs, words = tiles.map(o => o.word), right = tiles.filter(o => o.isT), it = q.nb.it;
    if (q.type !== 'comp' || tiles.some(o => o.kind !== 'pod')) bad.push('not word tiles: ' + q.full);
    if (right.length !== 1 || right[0].word !== q.ans) bad.push('right tile: ' + q.full);
    if (new Set(words).size !== words.length) bad.push('tiles repeat: ' + words);
    if (q.f !== f || 'sb:' + it.n !== f) bad.push('form: ' + f + ' ' + q.key);
    const plain = it.s.replace(/\\[([^\\]]+)\\]/, '$1').replace('{{_}}', it.n);
    if (q.full.toLowerCase() !== plain.toLowerCase()) bad.push('full: ' + q.full + ' / ' + plain);
    if (q.nb.kind === 'g') {{ g++; const w = it.s.match(/\\[([^\\]]+)\\]/)[1].toLowerCase();
      if (q.ans !== w || words.length !== 2 || !words.includes(E.twinOf(w).w) || !q.key.endsWith(':g')) bad.push('gender tiles: ' + q.full + ' ' + words); }}
    else if (q.ans !== it.n || words.some(w => w !== it.n && !it.x.includes(w)) || words.length < 3) bad.push('meaning tiles: ' + q.full + ' ' + words);
    if (/\\[/.test(it.s) && q.nb.g !== 'c') can++;  // this sentence can ask about gender (asked about 1 time in 3)
    if (last && last === it.id) rep++; last = it.id;
    if (q.hinted) hinted++; if (!q.hint) noHint++; kinds[q.nb.kind + words.length] = (kinds[q.nb.kind + words.length] || 0) + 1; }}
  const q = E.makeQuestion(pool[0], pool, null), why = E.friendly(q); E.quitRun();
  return {{bad: bad.slice(0, 6), n, rep, hinted, noHint, g, can, kinds, keys: keys.size, seen: seen.size, items: N.ITEMS.filter(it => pool.includes('sb:' + it.n)).length, why, kind: q.nb.kind}}; }}"""

WHY = f"""(kind) => {{ const E = {E}; E.startRun('step', 'n1-praticar'); let q;
  for (let i = 0; i < 300; i++) {{ q = E.makeQuestion('sb:semana', ['sb:semana'], null); if (q.nb.kind === kind) break; }}
  const w = E.friendly(q); E.quitRun(); return [q.nb.kind, w]; }}"""

ANSWER = f"""async (right) => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.meta.touchHinted = true; E.startRun('step', 'n1-praticar');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20);
  const q = E.G.q, att = () => Object.fromEntries(Object.entries(E.save.forms).map(([k, r]) => [k, r.att])), before = att(), o = E.G.objs.find(o => o.kind === 'pod' && !!o.isT === right);
  const r0 = Object.assign({{att: 0, cor: 0}}, E.save.forms[q.f]); E.answer(o, 'shot'); const r1 = E.save.forms[q.f] || {{}}, r = {{att: r1.att - r0.att, cor: r1.cor - r0.cor, m: r1.m}};
  const now = att(), after = Object.keys(now).filter(k => now[k] !== (before[k] || 0));
  const out = {{f: q.f, word: o.word, att: r.att, cor: r.cor, mem: !!r.m, newKeys: after, conf: Object.keys(E.save.conf), phase: E.G.phase}};
  E.quitRun(); return out; }}"""


# wrong nouns that also fitted (audit 2026-12-03): never again in these sentences
ALSO_FIT = {"n1-epoca-2": ["data"], "n2-crianca-2": ["família"], "n3-fila-1": ["esquina", "região", "sala"], "n3-area-1": ["fila", "sala", "esquina"],
            "n4-pergunta-2": ["resposta", "certeza", "razão", "dúvida", "palavra"], "n4-assunto-2": ["exemplo", "problema"],
            "n4-conversa-1": ["palavra"], "n4-razao-2": ["dúvida", "palavra"], "n4-resposta-2": ["ideia", "palavra"],
            "n5-emprego-1": ["contrato", "salário"], "n5-preco-1": ["troco", "aluguel"], "n5-compra-2": ["equipe", "reunião", "dívida"],
            "n5-salario-2": ["troco", "preço", "horário"], "n5-troco-1": ["salário", "contrato"], "n10-ladrao-1": ["advogado", "governo"]}


def main():
    c = Checker("nouns")

    # 1. content + 2. generator
    with game_page() as (page, errors):
        r = page.evaluate(CONTENT)
        for p in r["P"]:
            c.ok(False, p)
        c.ok(r["n"] >= 40 and r["nouns"] >= 20, f"noun sentences / nouns: {r['n']} / {r['nouns']}")
        c.ok(not r["soon"] and r["units"][:1] == ["n1"], f"the Coisas world should be open with its units: {r}")
        c.ok(page.evaluate(f"{E}.ALLFORMS.length") == 43, "ALLFORMS (u8, the campaign) should stay the 43 small words")
        for st in page.evaluate(f"{E}.WORLDS.find(w => w.id === 'w-coisas').units.flatMap(u => u.steps.map(s => s.id))"):
            g = page.evaluate(GEN, st)
            c.ok(not g["bad"], f"{st}: bad questions {g['bad']}")
            c.ok(g["rep"] == 0, f"{st}: the same sentence twice in a row {g['rep']} times")
            c.ok(g["seen"] == g["items"] and g["keys"] > g["items"], f"{st}: every sentence should come up, some as gender questions too: {g['seen']} of {g['items']} sentences, {g['keys']} questions")
            # of the sentences that can ask it: how many those are depends on the step's words and on chance
            c.ok(g["can"] > 80 and 0.18 < g["g"] / g["can"] < 0.5, f"{st}: about 1 in 3 should be gender questions: {g['g']} / {g['can']}")
            if "aprender" in st:
                c.ok(g["hinted"] == g["n"] and g["noHint"] == 0 and set(g["kinds"]) == {"m3", "g2"}, f"{st}: Aprender = hinted, 3 tiles (gender 2): {g}")
            if st.endswith("chefe"):
                c.ok(g["noHint"] == g["n"] and set(g["kinds"]) == {"m4", "g2"}, f"{st}: the boss has no hint and 4 tiles (gender 2): {g['kinds']}")
        for kind, must in (("m", ["week", "feminine", "Why not the others?"]), ("g", ["week", "feminine", "na</b>"])):
            k, why = page.evaluate(WHY, kind)
            c.ok(k == kind and all(m in why for m in must), f"Por quê? ({kind}) should give the meaning, the gender and {must}: {why[:300]}")
        xs = page.evaluate(f"Object.fromEntries({E}.NOUNDATA.ITEMS.map(it => [it.id, it.x]))")
        for k, ws in ALSO_FIT.items():
            c.ok(k in xs and not set(ws) & set(xs[k]), f"{k}: a wrong noun that also fits: {xs.get(k)}")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. memory and pools
    with game_page() as (page, errors):
        ok = page.evaluate(ANSWER, True)
        c.ok(ok["f"].startswith("sb:") and ok["att"] == 1 and ok["cor"] == 1 and ok["mem"] and ok["newKeys"] == [ok["f"]],
             f"a right answer should record on its noun only: {ok}")
        bad = page.evaluate(ANSWER, False)
        c.ok(bad["att"] == 1 and bad["cor"] == 0 and bad["phase"] == "retry" and f"{bad['f']}>{bad['word']}" in bad["conf"],
             f"a wrong tile should be a language error with the confusion saved: {bad}")
        pools = page.evaluate(f"""(() => {{ const E = {E}, nb = f => E.FORMS[f] && E.FORMS[f].kind === 'noun';
          for (const f of E.VFORMS.concat(E.ALLFORMS, E.NFORMS)) {{ const r = E.save.forms[f] || (E.save.forms[f] = {{att:0,cor:0,box:0,hist:[],rtSum:0,rtN:0}}); r.att = 3; r.hist = [0,0,1]; }}
          const out = {{}};
          for (const id of ['u8-revisar','u8-chefe','v5-revisar','v8-chefe','n1-revisar','n1-chefe']) out[id] = E.stepPool(E.STEP[id]).filter(f => nb(f) !== id.startsWith('n')).length;
          return out; }})()""")
        c.ok(all(n == 0 for n in pools.values()), f"Revisar / Chefe pools should stay in their world: {pools}")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        nxt = page.evaluate(f"""(() => {{ const E = {E};
          for (const id of ['u1','u2','u3','u4','u5','u6','v1','v2','v3','v4','v5']) for (const st of E.UNITS.find(u => u.id === id).steps) E.completeStep(st, 10, 10);
          return E.nextStep('shooter').unit.id; }})()""")
        c.ok(nxt == "n1", f"after the A1 units of the other worlds the Atirador's next step should be Coisas 1: {nxt}")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. play upright and sideways; the dashboard; the save is untouched by opening the world
    ph = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
    with game_page(**ph) as (page, errors):
        for st in ["n1-aprender-1", "n1-ouvir", "n1-chefe"]:
            c.ok(page.evaluate(START, st) == "active", f"upright {st}: the run did not start")
            L = check_layout(c, page, f"upright {st}")
            c.ok(not L["rot"] and L["state"] == "play", f"upright {st}: should play upright")
            page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "n1-praticar")
        r = page.evaluate(PLAY_TAPS)
        c.ok(r["summary"] and r["taps"] >= 10, f"a Coisas step played by taps upright should end on the summary: {r}")
        c.ok(not errors, f"upright JS errors: {errors}")
    with game_page(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3) as (page, errors):
        c.ok(page.evaluate(START, "n1-praticar") == "active", "sideways: the run did not start")
        r = page.evaluate(PLAY_TAPS)
        c.ok(r["summary"], f"sideways: a Coisas step by taps should end on the summary: {r}")
        c.ok(not errors, f"sideways JS errors: {errors}")
    with game_page() as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-praticar'], 9, 10); }})()")
        before = page.evaluate("localStorage.getItem('estelar_pt_v1')")
        page.evaluate(f"{E}.openWorld('w-coisas')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "n1" and "COISAS" in page.inner_text("#mapname").upper(), "the Coisas world should open on Coisas 1")
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("a semana" in page.inner_text("#dash"), "the dashboard should list the nouns")
        c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == before, "opening the Coisas world should not change the save")
        c.ok(json.loads(before)["trail"]["steps"]["u2-praticar"]["stars"] == 2, "stars kept")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
