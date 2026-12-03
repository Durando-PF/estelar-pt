"""iPhone bugs from play-testing (2026-12-01), on a landscape touch phone:
1. Locking the phone (page hidden) pauses the run, stops the voice and suspends the music's AudioContext; unlocking
   resumes it with the music scheduled from now (no backlog), and the run stays paused. audioInit (first tap) resumes
   a suspended context.
2. Por quê? opens one box; "Got it" closes it and nothing reopens it straight away (no second box), in both the
   retry (wrong answer) and resolved (right answer) phases; the closing click stops at the button; Por quê? works
   again afterwards.
3. The black strip (Home Screen app, upright): a height short by exactly the status bar is filled; nothing else changes."""
import sys
import time

from playwright.sync_api import sync_playwright

from helpers import PAGE, Checker, game_page, wait_until

PHONE = dict(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3)

START = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.settings.mix = 0; E.playRecommended('shooter');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(25); return E.G.phase; }"""
NEXT_ACTIVE = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 2000 && !(E.G.state === 'play' && E.G.phase === 'active'); i++) { if (E.G.phase === 'resolved') { E.G.pt = 9; document.getElementById('cont').click(); } await s(25); }
  return E.G.phase; }"""
ANSWER = """(right) => { const G = window.__estelar.G, q = G.q;
  const o = G.objs.find(o => o.word && (right ? o.isT : !o.isT)); window.__estelar.answer(o, 'shot'); return G.phase; }"""
HIDE = """(h) => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => h});
  Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => h ? 'hidden' : 'visible'});
  document.dispatchEvent(new Event('visibilitychange')); }"""
AUDIO = "({state: AU.ctx && AU.ctx.state, t: AU.ctx && AU.ctx.currentTime, next: AU.next, step: AU.step, g: window.__estelar.G.state})"


def lifecycle(c, page):
    c.ok(page.evaluate(START) == "active", "run did not start")
    page.tap("#touch", position={"x": 400, "y": 300})  # the first tap starts the audio
    page.wait_for_function("AU.ctx && AU.ctx.state === 'running'", timeout=20000)
    page.evaluate("window.__stops = 0; const sv = stopVoice; stopVoice = () => { window.__stops++; sv(); }")
    s0 = page.evaluate(AUDIO)
    page.evaluate(HIDE, True)
    page.wait_for_function("AU.ctx.state === 'suspended'", timeout=20000)
    a = page.evaluate(AUDIO)
    c.ok(a["g"] == "paused", f"page hidden: the run should pause, state {a['g']}")
    c.ok(page.evaluate("window.__stops") >= 1, "page hidden: the voice was not stopped")
    time.sleep(0.4)
    b = page.evaluate(AUDIO)
    c.ok(b["step"] == a["step"], f"page hidden: music kept being scheduled ({a['step']} → {b['step']})")
    c.ok(b["step"] >= s0["step"], "music step went backwards")
    page.evaluate(HIDE, False)
    page.wait_for_function("AU.ctx.state === 'running'", timeout=20000)
    # schedule once, then read, in one task: on a busy machine the 50 ms music timer runs late and the clock moves on alone
    v = page.evaluate(f"(musicTick(), {AUDIO})")
    c.ok(v["g"] == "paused", f"page visible again: the run should stay paused, state {v['g']}")
    c.ok(v["t"] - 0.1 <= v["next"] <= v["t"] + 0.35, f"music not restarted from now: next {v['next']:.2f}, now {v['t']:.2f}")
    c.ok(wait_until(page, f"AU.step > {v['step']}"), "music did not start again after the page came back")
    # pagehide (Home Screen app closed / switched) suspends too; a tap (audioInit) resumes
    page.evaluate("dispatchEvent(new Event('pagehide'))")
    page.wait_for_function("AU.ctx.state === 'suspended'", timeout=20000)
    page.tap("#box", position={"x": 5, "y": 5})
    c.ok(page.evaluate("AU.ctx.state") in ("running",) or page.wait_for_function("AU.ctx.state === 'running'", timeout=20000),
         "a tap did not resume the suspended audio")
    # hidden on the hub (no run): no error, audio suspended, nothing paused
    page.evaluate("window.__estelar.quitRun()")
    page.evaluate(HIDE, True)
    page.wait_for_function("AU.ctx.state === 'suspended'", timeout=20000)
    c.ok(page.evaluate("window.__estelar.G.state") != "paused", "hidden outside a run should not pause anything")
    page.evaluate(HIDE, False)


