"""Directions (L1, docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md): the page plays 'pt' (English speakers learning
Portuguese, the original game) or 'en' (Portuguese speakers learning English, behind ?lang=en until release).
Each direction has its own save key; playing one never reads or writes the other's save."""
import json
import sys

from helpers import PAGE, Checker, game_page, wait_until

PT, EN = "estelar_pt_v1", "estelar_en_v1"


def state(page):
    return page.evaluate("""({dir: window.ESTELAR_DIR, key: window.__estelar.SV.KEY, title: document.title,
        lang: document.documentElement.lang, xp: window.__estelar.save.player.xp,
        hasShooter: !!window.ESTELAR_CONTENT.shooter})""")


def go(page, query=""):
    page.goto(PAGE + query)
    page.wait_for_function("window.__estelar !== undefined")


def main():
    c = Checker("test_directions")
    with game_page() as (page, errors):
        # 1. Default: the original Portuguese game, its old save key, title unchanged.
        s = state(page)
        c.ok(s["dir"] == "pt" and s["key"] == PT, f"default should be pt with key {PT}: {s}")
        c.ok(s["title"] == "Estelar: Português" and s["lang"] == "pt-BR", f"pt title / lang changed: {s}")
        page.evaluate("window.__estelar.save.player.xp = 777; save()")
        pt_raw = page.evaluate(f"localStorage.getItem('{PT}')")
        c.ok(pt_raw and json.loads(pt_raw)["player"]["xp"] == 777, "pt save not written")

        # 2. ?lang=en: own save (fresh), English title, the game still loads; the pt save is untouched.
        go(page, "?lang=en")
        s = state(page)
        c.ok(s["dir"] == "en" and s["key"] == EN, f"?lang=en should use key {EN}: {s}")
        c.ok(s["title"] == "Estelar: English" and s["lang"] == "en", f"en title / lang: {s}")
        c.ok(s["xp"] == 0, f"en should start a fresh save, got xp {s['xp']}")
        c.ok(s["hasShooter"], "en pack should borrow the parts it does not have yet (L1)")
        page.evaluate("window.__estelar.save.player.xp = 55; save()")
        c.ok(page.evaluate(f"localStorage.getItem('{PT}')") == pt_raw, "playing en changed the pt save")
        en_raw = page.evaluate(f"localStorage.getItem('{EN}')")
        c.ok(en_raw and json.loads(en_raw)["player"]["xp"] == 55, "en save not written under its own key")

        # 3. Back to the plain address: pt progress as it was; the en save is kept.
        go(page)
        s = state(page)
        c.ok(s["dir"] == "pt" and s["xp"] == 777, f"pt progress after visiting en: {s}")
        c.ok(page.evaluate(f"localStorage.getItem('{EN}')") == en_raw, "en save lost after returning to pt")
        c.ok(page.evaluate(f"localStorage.getItem('{PT}')") == pt_raw, "pt save changed by reopening")

        # 4. Unknown ?lang → pt. The saved choice (written from L6 on) is honoured; ?lang wins over it.
        go(page, "?lang=xx")
        c.ok(state(page)["dir"] == "pt", "unknown ?lang should fall back to pt")
        page.evaluate("localStorage.setItem('estelar_dir', 'en')")
        go(page)
        c.ok(state(page)["dir"] == "en", "saved choice 'en' should open en")
        go(page, "?lang=pt")
        c.ok(state(page)["dir"] == "pt", "?lang=pt should win over the saved choice")
        page.evaluate("localStorage.setItem('estelar_dir', 'klingon')")
        go(page)
        c.ok(state(page)["dir"] == "pt", "a bad saved choice should fall back to pt")

        # 5. No backups or extra keys were made along the way.
        keys = page.evaluate("Object.keys(localStorage)")
        c.ok(not [k for k in keys if "_backup_" in k], f"unexpected backups: {keys}")
        c.ok(not errors, f"page errors: {errors}")

    # L2: interface text. pt is never touched; en translates every interface text it shows.
    with game_page() as (page, errors):
        c.ok(page.evaluate("window.__uiMiss === undefined && !document.querySelector('[data-ui-final]')"),
             "direction pt should run no translation")
        c.ok("Two kinds of mission" in page.inner_text("#s-help") or "Two kinds of mission" in page.content(),
             "pt help text changed")
        go(page, "?lang=en")
        misses = tour(page)
        c.ok(page.evaluate("document.querySelector('#s-help h3').textContent") == "Dois tipos de missão",
             "en help should be the Portuguese help block")
        left = [m for m in misses if not borrowed(page, m)]
        c.ok(not left, f"en interface text without a translation: {left}")
        page.evaluate("showScreen('hub')")
        hub = page.evaluate("document.querySelector('#s-hub').textContent")
        c.ok("Choose your game" in hub and "PLAY" in hub, f"en hub not translated: {hub[:200]}")
        page.evaluate("document.querySelector('[data-go=\"settings\"]').click()")
        st = page.inner_text("#s-settings")
        c.ok("Settings" in st and "Practice mode" in st and "Configurações" not in st, f"en settings not translated: {st[:200]}")
        c.ok(not errors, f"page errors (en tour): {errors}")

    # L3: English Carga. pt keeps its articles, grading and voice; en writes the English word alone, speaks en-US.
    with game_page() as (page, errors):
        pt = page.evaluate("""[objName('v:carro'), JSON.stringify(gradeWrite('carro','v:carro')), JSON.stringify(gradeWrite('o carro','v:carro')),
            SPEECH_LANG, REC.files.size > 0, writeTiles ? 1 : 0]""")
        c.ok(pt[0] == "o carro" and '"ok":false' in pt[1] and pt[2] == '{"ok":true}', f"pt Carga changed: {pt}")
        c.ok(pt[3] == "pt-BR" and pt[4], f"pt speech changed: {pt}")
        page.evaluate("document.querySelector('[data-go=\"dash\"]').click()")
        c.ok("Precisão por estrutura" in page.evaluate("document.querySelector('#dash').textContent")
             and not page.evaluate("document.querySelector('#freebtn').classList.contains('hidden')"), "pt dashboard / Prática livre changed")
        go(page, "?lang=en")
        en = page.evaluate("""(() => { const P = window.ESTELAR_PACKS.en, O = P.objects.OBJECTS, bad = [];
            for (const u of P.trail.UNITS.filter(u => u.game === 'objects')) for (const st of u.steps) for (const f of (st.forms || [])) if (!O[f]) bad.push(st.id + ':' + f);
            for (const w in O) if (!O[w].mean || !O[w].icon || O[w].g) bad.push('object ' + w);
            const ids = P.trail.UNITS.flatMap(u => u.steps.map(s => s.id));
            if (new Set(ids).size !== ids.length || ids.some(i => !i.startsWith('en-'))) bad.push('step ids');
            return {bad, units: UNITS.map(u => u.game).join(','), lang: SPEECH_LANG, rec: REC.files.size,
                    name: objName('v:car'), g: [gradeWrite('car','v:car').ok, gradeWrite('the car','v:car').ok, gradeWrite('house','v:car').ok,
                    gradeWrite('house','v:car').why]} })()""")
        c.ok(not en["bad"], f"en content problems: {en['bad']}")
        c.ok(en["units"].count("objects") == 6, f"en trail should have the six cargo units: {en['units']}")
        c.ok(en["lang"] == "en-US", f"en speech: {en}")  # en recordings: voice/en/ (its own index)
        c.ok(en["name"] == "car" and en["g"][:3] == [True, True, False] and en["g"][3] == "house = a casa", f"en writing: {en}")
        page.evaluate("startRun('step', 'en-c1-learn-1')")
        wait_until(page, "G.phase === 'active'")   # the first question is up (was a fixed 1200 ms)
        q = page.evaluate("({full: G.q.full, en: G.q.en, ans: G.q.ans, f: G.q.f, why: friendly(G.q)})")
        word = q["f"][2:]
        c.ok(q["ans"] == word and word in q["full"] and q["full"].endswith("!"), f"en order: {q}")
        c.ok(page.evaluate(f"window.ESTELAR_PACKS.en.objects.OBJECTS[{word!r}].mean") in q["en"], f"en order translation: {q}")
        c.ok("O que fazer" in q["why"], "en Por quê? should be the Portuguese explanation")
        page.evaluate("openWrite('destroy')")
        page.wait_for_timeout(100)
        c.ok("write its name" in page.text_content("#wr-sub") and not page.query_selector("#wr-area .tile.art"),
             "en writing screen: English line, no article tiles")
        c.ok(page.evaluate("[...document.querySelectorAll('[data-place]')].map(b => b.textContent).join('|')").count("Coming soon") == 1,
             "en hub: Station coming soon, Shooter and Cargo playable")
        page.evaluate("document.querySelector('[data-go=\"dash\"]').click()")
        dash = page.evaluate("document.querySelector('#dash').textContent")
        c.ok("nessa" not in dash and "car" in dash, "en dashboard: its own words, no pt grammar")
        c.ok(page.evaluate("document.querySelector('#freebtn').classList.contains('hidden')"), "en: Prática livre (pt grammar) hidden")
        c.ok(not errors, f"page errors (en Carga): {errors}")

    # L4: the English Shooter — engine 'gaps' (written gap sentences, Portuguese translation and Por quê?).
    with game_page() as (page, errors):
        pt = page.evaluate("[GAPS, ALLFORMS.length, ALLFORMS.includes('nessa'), typeof genGap]")
        c.ok(pt[0] is False and pt[1] > 30 and pt[2], f"pt engine changed: {pt}")
        go(page, "?lang=en")
        bad = page.evaluate(r"""(() => { const C = window.ESTELAR_PACKS.en.shooter, bad = [], ids = new Set();
            if (C.engine !== 'gaps') bad.push('engine');
            for (const it of C.ITEMS) { const T = C.TOPICS[it.t], words = T ? T.words : [];
              if (ids.has(it.id)) bad.push('duplicate id ' + it.id); ids.add(it.id);
              if (!T) bad.push(it.id + ': topic');
              if ((it.s.match(/\{_\}/g) || []).length !== 1) bad.push(it.id + ': one {_}');
              if (!words.includes(it.a)) bad.push(it.id + ': answer not a topic word');
              if (!it.opts.length || it.opts.includes(it.a) || new Set(it.opts).size !== it.opts.length || it.opts.some(w => !words.includes(w))) bad.push(it.id + ': opts');
              if (!it.pt || !it.why || /[{}]/.test(it.pt + it.why)) bad.push(it.id + ': pt / why');
              if (it.s.startsWith('{_}') && /^\{_\} [A-Z]/.test(it.s) && !/^\{_\} (I|English)/.test(it.s)) bad.push(it.id + ': lower-case after a leading gap');
              if (/  /.test(it.s)) bad.push(it.id + ': spaces'); }
            for (const t in C.TOPICS) for (const w of C.TOPICS[t].words) if (C.ITEMS.filter(i => i.t === t && i.a === w).length < 5) bad.push(t + ':' + w + ': fewer than 5 items');
            for (const st of STEPS.filter(s => s.unit.game === 'shooter')) { if (!st.id.startsWith('en-u')) bad.push('step id ' + st.id);
              for (const f of st.forms) if (!FORMS[f] || FORMS[f].kind !== 'gap') bad.push(st.id + ': ' + f); }
            // every step makes good questions. Gaps: one right pod, only the item's own options, a finished sentence,
            // the Portuguese on hand. Scenes (L5): the right number of targets, every other object a different word or noun.
            const seen = {comp: 0, zones: 0, owners: 0}; // scenes: the order generator, kept for Estação (the Shooter itself asks gaps only)
            const sc = f => { const T = C.TOPICS[FORMS[f].topic]; return T.scene && T.scene.words[FORMS[f].w] ? genScene(f) : null };
            for (const st of STEPS.filter(s => s.unit.game === 'shooter')) { startRun('step', st.id);
              for (let i = 0; i < 40; i++) { const pool = sess.poolFn(), f0 = pick(pool), q = (i % 2 && sc(f0)) || makeQuestion(f0, pool, null), o = q.scene.objs;
                const tgt = o.filter(x => x.isT), F = FORMS[q.f], T = C.TOPICS[F.topic];
                let ok = !/\s\s|\{_\}|\{/.test(q.full) && q.full[0] === q.full[0].toUpperCase() && !!q.note && !!q.en && !/[{}]/.test(q.en);
                if (q.type === 'comp') { seen.comp++;
                  ok = ok && q.gap && tgt.length === 1 && q.en === q.gap.pt && o.length <= 1 + q.gap.opts.length && o.length >= 2
                    && (!st.opts || o.length === Math.min(st.opts, 1 + q.gap.opts.length)) && o.every(x => x.isT || q.gap.opts.includes(x.fit === '—' ? '-' : x.fit)) }
                else { seen[q.scn]++;
                  ok = ok && T.scene && tgt.length === q.scene.need && tgt.every(x => x.fit === F.w) && q.full.includes(F.w + ' ')
                    && o.filter(x => !x.isT).every(x => x.fit !== F.w || x.noun !== q.noun)
                    && (q.scn !== 'owners' || o.every(x => x.label)) && (q.scn !== 'zones' || tgt.every(x => x.zone === (T.scene.words[F.w].zone === 'near' ? 'aqui' : 'la'))) }
                if (!ok) bad.push(st.id + ': ' + JSON.stringify([q.key, q.full, o.map(x => x.fit)])) }
              endRun() }
            if (!seen.comp || !seen.zones || !seen.owners) bad.push('question kinds seen: ' + JSON.stringify(seen));
            return bad })()""")
        c.ok(not bad, f"en gap content / questions: {bad}")
        c.ok(page.evaluate("[GAPS, typeof LEVELS[0].name, formLabel('art:-'), formLabel('place:in')]") == [True, "string", "—", "in"],
             "en: gap forms and labels")
        # L5 scenes: a zone order shows the pack's zone labels; an owner order shows name tags; Por quê? in Portuguese
        sc = page.evaluate("""(() => { startRun('step', 'en-u4-learn-1'); let q = null;
            for (let i = 0; i < 20 && !(q && q.scn === 'zones'); i++) { const p = sess.poolFn(); q = genScene(pick(p)) }
            const why = friendly(q); endRun();
            startRun('step', 'en-u5-learn-1'); let r = null;
            for (let i = 0; i < 20 && !(r && r.scn === 'owners'); i++) { const p = sess.poolFn(); r = genScene(pick(p)) }
            const why2 = friendly(r); endRun();
            return {zl: q.scene.zl.map(z => z[1]).join('|'), zwhy: why.includes('O que fazer') && why.includes('fileira'),
                    tags: r.scene.objs.map(o => o.label).join('|'), owhy: why2.includes('dono') || why2.includes('dona'), en: [q.en, r.en]} })()""")
        c.ok("NEAR" in sc["zl"] and "FAR" in sc["zl"] and sc["zwhy"], f"en zone scene: {sc}")
        c.ok(sc["tags"].count("|") == 3 and sc["owhy"] and all(sc["en"]), f"en owner scene: {sc}")
        page.evaluate("startRun('step', 'en-u2-learn-1')")
        wait_until(page, "G.phase === 'active'")   # the first question is up (was a fixed 1200 ms)
        q = page.evaluate("({full: G.q.full, en: G.q.en, t: document.querySelector('#qtext').textContent, hint: document.querySelector('#qhint').textContent})")
        c.ok(q["en"] and q["en"] in q["hint"] and q["full"] not in q["t"], f"en gap question on screen: {q}")
        why = page.evaluate("friendly(G.q)")
        c.ok("data-ui-final" in why and "E as outras?" in why and page.evaluate("G.q.gap.why") in why, "en Por quê? is the item's Portuguese")
        # a wrong shot: the learner tracks the topic form and the confusion by word
        f = page.evaluate("G.q.f")
        page.evaluate("(()=>{const o=G.objs.find(o=>!o.isT&&o.fit); if(o) wrong(o,'shot')})()")
        page.wait_for_timeout(300)
        c.ok(page.evaluate(f"fs({f!r}).att") >= 1 and any(k.startswith(f + ">") for k in page.evaluate("Object.keys(S.conf)")),
             f"en wrong answer recorded on {f}")
        page.evaluate("endRun()")
        page.wait_for_timeout(200)
        page.evaluate("document.querySelector('[data-go=\"dash\"]').click()")
        dash = page.evaluate("document.querySelector('#dash').textContent")
        c.ok("art:" not in dash and "place:" not in dash and "N2" in dash, f"en dashboard shows gap words by label: {dash[:300]}")
        c.ok(page.evaluate("document.querySelector('#freebtn').classList.contains('hidden')"), "en: Prática livre hidden")
        c.ok(not errors, f"page errors (en Shooter): {errors}")

    # L6: release. A brand-new player picks a course once; a save means no question; Configurações → Curso switches
    # (both saves kept); a backup file only imports into its own course.
    with game_page() as (page, errors):
        page.evaluate("localStorage.clear()")
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.is_visible("#s-lang") and not page.is_visible("#s-hub"), "new player: the course picker should show first")
        c.ok(page.evaluate("document.activeElement && document.activeElement.dataset.dir") in ("pt", "en")
             or page.wait_for_function("document.activeElement && document.activeElement.dataset.dir", timeout=20000),
             "picker: a course button should have keyboard / controller focus")
        page.click("#s-lang [data-dir=pt]")
        c.ok(page.is_visible("#s-hub") and page.evaluate("localStorage.getItem('estelar_dir')") == "pt"
             and state(page)["dir"] == "pt", "picker: Learn Portuguese should open the pt hub")
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.is_visible("#s-hub"), "a chosen course is not asked again")
        page.evaluate("localStorage.clear()")
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        with page.expect_navigation():
            page.click("#s-lang [data-dir=en]")
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(state(page)["dir"] == "en" and page.is_visible("#s-hub") and page.evaluate("localStorage.getItem('estelar_dir')") == "en",
             "picker: Aprender inglês should reload into the en game")
        # an existing pt save and no stored choice (the owner today): pt, no picker
        page.evaluate(f"localStorage.clear(); localStorage.setItem('{PT}', JSON.stringify(window.__estelar.SV.fresh({{}})))")
        page.reload(); page.wait_for_function("window.__estelar !== undefined")
        c.ok(state(page)["dir"] == "pt" and page.is_visible("#s-hub") and not page.is_visible("#s-lang"),
             "an existing save should open pt with no picker")
        # Configurações → Curso: pt → en → pt; the pt save is untouched
        page.evaluate("window.__estelar.save.player.xp = 321; save()")
        pt_raw = page.evaluate(f"localStorage.getItem('{PT}')")
        c.ok(page.evaluate("document.querySelector('#o-dir').value") == "pt", "settings: course shows pt")
        with page.expect_navigation():
            page.evaluate("(()=>{const e=document.querySelector('#o-dir');e.value='en';e.dispatchEvent(new Event('change'))})()")
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(state(page)["dir"] == "en" and page.evaluate("document.querySelector('#o-dir').value") == "en", "settings: switched to en")
        page.evaluate("document.querySelector('[data-go=\"settings\"]').click()")
        c.ok("Course" in page.inner_text("#s-settings"), "en settings: the course row is translated")
        # export / import keep to their course
        en_file = page.evaluate("window.__estelar.SV.exportText(window.__estelar.save)")
        pt_file = '{"app":"estelar-pt","format":1,"save":' + pt_raw + '}'
        c.ok('"dir":"en"' in en_file, "en export should name its course")
        c.ok(page.evaluate("(t) => window.__estelar.importText(t)", pt_file) is False, "en: a pt backup must not import")
        c.ok(page.evaluate("(t) => window.__estelar.importText(t)", en_file) is True, "en: its own backup imports")
        page.evaluate("showScreen('hub')")
        with page.expect_navigation():
            page.evaluate("(()=>{const e=document.querySelector('#o-dir');e.value='pt';e.dispatchEvent(new Event('change'))})()")
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(state(page)["dir"] == "pt" and state(page)["xp"] == 321 and page.evaluate(f"localStorage.getItem('{PT}')") == pt_raw,
             "switching back: the pt save is exactly as it was")
        c.ok(page.evaluate("(t) => window.__estelar.importText(t)", en_file) is False, "pt: an en backup must not import")
        c.ok(page.evaluate("(t) => window.__estelar.importText(t)", pt_file) is True, "pt: a pre-L6 backup (no course) still imports")
        c.ok(not errors, f"page errors (L6): {errors}")
    return c.done()


