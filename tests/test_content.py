"""Content validation: catches typos when adding sentences to content/shooter-pt.js."""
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
    if (F.kind === 'prep') { if (!C.PREPITEMS.some(i => i.a === f)) P.push(`no sentence for ${f}`); continue; }
    if (C.BASES[F.b].g === 'n') { if (!C.NEUTRAL.some(i => i.a === f)) P.push(`no neutral sentence for ${f}`); continue; }
    const pl = !!C.BASES[F.b].pl, g = C.BASES[F.b].g;
    const ok = C.FRAMES.some(fr => fr.p === F.p && !(pl && fr.noPl) && fr.nouns.some(n => C.NOUNS[n] && C.NOUNS[n].g === g && (!pl || C.NOUNS[n].pl)));
    if (!ok) P.push(`no frame can produce ${f}`);
  }
  return { problems: P, nForms: forms.length };
}
"""


def main():
    c = Checker("content")
    with game_page() as (page, errors):
        r = page.evaluate(CHECK_JS)
        for p in r["problems"]:
            c.ok(False, p)
        c.ok(r["nForms"] == 43, f"expected 43 word forms, got {r['nForms']}")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
