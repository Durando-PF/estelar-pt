"""PO: the De quem é? world (Portuguese possessives and pronouns). Plan: docs/plans/PO_DE_QUEM_PLAN.md.
1. Content (content/possess-pt.js): exactly one right answer per gap, checked by kind: A (meu / seu / nosso) the thing
   follows the gap, has that gender and number, and no article or em / de / a / por comes before; B (dele…) the thing with
   o / a comes before the gap and the owner is the only person in the text who could own it, of the answer's gender and
   number; C like A, with a person spoken to; D the question names the owner and the thing's form, and the tiles keep to a
   list of owners that can't also be right; E the right preposition (or none) before and nothing after. No banned word.
   Ids unique, English, 8 sentences per memory item; the world's steps use only these forms and no other world does.
2. Generator: hundreds of questions per step: one right tile, only the kind's tiles, hints, Por quê?.
3. Memory: an answer records on its own item only; Revisar / Chefe stay in the world; Jogar order.
4. Play: every step type by taps upright (iPhone 15) and sideways; dashboard; opening the world leaves the save alone."""
import json
import sys

from helpers import Checker, game_page
from test_upright import check_layout
from test_upright_more import PLAY_TAPS, START

E = "window.__estelar"

CONTENT = f"""() => {{ const E = {E}, D = E.POSS, P = [], ids = new Set(), per = {{}}, texts = new Set();
  const gen = n => D.THINGS[n] || (E.NOUNDATA.NOUNS[n] || E.OBJC.OBJECTS[n] || {{}}).g;
  const plur = n => ({{'mão':'mãos','irmão':'irmãos'}})[n] || n.replace(/m$/, 'n').replace(/(?<=[rz])$/, 'e').replace(/al$/, 'ai').replace(/ão$/, 'õe') + 's';
  const words = s => s.toLowerCase().split(/[^\\p{{L}}-]+/u).filter(Boolean);
  const F1 = ['ana','bia','lia','maria','júlia','irmã','tia','menina','prima','amiga','mãe','avó','filha','professora','mulher','secretária','médica'];
  const M1 = ['rui','téo','caio','pedro','joão','irmão','tio','menino','primo','amigo','pai','avô','filho','professor','homem','cantor','médico','vizinho'];
  const pl = w => w + 's';  // irmãos, tias…; avós = avô + avó (m)
  const Fp = F1.filter(w => w !== 'avó').map(pl), Mp = M1.map(pl).concat(['avós']);
  const people = s => words(s).map(w => F1.includes(w) ? 'f' : M1.includes(w) ? 'm' : Fp.includes(w) ? 'fp' : Mp.includes(w) ? 'mp' : null).filter(Boolean);
  const group = ps => ps.length === 1 ? ps[0] : ps.length ? (ps.every(x => x[0] === 'f') ? 'fp' : 'mp') : null;
  const BAN = ['ti','contigo','teu','tua','teus','tuas','tu','óculos','ônibus','lápis','senhor','senhora','pessoal','família'];
  for (const it of D.ITEMS) {{ const tag = it.id, a = E.possAns(it), wrong = E.possWrong(it), all = [a, ...wrong];
    if (!it.id || ids.has(it.id)) P.push(tag + ': missing or repeated id'); ids.add(it.id);
    if (texts.has(it.s)) P.push(tag + ': sentence used twice'); texts.add(it.s);
    if (it.s.split('{{_}}').length !== 2) P.push(tag + ': needs one gap');
    if (!it.en) P.push(tag + ': no English');
    if (!a || new Set(all).size !== all.length || all.length < 4) P.push(tag + ': tiles ' + all);
    if (words(it.s.replace('{{_}}', 'x') + ' ' + all.join(' ')).some(w => BAN.includes(w)) && it.n !== 'família') P.push(tag + ': a banned word');
    const [pre, post] = it.s.split('{{_}}'), before = words(pre).pop(), after = words(post)[0], u = E.UNITS.find(x => x.id === it.u);
    if (!u || !u.forms.includes(it.f)) P.push(tag + ': unit ' + it.u + ' does not teach ' + it.f);
    per[it.f] = (per[it.f] || 0) + 1;
    if (it.k === 'A' || it.k === 'C') {{
      const g = it.k === 'A' ? it.f.split(':')[2] : a === 'seu' ? 'm' : 'f', G = gen(it.n);
      if (G !== g[0]) P.push(tag + ': ' + it.n + ' is ' + G + ', not ' + g);
      if (after !== (g[1] ? plur(it.n) : it.n)) P.push(tag + ': after the gap "' + after + '", expected ' + (g[1] ? plur(it.n) : it.n));
      if (/^(o|a|os|as|um|uma|em|de|por|no|na|do|da|ao|à|pelo|pela|nos|nas|dos|das)$/.test(before || '')) P.push(tag + ': "' + before + '" before the gap');
      const ok = it.k === 'A' ? D.OWN[it.f.split(':')[1]] : ['seu','sua','dele','dela'];
      if (all.some(w => !ok.includes(w))) P.push(tag + ': tiles ' + all); }}
    if (it.k === 'C' && !/^\\p{{L}}+, [oa] /u.test(it.s)) P.push(tag + ': should speak to one person about another');
    if (it.k === 'B') {{
      if (all.slice().sort().join() !== D.AFTER.slice().sort().join()) P.push(tag + ': tiles ' + all);
      if (!pre.includes(it.own)) P.push(tag + ': the owner is not before the gap');
      const own = group(people(it.own)), want = ['m','f','mp','fp'][D.AFTER.indexOf(a)];
      if (own !== want) P.push(tag + ': owner ' + it.own + ' is ' + own + ', answer ' + a);
      const th = words(it.s).find(w => w === it.n || w === plur(it.n)), pn = before === it.n ? 1 : before === plur(it.n) ? 2 : 0;
      if (!pn || !/^(o|a|os|as)$/.test(words(pre).slice(-2)[0])) P.push(tag + ': o / a + the thing should come right before the gap');
      if (gen(it.n) !== (/^a/.test(words(pre).slice(-2)[0]) ? 'f' : 'm')) P.push(tag + ': article / gender of ' + it.n);
      let rest = it.s.replace(it.own, ' '); if (it.u === 'p5') {{ if (!/^\\p{{L}}+, /u.test(rest)) P.push(tag + ': p5 speaks to someone');
        if (people(rest.split(',')[0])[0] === own) P.push(tag + ': the person spoken to has the same gender as the owner'); rest = rest.replace(/^[^,]+,/, ''); }}
      const other = people(words(rest).filter(w => w !== it.n && w !== plur(it.n) && w !== 'médica' && w !== 'médico').join(' '));
      if (other.length) P.push(tag + ': another possible owner in the text'); }}
    if (it.k === 'D') {{ const o = it.f.split(':')[1], i = D.AGR.indexOf(it.g), qn = it.s.split('?')[0];
      const cue = {{eu: D.OWN.seu[i], voce: D.OWN.meu[i], nos: 'de vocês', voces: D.OWN.nosso[i]}}[o], right = {{eu: D.OWN.meu[i], voce: D.OWN.seu[i], nos: D.OWN.nosso[i], voces: 'de vocês'}}[o];
      if (cue ? !qn.endsWith(' ' + cue) || a !== right : false) P.push(tag + ': question / answer');
      if (o === 'ele') {{ const own = group(people(it.s.match(/ d[oa] (.*?)[?.]/)[1])); if (D.AFTER[['m','f','mp','fp'].indexOf(own)] !== a) P.push(tag + ': owner ' + own + ' answer ' + a); }}
      if (!new RegExp('^' + {{m: '(Este|Aquele) ', f: '(Esta|Aquela) ', mp: '(Estes|Aqueles) ', fp: '(Estas|Aquelas) '}}[it.g]).test(it.s)) P.push(tag + ': demonstrative / g');
      const th = words(it.s)[1], sg = [...Object.keys(E.NOUNDATA.NOUNS), ...Object.keys(E.OBJC.OBJECTS), ...Object.keys(D.THINGS)].find(n => (it.g[1] ? plur(n) : n) === th);
      if (sg && gen(sg) !== it.g[0]) P.push(tag + ': gender of ' + th);
      const fam = Object.fromEntries(Object.keys(D.OWN).map(k => [k, D.OWN[k][i]]));
      const never = {{eu: [fam.nosso], voce: [fam.nosso, 'de vocês'], nos: [fam.meu, 'de vocês'], voces: [fam.seu, fam.nosso], ele: [fam.seu, 'de vocês']}}[o];
      if (wrong.some(w => never.includes(w))) P.push(tag + ': a tile that could also be right: ' + wrong);
      if (wrong.some(w => !D.AFTER.includes(w) && !Object.values(fam).includes(w))) P.push(tag + ': tiles ' + wrong); }}
    if (it.k === 'E') {{ const prep = ['para','de','por','sem','sobre','contra','com'].includes(before);
      if (!/^[.?!]$/.test(post)) P.push(tag + ': the gap must end the sentence');
      if (a === 'comigo' ? prep : !prep || (a === 'mim' && before === 'com') || (a === 'a gente' && (['de','por'].includes(before) || wrong.includes('nós')))) P.push(tag + ': "' + before + '" before ' + a);
      if (['ele','ela','eles','elas'].includes(a)) {{ const own = group(people(it.s.split('. ')[0])); if (['ele','ela','eles','elas'][['m','f','mp','fp'].indexOf(own)] !== a) P.push(tag + ': person ' + own); }} }} }}
  for (const f of Object.keys(per)) if (per[f] < (f === 'pr:ele' ? 10 : 8)) P.push(f + ': only ' + per[f] + ' sentences');
  const w = E.WORLDS.find(x => x.id === 'w-dequem'), ps = f => E.FORMS[f] && E.FORMS[f].kind === 'poss';
  for (const st of E.STEPS) if (st.forms.some(f => ps(f) !== (E.worldOf(st.unit) === w)) && (E.worldOf(st.unit) === w || st.forms.some(ps))) P.push(st.id + ': forms of another world');
  return {{P, n: D.ITEMS.length, forms: Object.keys(per).length, soon: w.soon, steps: w.units.flatMap(u => u.steps.map(s => s.id))}}; }}"""

