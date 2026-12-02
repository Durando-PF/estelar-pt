"""H4 streamline: Configurações shows the few settings most players need up front (Curso, modo, voz, velocidade da fala,
som, música, backup, Como jogar); the rest sits behind "Mais opções" (open state never saved); Perguntas por rodada and the
level campaign / level select are hidden (code and saved values kept, ?dev shows them). Saved values never change and the
hidden ones keep working; a campaign player keeps every stat. Mais opções works with mouse, keyboard, controller and
touch, and fits an iPhone upright and sideways. Prática livre: Escolher estruturas and Treinar pontos fracos; its summary
button only after a Prática livre run. English course translated."""
import json
import sys

from helpers import FAKE_PAD, PAGE, Checker, game_page, pad_tap, wait_until

E = "window.__estelar"
c = Checker("settings")
VIS = "(s) => { const e = document.querySelector(s); return !!(e && e.offsetParent !== null); }"
UP_FRONT = ["#o-dir", "#o-mode", "#o-voice", "#o-rate", "#testvoice", "#o-sfx", "#o-music",
            "#s-settings [data-act=export]", "#s-settings [data-act=import]", "#s-settings [data-go=help]", "#moreopts"]
MORE = ["#o-readfull", "#o-adv", "#o-gs", "#o-timed", "#o-q"]
ODD = {"mode": "audio", "rate": 1.1, "readFull": 0, "adv": "auto", "gs": 1.2, "timed": "adaptive", "len": 50,
       "sfx": 0.2, "music": 0, "quality": "low", "touch": "follow", "rec": 1}


def vis(page, sel):
    return page.evaluate(VIS, sel)


def open_settings(page):
    page.click("#s-hub [data-go=settings]")
    wait_until(page, "document.querySelector('#s-settings').offsetParent !== null")
    wait_until(page, "document.activeElement && document.activeElement.id === 'o-dir'", timeout=20000)  # the screen's first focus


# 1. desktop: what shows up front, what is behind Mais opções, what is hidden; mouse opens and closes it
with game_page() as (page, errors):
    open_settings(page)
    c.ok(all(vis(page, s) for s in UP_FRONT), "every up-front setting and button should show: " +
         str([s for s in UP_FRONT if not vis(page, s)]))
    c.ok(not any(vis(page, s) for s in MORE), "Mais opções should start closed")
    c.ok(page.get_attribute("#moreopts", "aria-expanded") == "false", "Mais opções: aria-expanded false when closed")
    order = page.evaluate("[...document.querySelectorAll('#s-settings label')].filter(l => l.offsetParent !== null).map(l => l.htmlFor)")
    c.ok(order == ["o-dir", "o-mode", "o-voice", "o-rate", "o-sfx", "o-music"], f"up-front order: {order}")
    page.click("#moreopts")
    c.ok(all(vis(page, s) for s in MORE), "Mais opções should show its settings: " + str([s for s in MORE if not vis(page, s)]))
    c.ok(page.get_attribute("#moreopts", "aria-expanded") == "true" and "Menos opções" in page.inner_text("#moreopts"),
         "Mais opções open: aria-expanded true, label Menos opções")
    c.ok(page.evaluate("document.activeElement.id") == "o-readfull", "opening Mais opções should focus its first setting")
    c.ok(not vis(page, "#o-len") and not vis(page, "#o-touch"),
         "Perguntas por rodada hidden; Controle por toque only on touch screens")
    page.click("#moreopts")
    c.ok(not vis(page, "#o-readfull") and "Mais opções" in page.inner_text("#moreopts"), "Mais opções should close again")
    page.click("#moreopts"); page.click("#s-settings [data-back]"); open_settings(page)
    c.ok(not vis(page, "#o-readfull"), "Configurações should open with Mais opções closed (never remembered)")
    # Como jogar from Configurações, Voltar returns there
    page.click("#s-settings [data-go=help]")
    c.ok(vis(page, "#s-help"), "Como jogar should open from Configurações")
    page.click("#s-help [data-back]")
    c.ok(vis(page, "#s-settings"), "Como jogar's Voltar should return to Configurações")
    # a change behind Mais opções is saved as before
    page.click("#moreopts"); page.select_option("#o-q", "low")
    c.ok(page.evaluate(f"{E}.ST.quality") == "low" and '"quality":"low"' in page.evaluate("localStorage.getItem('estelar_pt_v1')"),
         "a setting behind Mais opções should still save")
    c.ok(not errors, f"JS errors: {errors}")

