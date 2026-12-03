"""V: the Verbos world (Portuguese). Plan: docs/plans/V_VERBOS_PLAN.md.
1. Content (content/verbs-pt.js): every sentence has one gap, a known verb and person, its subject written before the
   gap (a pronoun subject matches the person; a gente = the ele form), one right tile computed from the verb table
   and three other real forms of the same verb, all different; no tu / vós; unique ids; English; every verb form in a
   step has at least 3 sentences; the Verbos world lists its units, the steps use only verb forms.
2. Generator: thousands of questions per form are well formed (word tiles, one right tile = the computed answer,
   3-4 tiles of the same verb, the sentence with the answer); hints: Aprender hinted, Chefe none and 4 tiles; no verb
   twice in a row when there is a choice; Por quê? names the subject, the rule and the other tiles.
3. Memory: a right answer records on its verb form only; a wrong tile is a language error with the confusion saved;
   the small-word units never get a verb form and the verb units never a small word (Revisar / Chefe stay in their world).
4. Play: a Verbos 1 step by taps upright (iPhone 15) to the summary, and sideways; Ouvir starts; a v4 save is unchanged
   after opening the Verbos world."""
import json
import sys

from helpers import Checker, game_page, wait_until
from test_upright import check_layout
from test_upright_more import PLAY_TAPS, START

E = "window.__estelar"

CONTENT = f"""() => {{ const E = {E}, V = E.VERBDATA, P = [], ids = new Set(), per = {{}};
  const low = s => s.toLowerCase();
  for (const it of V.ITEMS) {{
    const tag = it.id || JSON.stringify(it).slice(0, 40);
    if (!it.id || ids.has(it.id)) P.push(tag + ': missing or repeated id'); ids.add(it.id);
    if (!V.VERBS[it.v]) {{ P.push(tag + ': unknown verb ' + it.v); continue; }}
    if (!V.ORDER.includes(it.p)) {{ P.push(tag + ': unknown person ' + it.p); continue; }}
    if ((it.s.match(/\\{{_\\}}/g) || []).length !== 1) P.push(tag + ': needs exactly one {{_}}');
    if (!it.en || !it.en.trim()) P.push(tag + ': no English');
    const before = it.s.split('{{_}}')[0], words = low(before).split(/[^\\p{{L}}]+/u).filter(Boolean);
    if (it.subj) {{ if (!before.includes(it.subj)) P.push(tag + ': subject "' + it.subj + '" must come before the gap'); }}
    else {{ const own = V.PERSONS[it.p].pron.filter(w => words.includes(w));
      if (!own.length) P.push(tag + ': no ' + V.PERSONS[it.p].label + ' pronoun before the gap (or give subj)'); }}
    // a pronoun of another person before the gap (not an object pronoun like me / te) would make two answers possible
    for (const q of V.ORDER) if (q !== it.p) for (const w of V.PERSONS[q].pron) if (words.includes(w) && !(it.subj && it.subj.toLowerCase().split(' ').includes(w)))
      P.push(tag + ': "' + w + '" (' + V.PERSONS[q].label + ') before the gap');
    const ag = !!it.subj && /^a gente$/i.test(it.subj);
    if (ag !== !!it.ag) P.push(tag + ': a gente needs ag:1 (and only a gente)');
    if (it.p === 'nos' || /\\bnós\\b/i.test(it.s)) P.push(tag + ': we is a gente (AG)');
    if (it.ag && it.p !== 'ele') P.push(tag + ': a gente takes the ele form');
    if (/\\b(tu|vós)\\b/i.test(it.s)) P.push(tag + ': tu / vós are not taught');
    const forms = V.ORDER.map(p => E.conj(it.v, p));
    if (forms.some(f => !f) || new Set(forms).size !== 4) P.push(tag + ': the verb\\'s four forms must all differ: ' + forms.join(' · '));
    if (E.conj(it.v, it.p) !== forms[V.ORDER.indexOf(it.p)]) P.push(tag + ': answer mismatch');
    const f = E.vFormOf(it); per[f] = (per[f] || 0) + 1;
    if (!E.FORMS[f] || E.FORMS[f].kind !== 'verb') P.push(tag + ': no form ' + f);
    else if (it.use && (!V.USES[it.use] || V.USES[it.use].v !== it.v)) P.push(tag + ': use ' + it.use + ' is not a ' + it.v + ' use');
    else if (E.FORMS[f].v !== (V.VERBS[it.v].irr ? it.v : null) || E.FORMS[f].g !== (V.VERBS[it.v].irr ? null : it.v.slice(-2)))
      P.push(tag + ': form ' + f + ' belongs to another verb or group');  // e.g. the verb ir vs the -ir group
    const u = E.UNITS.find(x => x.id === it.u); if (!u) P.push(tag + ': unknown unit ' + it.u);
    else if (!u.forms.includes(f)) P.push(tag + ': unit ' + it.u + ' does not teach ' + f);
  }}
  const w = E.WORLDS.find(x => x.id === 'w-verbos');
  for (const u of w.units) for (const st of u.steps) for (const f of st.forms) {{
    if (!E.FORMS[f] || E.FORMS[f].kind !== 'verb') P.push(st.id + ': not a verb form ' + f);
    else if ((per[f] || 0) < 3) P.push(st.id + ': ' + f + ' has only ' + (per[f] || 0) + ' sentences'); }}
  for (const st of E.STEPS) if (st.unit.game === 'shooter' && E.worldOf(st.unit) !== w && st.forms.some(f => E.FORMS[f] && E.FORMS[f].kind === 'verb'))
    P.push(st.id + ': a verb form outside the Verbos world');
  return {{P, n: V.ITEMS.length, forms: Object.keys(per).length, units: w.units.map(u => u.id), soon: w.soon}}; }}"""

