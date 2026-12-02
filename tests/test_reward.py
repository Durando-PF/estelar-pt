"""Varied paths and rewards (P1–P3).
P1: each unit has its own road shape and colour; the unit's planet sits on the road after the last step (opens the
    unit's next step, glows when the unit is complete); asteroids and the mascot never cover a step.
P2: after a step run: stars pop in, "+N XP" counts up to the XP the run gave, the rank bar fills; a headline for firsts
    (first star, first ★★★, new rank). Leves shows the end state at once.
P3: a run that finishes a unit says "Unidade completa!" on the one end screen; Dev mode's ⚡ buttons show the same screen.
End screen (2026-12-02): one simple screen per result; its big button, focus, details, fit and English."""
import sys

from helpers import PAGE, Checker, game_page, wait_until

E = "window.__estelar"
c = Checker("reward")

# a step run that ends with every answer right (no playing): the real endRun
FIN = """(id) => { const E = window.__estelar; E.startRun('step', id); const s = E.sess; s.correct = s.N; s.answered = s.N; endRun(); }"""
OVERLAP = """(sel) => { const steps = [...document.querySelectorAll('#path [data-step], #path [data-side]')].map(b => b.querySelector('.dot, .sdot') || b);
  const hit = (a, b) => a.left < b.right - 4 && b.left < a.right - 4 && a.top < b.bottom - 4 && b.top < a.bottom - 4;
  const out = []; for (const el of document.querySelectorAll(sel)) { const r = el.getBoundingClientRect();
    for (const s of steps) if (hit(r, s.getBoundingClientRect())) out.push((el.className || el.tagName) + ' over ' + (s.closest('button').dataset.step || s.closest('button').dataset.side)); }
  return out; }"""

with game_page() as (page, errors):
    # P1: shapes differ, planet on the road, nothing covers a step
    page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
    xs, seen = [], []
    for i in range(4):
        uid = page.evaluate(f"{E}.mapUnit")
        xs.append(tuple(page.evaluate("[...document.querySelectorAll('#path [data-step]')].map(b => Math.round(b.offsetLeft))")))
        pl = page.locator(f"#path [data-planet={uid}]")
        c.ok(pl.count() == 1, f"{uid}: the unit's planet should be on the road")
        last = page.evaluate("Math.max(...[...document.querySelectorAll('#path [data-step]')].map(b => b.offsetTop))")
        c.ok(pl.count() == 1 and page.evaluate(f"document.querySelector('#path [data-planet={uid}]').offsetTop") > last,
             f"{uid}: the planet should come after the last step")
        bad = page.evaluate(OVERLAP, "#path .aster, #path .mascot, #path .uplanet .u-art")
        c.ok(not bad, f"{uid}: asteroids / mascot / planet must not cover a step: {bad}")
        seen.append(page.evaluate("document.querySelector('#path svg path.road').getAttribute('stroke')"))
        page.click("#unext")
    c.ok(len(set(xs)) == 4, f"the first four units should each have their own road shape: {xs}")
    c.ok(len(set(seen)) == 4, f"each unit's road should take its planet's colour: {seen}")
    # the planet opens the unit's next step
    page.evaluate(f"{E}.showUnit('u1')")
    page.click("#path [data-planet=u1]")
    c.ok(page.is_visible("#s-step") and page.evaluate(f"{E}.cardStep && {E}.cardStep.id") in (None, "u1-aprender") and "Aprender" in page.inner_text("#sc-title"),
         "tapping the planet should open the unit's next step")
    c.ok(not errors, f"JS errors (P1): {errors}")

