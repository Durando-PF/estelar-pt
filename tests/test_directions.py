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
    return c.done()


def tour(page):
    """Visit every screen (and a run of each game) in the current direction; return the untranslated texts seen."""
    for g in ["dash", "settings", "help", "menu", "levels", "custom"]:
        page.evaluate(f"(()=>{{const b=document.querySelector('[data-go=\"{g}\"]'); if(b) b.click(); else showScreen('{g}')}})()")
        page.wait_for_timeout(100)
        page.evaluate("showScreen('hub')")
    for game in ["shooter", "objects"]:
        page.evaluate(f"openMap('{game}')")
        page.evaluate(f"""(()=>{{const u=UNITS.filter(u=>(u.game||'shooter')==='{game}');
            for(const x of u.slice(0,3)) for(const st of x.steps) openStep(st)}})()""")
        page.evaluate(f"(()=>{{const u=UNITS.find(u=>(u.game||'shooter')==='{game}'); startRun('step', u.steps[0].id)}})()")
        page.wait_for_timeout(1200)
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
             "often blur; the game keeps the classic aqui / aí / lá split so every target has one right answer.",
             "Demonstrativos, preposições e contrações — aprenda atirando no lugar certo. Tudo aqui também conta para o seu progresso."}


def borrowed(page, text):
    """True when the text is made of borrowed pt content (sentences, words, unit / step / place / rank names): those
    parts come from the pt pack until the en pack has its own (L3-L5), so they are not interface text."""
    if text in PT_ENGINE or text.lower().startswith("a energia"):  # pt shooter: energy-orb labels made in code (L4)
        return True
    return page.evaluate("""(t) => {
      const C = window.ESTELAR_PACKS.pt, bits = new Set();
      const add = v => { if (typeof v === 'string') { bits.add(v); v.split(/\{\w+\}/).forEach(x => bits.add(x)) } else if (v && typeof v === 'object') Object.entries(v).forEach(([k, x]) => { bits.add(k); add(x) }) };
      ['shooter', 'objects', 'trail', 'hub'].forEach(k => add(C[k]));
      const sorted = [...bits].filter(b => /\\p{L}/u.test(b)).sort((a, b) => b.length - a.length);
      let r = t.toLowerCase();
      for (const b of sorted) r = r.split(b.toLowerCase()).join(' ');
      // what is left: separators, numbers, articles, the step's "(next)" mark — nothing that reads as interface text
      r = r.replace(/[\\d\\s·—,:()!.?…★✓›‹+\\/=→-]+/g, ' ').replace(/\\b(o|a|os|as|unidade|carga|nível|a1|a2|b1)\\b/g, ' ');
      return !/\\p{L}{2}/u.test(r.replace(/\\p{Extended_Pictographic}/gu, ''));
    }""", text)


if __name__ == "__main__":
    sys.exit(main())