GEN = f"""(stepId) => {{ const E = {E}, V = E.VERBDATA, bad = [], kinds = {{}}; E.startRun('step', stepId);
  const pool = E.sess.poolFn(); let n = 0, rep = 0, hinted = 0, noHint = 0, last = null, keys = new Set();
  for (let i = 0; i < 600; i++) {{ const f = pool[i % pool.length], q = E.makeQuestion(f, pool, null); n++; keys.add(q.key);
    const tiles = q.scene.objs, right = tiles.filter(o => o.isT), all = V.ORDER.map(p => E.conj(q.vb.v, p));
    if (q.type !== 'comp' || tiles.some(o => o.kind !== 'pod')) bad.push('not word tiles: ' + q.full);
    if (right.length !== 1 || right[0].word !== q.ans || q.ans !== E.conj(q.vb.v, q.vb.p)) bad.push('right tile: ' + q.full);
    if (tiles.length < 3 || tiles.length > 4 || new Set(tiles.map(o => o.word)).size !== tiles.length) bad.push('tiles: ' + tiles.map(o => o.word));
    const se = E.FORMS[f].se, other = se && (q.vb.v === 'ser' ? 'estar' : 'ser');  // Verbos 7: the other verb is the question
    const allowed = se ? all.concat(V.ORDER.map(p => E.conj(other, p))) : all;
    if (tiles.some(o => !allowed.includes(o.word))) bad.push('a tile from another verb: ' + tiles.map(o => o.word));
    if (se && (V.USES[se].v !== q.vb.v || !tiles.some(o => o.word === E.conj(other, q.vb.p)))) bad.push('ser / estar: ' + q.full + ' ' + tiles.map(o => o.word));
    if (q.full !== (q.vb.it.s.replace('{{_}}', q.ans))) bad.push('full: ' + q.full);
    if (q.f !== f || E.vFormOf(q.vb.it) !== f) bad.push('form: ' + f + ' ' + q.key);
    if (q.vb.g && last && last === q.vb.v && pool.length > 1) rep++; last = q.vb.v;  // regular forms: a choice of verbs
    if (q.vb.it.ag && !tiles.some(o => o.word === E.conj(q.vb.v, 'nos'))) bad.push('a gente without the nós tile: ' + q.full);
    if (q.hinted) hinted++; if (!q.hint) noHint++; kinds[tiles.length] = (kinds[tiles.length] || 0) + 1; }}
  const why = E.friendly(E.makeQuestion(pool[0], pool, null)); E.quitRun();
  return {{bad: bad.slice(0, 6), n, rep, hinted, noHint, kinds, keys: keys.size, why}}; }}"""

ANSWER = f"""async (right) => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.meta.touchHinted = true; E.startRun('step', 'v1-praticar');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20);
  const q = E.G.q, att = () => Object.fromEntries(Object.entries(E.save.forms).map(([k, r]) => [k, r.att])), before = att(), o = E.G.objs.find(o => o.kind === 'pod' && !!o.isT === right);
  const r0 = Object.assign({{att: 0, cor: 0}}, E.save.forms[q.f]); E.answer(o, 'shot'); const r1 = E.save.forms[q.f] || {{}}, r = {{att: r1.att - r0.att, cor: r1.cor - r0.cor, m: r1.m}};
  const now = att(), after = Object.keys(now).filter(k => now[k] !== (before[k] || 0));
  const out = {{f: q.f, word: o.word, att: r.att, cor: r.cor, mem: !!r.m, newKeys: after, conf: Object.keys(E.save.conf), phase: E.G.phase}};
  E.quitRun(); return out; }}"""