with game_page() as (page, errors):
    # P2: first star, then first ★★★ (a later run), XP counts to what the run gave
    page.evaluate(f"({FIN})('u1-aprender')")
    c.ok(page.is_visible("#s-summary"), "a step run should end on the summary")
    r = page.evaluate("lastReward")
    c.ok(r["first"] == "Sua primeira estrela!" and page.inner_text("#sumbody .sumfirst") == "Sua primeira estrela!", f"first star headline: {r}")
    c.ok(wait_until(page, f"document.querySelector('#sumbody .xpgain').textContent === '+{r['gained']} XP'", 4000),
         f"+XP should count up to what the run gave ({r['gained']}): {page.inner_text('#sumbody .xpgain')}")
    c.ok(wait_until(page, "(() => { const b = document.querySelector('#sumbody .xpbar i'); return b.style.width === b.dataset.to + '%' })()", 3000),
         "the rank bar should fill to the new XP")
    c.ok(page.locator("#sumbody .sumstars i").count() == 3, "three earned stars pop in")
    page.evaluate(f"({FIN})('u1-praticar')")
    c.ok(page.evaluate("lastReward.first") == "", "a second 3-star run after a 3-star first run is no first")
    # a fresh player whose first star run is 2 stars, then a 3-star run: "Primeiro ★★★!"
    page.evaluate(f"""(() => {{ const E = {E}; E.save.trail.steps = {{}}; E.startRun('step', 'u1-ouvir'); const s = E.sess; s.correct = Math.ceil(s.N * 0.86); s.answered = s.N; endRun(); }})()""")
    c.ok(page.evaluate("lastReward.first") == "Sua primeira estrela!" and page.evaluate("lastReward.stars") == 2, f"2-star first run: {page.evaluate('lastReward')}")
    page.evaluate(f"({FIN})('u1-revisar')")
    c.ok(page.evaluate("lastReward.first") == "Primeiro ★★★!", f"the first ★★★ should say so: {page.evaluate('lastReward')}")
    # a new rank wins the headline
    page.evaluate(f"(() => {{ {E}.save.player.xp = 240; }})()")
    page.evaluate(f"({FIN})('u2-aprender')")
    c.ok(page.evaluate("lastReward.first") == "Nova patente: Aspirante!", f"a new rank should be the headline: {page.evaluate('lastReward')}")
    c.ok(not errors, f"JS errors (P2): {errors}")

with game_page() as (page, errors):
    # Leves: no count-up, the end state at once
    page.evaluate(f"(() => {{ {E}.ST.quality = 'low'; }})()")
    page.evaluate(f"({FIN})('u1-aprender')")
    g = page.evaluate("lastReward.gained")
    c.ok(page.inner_text("#sumbody .xpgain") == f"+{g} XP", "Leves: +XP shows its final value at once")
    c.ok(page.evaluate("(() => { const b = document.querySelector('#sumbody .xpbar i'); return b.style.width === b.dataset.to + '%' })()"), "Leves: the bar is full at once")
    c.ok(not errors, f"JS errors (Leves): {errors}")

with game_page() as (page, errors):
    # P3: finishing a unit shows Unidade completa first; Continuar, a tap and Enter go on
    page.evaluate(f"(() => {{ const E = {E}; E.STEP['u1-aprender'].unit.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); }})()")
    page.evaluate(f"({FIN})('u1-chefe')")
    t = page.inner_text("#sumbody")
    c.ok("Unidade completa!" in t and "Unidade 1" in t and "de 15 estrelas" in t, f"Unidade completa text: {t}")
    c.ok("Carga 1" in page.text_content("#sumdet"), "the waiting Carga station should be named in the details")
    c.ok(wait_until(page, "document.activeElement && document.activeElement.id === 'sumgo'"), "Continuar should have the focus (Enter / A)")
    page.keyboard.press("Enter")
    c.ok(wait_until(page, f"{E}.sess.step.unit.id === 'u2' && {E}.G.state === 'play'"), "Enter should start the next unit")
    page.evaluate(f"(() => {{ const E = {E}; E.save.trail.steps = {{}}; E.STEP['u2-aprender'].unit.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); }})()")
    page.evaluate(f"({FIN})('u2-chefe')")
    c.ok(page.inner_text("#sumbody h2") == "Unidade completa!", "u2 finished")
    # replaying a finished unit doesn't celebrate again
    page.evaluate(f"({FIN})('u2-chefe')")
    c.ok(page.inner_text("#sumbody h2") == "Chefe vencido!", "replaying a finished unit should not celebrate again")
    c.ok(not errors, f"JS errors (P3): {errors}")