def tour(page):
    """Visit every screen (and a run of each game) in the current direction; return the untranslated texts seen."""
    for g in ["dash", "settings", "help", "menu", "levels", "custom", "worlds"]:
        page.evaluate(f"(()=>{{const b=document.querySelector('[data-go=\"{g}\"]'); if(b) b.click(); else showScreen('{g}')}})()")
        page.wait_for_timeout(100)
        page.evaluate("showScreen('hub')")
    for game in ["shooter", "objects"]:
        if not page.evaluate(f"UNITS.some(u => u.game === '{game}')"):
            continue
        page.evaluate(f"openMap('{game}')")
        page.evaluate(f"""(()=>{{const u=UNITS.filter(u=>(u.game||'shooter')==='{game}');
            for(const x of u.slice(0,3)) for(const st of x.steps) openStep(st)}})()""")
        page.evaluate(f"(()=>{{const u=UNITS.find(u=>(u.game||'shooter')==='{game}'); startRun('step', u.steps[0].id)}})()")
        wait_until(page, "G.phase === 'active'")   # the first question is up (was a fixed 1200 ms)
        page.evaluate("endRun()")
        page.wait_for_timeout(200)
    page.evaluate("showScreen('review')")
    page.evaluate("showScreen('pause')")
    page.wait_for_timeout(200)
    return page.evaluate("[...window.__uiMiss]")


