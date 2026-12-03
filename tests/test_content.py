"""Content validation: catches typos when adding sentences to content/shooter-pt.js or steps to content/trail.js."""
import sys

from helpers import Checker, game_page

CHECK_JS = r"""
() => {
  const C = window.ESTELAR_CONTENT.shooter, E = window.__estelar, P = [];
  const nounOk = n => { if (!C.NOUNS[n]) P.push(`unknown noun "${n}"`); };
  const ids = new Set();
  for (const fr of C.FRAMES) {
    if (ids.has(fr.id)) P.push(`duplicate frame id ${fr.id}`); ids.add(fr.id);
    if (!fr.t.includes('{X}') || !fr.t.includes('{N}')) P.push(`frame ${fr.id}: needs {X} and {N}`);
    if (!fr.en || !fr.note) P.push(`frame ${fr.id}: missing English or note`);
    if (!['', 'em', 'de', 'por'].includes(fr.p)) P.push(`frame ${fr.id}: bad preposition ${fr.p}`);
    if (fr.bad.includes(fr.p)) P.push(`frame ${fr.id}: its own preposition is listed as wrong`);
    fr.nouns.forEach(nounOk);
  }
  for (const it of C.NEUTRAL) {
    if (!E.FORMS[it.a]) P.push(`neutral item "${it.t}": unknown form ${it.a}`);
    if (it.t.split('___').length !== 2) P.push(`neutral item "${it.t}": needs exactly one ___`);
    if (!it.en) P.push(`neutral item "${it.t}": missing English`);
  }
  for (const it of C.PREPITEMS) {
    if (!['em', 'de', 'por', 'para'].includes(it.a)) P.push(`prep item "${it.t}": bad answer ${it.a}`);
    if (it.t.split('___').length !== 2) P.push(`prep item "${it.t}": needs exactly one ___`);
  }
  const tpls = [...Object.values(C.INSTR_DEM).flat(), ...Object.values(C.INSTR_NEU), ...Object.values(C.INSTR_ART).flat()];
  for (const t of tpls) {
    if (!t.t.includes('{X}')) P.push(`instruction "${t.t}": needs {X}`);
    if (!['shoot', 'touch'].includes(t.act)) P.push(`instruction "${t.t}": bad act ${t.act}`);
    if (t.nouns) Object.values(t.nouns).flat().forEach(nounOk);
  }
  C.SHOOTNOUNS.forEach(nounOk);
  for (const [n, N] of Object.entries(C.NOUNS)) if (!['m', 'f'].includes(N.g)) P.push(`noun ${n}: gender must be m or f`);
  // every level form is a known structure and can produce a question
  for (const L of C.LEVELS) for (const f of L.batches.flat()) if (!E.FORMS[f]) P.push(`level ${L.n}: unknown form ${f}`);
  const forms = Object.keys(E.FORMS);
  for (const f of forms) {
    const F = E.FORMS[f];
    if (F.kind === 'verb' || F.kind === 'noun' || F.kind === 'poss') continue;  // Verbos / Coisas / De quem é?: test_verbos / test_nouns / test_possess
    if (F.kind === 'prep') { if (!C.PREPITEMS.some(i => i.a === f)) P.push(`no sentence for ${f}`); continue; }
    if (C.BASES[F.b].g === 'n') { if (!C.NEUTRAL.some(i => i.a === f)) P.push(`no neutral sentence for ${f}`); continue; }
    const pl = !!C.BASES[F.b].pl, g = C.BASES[F.b].g;
    const ok = C.FRAMES.some(fr => fr.p === F.p && !(pl && fr.noPl) && fr.nouns.some(n => C.NOUNS[n] && C.NOUNS[n].g === g && (!pl || C.NOUNS[n].pl)));
    if (!ok) P.push(`no frame can produce ${f}`);
  }
  // trail: unique step ids, known step types, known forms, every unit ends in a boss, every form is taught
  const T = window.ESTELAR_CONTENT.trail, sids = new Set(), taught = new Set();
  const FIELDS = { hint: ['auto', 'easy', 'none'], pool: ['step', 'review', 'boss'], mode: [null, 'audio'] };
  for (const u of T.UNITS) {
    if (u.level != null && !C.LEVELS[u.level - 1]) P.push(`unit ${u.id}: unknown level ${u.level}`);
    if (!u.steps.length || !T.STEP_TYPES[u.steps[u.steps.length - 1].type].boss) P.push(`unit ${u.id}: must end with a boss step`);
    for (const st of u.steps) {
      if (sids.has(st.id)) P.push(`duplicate step id ${st.id}`); sids.add(st.id);
      const ty = T.STEP_TYPES[st.type];
      if (!ty) { P.push(`step ${st.id}: unknown type ${st.type}`); continue; }
      const m = { ...ty, ...st };
      for (const k in FIELDS) if (!FIELDS[k].includes(m[k])) P.push(`step ${st.id}: bad ${k} ${m[k]}`);
      if (!(m.n >= 4 && m.n <= 20)) P.push(`step ${st.id}: question count ${m.n} out of range`);
      if (m.opts != null && ![3, 4].includes(m.opts)) P.push(`step ${st.id}: opts must be 3 or 4`);
    }
  }
  for (const st of E.STEPS) {
    for (const f of st.forms) { if (!(st.unit.game === 'objects' ? E.OBJ[f] : E.FORMS[f])) P.push(`step ${st.id}: unknown ${st.unit.game} form ${f}`); taught.add(f); }
    if (!(st.write >= 0 && st.write <= 1)) P.push(`step ${st.id}: write must be 0-1`);
    if (st.bubbles != null && !(st.bubbles >= 4 && st.bubbles <= 16)) P.push(`step ${st.id}: bubbles must be 4-16`);
    if (st.unit.game === 'objects' && !['step', 'boss'].includes(st.pool)) P.push(`step ${st.id}: objects units support pool 'step' or 'boss'`);
  }
  // everyday objects (content/objects-pt.js)
  const O = window.ESTELAR_CONTENT.objects;
  for (const [w, o] of Object.entries(O.OBJECTS)) {
    if (!['m', 'f'].includes(o.g)) P.push(`object ${w}: gender must be m or f`);
    if (!o.en || !o.icon) P.push(`object ${w}: needs en and icon`);
    if (!taught.has('v:' + w)) P.push(`object ${w} is not on the trail`);
  }
  // N: one picture, one word (an emoji shared by two words would make a Carga order ambiguous)
  const icons = {};
  for (const [w, o] of Object.entries(O.OBJECTS)) { if (icons[o.icon]) P.push(`objects ${icons[o.icon]} and ${w} share the picture ${o.icon}`); icons[o.icon] = w; }
  for (const T of O.ORDERS) if (T.t.split('{X}').length !== 2 || !T.en.includes('{n}')) P.push(`object order "${T.t}": needs one {X} and {n} in English`);
  for (const f of forms) if (!taught.has(f)) P.push(`form ${f} is not on the trail`);
  const CEFR_RANGE = /^(A1|A2|B1|B2)(–(A1|A2|B1|B2))?$/;
  // worlds (W), both courses: every grammar unit in exactly one world, in UNITS order; cargo units in none (they follow
  // their host); a future world (soon) has no units and its own cefr; group units belong to their world; ids unique
  for (const [tag, TT] of [['pt', T], ['en', window.ESTELAR_PACKS.en.trail]]) {
    const W = TT.WORLDS || [], seen = new Set();
    if (!W.length) P.push(`${tag}: WORLDS is empty`);
    if (TT.SECTORS) P.push(`${tag}: SECTORS was replaced by WORLDS`);
    const inW = W.flatMap(w => w.units || []), grammar = TT.UNITS.filter(u => !u.side && (u.game || 'shooter') === 'shooter').map(u => u.id);
    for (const id of grammar) if (inW.filter(x => x === id).length !== 1) P.push(`${tag}: unit ${id} must be in exactly one world`);
    for (const id of inW) if (!grammar.includes(id)) P.push(`${tag}: world lists ${id}, which is not a grammar unit`);
    for (const w of W) {
      if (!w.id || seen.has(w.id)) P.push(`${tag}: world ids must be unique (${w.id})`); seen.add(w.id);
      if (!w.name || typeof w.line !== 'string') P.push(`${tag}: world ${w.id} needs a name and a line`);
      const ord = (w.units || []).map(id => grammar.indexOf(id));
      if (ord.some((x, i) => i && x < ord[i - 1])) P.push(`${tag}: world ${w.id} must list its units in UNITS order`);
      if (w.soon && ((w.units || []).length || !CEFR_RANGE.test(w.cefr || ''))) P.push(`${tag}: future world ${w.id}: no units and a cefr range like A1–B1`);
      if (!w.soon && !(w.units || []).length) P.push(`${tag}: world ${w.id} has no units (mark it soon)`);
      for (const g of w.groups || []) for (const id of g.units) if (!(w.units || []).includes(id)) P.push(`${tag}: group ${g.name} lists ${id}, not in world ${w.id}`);
    }
  }
  for (const u of T.UNITS) if ((u.game || 'shooter') === 'shooter' && !u.look) P.push(`unit ${u.id}: grammar units need a planet look`);
  // level badges (H1): every unit has one; levels never go down along the path
  const CEFR = ['A1', 'A2', 'B1'];
  for (const u of T.UNITS) if (!CEFR.includes(u.cefr)) P.push(`unit ${u.id}: cefr must be A1, A2 or B1, got ${u.cefr}`);
  for (let i = 1; i < T.UNITS.length; i++) if (CEFR.indexOf(T.UNITS[i].cefr) < CEFR.indexOf(T.UNITS[i - 1].cefr)) P.push(`unit ${T.UNITS[i].id}: level badge lower than the unit before it`);
  if (!(T.RECOMMEND && Number.isInteger(T.RECOMMEND.reviewDue) && T.RECOMMEND.reviewDue >= 1)) P.push('RECOMMEND.reviewDue must be a whole number >= 1');
  for (let i = 1; i < T.RANKS.length; i++) if (T.RANKS[i].xp <= T.RANKS[i - 1].xp) P.push(`rank ${T.RANKS[i].name}: XP must increase`);
  return { problems: P, nForms: forms.filter(f => !['verb', 'noun', 'poss'].includes(E.FORMS[f].kind)).length };
}
"""