with game_page() as (page, errors):
    # dev mode: ⚡ Passo feito shows the reward, ⚡ Unidade feita shows Unidade completa
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur"); page.click("#path [data-step=u1-aprender]"); page.click("#sc-devstep")
    c.ok(page.is_visible("#s-summary") and page.inner_text("#sumbody .sumfirst") == "Sua primeira estrela!", "dev Passo feito should show the reward")
    page.click("#totrail"); page.click("#path [data-step=u1-praticar]"); page.click("#sc-devunit")
    c.ok(page.inner_text("#sumbody h2") == "Unidade completa!", "dev Unidade feita should show Unidade completa")
    page.click("#totrail")
    c.ok(page.locator("#path .uplanet.done").count() == 1, "a complete unit's planet should glow")
    c.ok(not errors, f"JS errors (dev): {errors}")

with game_page() as (page, errors):
    # English course: the new texts are translated
    page.goto(PAGE + "?lang=en"); page.wait_for_function("window.__estelar !== undefined")
    page.evaluate(f"(() => {{ const E = {E}; const u = E.UNITS.find(u => u.game === 'shooter'); u.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); window.__last = u.steps[u.steps.length - 1].id; }})()")
    page.evaluate(f"({FIN})(window.__last)")
    t = page.inner_text("#s-summary")
    c.ok("Unit complete!" in t and "Continue" in t, f"en: Unidade completa should be in English: {t}")
    c.ok(not errors, f"JS errors (en): {errors}")

# End screen: the big button fits the result; "Ver detalhes" holds the rest; only passed units celebrate
RUN = """([id, ok]) => { const E = window.__estelar; E.startRun('step', id); const s = E.sess; s.answered = s.N; s.correct = Math.floor(s.N * ok);
  s.maxCombo = 4; s.rts = [2, 3]; s.missed = ok < 1 ? {nessa: 2, dessa: 1, essa: 3, esse: 1} : {}; endRun(); }"""
SEEN = "[document.querySelector('#sumbody h2').innerText, document.getElementById('sumgo').innerText, document.getElementById('sumgo').dataset.for]"
with game_page() as (page, errors):
    seen = lambda sid, ok: (page.evaluate(RUN, [sid, ok]), page.evaluate(SEEN))[1]
    c.ok(seen("u1-aprender", 1) == ["Muito bem!", "Continuar", "next"], f"step passed: {page.evaluate(SEEN)}")
    c.ok(page.locator("#sumbody .sumchips").count() == 0, "no missed words, no tags")
    c.ok(seen("u1-praticar", 0.4) == ["Quase!", "Tentar de novo", "again"], f"step failed: {page.evaluate(SEEN)}")
    c.ok(page.evaluate("[...document.querySelectorAll('.sumchips span')].map(e => e.innerText.toLowerCase())") == ["essa", "nessa", "dessa"], "up to three missed words, most missed first")
    c.ok("você precisa de 70%" in page.inner_text("#sumbody"), "a failed step should say what it needs")
    c.ok(wait_until(page, "document.activeElement && document.activeElement.id === 'sumgo'"), "the main button should have the focus")
    c.ok(not page.is_visible("#next") and not page.is_visible("#s-summary [data-go=dash]"), "simple view: no other buttons")
    page.click("#sumdetb")
    t = page.inner_text("#s-summary")
    c.ok(page.is_visible("#next") and not page.is_visible("#again") and "pontos" in t and "tempo médio" in t and "Para revisar" in t and "of / from" in t, f"details: {t}")
    page.click("#sumdetb")
    c.ok(not page.is_visible("#sumdetbox") and page.is_visible("#sumbody h2"), "Fechar detalhes should bring the result back")
    page.click("#sumgo")
    c.ok(page.evaluate(f"{E}.sess.step.id") == "u1-praticar" and page.evaluate(f"{E}.G.state") == "play", "Tentar de novo should replay the step")
    c.ok(seen("u3-chefe", 1) == ["Chefe vencido!", "Continuar", "next"], f"boss won: {page.evaluate(SEEN)}")
    # a unit whose last step is a lost boss: no party and Tentar de novo; the party comes when it is won
    page.evaluate(f"(() => {{ const E = {E}; E.save.trail.steps = {{}}; E.STEP['u2-chefe'].unit.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); }})()")
    c.ok(seen("u2-chefe", 0.4) == ["Quase!", "Tentar de novo", "again"], f"boss lost: {page.evaluate(SEEN)}")
    c.ok(page.evaluate("srec(STEP['u2-chefe']).plays") == 1, "a lost boss still counts as played")
    c.ok(seen("u2-chefe", 1)[0] == "Unidade completa!", "winning it later should celebrate the unit")
    c.ok(seen("u2-chefe", 1)[0] == "Chefe vencido!", "and only once")
    # Revisar and Prática livre: no stars
    page.evaluate(f"(() => {{ const E = {E}; E.startRun('weak'); E.sess.answered = 4; E.sess.correct = 3; endRun(); }})()")
    c.ok(page.evaluate(SEEN) == ["Rodada completa!", "Jogar de novo", "again"] and page.locator(".sumstars").count() == 0, f"Prática livre: {page.evaluate(SEEN)}")
    page.evaluate(f"(() => {{ const E = {E}; E.startRun('step', 'u1-aprender'); E.sess.mode = 'review'; E.sess.arg = 'shooter'; E.sess.step = null; endRun(); }})()")
    c.ok(page.evaluate(SEEN) == ["Revisão feita!", "Continuar", "totrail"], f"Revisar: {page.evaluate(SEEN)}")
    page.click("#sumgo")
    c.ok(page.is_visible("#s-trail"), "Revisar: Continuar should open the map")
    c.ok(not errors, f"JS errors (end screen): {errors}")