# The pt grammar's own legend in Prática livre (zones and contractions) is part of the borrowed pt shooter;
# direction en replaces it with its own engine (L4).
PT_ENGINE = {"As três zonas de distância", "AQUI", "AÍ", "LÁ", "perto de você →", "um pouco à frente →", "longe →",
             "(this, right here)", "(that, near you)", "(that, over there)", "Contrações:", "+ essa =",
             ". In everyday Brazilian speech",
             "often blur; the game keeps the classic aqui / aí / lá split so every sentence has one right answer.",
             "Treine as palavras pequenas do seu jeito: escolha as estruturas ou deixe o jogo trazer as que você mais erra. Tudo aqui também conta para o seu progresso."}


def borrowed(page, text):
    """True when the text is made of content (sentences, words, unit / step / place / rank names) from either pack:
    content is written in its pack's languages, so it is not interface text. (The pt shooter is still borrowed until L4.)"""
    if text in PT_ENGINE or text.lower().startswith("a energia"):  # pt shooter: energy-orb labels made in code (L4)
        return True
    return page.evaluate("""(t) => {
      const bits = new Set();
      const add = v => { if (typeof v === 'string') { bits.add(v); v.split(/\{\w+\}/).forEach(x => { bits.add(x); bits.add(x.trim()) }) } else if (v && typeof v === 'object') Object.entries(v).forEach(([k, x]) => { bits.add(k); add(x) }) };
      for (const d of ['pt', 'en']) ['shooter', 'objects', 'trail', 'hub'].forEach(k => add((window.ESTELAR_PACKS[d] || {})[k]));
      if (/\([a-z]{2}-[A-Z]{2}\)$/.test(t)) return true; // a device voice's name in the Voz menu
      const sorted = [...bits].filter(b => /\\p{L}/u.test(b)).sort((a, b) => b.length - a.length);
      let r = t.toLowerCase();
      for (const b of sorted) r = r.split(b.toLowerCase()).join(' ');
      // what is left: separators, numbers, articles, the step's "(next)" mark — nothing that reads as interface text
      r = r.replace(/[\\d\\s·—,:()!.?…★✓›‹+\\/=→-]+/g, ' ').replace(/\\b(o|a|os|as|unidade|carga|nível|a1|a2|b1)\\b/g, ' ');
      return !/\\p{L}{2}/u.test(r.replace(/\\p{Extended_Pictographic}/gu, ''));
    }""", text)


if __name__ == "__main__":
    sys.exit(main())