# 2. saved values: nothing changes by opening, toggling, leaving; hidden ones keep their value and keep working
with game_page() as (page, errors):
    page.evaluate(f"(o) => {{ Object.assign({E}.ST, o); save(); }}", ODD)
    page.reload(); page.wait_for_function("window.__estelar !== undefined")
    before = page.evaluate(f"JSON.stringify({E}.save.settings)")
    open_settings(page)
    shown = page.evaluate("['mode','rate','readfull','adv','gs','timed','len','sfx','music','q','touch'].map(k => document.getElementById('o-' + k).value)")
    c.ok(shown == ["audio", "1.1", "0", "auto", "1.2", "adaptive", "50", "0.2", "0", "low", "follow"],
         f"every control should show its saved value, hidden ones too: {shown}")
    page.click("#moreopts"); page.click("#moreopts"); page.click("#moreopts")
    page.click("#s-settings [data-back]")
    c.ok(page.evaluate(f"JSON.stringify({E}.save.settings)") == before, "opening Configurações / Mais opções changed a saved value")
    page.evaluate(f"{E}.startRun('weak')")
    c.ok(page.evaluate(f"{E}.sess.N") == 50, "the hidden Perguntas por rodada should still set a Prática livre run's length")
    page.evaluate(f"{E}.quitRun()")
    c.ok(page.evaluate(f"JSON.stringify({E}.save.settings)") == before, "a run changed a saved setting")
    c.ok(not errors, f"JS errors: {errors}")

# 3. keyboard: Enter / Space on Mais opções opens it with focus inside; Tab walks on; Esc goes back
with game_page() as (page, errors):
    open_settings(page)
    page.focus("#moreopts"); page.keyboard.press("Enter")
    c.ok(vis(page, "#o-readfull") and page.evaluate("document.activeElement.id") == "o-readfull",
         "keyboard Enter should open Mais opções and focus its first setting")
    page.keyboard.press("Tab")
    c.ok(page.evaluate("document.activeElement.id") == "o-adv", "Tab should go on to the next setting inside Mais opções")
    page.focus("#moreopts"); page.keyboard.press(" ")
    c.ok(not vis(page, "#o-readfull"), "keyboard Space should close Mais opções")
    page.keyboard.press("Escape")
    c.ok(vis(page, "#s-hub"), "Esc should leave Configurações")
    c.ok(not errors, f"JS errors: {errors}")

# 4. controller: D-pad down reaches Mais opções, A opens (focus inside), D-pad walks on, B goes back
with game_page() as (page, errors):
    page.evaluate(FAKE_PAD)
    open_settings(page)
    page.focus("#o-dir")
    for _ in range(20):
        if page.evaluate("document.activeElement.id") == "moreopts":
            break
        pad_tap(page, 13)   # D-pad down
    c.ok(page.evaluate("document.activeElement.id") == "moreopts", "D-pad down should reach Mais opções")
    pad_tap(page, 0)        # A
    c.ok(vis(page, "#o-readfull") and page.evaluate("document.activeElement.id") == "o-readfull",
         "controller A should open Mais opções and focus its first setting")
    pad_tap(page, 13)
    c.ok(page.evaluate("document.activeElement.id") == "o-adv", "D-pad down should walk on inside Mais opções")
    pad_tap(page, 12); pad_tap(page, 12)   # up, up: back to the button
    c.ok(page.evaluate("document.activeElement.id") == "moreopts", "D-pad up should return to Mais opções")
    pad_tap(page, 0)
    c.ok(not vis(page, "#o-readfull"), "controller A again should close Mais opções")
    pad_tap(page, 1)        # B
    c.ok(vis(page, "#s-hub"), "controller B should leave Configurações")
    c.ok(not errors, f"JS errors: {errors}")

