"""Varied paths and rewards (P1–P3).
P1: each unit has its own road shape and colour; the unit's planet sits on the road after the last step (opens the
    unit's next step, glows when the unit is complete); asteroids and the mascot never cover a step.
P2: after a step run: stars pop in, "+N XP" counts up to the XP the run gave, the rank bar fills; a headline for firsts
    (first star, first ★★★, new rank). Leves shows the end state at once.
P3: a run that finishes a unit shows "Unidade completa!" full screen first; Continuar / a tap / Enter go on to the
    summary. Dev mode's ⚡ buttons show the same screens."""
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
    c.ok(page.is_visible("#s-unitdone") and not page.is_visible("#s-summary"), "finishing a unit should show Unidade completa first")
    t = page.inner_text("#udbody")
    c.ok("Unidade completa!" in t and "Unidade 1" in t and "Carga 1" in t and "Próxima unidade: Unidade 2" in t, f"Unidade completa text: {t}")
    c.ok(page.evaluate("document.activeElement && document.activeElement.id") == "udgo", "Continuar should have the focus (Enter / A)")
    page.keyboard.press("Enter")
    c.ok(wait_until(page, "!document.querySelector('#s-summary').classList.contains('hidden')"), "Enter should go on to the summary")
    # a tap anywhere also goes on
    page.evaluate(f"(() => {{ const E = {E}; E.save.trail.steps = {{}}; E.STEP['u2-aprender'].unit.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); }})()")
    page.evaluate(f"({FIN})('u2-chefe')")
    page.mouse.click(60, 600)
    c.ok(wait_until(page, "!document.querySelector('#s-summary').classList.contains('hidden')"), "a tap on Unidade completa should go on to the summary")
    # a run that doesn't finish its unit goes straight to the summary; replaying a finished unit doesn't celebrate again
    page.evaluate(f"({FIN})('u2-chefe')")
    c.ok(page.is_visible("#s-summary") and not page.is_visible("#s-unitdone"), "replaying a finished unit should not celebrate again")
    c.ok(not errors, f"JS errors (P3): {errors}")

with game_page() as (page, errors):
    # dev mode: ⚡ Passo feito shows the reward, ⚡ Unidade feita shows Unidade completa
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur"); page.click("#path [data-step=u1-aprender]"); page.click("#sc-devstep")
    c.ok(page.is_visible("#s-summary") and page.inner_text("#sumbody .sumfirst") == "Sua primeira estrela!", "dev Passo feito should show the reward")
    page.click("#totrail"); page.click("#path [data-step=u1-praticar]"); page.click("#sc-devunit")
    c.ok(page.is_visible("#s-unitdone"), "dev Unidade feita should show Unidade completa")
    page.click("#udgo")
    c.ok(page.is_visible("#s-summary"), "dev: Continuar goes on to the summary")
    page.click("#totrail")
    c.ok(page.locator("#path .uplanet.done").count() == 1, "a complete unit's planet should glow")
    c.ok(not errors, f"JS errors (dev): {errors}")

with game_page() as (page, errors):
    # English course: the new texts are translated
    page.goto(PAGE + "?lang=en"); page.wait_for_function("window.__estelar !== undefined")
    page.evaluate(f"(() => {{ const E = {E}; const u = E.UNITS.find(u => u.game === 'shooter'); u.steps.slice(0, -1).forEach(st => E.completeStep(st, 10, 10)); window.__last = u.steps[u.steps.length - 1].id; }})()")
    page.evaluate(f"({FIN})(window.__last)")
    t = page.inner_text("#s-unitdone")
    c.ok("Unit complete!" in t and "Continue" in t, f"en: Unidade completa should be in English: {t}")
    c.ok(not errors, f"JS errors (en): {errors}")

sys.exit(c.done())
