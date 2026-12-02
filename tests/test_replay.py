"""Answer screen and voice (owner, 2026-12-01):
1. Carga never shows the English word before you answer, Aprender included (owner, iPhone: the picture is the help);
   the meaning shows in the feedback after the answer.
2. After a right answer the whole sentence shows with its translation and is read aloud (Carga too: the stream waits
   about 2 s for it before the next order; Só texto: no wait). A wrong answer shows the sentence and its translation.
3. 🐢 slow replay: V / controller Back / the 🐢 button / the pause screen play the same line at 0.7x the speech speed
   (recordings keep their pitch; the device voice too); 🔊 / R stay at normal speed; en labels translated."""
import sys

from helpers import PAGE, Checker, game_page, game_wait, pad_tap, wait_until

E = "window.__estelar"
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.startRun('step', id); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.q.type; }"""
# fake media + speech: record what plays and how fast
FAKE = """() => { window.__plays = []; window.__spoken = [];
  HTMLMediaElement.prototype.play = function () { const el = this, src = this.getAttribute('src') || this.src;
    window.__plays.push({src: src.replace(/^.*?(voice\\/)/, '$1'), rate: this.playbackRate, pitch: this.preservesPitch});
    setTimeout(() => el.dispatchEvent(new Event('playing')), 5); return Promise.resolve(); };
  HTMLMediaElement.prototype.pause = function () {};
  speechSynthesis.cancel = () => {};
  speechSynthesis.speak = u => { if (!u.__hush) window.__spoken.push({text: u.text, rate: u.rate}); }; }"""
TARGET_TOUCH = f"""(() => {{ const E = {E}, q = E.G.q, t = E.G.objs.find(o => o.isT && !o.dead && !o.done);
  t.y = 300; t.ghost = false; E.G.lastBullet = {{aim: t}}; E.answer(t, q.act === 'shoot' ? 'shot' : 'touch'); return E.G.phase; }})()"""


def main():
    c = Checker("replay")
    try:
        return run(c)
    except Exception:
        import traceback
        print("replay: FAIL (crashed; traceback follows)")
        traceback.print_exc()
        return 1


def run(c):
    # 1. English under the order: Aprender only
    with game_page() as (page, errors):
        page.evaluate(START, "u0-aprender-1")
        c.ok(not page.evaluate(f"{E}.G.q.hint") and "(" not in page.inner_text("#qhint"), "Aprender should not show the English word")
        for step in ("u0-aprender-1", "u0-praticar", "u0-chefe", "u0-escrever"):
            page.evaluate(f"{E}.quitRun()")
            page.evaluate(START, step)
            n = page.evaluate(f"(() => {{ const E = {E}; let s = 0; for (let i = 0; i < 100; i++) s += !!E.genObj('v:sapato').hint; return s; }})()")
            c.ok(n == 0, f"{step} should not show the English before the answer: {n}/100")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. the whole sentence after the answer (Carga), read aloud; the stream waits for it
    with game_page() as (page, errors):
        page.evaluate(FAKE)
        page.evaluate(START, "u0-praticar")
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{full: q.full, en: q.en}}; }})()")
        qi = page.evaluate(f"{E}.sess.qi")
        # answer and step the game by hand in one task (update(0.05) = 0.05 s of game time): between test calls the
        # game's own clock would run on, so on a busy machine the next order could come before the check
        r = page.evaluate(f"""() => {{ const E = {E}, step = s => {{ for (let i = 0; i < Math.round(s / 0.05); i++) update(0.05); }};
          const phase = {TARGET_TOUCH}, o = {{phase, fb: document.getElementById('fb').innerText, qt: document.getElementById('qtext').innerText, last: E.TTS.last}};
          step(1.2); o.wait = E.sess.qi; step(1.5); o.next = E.sess.qi; return o; }}""")
        c.ok(r["phase"] == "resolved", "the right bubble should resolve")
        fb, qt = r["fb"], r["qt"]
        c.ok(qt.strip() == q["full"] and "✔" in fb and q["en"] in fb, f"the right answer should show the whole order and its translation: {qt} / {fb} / {q}")
        c.ok(r["last"] == [q["full"]], f"the whole order should be read aloud: {r['last']}")
        c.ok(r["wait"] == qi, "the next order should wait for the sentence")
        c.ok(r["next"] == qi + 1, "the next order should follow after it")
        # a wrong answer: the order and its translation
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{full: q.full, en: q.en}}; }})()")
        page.evaluate(f"{E}.G.phase = 'active'")
        page.evaluate(f"{E}.renderPanel('bad')")
        c.ok(q["en"] in page.inner_text("#fb") and page.inner_text("#qtext").lower().replace(" ", "") in q["full"].lower().replace(" ", ""),
             f"a wrong answer should show the sentence and translation: {page.inner_text('#qtext')} / {page.inner_text('#fb')}")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):   # Só texto: nothing to wait for
        page.evaluate(f"{E}.ST.mode = 'text'")
        page.evaluate(START, "u0-praticar")
        qi = page.evaluate(f"{E}.sess.qi")
        page.evaluate(TARGET_TOUCH)
        game_wait(page, 1.3)
        c.ok(page.evaluate(f"{E}.sess.qi") == qi + 1, "Só texto: the next order follows at once")
        c.ok(not errors, f"JS errors: {errors}")

    # 3. slow replay
    with game_page() as (page, errors):
        page.evaluate(FAKE)
        page.evaluate(START, "u0-praticar")
        rate = page.evaluate(f"{E}.ST.rate")
        page.evaluate("window.__plays = []")
        page.keyboard.press("r")
        page.keyboard.press("v")
        wait_until(page, "window.__plays.length >= 2")
        plays = page.evaluate("window.__plays")
        c.ok(len(plays) == 2 and plays[0]["src"] == plays[1]["src"], f"R and V should play the same recording: {plays}")
        c.ok(abs(plays[0]["rate"] - rate) < 1e-6 and abs(plays[1]["rate"] - rate * 0.7) < 1e-6 and plays[1]["pitch"] is True,
             f"V should play at 0.7x with the pitch kept: {plays} (speed {rate})")
        page.evaluate("window.__plays = []; document.getElementById('tb-slow').click()")
        wait_until(page, "window.__plays.length >= 1")
        c.ok([round(p["rate"], 4) for p in page.evaluate("window.__plays")] == [round(rate * 0.7, 4)], "the 🐢 button should play slowly")
        page.evaluate(f"{E}.pauseGame(); window.__plays = []")
        page.click("#pslow")
        wait_until(page, "window.__plays.length >= 1")
        c.ok([round(p["rate"], 4) for p in page.evaluate("window.__plays")] == [round(rate * 0.7, 4)], "the pause screen's Ouvir devagar should play slowly")
        page.evaluate(f"{E}.resumeGame()")
        # controller: Back = slowly, Y = normal
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")
        page.evaluate("window.__plays = []")
        pad_tap(page, 8)
        pad_tap(page, 3)
        wait_until(page, "window.__plays.length >= 2")
        rs = [round(p["rate"], 4) for p in page.evaluate("window.__plays")]
        c.ok(rs == [round(rate * 0.7, 4), round(rate, 4)], f"controller Back = slowly, Y = normal: {rs}")
        # the device voice (a device voice chosen) slows down too
        page.evaluate(f"{E}.ST.rec = 0; window.__spoken = []")
        page.keyboard.press("v")
        sp = page.evaluate("window.__spoken")
        c.ok(sp and abs(sp[0]["rate"] - rate * 0.7) < 1e-6, f"the device voice should slow down too: {sp}")
        page.evaluate(f"{E}.ST.rec = 1")
        c.ok(not errors, f"JS errors: {errors}")

    # Atirador: the sentence read again after a right answer; slow works there too
    with game_page() as (page, errors):
        page.evaluate(FAKE)
        page.evaluate(START, "u1-praticar")
        full = page.evaluate(f"{E}.G.q.full")
        page.evaluate(f"(() => {{ const E = {E}, t = E.G.objs.find(o => o.isT); E.G.lastBullet = {{aim: t}}; E.answer(t, 'shot', t.x); }})()")
        c.ok(page.evaluate(f"{E}.G.phase") == "resolved" and page.evaluate(f"{E}.TTS.last") == [full], "Atirador: the whole sentence after a right answer")
        page.evaluate("window.__plays = []")
        page.keyboard.press("v")
        wait_until(page, "window.__plays.length >= 1")
        rs = [round(p["rate"], 4) for p in page.evaluate("window.__plays")]
        c.ok(rs and all(r == round(page.evaluate(f"{E}.ST.rate") * 0.7, 4) for r in rs), f"Atirador: V plays slowly: {rs}")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        page.evaluate(START, page.evaluate(f"{E}.STEPS.find(s => s.unit.game === 'objects' && s.type === 'praticar').id"))
        c.ok(page.get_attribute("#tb-slow", "aria-label") == "Hear slowly", f"en: 🐢 label: {page.get_attribute('#tb-slow', 'aria-label')}")
        c.ok(page.evaluate(f"{E}.G.q.hint") is None, "en Praticar: no translation before the answer")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
