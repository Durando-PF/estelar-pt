"""The shooter says what to do and shows what it says (owner, Unit 1 feedback, 2026-11-30).
1. Fill the gap: no sentence orders the opposite of shooting; answers are always word pods; the panel says
   "Complete a frase: atire na palavra" (hint kept beside it; nothing while Ouvir hides the text).
2. Instructions: zone labels are in the target's gender (essa / esta / aquela, isso / isto / aquilo); the panel shows
   the action (shoot / fly to the target / fly to the energy) except in Chefe (no hints) and while the text is hidden.
3. Pictures: base has its own drawing (not the station's), and drawing it works.
4. Direction en: the labels are translated.
5. Words only (owner, 2026-12-01): every Atirador question is a gap with word answers, in every step of both
   courses, whatever the old orders setting says and in Ouvir too. The order generators (2, 3) are kept for Estação
   and still tested directly."""
import sys

from playwright.sync_api import sync_playwright

from helpers import PAGE, Checker, game_page

E = "window.__estelar"
REMOVED = ["Não toque", "Saia ", "Se afaste", "Cuide ", "Proteja", "Não faça"]
GAP = "Complete a frase: atire na palavra"
CUES = {"shoot": "🎯 Atire no alvo", "touch": "🚀 Voe até o alvo", "orb": "🚀 Voe até a energia"}
QUIET = f"""() => {{ const E = {E}; E.ST.rec = 0; E.ST.adv = 'manual';
  if (!E.TTS.voices.length) E.TTS.voices.push({{name: 'Teste', lang: 'pt-BR'}});
  speechSynthesis.speak = u => setTimeout(() => u.onstart && u.onstart(), 30); speechSynthesis.cancel = () => {{}}; }}"""
START = f"""async (id) => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', id); for (let i = 0; i < 200 && E.G.phase !== 'active'; i++) await s(20); return E.G.phase; }}"""
# show a question of the wanted type in the running step (same panel code as the run)
SHOW = f"""(type) => {{ const sceneFor = f => {{ const T = window.ESTELAR_CONTENT.shooter.TOPICS[FORMS[f].topic];
    return T && T.scene && T.scene.words[FORMS[f].w] ? genScene(f) : null; }}; const E = {E}, forms = Object.keys(E.FORMS).filter(f => !E.isObj(f));
  const pool = E.sess.poolFn(); for (let i = 0; i < 400; i++) {{
    const f = pool[i % pool.length], q = type === 'instr' ? (typeof GAPS !== 'undefined' && GAPS ? sceneFor(f) : (canInstr(f, pool) ? E.genInstr(f, pool) : null))
      : E.makeQuestion(f, pool, null); if (!q) continue;
    if (q.type === type) {{ E.G.q = q; E.renderPanel('ask'); return true; }} }} return false; }}"""
PANEL = f"""() => {{ const q = {E}.G.q, orb = q.scene.objs.some(o => o.kind === 'orb' && o.isT);
  return {{type: q.type, act: orb ? 'orb' : q.scene.act, hint: q.hint, qt: document.querySelector('#qtext').innerText,
    qh: document.querySelector('#qhint').innerText}}; }}"""