def explainer(c, page, right):
    tag = "right answer (resolved)" if right else "wrong answer (retry)"
    ph0 = page.evaluate(NEXT_ACTIVE)
    c.ok(ph0 == "active", f"{tag}: no active question: {ph0} {page.evaluate('[window.__estelar.G.state, window.__estelar.G.explainOpen, window.__estelar.ST.adv]')}")
    ph = page.evaluate(ANSWER, right)
    c.ok(ph == ("resolved" if right else "retry"), f"{tag}: phase {ph}")
    page.wait_for_function("!document.getElementById('whyb').classList.contains('hidden')", timeout=20000)
    page.evaluate("""() => { window.__opens = 0; window.__bubbled = 0; if (window.__spy) return; window.__spy = 1; const ex = document.getElementById('explain');
      new MutationObserver(() => { if (!ex.classList.contains('hidden')) window.__opens++; }).observe(ex, {attributes: true});
      document.addEventListener('click', e => { if (e.target.id === 'exclose') window.__bubbled++; }); }""")
    page.tap("#whyb")
    c.ok(page.is_visible("#explain"), f"{tag}: Por quê? did not open the box")
    page.evaluate("document.getElementById('exbody').dataset.mark = '1'; document.getElementById('whyb').click()")
    c.ok(page.evaluate("document.getElementById('exbody').dataset.mark") == "1", f"{tag}: a second open re-rendered the open box")
    page.evaluate("window.__estelar.G.exClosedAt = -1e9")
    page.tap("#exclose")
    c.ok(not page.is_visible("#explain"), f"{tag}: Got it did not close the box")
    c.ok(page.evaluate("window.__estelar.G.exClosedAt") > 0, f"{tag}: closing did not start the no-reopening moment")
    # whatever follows the closing tap straight away (a stray click on Por quê?, E, a controller X) opens nothing
    # (the 400 ms moment restarted in the same task: on a busy machine the test itself can take longer than that to get here)
    page.evaluate("window.__estelar.G.exClosedAt = performance.now(); document.getElementById('whyb').click(); window.__estelar.G.explainOpen || dispatchEvent(new KeyboardEvent('keydown', {key: 'e'}))")
    c.ok(not page.is_visible("#explain"), f"{tag}: a second box opened right after Got it")
    c.ok(page.evaluate("window.__opens") == 1, f"{tag}: the box opened {page.evaluate('window.__opens')} times")
    c.ok(page.evaluate("window.__bubbled") == 0, f"{tag}: the Got it click reached the page")
    wait_until(page, "performance.now() - window.__estelar.G.exClosedAt > 450")
    page.tap("#whyb")
    c.ok(page.is_visible("#explain"), f"{tag}: Por quê? does not open again after a moment")
    page.tap("#exclose")
    c.ok(not page.is_visible("#explain"), f"{tag}: second Got it did not close")
    if not right:
        page.evaluate("window.__estelar.G.phase === 'retry' && document.getElementById('skipb').click()")


def strip(c):
    """Fake iOS numbers: (what, reported w x h, screen w x h, top inset, bottom inset, installed, filled?)."""
    STAGE = """() => { const b = document.getElementById('box').getBoundingClientRect(); return {h: Math.round(b.height), w: Math.round(b.width), top: Math.round(b.top),
      sat: parseInt(document.getElementById('box').style.getPropertyValue('--sat')) * STG.s, sab: parseInt(document.getElementById('box').style.getPropertyValue('--sab')) * STG.s, html: document.documentElement.style.height, sc: scrollY}; }"""
    for what, w, h, sw, sh, top, bot, app, filled in [
            ("the owner's iPhone", 402, 812, 402, 874, 62, 34, True, True),
            ("the same, no bottom inset reported", 402, 812, 402, 874, 62, 0, True, True),
            ("an iPhone 13", 390, 797, 390, 844, 47, 34, True, True),
            ("right height", 402, 874, 402, 874, 62, 34, True, False),
            ("a Safari tab", 402, 812, 402, 874, 62, 34, False, False),
            ("another gap (keyboard)", 402, 560, 402, 874, 62, 34, True, False),
            ("no top inset", 402, 812, 402, 874, 0, 34, True, False),
            ("sideways", 874, 402, 402, 874, 0, 21, True, False),
            ("desktop", 1280, 720, 1280, 782, 62, 0, False, False)]:
        with game_page(viewport={"width": w, "height": h}, screen={"width": sw, "height": sh}) as (page, errors):
            page.evaluate(f"""(() => {{ Object.defineProperty(navigator, 'standalone', {{configurable: true, get: () => {'true' if app else 'undefined'}}});
              safeProbe.style.paddingTop = '{top}px'; safeProbe.style.paddingBottom = '{bot}px'; fit(); }})()""")
            s = page.evaluate(STAGE)
            c.ok(abs(page.evaluate("screen.height") - sh) < 1, f"{what}: the fake screen is wrong")
            if filled:
                c.ok(abs(s["h"] - sh) <= 1 and abs(s["w"] - w) <= 1 and s["top"] == 0 and s["html"] == f"{sh}px", f"{what}: the stage should fill the screen: {s}")
                c.ok(abs(s["sat"] - top) <= 1 and s["sab"] >= 33, f"{what}: status bar and home bar must stay clear: {s}")
                c.ok(s["sc"] == 0 and page.evaluate("(scrollTo(0, 50), true)") and wait_until(page, "scrollY === 0"), f"{what}: a scroll must snap back")
                # iOS later reports the right height: plain layout again, nothing left behind
                page.set_viewport_size({"width": w, "height": sh})
                c.ok(wait_until(page, "document.documentElement.style.height === '' && document.body.style.height === ''"), f"{what}: the fix should switch itself off")
                c.ok(abs(page.evaluate(STAGE)["h"] - sh) <= 1, f"{what}: full height with the right report")
            else:
                c.ok(s["h"] <= h + 1 and s["html"] == "", f"{what}: nothing should change: {s}")
            c.ok(not errors, f"{what}: JS errors {errors}")


def main():
    c = Checker("ios_bugs")
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = browser.new_context(**PHONE)
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script("if (!sessionStorage.getItem('__s')) { sessionStorage.setItem('__s', '1'); localStorage.clear(); localStorage.setItem('estelar_dir', 'pt'); }")
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        lifecycle(c, page)
        c.ok(page.evaluate(START) == "active", "second run did not start")
        explainer(c, page, right=False)
        explainer(c, page, right=True)
        c.ok(not errors, f"page errors: {errors}")
        browser.close()
    strip(c)
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
