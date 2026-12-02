"""Developer mode (?dev in the address): a separate test save, so the real progress is never touched; the step card can
mark a step or its whole unit done (3 stars) without playing, and wipe the test save. Without ?dev nothing of it shows."""
import sys

from helpers import PAGE, Checker, game_page

E = "window.__estelar"
c = Checker("dev")

with game_page() as (page, errors):
    # 1. normal play: no dev buttons, no badge, the real save key
    page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
    page.click("#path [data-step=u1-aprender]")
    c.ok(page.is_visible("#sc-go") and not page.is_visible("#sc-dev") and not page.is_visible("#devbadge"),
         "without ?dev the step card must show no dev buttons and no badge")
    c.ok(page.evaluate("EstelarSave.KEY") == "estelar_pt_v1", "without ?dev the real save key is used")
    page.evaluate(f"{E}.completeStep({E}.STEP['u1-aprender'], 7, 10)")   # some real progress
    real = page.evaluate("localStorage.getItem('estelar_pt_v1')")
    c.ok(real and '"u1-aprender"' in real, "the real save should hold the real step")

    # 2. ?dev: its own save, starts fresh; the real save is never touched
    page.goto(PAGE + "?dev")
    page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.evaluate("EstelarSave.KEY") == "estelar_pt_v1_dev", "?dev should play a separate test save")
    c.ok(page.is_visible("#devbadge"), "?dev should show the DEV badge")
    c.ok(page.evaluate(f"Object.keys({E}.save.trail.steps).length") == 0, "the test save should start empty")
    page.click("[data-place=atirador]"); page.click("#wlist .wcard.cur")
    page.click("#path [data-step=u1-aprender]")
    c.ok(page.is_visible("#sc-dev"), "?dev should show the dev buttons on the step card")
    page.click("#sc-devstep")
    c.ok(page.is_visible("#s-summary"), "Passo feito should end like a run: the summary (reward)")
    page.click("#totrail")
    c.ok(page.is_visible("#s-trail"), "Mapa should go back to the trail")
    c.ok(page.evaluate(f"{E}.save.trail.steps['u1-aprender'].stars") == 3, "Passo feito should give the step 3 stars")
    c.ok(page.evaluate("document.querySelector('#path .node.cur').dataset.step") == "u1-praticar",
         "the trail should glow the next step after Passo feito")
    page.click("#path [data-step=u1-praticar]")
    page.click("#sc-devunit")
    r = page.evaluate(f"{E}.STEP['u1-aprender'].unit.steps.map(st => ({E}.save.trail.steps[st.id] || {{}}).stars || 0)")
    c.ok(all(s == 3 for s in r), f"Unidade feita should give every step of the unit 3 stars: {r}")
    c.ok(page.evaluate(f"{E}.recommend().step.id") == "u0-aprender-1", "after a whole unit, Jogar should offer its Carga station (side turn)")
    c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == real, "dev actions must never change the real save")

    # 3. Apagar teste: wipes only the test save
    c.ok("Unidade completa!" in page.inner_text("#sumbody h2"), "Unidade feita should end on Unidade completa")
    page.click("#totrail")
    page.once("dialog", lambda d: d.accept())
    page.click("#path [data-step=u1-aprender]")
    page.click("#sc-devreset")
    page.wait_for_function("window.__estelar !== undefined && Object.keys(window.__estelar.save.trail.steps).length === 0")
    c.ok(page.evaluate("EstelarSave.KEY") == "estelar_pt_v1_dev", "after Apagar teste the page is still in dev mode")
    c.ok(page.evaluate("localStorage.getItem('estelar_pt_v1')") == real, "Apagar teste must not touch the real save")

    # 4. English course: its own test save too
    page.goto(PAGE + "?lang=en&dev")
    page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.evaluate("EstelarSave.KEY") == "estelar_en_v1_dev", "?lang=en&dev should use the English test save")
    c.ok(page.evaluate("localStorage.getItem('estelar_en_v1')") is None, "the English real save must not be created by dev mode")
    c.ok(not errors, f"JS errors: {errors}")

sys.exit(c.done())