def main():
    c = Checker("verbos")

    # 1. content + 2. generator
    with game_page() as (page, errors):
        r = page.evaluate(CONTENT)
        for p in r["P"]:
            c.ok(False, p)
        c.ok(r["n"] >= 30 and r["forms"] >= 4, f"verb sentences / forms: {r['n']} / {r['forms']}")
        c.ok(not r["soon"] and r["units"][:1] == ["v1"], f"the Verbos world should be open with its units: {r}")
        c.ok(page.evaluate(f"{E}.ALLFORMS.length") == 43 and page.evaluate(f"{E}.ALLFORMS.every(f => {E}.FORMS[f].kind !== 'verb')"),
             "ALLFORMS (u8, the campaign) should stay the 43 small words")
        for st in page.evaluate(f"{E}.WORLDS.find(w => w.id === 'w-verbos').units.flatMap(u => u.steps.map(s => s.id))"):
            g = page.evaluate(GEN, st)
            c.ok(not g["bad"], f"{st}: bad questions {g['bad']}")
            c.ok(g["rep"] == 0, f"{st}: the same verb twice in a row {g['rep']} times")
            c.ok(g["keys"] >= 4, f"{st}: too few different sentences: {g['keys']}")
            if "aprender" in st:
                c.ok(g["hinted"] == g["n"] and g["noHint"] == 0 and set(g["kinds"]) == {"3"}, f"{st}: Aprender = hinted, 3 tiles: {g}")
            if st.endswith("chefe"):
                c.ok(g["noHint"] == g["n"] and set(g["kinds"]) == {"4"}, f"{st}: the boss has no hint and 4 tiles: {g['kinds']}")
            if st.endswith("praticar"):
                why = g["why"]
                c.ok("Who?" in why and ("The rule" in why or "Ser or estar?" in why) and ("regular <b>-" in why or "irregular" in why or "Ser or estar?" in why) and "Why not the others?" in why,
                     f"Por quê? should name the subject, the rule and the other tiles: {why[:300]}")
        ag = page.evaluate(f"""(() => {{ const E = {E}; E.startRun('step', 'v3-praticar'); let q;
          for (let i = 0; i < 400; i++) {{ q = E.makeQuestion('vb:ar:gente', ['vb:ar:gente'], null); if (q.vb.it.ag) break; }}
          const w = E.friendly(q); E.quitRun(); return [q.vb.it.ag, w]; }})()""")
        c.ok(ag[0] and "a gente" in ag[1] and "is correct too" in ag[1] and "like <i>ele</i>" in ag[1], f"Por quê? for a gente should explain the ele form: {ag[1][:300]}")
        c.ok(not errors, f"JS errors: {errors}")

    # 2b. Verbos 7: a sentence where ser and estar both fit (also:1): the other one counts for the run, not for memory
    with game_page() as (page, errors):
        page.evaluate(START, "v7-praticar")
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, key = 'se:jeito'; let q, other = null;
          for (let i = 0; i < 500; i++) {{ const x = E.genVerb(key); if (x.vb.it.id === 'v7-jeito-6') q = x; else if (!x.vb.it.also) other = x; if (q && other) break; }}
          const est = q.scene.objs.find(o => o.word === 'estão'), no = q.scene.objs.find(o => o.word !== 'estão' && !o.isT);
          const oe = E.conj('estar', other.vb.p), rules = [E.isVariant(q, est), E.isVariant(q, no), E.isVariant(other, {{fit: oe, isT: false}})];
          q.scene.objs.forEach(o => {{ o.r = 30; o.dead = false; o.done = false; }});
          Object.assign(q, {{hits: 0, firstRt: null, limit: Infinity, t0: E.G.q.t0}}); E.G.q = q; E.G.objs = q.scene.objs; E.G.phase = 'active';
          const before = JSON.stringify([S.forms[key] || null, S.conf]); E.answer(est, 'shot', est.x);
          return {{rules, same: before === JSON.stringify([S.forms[key] || null, S.conf]), phase: E.G.phase, log: S.log.slice(-1)[0], fb: document.querySelector('#fb').innerText, why: E.friendly(q)}}; }})()""")
        c.ok(r["rules"] == [True, False, False], f"isVariant on ser / estar: {r['rules']}")
        c.ok(r["same"] and r["phase"] == "resolved" and r["log"]["r"] == "variant", f"estão should be right for the run and change no memory: {r}")
        c.ok("também vale" in r["fb"] and "also fine" in r["why"], f"the feedback should say estão is fine too: {r['fb']}")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. memory and pools
    with game_page() as (page, errors):
        ok = page.evaluate(ANSWER, True)
        c.ok(ok["f"].startswith("vb:ar:") and ok["att"] == 1 and ok["cor"] == 1 and ok["mem"] and ok["newKeys"] == [ok["f"]],
             f"a right answer should record on its verb form only: {ok}")
        bad = page.evaluate(ANSWER, False)
        c.ok(bad["att"] == 1 and bad["cor"] == 0 and bad["phase"] == "retry" and f"{bad['f']}>{bad['word']}" in bad["conf"],
             f"a wrong tile should be a language error with the confusion saved: {bad}")
        pools = page.evaluate(f"""(() => {{ const E = {E}, vb = f => E.FORMS[f] && E.FORMS[f].kind === 'verb';
          for (const f of E.VFORMS.concat(E.ALLFORMS)) {{ const r = E.save.forms[f] || (E.save.forms[f] = {{att:0,cor:0,box:0,hist:[],rtSum:0,rtN:0}}); r.att = 3; r.hist = [0,0,1]; }}
          const out = {{}};
          for (const id of ['u8-revisar','u8-chefe','u7-chefe','v1-revisar','v1-chefe']) out[id] = E.stepPool(E.STEP[id]).filter(f => vb(f) !== id.startsWith('v')).length;
          return out; }})()""")
        c.ok(all(n == 0 for n in pools.values()), f"Revisar / Chefe pools should stay in their world: {pools}")
        c.ok(not errors, f"JS errors: {errors}")

    # AG: the retired nós memory stays in an old save, unused; a gente starts as new
    with game_page() as (page, errors):
        r = page.evaluate(f"""(() => {{ const E = {E}, S = E.save, past = Date.now() - 9e7;
          E.completeStep(E.STEP['v1-praticar'], 10, 10); const stars = JSON.stringify(S.trail), xp = S.trail.xp;
          for (const k of ['vb:ar:nos', 'pr:nos', 'pr:conosco']) S.forms[k] = {{att: 6, cor: 6, box: 4, hist: [1,1,1], rtSum: 9, rtN: 6, m: {{ivl: 2.5, due: past, streak: 3, lapses: 0, last: past - 9e7, relearn: 0}}}};
          S.conf['vb:ar:nos>falo'] = 3;
          const old = JSON.stringify(S.forms); E.showScreen('dash'); E.openWorld('w-verbos');
          const out = {{due: E.dueForms('shooter'), kept: JSON.stringify(S.forms) === old, stars: JSON.stringify(S.trail) === stars, g: !!(S.forms['vb:ar:gente'] || {{}}).att}};
          E.startRun('step', 'v1-revisar'); out.pool = E.sess.poolFn(); E.quitRun(); return out; }})()""")
        c.ok(not r["due"] and r["kept"] and r["stars"] and not r["g"] and r["pool"] and not any(f.endswith(":nos") for f in r["pool"]), f"old nós memory: {r}")
        c.ok(not errors, f"old nós memory JS errors: {errors}")

    # Jogar's order across worlds: the A1 verb units come right after Unidade 6 (badges never go down along UNITS)
    with game_page() as (page, errors):
        nxt = page.evaluate(f"""(() => {{ const E = {E};
          for (const id of ['u1','u2','u3','u4','u5','u6']) for (const st of E.UNITS.find(u => u.id === id).steps) E.completeStep(st, 10, 10);
          return E.nextStep('shooter').unit.id; }})()""")
        c.ok(nxt == "v1", f"after Unidade 6 the Atirador's next step should be Verbos 1: {nxt}")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. play upright and sideways; the save is untouched by opening the world
    ph = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
    with game_page(**ph) as (page, errors):
        for st in ["v1-aprender-1", "v1-ouvir", "v1-chefe"]:
            c.ok(page.evaluate(START, st) == "active", f"upright {st}: the run did not start")
            L = check_layout(c, page, f"upright {st}")
            c.ok(not L["rot"] and L["state"] == "play", f"upright {st}: should play upright")
            page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "v1-praticar")
        r = page.evaluate(PLAY_TAPS)
        c.ok(r["summary"] and r["taps"] >= 10, f"a Verbos step played by taps upright should end on the summary: {r}")
        c.ok(not errors, f"upright JS errors: {errors}")
    with game_page(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3) as (page, errors):
        c.ok(page.evaluate(START, "v1-praticar") == "active", "sideways: the run did not start")
        r = page.evaluate(PLAY_TAPS)
        c.ok(r["summary"], f"sideways: a Verbos step by taps should end on the summary: {r}")
        c.ok(not errors, f"sideways JS errors: {errors}")
    with game_page() as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-praticar'], 9, 10); }})()")
        before = page.evaluate("localStorage.getItem('estelar_pt_v1')")
        page.evaluate(f"{E}.openWorld('w-verbos')")
        c.ok(page.evaluate(f"{E}.mapUnit") == "v1" and "VERBOS" in page.inner_text("#mapname"), "the Verbos world should open on Verbos 1")
        page.evaluate(f"{E}.showScreen('dash')")
        c.ok("-ar · eu → -o" in page.inner_text("#dash"), "the dashboard should list the verb forms")
        c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == before, "opening the Verbos world should not change the save")
        c.ok(json.loads(before)["trail"]["steps"]["u2-praticar"]["stars"] == 2, "stars kept")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