def run(c):
    # 1 + 2 + 3: generated questions for every pt grammar form
    with game_page() as (page, errors):
        page.evaluate(QUIET)
        page.evaluate(START, "u1-praticar")
        r = page.evaluate(f"""() => {{ const E = {E}, forms = Object.keys(E.FORMS).filter(f => !E.isObj(f));
          const out = {{bad: [], nonPod: [], noComp: [], zl: [], base: 0, baseKinds: [], instr: 0}}, comp = {{}};
          const BASES = {{essa: 'f', esse: 'm', isso: 'n', esta: 'f', este: 'm', isto: 'n', aquela: 'f', aquele: 'm', aquilo: 'n'}};
          const want = {{f: ['aquela', 'essa', 'esta'], m: ['aquele', 'esse', 'este'], n: ['aquilo', 'isso', 'isto']}};
          for (const f of forms) for (let i = 0; i < 120; i++) {{
            const q = i % 2 ? E.makeQuestion(f, forms, null) : (canInstr(f, forms) ? E.genInstr(f, forms) : E.makeQuestion(f, forms, null));
            if (q.type === 'comp') {{ comp[f] = 1;
              if ({REMOVED!r}.some(w => q.full.includes(w))) out.bad.push(q.full);
              if (q.scene.objs.some(o => o.kind !== 'pod')) out.nonPod.push(q.full); }}
            if (q.type === 'instr' && q.scene.zones) {{ out.instr++;
              const g = Object.entries(BASES).find(([b]) => E.FORMS[f].b === b);
              const labs = (q.scene.zl || []).map(([z, l]) => l.split(' · ')[1]);
              if (g && labs.join() !== want[g[1]].join()) out.zl.push(f + ': ' + labs.join(' / ')); }}
            for (const o of q.scene.objs) if (o.noun === 'base') {{ out.base++; if (o.kind !== 'base') out.baseKinds.push(o.kind); }} }}
          out.noComp = forms.filter(f => !comp[f]); return out; }}""")
        c.ok(not r["bad"], f"gap sentences that contradict shooting: {r['bad'][:4]}")
        c.ok(not r["nonPod"], f"gap answers not drawn as pods: {r['nonPod'][:4]}")
        c.ok(not r["noComp"], f"forms left without gap sentences: {r['noComp']}")
        c.ok(r["instr"] > 50 and not r["zl"], f"zone labels not in the target's gender ({r['instr']} scenes): {r['zl'][:4]}")
        c.ok(r["base"] > 0 and not r["baseKinds"], f"base should use its own drawing: {r['base']} / {r['baseKinds'][:3]}")
        # drawing a base works (a frame with one on screen, no errors)
        drew = page.evaluate(f"""async () => {{ const E = {E}, s = ms => new Promise(r => setTimeout(r, ms));
          for (let i = 0; i < 400; i++) {{ const q = E.genInstr('essa', ['essa', 'nessa', 'dessa']);
            if (q.scene.objs.some(o => o.noun === 'base')) {{ E.G.q = q; E.G.objs = q.scene.objs.map(o => Object.assign(o, {{
              x: o.x || 640, y: 300, r: 44, sc: 1, ang: 0, bob: 0, alpha: 1, flash: 0}})); await s(200); return true; }} }} return false; }}""")
        c.ok(drew, "no question with a base to draw")
        c.ok(not errors, f"JS errors: {errors}")

    # panel: gap label and action cue in real Unit 1 runs; none in Chefe; none while Ouvir hides the text
    with game_page() as (page, errors):
        page.evaluate(QUIET)
        for step in ["u1-aprender", "u1-praticar", "u1-revisar"]:
            c.ok(page.evaluate(START, step) == "active", f"{step} did not start")
            for typ in ["comp", "instr"]:
                if not page.evaluate(SHOW, typ):
                    c.ok(False, f"{step}: no {typ} question"); continue
                p = page.evaluate(PANEL)
                if typ == "comp":
                    c.ok(GAP in p["qh"] and not any(v in p["qh"] for v in CUES.values()), f"{step}: gap panel: {p}")
                    c.ok(not p["hint"] or p["hint"] in p["qh"], f"{step}: hint lost beside the label: {p}")
                else:
                    c.ok(CUES[p["act"]] in p["qh"] and GAP not in p["qh"], f"{step}: action cue should be {CUES[p['act']]}: {p}")
            page.evaluate(f"{E}.quitRun()")
        # every action gets its own cue
        seen = page.evaluate(f"""() => {{ const E = {E}, s = new Set(); E.startRun('step', 'u1-praticar');
          for (let i = 0; i < 300; i++) {{ const q = E.genInstr(['essa', 'nessa', 'dessa'][i % 3], ['essa', 'nessa', 'dessa']);
            if (q.type !== 'instr') continue; E.G.q = q; E.renderPanel('ask');
            s.add(document.querySelector('#qhint').innerText.split(' (')[0]); }} E.quitRun(); return [...s].sort(); }}""")
        c.ok(sorted(CUES.values()) == seen, f"each action should show its cue: {seen}")
        page.evaluate(START, "u1-chefe")
        if page.evaluate(SHOW, "instr"):
            p = page.evaluate(PANEL)
            c.ok(not any(v in p["qh"] for v in CUES.values()), f"Chefe should show no action cue: {p}")
        page.evaluate(f"{E}.quitRun()")
        for _ in range(4):
            page.evaluate(START, "u1-ouvir")
            p = page.evaluate(PANEL)
            c.ok("Ouça" in p["qt"] and GAP not in p["qh"] and not any(v in p["qh"] for v in CUES.values()),
                 f"Ouvir with the text hidden should show no label or cue: {p}")
            page.evaluate(f"{E}.quitRun()")
        c.ok(not errors, f"JS errors: {errors}")

    # direction en: the labels are translated
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1280, "height": 720})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.route("http*://**", lambda r: r.abort())
        page.goto(PAGE + "?lang=en")
        page.evaluate("localStorage.clear()")
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(QUIET)
        page.evaluate(START, "en-u1-learn-1")
        got = page.evaluate(SHOW, "comp") and page.evaluate(PANEL)
        c.ok(got and "Complete the sentence: shoot the word" in got["qh"], f"en gap label not translated: {got}")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "en-u4-learn-1")  # this / that: orders in zones
        cue = page.evaluate(SHOW, "instr") and page.evaluate(PANEL)
        c.ok(cue and any(v in cue["qh"] for v in ["Shoot the target", "Fly to the target", "Fly to the energy"]),
             f"en action cue not translated: {cue}")
        c.ok(not errs, f"en JS errors: {errs}")
        b.close()


WORDS = f"""() => {{ const E = {E}, out = {{n: 0, other: []}}; E.save.settings.mix = 1;
  for (const mode of ['both', 'audio']) {{ E.ST.mode = mode;
    for (const st of E.STEPS.filter(s => s.unit.game === 'shooter')) {{ E.startRun('step', st.id);
      for (let i = 0; i < 25; i++) {{ const pool = E.sess.poolFn(), q = E.makeQuestion(pool[i % pool.length], pool, null); out.n++;
        if (q.type !== 'comp' || q.scene.objs.some(o => o.kind !== 'pod')) out.other.push(st.id + ' ' + mode + ': ' + q.type); }}
      E.quitRun(); }} }}
  E.ST.mode = 'both'; return out; }}"""


def words_only(c):
    with game_page() as (page, errors):
        page.evaluate(QUIET)
        r = page.evaluate(WORDS)
        c.ok(r["n"] > 500 and not r["other"], f"pt Atirador should ask only gap questions ({r['n']}): {r['other'][:4]}")
        c.ok(not page.evaluate("!!document.querySelector('#o-mix')"), "the orders / gaps setting should be gone")
        c.ok(not errors, f"JS errors: {errors}")
    with game_page({"estelar_dir": "en"}) as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(QUIET)
        r = page.evaluate(WORDS)
        c.ok(r["n"] > 200 and not r["other"], f"en Shooter should ask only gap questions ({r['n']}): {r['other'][:4]}")
        c.ok(not errors, f"en JS errors: {errors}")


def main():
    c = Checker("consistency")
    run(c)
    words_only(c)
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