GEN = f"""(stepId) => {{ const E = {E}, bad = [], kinds = {{}}; E.startRun('step', stepId);
  const pool = E.sess.poolFn(); let n = 0, rep = 0, hinted = 0, noHint = 0, last = null, seen = new Set(), noWhy = 0;
  for (let i = 0; i < 400; i++) {{ const f = pool[i % pool.length], q = E.makeQuestion(f, pool, null), it = q.ps.it; n++; seen.add(it.id);
    const tiles = q.scene.objs, words = tiles.map(o => o.word), right = tiles.filter(o => o.isT), ok = [E.possAns(it), ...E.possWrong(it)];
    if (q.type !== 'comp' || tiles.some(o => o.kind !== 'pod')) bad.push('not word tiles: ' + q.full);
    if (right.length !== 1 || right[0].word !== q.ans || q.ans !== E.possAns(it)) bad.push('right tile: ' + q.full);
    if (new Set(words).size !== words.length || words.some(w => !ok.includes(w))) bad.push('tiles: ' + words);
    if (q.f !== f || it.f !== f || q.key !== 'P:' + it.id) bad.push('form: ' + f + ' ' + q.key);
    if (q.full.toLowerCase() !== it.s.replace('{{_}}', q.ans).toLowerCase()) bad.push('full: ' + q.full);
    const why = E.friendly(q); if (/undefined|null|NaN/.test(why) || !why.includes('Why not the others?') || words.some(w => !why.includes(w))) bad.push('why: ' + why);
    if (last === it.id) rep++; last = it.id;
    if (q.hinted) hinted++; if (!q.hint) noHint++; if (q.hint && /undefined/.test(q.hint)) bad.push('hint ' + q.hint);
    kinds[words.length] = (kinds[words.length] || 0) + 1; }}
  const items = E.POSS.ITEMS.filter(it => pool.includes(it.f) && (stepId.startsWith('p8') || it.u === stepId.slice(0, 2))).length;
  E.quitRun(); return {{bad: bad.slice(0, 4), n, rep, hinted, noHint, kinds, seen: seen.size, items}}; }}"""