# Exactly one right tile (2026-12-03): what the sentence questions really offer, with 4 tiles (Chefe), also for a player
# whose old confusion records put every unfair tile first.
FAIR_JS = r"""
() => {
  const C = window.ESTELAR_CONTENT.shooter, E = window.__estelar, P = new Set(), PREPS = ['em', 'de', 'por', 'para'], N3 = ['isso', 'isto', 'aquilo'];
  const split = w => { for (const p of ['', 'n', 'd']) for (const b of N3) if (p + b === w) return [p, b]; return null; };
  const neu = [...new Set(C.NEUTRAL.map(i => i.a))], seenCue = new Set(), seenPrep = new Set();
  for (const it of C.NEUTRAL) for (const b of it.cue || []) {
    if (!N3.includes(b) || it.a.endsWith(b)) P.add(`"${it.t}": bad cue ${b}`);
    if (b === 'aquilo' ? !/\baqui\b/.test(it.t) : true) P.add(`"${it.t}": nothing in it rules out ${b}`); }
  for (const it of C.PREPITEMS) {
    if (!Array.isArray(it.bad) || it.bad.length < 2) P.add(`"${it.t}": needs at least 2 wrong prepositions`);
    if ((it.bad || []).some(b => !PREPS.includes(b) || b === it.a)) P.add(`"${it.t}": bad wrong preposition`); }
  // second right answers found by the audit: never offered
  const ALSO = {'Um copo ___ água, por favor.': ['para'], 'O livro foi escrito ___ Machado de Assis.': ['para'], 'Ligue ___ mim amanhã.': ['por'],
    'Este presente é ___ você.': ['de'], 'Eu sou ___ Salvador.': ['por'], 'Vamos ___ a praia!': ['em'], 'Paguei vinte reais ___ esse livro.': ['em']};
  for (const t in ALSO) { const it = C.PREPITEMS.find(i => i.t === t); if (!it) P.add('no item ' + t); else for (const w of ALSO[t]) if (it.bad.includes(w)) P.add(`"${t}": ${w} also fits`); }
  E.startRun('step', 'u7-chefe'); let n = 0;
  if (E.sess.cfg.opts !== 4) P.add('the boss should ask for 4 tiles');
  for (const unfair of [false, true]) for (const f of [...neu, ...PREPS]) {
    if (unfair) for (const w of [...neu, ...PREPS]) if (w !== f) E.save.conf[f + '>' + w] = 99;
    for (let i = 0; i < 150; i++) { const q = E.genComp(f), ws = q.scene.objs.map(o => o.word), t = q.key.slice(2); n++;
      if (new Set(ws).size !== ws.length || ws.length < 3) P.add(`"${t}": tiles ${ws}`);
      if (q.scene.objs.filter(o => o.isT).length !== 1) P.add(`"${t}": right tiles ${ws}`);
      if (PREPS.includes(f)) { const it = C.PREPITEMS.find(x => x.t === t); if (ws.some(w => w !== f && !it.bad.includes(w))) P.add(`"${t}": unsafe tile in ${ws}`); seenPrep.add(t); continue; }
      const it = C.NEUTRAL.find(x => x.t === t && x.a === f), [p, b] = split(f);
      if (ws.length !== 4) P.add(`"${t}": not enough wrong tiles: ${ws}`);
      for (const w of ws) { const x = split(w); if (!x || w === f) continue;
        const far = (x[1] === 'aquilo') !== (b === 'aquilo');
        if (x[0] === p && far) { if ((it.cue || []).includes(x[1])) seenCue.add(t); else P.add(`"${t}": ${w} also fits (answer ${f})`); } } } }
  E.quitRun();
  return {problems: [...P], n, cues: seenCue.size, preps: seenPrep.size, total: C.PREPITEMS.length};
}
"""


def main():
    c = Checker("content")
    with game_page() as (page, errors):
        r = page.evaluate(CHECK_JS)
        for p in r["problems"]:
            c.ok(False, p)
        c.ok(r["nForms"] == 43, f"expected 43 small-word forms (Verbos forms apart), got {r['nForms']}")
        c.ok(not errors, f"JS errors: {errors}")
    with game_page() as (page, errors):
        r = page.evaluate(FAIR_JS)
        for p in r["problems"]:
            c.ok(False, p)
        c.ok(r["cues"] == 3, f"aquilo should still be a wrong tile beside aqui (3 sentences), got {r['cues']}")
        c.ok(r["preps"] == r["total"], f"not every preposition sentence came up: {r}")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