# 5. iPhone upright and sideways: tap opens, Controle por toque shows, nothing wider than the screen
for name, vw, vh in [("iPhone upright", 393, 852), ("iPhone sideways", 852, 393)]:
    with game_page(viewport={"width": vw, "height": vh}, device_scale_factor=3, is_mobile=True, has_touch=True) as (page, errors):
        page.tap("#s-hub [data-go=settings]")
        wait_until(page, "document.querySelector('#s-settings').offsetParent !== null")
        page.tap("#moreopts")
        c.ok(vis(page, "#o-readfull") and vis(page, "#o-touch"), f"{name}: tap should open Mais opções with Controle por toque")
        fit = page.evaluate("""(() => { const b = document.getElementById('box').getBoundingClientRect(), s = document.getElementById('s-settings');
          const out = [...s.querySelectorAll('button,select,input,label')].filter(e => e.offsetParent !== null)
            .filter(e => { const r = e.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1; }).map(e => e.id || e.textContent.slice(0, 20));
          return {out, side: s.scrollWidth <= s.clientWidth + 1}; })()""")
        c.ok(not fit["out"] and fit["side"], f"{name}: Configurações wider than the screen: {fit}")
        page.tap("#moreopts")
        c.ok(not vis(page, "#o-readfull"), f"{name}: tap should close Mais opções")
        c.ok(not errors, f"{name}: JS errors {errors}")

# 6. Prática livre trimmed; a campaign player keeps every stat; the summary's Prática livre only after its own runs
with game_page() as (page, errors):
    page.evaluate(f"""(() => {{ const S = {E}.save; S.unlocked = 6; S.answered = 400; S.correct = 333;
      S.forms['nesse'] = {{att: 30, cor: 25, box: 4, hist: [1,1,0,1], rtSum: 60, rtN: 30}}; save(); }})()""")
    page.reload(); page.wait_for_function("window.__estelar !== undefined")
    keep = page.evaluate(f"JSON.stringify({{u: {E}.save.unlocked, a: {E}.save.answered, c: {E}.save.correct, f: {E}.save.forms.nesse}})")
    page.click("#s-hub [data-go=dash]"); page.click("#freebtn")
    shown = page.evaluate("[...document.querySelectorAll('#s-menu .col button')].filter(b => b.offsetParent !== null).map(b => b.dataset.go || b.dataset.back)")
    c.ok(shown == ["dash", "custom", "weak"], f"Prática livre should show Voltar, Escolher estruturas, Treinar pontos fracos: {shown}")
    page.click("#s-menu [data-go=weak]")
    page.evaluate("(() => { const s = window.__estelar.sess; s.correct = 3; s.answered = 4; endRun(); })()")
    page.click("#sumdetb")
    c.ok(vis(page, "#tomenu") and "Nível de campanha" not in page.inner_text("#s-summary"),
         "after a Prática livre run: its button on the summary, no campaign level")
    page.click("#tomenu")
    c.ok(vis(page, "#s-menu"), "the summary's Prática livre should open Prática livre")
    page.evaluate(f"(() => {{ {E}.startRun('step', 'u1-aprender'); const s = {E}.sess; s.correct = s.N; s.answered = s.N; endRun(); }})()")
    page.click("#sumdetb")
    c.ok(not vis(page, "#tomenu"), "after a trail step the summary should not offer Prática livre")
    now = page.evaluate(f"JSON.stringify({{u: {E}.save.unlocked, a: {E}.save.answered - 4, c: {E}.save.correct - 3, f: {E}.save.forms.nesse}})")
    c.ok(json.loads(now)["u"] == 6 and json.loads(now)["f"] == json.loads(keep)["f"],
         f"the campaign level and form stats must be kept: {keep} → {now}")
    page.click("#s-summary [data-go=dash]")
    c.ok("nesse" in page.inner_text("#dash"), "Painel should still show the old stats")
    c.ok(not errors, f"JS errors: {errors}")

