"""Grammar worlds (W, docs/plans/W_GRAMMAR_WORLDS_PLAN.md). W1: every grammar unit is in one world (pt: Palavras pequenas
u1–u8, Verbos and De quem é? "em breve"; en: Little words / Whose is it? / Verbs), side stations belong to their host's
world; the unit screen stays in its world (header, group line, ‹ › / ← → stop at the world's ends, count per world), the
last unit of a world offers the next world, Jogar goes on across worlds; step ids and saves unchanged. W2: the hub's
Atirador opens the world picker (cards in data order, level range, stars, the current world marked, focused and pulsing
except in Leves / reduced motion, "em breve" starts nothing), a card opens its world; ◂ / Esc / B: trail → picker → hub
(a station first); a run returns to its unit screen; keyboard, controller, touch; iPhone upright / sideways fit; en."""
import json
import sys

from helpers import FAKE_PAD, PAGE, Checker, game_page, pad_tap, wait_until

E = "window.__estelar"
VERBOS = ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"]  # the Verbos world's units (V); grows slice by slice
VERBOS_CEFR = "A1–A2"
WORLDS = f"{E}.WORLDS.map(w => [w.id, w.name, w.soon, w.cefr, w.units.map(u => u.id)])"


def main():
    c = Checker("worlds")

    # 1. pt data and the unit screen inside Palavras pequenas
    with game_page() as (page, errors):
        got = page.evaluate(WORLDS)
        c.ok(got == [["w-pequenas", "Palavras pequenas", False, "A1–A2", [f"u{i}" for i in range(1, 9)]],
                     ["w-verbos", "Verbos", False, VERBOS_CEFR, VERBOS], ["w-coisas", "Coisas", False, "A1–A2", ["n1", "n2", "n3", "n4", "n5"]],
                     ["w-dequem", "De quem é?", True, "A1–A2", []]], f"pt worlds: {got}")
        c.ok(page.evaluate(f"{E}.UNITS.every(u => u.world && (!u.host || u.world === u.host.world))"),
             "every unit (side stations too) should have a world, a station its host's")
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u3')")
        c.ok("PALAVRAS PEQUENAS" in page.inner_text("#mapname"), f"header: {page.inner_text('#mapname')}")
        c.ok(page.inner_text("#ugroup") == "ESSE · ESTE · AQUELE", f"group line: {page.inner_text('#ugroup')}")
        c.ok(page.inner_text("#ucount") == "3 / 8", f"count: {page.inner_text('#ucount')}")
        page.evaluate(f"{E}.showUnit('u8')")
        c.ok(page.is_disabled("#unext") and page.evaluate(f"{E}.stepUnit(1)") is False, "› should stop at the world's last unit")
        nb = page.inner_text("#nextunit") if page.is_visible("#nextunit") else ""
        c.ok("PRÓXIMO MUNDO" in nb.upper() and "Verbos" in nb, f"the last unit should offer the next world, Verbos: {nb}")
        page.evaluate(f"{E}.showUnit('u1')")
        c.ok(page.is_disabled("#uprev"), "‹ should stop at the world's first unit")
        # inside a side station the group line still names the host's world
        page.evaluate(f"{E}.openSide('c2')")
        c.ok(page.inner_text("#ugroup") == "ESSE · ESTE · AQUELE" and "PALAVRAS PEQUENAS" in page.inner_text("#mapname"), f"station group line: {page.inner_text('#ugroup')}")
        c.ok(not errors, f"page errors: {errors}")

    # 2. en: three worlds, arrows stay in a world, the next-world card, Jogar across worlds
    with game_page(storage={"estelar_dir": "en"}) as (page, errors):
        got = page.evaluate(WORLDS)
        c.ok([w[0] for w in got] == ["en-w-little", "en-w-whose", "en-w-verbs"] and got[0][4] == ["en-u1", "en-u2", "en-u3", "en-u4"]
             and got[1][4] == ["en-u5"] and got[2][4] == ["en-u6"] and not any(w[2] for w in got), f"en worlds: {got}")
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('en-u4')")
        c.ok(page.inner_text("#ucount") == "4 / 4" and page.is_disabled("#unext"), f"en count / › at the end: {page.inner_text('#ucount')}")
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate(f"{E}.mapUnit") == "en-u4", "→ should not leave the world")
        nb = page.inner_text("#nextunit")
        c.ok(page.is_visible("#nextunit") and "NEXT WORLD" in nb and "Whose is it?" in nb, f"next-world card: {nb}")
        page.click("#nextunit")
        c.ok(wait_until(page, f"{E}.mapUnit === 'en-u5'") and "WHOSE IS IT?" in page.inner_text("#mapname"),
             f"the next-world card should open Whose is it?: {page.evaluate(f'{E}.mapUnit')} {page.inner_text('#mapname')}")
        c.ok(page.inner_text("#ucount") == "1 / 1" and page.is_disabled("#uprev"), "‹ should stop at the world's first unit")
        # Jogar after the last unit of Little words: goes on to Whose is it?
        page.evaluate(f"""(() => {{ const E = {E};
          for (const u of ['en-u1','en-u2','en-u3','en-u4']) for (const st of E.UNITS.find(x => x.id === u).steps) E.completeStep(st, 10, 10); }})()""")
        rec = page.evaluate(f"(() => {{ const r = {E}.recommend(); return r.step && r.step.unit.id; }})()")
        c.ok(rec in ("en-u5", "en-c5", "en-c1", "en-c2", "en-c3", "en-c4"), f"Jogar should go on into the next world (or a side turn): {rec}")
        c.ok(page.evaluate(f"{E}.nextStep('shooter').unit.id") == "en-u5", "the Atirador's next step should be in Whose is it?")
        c.ok(not errors, f"page errors: {errors}")

    # 3. a v4 save and its step ids are untouched by visiting every world
    with game_page() as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-praticar'], 9, 10); }})()")
        before = page.evaluate("localStorage.getItem('estelar_pt_v1')")
        for u in [f"u{i}" for i in range(1, 9)]:
            page.evaluate(f"{E}.showUnit('{u}')")
        page.evaluate(f"{E}.openSide('c2')")
        c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == before, "visiting worlds should not change the save")
        c.ok(json.loads(before)["trail"]["steps"].get("u2-praticar", {}).get("stars") == 2, "the step's stars should be kept")
        c.ok(not errors, f"page errors: {errors}")

    # 4. W2: the picker from the hub (pt): cards in data order, level ranges, stars, the current world marked and
    #    focused, "em breve" starts nothing, a card opens its world, ◂ / Esc: trail → picker → hub
    CARDS = """[...document.querySelectorAll('#wlist [data-world]')].map(b => ({id: b.dataset.world, cur: b.classList.contains('cur'),
        soon: b.classList.contains('soon'), text: b.innerText}))"""
    with game_page() as (page, errors):
        page.evaluate(f"(() => {{ const E = {E}; E.completeStep(E.STEP['u2-praticar'], 9, 10); E.completeStep(E.STEP['c2-aprender-1'], 10, 10); }})()")
        page.click("[data-place=atirador]")
        c.ok(page.is_visible("#s-worlds") and "ATIRADOR" in page.inner_text("#wname"), "the hub's Atirador should open the picker")
        cards = page.evaluate(CARDS)
        c.ok([x["id"] for x in cards] == ["w-pequenas", "w-verbos", "w-coisas", "w-dequem"], f"cards in data order: {cards}")
        w1 = cards[0]["text"]
        total = page.evaluate(f"(() => {{ const w = {E}.WORLDS[0]; return w.units.flatMap(u => u.steps.concat(...u.sides.map(s => s.steps))).length * 3; }})()")
        c.ok("A1–A2" in w1 and f"★ 5 / {total}" in w1 and "8 unidades" in w1 and "6 cargas" in w1, f"Palavras pequenas card: {w1}")
        c.ok(cards[0]["cur"] and ("Continuar: Unidade 2" in w1 or "Continuar: Carga 2" in w1), f"the current world should be marked with Continuar: {w1}")
        c.ok(not cards[1]["soon"] and VERBOS_CEFR in cards[1]["text"] and "★" in cards[1]["text"], f"Verbos should be open: {cards[1]}")
        c.ok(not cards[2]["soon"] and "A1" in cards[2]["text"] and "★" in cards[2]["text"], f"Coisas should be open: {cards[2]}")
        c.ok(cards[3]["soon"] and "em breve" in cards[3]["text"] and "★" not in cards[3]["text"], f"De quem é?: {cards[3]}")
        c.ok(wait_until(page, "document.activeElement && document.activeElement.dataset.world === 'w-pequenas'"), "focus should start on the current world")
        # keyboard walks the cards; Enter on "em breve" says so and starts nothing
        page.keyboard.press("ArrowRight")
        c.ok(page.evaluate("document.activeElement.dataset.world") == "w-verbos", "→ should move to the next world")
        page.keyboard.press("ArrowRight"); page.keyboard.press("ArrowRight"); page.keyboard.press("Enter")
        c.ok(wait_until(page, "document.getElementById('toasts').innerText.includes('em breve')") and page.is_visible("#s-worlds")
             and page.evaluate(f"!{E}.sess"), "an 'em breve' world should say so and start nothing")
        for _ in range(3):
            page.keyboard.press("ArrowLeft")
        page.keyboard.press("Enter")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapUnit") == "u2", f"Enter should open the world on its recommended unit: {page.evaluate(f'{E}.mapUnit')}")
        c.ok(page.get_attribute("#homebtn", "data-back") == "worlds" and page.get_attribute("#homebtn", "aria-label") == "Mundos", "the trail's ◂ should name the worlds")
        page.evaluate(f"{E}.openSide('c2')"); page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapSide") is None, "Esc inside a station: back to its unit first")
        page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-worlds"), "Esc on the trail should go back to the picker")
        page.keyboard.press("Escape")
        c.ok(page.is_visible("#s-hub"), "Esc on the picker should go back to the hub")
        # a run returns to its unit screen, not the picker
        page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
        page.click("#path [data-step]"); page.click("#sc-go")
        wait_until(page, f"!!{E}.sess"); page.evaluate(f"{E}.quitRun()")
        c.ok(page.is_visible("#s-trail"), "quitting a run should return to its unit screen")
        # Gráficos: Leves / reduced motion: no pulse
        anim = "getComputedStyle(document.querySelector('#wlist .wcard.cur .w-main')).animationName"
        page.evaluate(f"{E}.showScreen('worlds')")
        c.ok(page.evaluate(anim) != "none", "the current world should pulse gently")
        page.evaluate(f"{E}.ST.quality = 'low'"); page.evaluate(f"{E}.showScreen('worlds')")
        c.ok(page.evaluate(anim) == "none", "Leves: no pulse")
        page.evaluate(f"{E}.ST.quality = 'high'"); page.emulate_media(reduced_motion="reduce"); page.evaluate(f"{E}.showScreen('worlds')")
        c.ok(page.evaluate(anim) == "none", "reduced motion: no pulse")
        c.ok(not errors, f"page errors: {errors}")

    # 5. en: the picker in English, three open worlds, tapping the second opens it
    with game_page(storage={"estelar_dir": "en"}) as (page, errors):
        page.click("[data-place=atirador]")
        cards = page.evaluate(CARDS)
        c.ok([x["id"] for x in cards] == ["en-w-little", "en-w-whose", "en-w-verbs"] and not any(x["soon"] for x in cards), f"en cards: {cards}")
        c.ok("Choose a world" in page.inner_text("#s-worlds") and "1 unit" in cards[1]["text"] and "4 units" in cards[0]["text"]
             and "Continue: Unit 1" in cards[0]["text"], f"en picker text: {cards}")
        page.click("[data-world=en-w-whose]")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapUnit") == "en-u5" and "WHOSE IS IT?" in page.inner_text("#mapname"),
             "an en world card should open its unit screen")
        c.ok(not errors, f"page errors: {errors}")

    # 6. controller: D-pad walks the cards, A opens, B goes back
    with game_page() as (page, errors):
        page.evaluate(FAKE_PAD)
        page.evaluate(f"{E}.showScreen('worlds')")
        wait_until(page, "document.activeElement && document.activeElement.dataset.world === 'w-pequenas'")
        pad_tap(page, 15)   # D-pad →
        c.ok(page.evaluate("document.activeElement.dataset.world") == "w-verbos", "D-pad → should move to the next world")
        pad_tap(page, 14); pad_tap(page, 0)
        c.ok(page.is_visible("#s-trail"), "A on a world should open it")
        pad_tap(page, 1)
        c.ok(page.is_visible("#s-worlds"), "B on the trail should go back to the picker")
        pad_tap(page, 1)
        c.ok(page.is_visible("#s-hub"), "B on the picker should go back to the hub")
        c.ok(not errors, f"page errors: {errors}")

    # 7. phones: upright and sideways, the cards fit the screen width and don't overlap; a tap opens the world
    FIT = """(() => { const s = document.getElementById('s-worlds'), b = s.getBoundingClientRect();
      const r = [...document.querySelectorAll('#wlist .wcard')].map(e => e.getBoundingClientRect());
      const over = r.some((a, i) => r.some((q, j) => j > i && !(q.right <= a.left || q.left >= a.right || q.bottom <= a.top || q.top >= a.bottom)));
      return {inside: r.every(q => q.left >= b.left - 1 && q.right <= b.right + 1), over, side: s.scrollWidth <= s.clientWidth + 1,
              first: r[0].top >= b.top - 1 && r[0].bottom <= b.bottom + 1}; })()"""
    for tag, vp in (("iPhone 15 upright", {"width": 390, "height": 844}), ("iPhone SE upright", {"width": 375, "height": 667}),
                    ("iPhone 15 sideways", {"width": 844, "height": 390})):
        with game_page(viewport=vp, is_mobile=True, has_touch=True) as (page, errors):
            page.tap("[data-place=atirador]")
            f = page.evaluate(FIT)
            c.ok(f["inside"] and not f["over"] and f["side"] and f["first"], f"{tag}: the cards should fit: {f}")
            page.tap("#wlist .wcard.cur")
            c.ok(page.is_visible("#s-trail"), f"{tag}: tapping a world should open it")
            page.tap("#homebtn")
            c.ok(page.is_visible("#s-worlds"), f"{tag}: ◂ should go back to the picker")
            c.ok(not errors, f"{tag}: page errors: {errors}")

    # 8. home-screen app upright: iOS's status bar covers the top (--sat, from env(safe-area-inset-top)); taps there
    #    go to iOS, so every menu screen's top buttons sit below it (owner: "the top buttons dont click", 2026-12-01)
    SAFE_TOP = """(id) => { const box = document.getElementById('box'), r = box.getBoundingClientRect(), s = r.height / box.offsetHeight;
        const bar = parseFloat(box.style.getPropertyValue('--sat')) * s + r.top;
        const tops = [...document.querySelectorAll('#' + id + ' .thead .btn')].filter(b => b.offsetParent)
            .map(b => b.getBoundingClientRect().top);
        return {bar, tops, ok: tops.length > 0 && tops.every(t => t >= bar)}; }"""
    with game_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as (page, errors):
        page.evaluate("document.getElementById('box').style.setProperty('--sat','90px')")
        for scr, go in (("s-worlds", "[data-place=atirador]"), ("s-trail", "#wlist .wcard.cur")):
            page.tap(go)
            page.evaluate("document.getElementById('box').style.setProperty('--sat','90px')")
            r = page.evaluate(SAFE_TOP, scr)
            c.ok(r["ok"], f"{scr}: the top buttons should sit below the status bar: {r}")
            c.ok(page.evaluate(f"(() => {{ const b = document.querySelector('#{scr} .thead .btn'), r = b.getBoundingClientRect();"
                               " return document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === b; })()"),
                 f"{scr}: the top-left button should be the thing under a tap")
        c.ok(not errors, f"safe area: page errors: {errors}")

    next_in_world(c)
    return c.done()