ANSWER = f"""async (right) => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.meta.touchHinted = true; E.startRun('step', 'p5-praticar');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20);
  const q = E.G.q, att = () => Object.fromEntries(Object.entries(E.save.forms).map(([k, r]) => [k, r.att])), before = att(), o = E.G.objs.find(o => o.kind === 'pod' && !!o.isT === right);
  const r0 = Object.assign({{att: 0, cor: 0}}, E.save.forms[q.f]); E.answer(o, 'shot'); const r1 = E.save.forms[q.f] || {{}};
  const now = att(), out = {{f: q.f, word: o.word, att: r1.att - r0.att, cor: r1.cor - r0.cor, mem: !!r1.m,
    newKeys: Object.keys(now).filter(k => now[k] !== (before[k] || 0)), conf: Object.keys(E.save.conf), phase: E.G.phase}};
  E.quitRun(); return out; }}"""


def main():
    c = Checker("possess")
    # 1. content + 2. generator
    with game_page() as (page, errors):
        r = page.evaluate(CONTENT)
        for p in r["P"]:
            c.ok(False, p)
        c.ok(r["n"] == 242 and r["forms"] == 30 and not r["soon"], f"242 sentences, 30 memory items, world open: {r['n']} {r['forms']} {r['soon']}")
        c.ok(page.evaluate(f"{E}.ALLFORMS.length") == 43, "ALLFORMS (u8, the campaign) should stay the 43 small words")
        for st in r["steps"]:
            g = page.evaluate(GEN, st)
            c.ok(not g["bad"], f"{st}: bad questions {g['bad']}")
            c.ok(g["rep"] == 0, f"{st}: the same sentence twice in a row {g['rep']} times")
            if st.startswith("p8"):
                c.ok(g["seen"] > 40, f"{st}: many sentences should come up: {g['seen']}")
            elif not st.endswith(("revisar", "chefe")):
                c.ok(g["seen"] == g["items"], f"{st}: every sentence should come up: {g['seen']} of {g['items']}")
            if "aprender" in st:
                c.ok(g["hinted"] == g["n"] and g["noHint"] == 0 and set(g["kinds"]) == {"3"}, f"{st}: Aprender = hinted, 3 tiles: {g}")
            if st.endswith("chefe"):
                c.ok(g["noHint"] == g["n"] and set(g["kinds"]) == {"4"}, f"{st}: the boss has no hint and 4 tiles: {g}")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. memory, pools, Jogar
    with game_page() as (page, errors):
        ok = page.evaluate(ANSWER, True)
        c.ok(ok["f"].startswith("pd:") and ok["att"] == 1 and ok["cor"] == 1 and ok["mem"] and ok["newKeys"] == [ok["f"]], f"a right answer should record on its item only: {ok}")
        bad = page.evaluate(ANSWER, False)
        c.ok(bad["att"] == 1 and bad["cor"] == 0 and bad["phase"] == "retry" and bad["newKeys"] == [bad["f"]] and f"{bad['f']}>{bad['word']}" in bad["conf"],
             f"a wrong tile should be a language error on its item with the confusion saved: {bad}")
        pools = page.evaluate(f"""(() => {{ const E = {E}, ps = f => E.FORMS[f] && E.FORMS[f].kind === 'poss';
          for (const f of E.VFORMS.concat(E.ALLFORMS, E.NFORMS, E.PFORMS)) {{ const r = E.save.forms[f] || (E.save.forms[f] = {{att:0,cor:0,box:0,hist:[],rtSum:0,rtN:0}}); r.att = 3; r.hist = [0,0,1]; }}
          const out = {{}};
          for (const id of ['u8-revisar','u8-chefe','v8-revisar','v8-chefe','n10-revisar','n10-chefe','p1-revisar','p5-chefe','p8-revisar','p8-chefe']) out[id] = E.stepPool(E.STEP[id]).filter(f => ps(f) !== id.startsWith('p')).length;
          return out; }})()""")
        c.ok(all(n == 0 for n in pools.values()), f"Revisar / Chefe pools should stay in their world: {pools}")
        c.ok(not errors, f"JS errors: {errors}")
    for done, want in ((["n1", "n2", "n3"], "p1"), (["p1", "p2", "p3", "p4"], "u7"), (["v8"], "p5"), (["p5", "p6", "p7", "p8"], "n4")):
        with game_page() as (page, errors):
            nxt = page.evaluate(f"""(ids) => {{ const E = {E}; for (const id of ids) for (const st of E.UNITS.find(u => u.id === id).steps) E.completeStep(st, 10, 10);
              for (const id in E.save.trail.steps) E.save.trail.steps[id].last = id.startsWith(ids[ids.length - 1]) ? 2e12 : 1e12;
              return E.nextStep('shooter').unit.id; }}""", done)
            c.ok(nxt == want, f"Jogar after {done[-1]} should be {want}: {nxt}")

    # 4. every step type upright and sideways (p6 has the widest tiles: de vocês)
    ph = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
    for name, kw in (("upright", ph), ("sideways", {**ph, "viewport": {"width": 844, "height": 390}})):
        with game_page(**kw) as (page, errors):
            for st in ["p6-aprender-2", "p6-praticar", "p4-ouvir", "p7-revisar", "p8-chefe"]:
                c.ok(page.evaluate(START, st) == "active", f"{name} {st}: the run did not start")
                if name == "upright":
                    L = check_layout(c, page, f"upright {st}")
                    c.ok(not L["rot"] and L["state"] == "play", f"upright {st}: should play upright")
                r = page.evaluate(PLAY_TAPS)
                c.ok(r["summary"] and r["taps"] >= 5, f"{name} {st}: played by taps should end on the summary: {r}")
            c.ok(not errors, f"{name} JS errors: {errors}")
    with game_page() as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-praticar'], 9, 10); }})()")
        before = page.evaluate("localStorage.getItem('estelar_pt_v1')")
        page.evaluate(f"{E}.openWorld('w-dequem')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "p1" and "DE QUEM" in page.inner_text("#mapname").upper(), "the world should open on De quem é? 1")
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("comigo" in page.inner_text("#dash"), "the dashboard should list the new items")
        c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == before, "opening the world should not change the save")
        c.ok(json.loads(before)["trail"]["steps"]["u2-praticar"]["stars"] == 2, "stars kept")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