# it fits without scrolling, with the most content it can have (unit complete + new rank + three missed words), and is solid
FITS = """() => { const B = document.getElementById('s-summary').getBoundingClientRect(), f = document.getElementById('sumfoot').getBoundingClientRect(), bad = [];
  for (const e of document.querySelectorAll('#sumbody h2,#sumbody p,.sumpic,.sumpic img,.sumstars,.sumxp,.sumnums,.sumchips,#sumgo,#sumlinks button')) {
    const r = e.getBoundingClientRect(); if (r.left < B.left - 1 || r.right > B.right + 1 || r.top < B.top - 1 || r.bottom > B.bottom + 1) bad.push(e.className || e.id || e.tagName);
    if (!e.closest('#sumfoot') && r.bottom > f.top + 1) bad.push('over the button: ' + (e.className || e.tagName)); }
  return bad; }"""
for name, w, h in [("SE upright", 375, 667), ("iPhone upright", 393, 852), ("iPhone short", 402, 812), ("iPhone sideways", 852, 393), ("SE sideways", 667, 375), ("desktop", 1280, 720)]:
    for lang in ("pt", "en"):
        with game_page(storage={"estelar_dir": lang}, viewport={"width": w, "height": h}, reduced_motion="reduce", has_touch=name != "desktop") as (page, errors):
            page.evaluate(f"""(() => {{ const E = {E}, u = E.UNITS.find(u => u.game === 'shooter' && !u.host); u.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10));
              E.save.player.xp = 245; E.startRun('step', u.steps[u.steps.length - 1].id); const s = E.sess; gainXP(10); s.answered = s.N; s.correct = Math.ceil(s.N * 0.86); s.maxCombo = 12;
              Object.keys(E.save.forms); u.forms.slice(0, 4).forEach((f, i) => s.missed[f] = i + 1); endRun(); }})()""")
            c.ok(page.get_attribute("#s-summary", "data-kind") == "unit" and page.locator(".sumfirst").count() == 1, f"{name} {lang}: should be the fullest screen")
            bad = page.evaluate(FITS)
            c.ok(not bad, f"{name} {lang}: end screen does not fit: {bad}")
            page.click("#sumdetb")
            c.ok(page.evaluate("document.getElementById('sumgo').getBoundingClientRect().bottom <= innerHeight + 1"), f"{name} {lang}: details must not push the button away")
            if lang == "en":
                t = page.text_content("#s-summary")
                c.ok("Unit complete!" in t and "stars" in t and "Close details" in t and "right on the first try" in t and "best combo" in t and "To review" in t and "Map" in t and "New rank" in t, f"en: end screen: {t}")
            c.ok(not errors, f"{name} {lang}: JS errors {errors}")

sys.exit(c.done())