def next_in_world(c):
    """B4 (owner 2026-12-02, "Same world"): the end screen's Próximo stays in the run's world, like the trail's ‹ ›; at a
    world's end it offers the world picker; a Carga station walks its own steps, then goes back to its grammar unit."""
    SUMMARY = "!document.getElementById('s-summary').classList.contains('hidden')"
    NEXT = "[document.getElementById('next').innerText, document.getElementById('next').dataset.step, document.getElementById('next').dataset.end, !document.getElementById('next').classList.contains('hidden')]"
    with game_page() as (page, errors):
        page.goto(PAGE + "?dev")
        page.wait_for_function("window.__estelar !== undefined")
        nx = lambda sid: page.evaluate(f"(nextStepOf(STEP['{sid}']) || {{}}).id || null")
        c.ok(nx("u6-chefe") == "u7-aprender-1", f"after Unidade 6 comes Unidade 7 (same world), not Verbos 1: {nx('u6-chefe')}")
        c.ok(nx("v5-chefe") == "v6-aprender-1", f"after Verbos 5 comes Verbos 6, not Unidade 7: {nx('v5-chefe')}")
        c.ok(nx("u4-chefe") == "u5-aprender-1", f"the stations beside a unit are not in the walk: {nx('u4-chefe')}")
        c.ok(nx("u8-chefe") is None and nx("v8-chefe") is None, "a world's last step has no next step")
        c.ok(nx("u0-aprender-1") == "u0-aprender-2" and nx("u0-chefe") is None, "a Carga station walks only its own steps")
        # the end screen itself (devRun: the real summary without playing)
        t7, t6v = page.evaluate("[UNITS.find(u => u.id === 'u7').title, UNITS.find(u => u.id === 'v6').title]")
        page.evaluate("devRun(STEP['u6-chefe'])"); wait_until(page, SUMMARY)
        n = page.evaluate(NEXT)
        c.ok(n[3] and n[0].startswith("Próxima unidade: " + t7) and n[1] == "u7-aprender-1", f"u6's end screen: {n}")
        page.evaluate("devRun(STEP['v5-chefe'])"); wait_until(page, SUMMARY)
        n = page.evaluate(NEXT)
        c.ok(n[3] and n[0].startswith("Próxima unidade: " + t6v) and n[1] == "v6-aprender-1", f"v5's end screen: {n}")
        page.evaluate("devRun(STEP['u8-chefe'])"); wait_until(page, SUMMARY)
        n = page.evaluate(NEXT)
        c.ok(n[3] and n[0].startswith("Mundos") and n[1] == "" and n[2] == "worlds", f"a world's last step offers the world picker: {n}")
        c.ok("main" in page.get_attribute("#next", "class"), "the world-picker button should be the main one")
        page.click("#next")
        c.ok(page.is_visible("#s-worlds"), "Mundos should open the world picker")
        page.evaluate("devRun(STEP['u0-chefe'])"); wait_until(page, SUMMARY)
        n = page.evaluate(NEXT)
        c.ok(n[3] and n[0].startswith("Voltar: Unidade 1") and n[2] == "host", f"a station's last step goes back to its unit: {n}")
        page.click("#next")
        c.ok(page.is_visible("#s-trail") and page.evaluate(f"{E}.mapUnit") == "u1" and page.evaluate(f"{E}.mapSide") is None,
             "Voltar should show the station's grammar unit on the trail")
        # Unidade completa names the same next unit
        party = lambda uid: page.evaluate(f"unitPartyHTML(UNITS.find(u => u.id === '{uid}'))")
        c.ok("Próxima unidade: " + t7 in party("u6") and "Próxima unidade: " + t6v in party("v5") and "Próxima unidade" not in party("u8"),
             "Unidade completa should name the next unit of the same world")
        c.ok(not errors, f"next in world: page errors: {errors}")
    with game_page() as (page, errors):  # en: the same, translated
        page.goto(PAGE + "?lang=en&dev")
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate("(() => { const w = WORLDS.find(x => x.units.length), u = w.units[w.units.length - 1]; devRun(u.steps[u.steps.length - 1]); })()")
        wait_until(page, SUMMARY)
        n = page.evaluate(NEXT)
        c.ok(n[3] and n[0].startswith("Worlds"), f"en: a world's last step offers the world picker: {n}")
        c.ok(not errors, f"next in world (en): page errors: {errors}")


if __name__ == "__main__":
    sys.exit(main())
