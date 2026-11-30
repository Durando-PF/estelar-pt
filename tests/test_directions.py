"""Directions (L1, docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md): the page plays 'pt' (English speakers learning
Portuguese, the original game) or 'en' (Portuguese speakers learning English, behind ?lang=en until release).
Each direction has its own save key; playing one never reads or writes the other's save."""
import json
import sys

from helpers import PAGE, Checker, game_page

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
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
