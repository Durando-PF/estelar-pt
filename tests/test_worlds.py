"""Grammar worlds (W, docs/plans/W_GRAMMAR_WORLDS_PLAN.md). W1: every grammar unit is in one world (pt: Palavras pequenas
u1–u8, Verbos and De quem é? "em breve"; en: Little words / Whose is it? / Verbs), side stations belong to their host's
world; the unit screen stays in its world (header, group line, ‹ › / ← → stop at the world's ends, count per world), the
last unit of a world offers the next world, Jogar goes on across worlds; step ids and saves unchanged."""
import json
import sys

from helpers import Checker, game_page, wait_until

E = "window.__estelar"
WORLDS = f"{E}.WORLDS.map(w => [w.id, w.name, w.soon, w.cefr, w.units.map(u => u.id)])"


def main():
    c = Checker("worlds")

    # 1. pt data and the unit screen inside Palavras pequenas
    with game_page() as (page, errors):
        got = page.evaluate(WORLDS)
        c.ok(got == [["w-pequenas", "Palavras pequenas", False, "A1–A2", [f"u{i}" for i in range(1, 9)]],
                     ["w-verbos", "Verbos", True, "A1–B1", []], ["w-dequem", "De quem é?", True, "A1–A2", []]], f"pt worlds: {got}")
        c.ok(page.evaluate(f"{E}.UNITS.every(u => u.world && (!u.host || u.world === u.host.world))"),
             "every unit (side stations too) should have a world, a station its host's")
        page.evaluate(f"{E}.openMap('shooter')"); page.evaluate(f"{E}.showUnit('u3')")
        c.ok("PALAVRAS PEQUENAS" in page.inner_text("#mapname"), f"header: {page.inner_text('#mapname')}")
        c.ok(page.inner_text("#ugroup") == "ESSE · ESTE · AQUELE", f"group line: {page.inner_text('#ugroup')}")
        c.ok(page.inner_text("#ucount") == "3 / 8", f"count: {page.inner_text('#ucount')}")
        page.evaluate(f"{E}.showUnit('u8')")
        c.ok(page.is_disabled("#unext") and page.evaluate(f"{E}.stepUnit(1)") is False, "› should stop at the world's last unit")
        c.ok(page.is_hidden("#nextunit"), "no next world in pt yet (Verbos is em breve): no Próxima card")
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

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