# 7. ?dev shows what H4 hides: campaign, level select, Perguntas por rodada
with game_page() as (page, errors):
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    page.click("#s-hub [data-go=dash]"); page.click("#freebtn")
    c.ok(vis(page, "#s-menu [data-go=campaign]") and vis(page, "#s-menu [data-go=levels]"), "?dev should show campaign and level select")
    page.click("#s-menu [data-go=levels]")
    c.ok(vis(page, "#s-levels"), "?dev: Escolher nível should still open")
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    open_settings(page); page.click("#moreopts")
    c.ok(vis(page, "#o-len"), "?dev should show Perguntas por rodada")
    c.ok(not errors, f"JS errors: {errors}")

# 8. English course: translated, Como jogar reachable from Settings (it had no way in before)
with game_page() as (page, errors):
    page.goto(PAGE + "?lang=en"); page.wait_for_function("window.__estelar !== undefined")
    open_settings(page)
    c.ok(page.inner_text("#moreopts").strip() == "More options ▾", f"en label: {page.inner_text('#moreopts')!r}")
    page.click("#moreopts")
    c.ok(page.inner_text("#moreopts").strip() == "Fewer options ▴", f"en label open: {page.inner_text('#moreopts')!r}")
    miss = page.evaluate("""(() => { const t = [...document.querySelectorAll('#s-settings label, #s-settings button, #s-settings option, #s-settings h2')]
      .map(e => e.textContent.trim()); return [...window.__uiMiss].filter(m => !/[(]en-US[)]$/.test(m) && t.includes(m)); })()""")
    c.ok("Settings" in page.inner_text("#settitle") and "Export progress" in page.inner_text("#s-settings"), "en: Settings not translated")
    c.ok(not miss, f"en: untranslated text in Settings: {miss}")
    page.click("#s-settings [data-go=help]")
    c.ok(vis(page, "#s-help") and "Dois tipos de missão" in page.inner_text("#s-help"), "en: How to play from Settings, in Portuguese")
    c.ok(not errors, f"JS errors: {errors}")

# 9. B3 (AUDIT_2026-12-02): a slow device gets Leves for this session only, never saved; the player's own choice is
# saved and ends it. The automatic switch is off under test automation (a busy machine must not change graphics).
with game_page() as (page, errors):
    c.ok(page.evaluate("PERF.off === true"), "the automatic Leves switch should be off under browser automation")
    slow = """(() => { PERF.off = false; const s = G.state; G.state = 'play'; for (let i = 0; i < 90; i++) perfCheck(0.05);
      G.state = s; })()"""
    page.evaluate(slow)
    c.ok(page.evaluate("!HQ() && fxAuto && ST.quality === 'high'"), "a slow device should get Leves for the session, choice kept")
    saved = json.loads(page.evaluate("localStorage.getItem('estelar_pt_v1') || '{}'"))
    c.ok(saved.get("settings", {}).get("quality") != "low", f"the automatic Leves must not be saved: {saved.get('settings')}")
    c.ok("nesta sessão" in page.evaluate("window.__toasts.join()"), "a toast should say Leves is on for this session")
    page.evaluate(f"{E}.showScreen('hub')")
    c.ok(page.evaluate("document.body.classList.contains('lowfx')"), "the hub should go light with the automatic Leves")
    open_settings(page); page.click("#moreopts")
    c.ok(page.input_value("#o-q") == "low", f"Configurações should show Leves while it is on: {page.input_value('#o-q')}")
    page.select_option("#o-q", "high")
    c.ok(page.evaluate("HQ() && !fxAuto && ST.quality === 'high'"), "choosing Bonitos should end the automatic Leves")
    page.evaluate(slow)
    c.ok(page.evaluate("HQ()"), "after the player's own choice the automatic switch should not come back")
    page.reload(); page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.evaluate("HQ() && !fxAuto"), "a new visit should start on the player's choice")
    page.evaluate(slow)
    page.evaluate(f"{E}.showScreen('hub')"); page.evaluate(f"{E}.showScreen('settings')")
    page.click("#moreopts")
    page.select_option("#o-q", "low")
    saved = json.loads(page.evaluate("localStorage.getItem('estelar_pt_v1')"))
    c.ok(saved["settings"]["quality"] == "low", "choosing Leves should be saved")
    c.ok(not errors, f"JS errors: {errors}")

sys.exit(c.done())
