"""Ouvir (listening only) can't get you stuck, and este <-> esse counts as right (owner, 2026-11-29).
1. A voice that never starts: the text appears by itself with a note; a voice that starts: the text stays hidden.
   The tap that starts a run speaks (or primes speech once).
2. Touch shows "Toque 🔊 para ouvir de novo"; keyboard / controller keep "R / Y".
3. The first Ouvir run explains the task once; "Mostrar texto" (button, T, controller LB) shows the text and counts
   like a hint (no memory credit).
4. este / esse swapped: right for the run (score, stars), logged 'variant', no memory change; aquele still wrong;
   the Por quê? text says so."""
import sys

from helpers import Checker, game_page, pad_tap, wait_until

E = "window.__estelar"
# fake speech: mode 'never' = blocked (onstart never fires), 'start' = a working voice
FAKE = """(mode) => { const E = window.__estelar; window.__spoken = [];
  if (!E.TTS.voices.length) E.TTS.voices.push({name: 'Teste', lang: 'pt-BR'});
  /* the "Sem som?" timer fires when the test says so (SILENCE), never by the clock: a busy machine can't make it early */
  E.TTS.silenceMs = 77777; window.__sil = [];
  if (!window.__st) { window.__st = setTimeout; window.setTimeout = (f, ms, ...a) => ms === 77777 ? (window.__sil.push(f), 0) : window.__st(f, ms, ...a); }
  E.ST.adv = 'auto'; E.ST.readFull = 0; E.ST.rec = 0;  // device voice (recordings: test_voice.py)
  speechSynthesis.cancel = () => {};
  speechSynthesis.speak = u => { window.__spoken.push({text: u.text, vol: u.volume});
    if (mode === 'start') setTimeout(() => u.onstart && u.onstart(), 30); }; }"""
START = """async (id) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  const before = window.__spoken.length; E.startRun('step', id); const inTap = window.__spoken.length - before;
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return inTap; }"""
SILENCE = "window.__sil.splice(0).forEach(f => f())"
QT = "document.querySelector('#qtext').innerText"
QH = "document.querySelector('#qhint').innerText"


def run(c):
    # 0. Voice choice (2026-11-30): never default to an iPhone joke voice; prefer Premium / Enhanced; a chosen voice stays
    with game_page() as (page, errors):
        pick = """(names) => { const E = window.__estelar;
          speechSynthesis.getVoices = () => names.map(([name, lang, uri]) => ({name, lang, voiceURI: uri || name}));
          E.loadVoices(); return [E.TTS.voice && E.TTS.voice.name, E.TTS.voices.map(v => v.name)]; }"""
        ios = [["Eddy (Português (Brasil))", "pt-BR", "com.apple.eloquence.pt-BR.Eddy"],
               ["Flo (Português (Brasil))", "pt-BR", "com.apple.eloquence.pt-BR.Flo"],
               ["Vovó (Português (Brasil))", "pt-BR", "com.apple.eloquence.pt-BR.Grandma"],
               ["Joana", "pt-PT", "com.apple.voice.compact.pt-PT.Joana"],
               ["Luciana", "pt-BR", "com.apple.voice.compact.pt-BR.Luciana"]]
        c.ok(page.evaluate(pick, ios)[0] == "Luciana", f"iPhone: should skip joke voices: {page.evaluate(pick, ios)}")
        prem = ios + [["Luciana (Premium)", "pt-BR", "com.apple.voice.premium.pt-BR.Luciana"]]
        c.ok(page.evaluate(pick, prem)[0] == "Luciana (Premium)", f"iPhone: should prefer Premium: {page.evaluate(pick, prem)}")
        pc = [["Microsoft Daniel - Portuguese (Brazil)", "pt-BR"], ["Google português do Brasil", "pt-BR"],
              ["Microsoft Francisca Online (Natural) - Portuguese (Brazil)", "pt-BR"]]
        c.ok(page.evaluate(pick, pc)[0].startswith("Microsoft Francisca"), f"Edge: Francisca Natural first: {page.evaluate(pick, pc)}")
        c.ok(page.evaluate(pick, pc[:2])[0].startswith("Google"), f"Chrome: Google voice first: {page.evaluate(pick, pc[:2])}")
        names = page.evaluate(pick, prem)[1]
        c.ok(names[0] == "Luciana (Premium)" and names[-1] == "Joana" and names.index("Eddy (Português (Brasil))") > names.index("Luciana"),
             f"menu order should be best first: {names}")
        page.evaluate(f"{E}.ST.voice = 'Flo (Português (Brasil))'")
        c.ok(page.evaluate(pick, prem)[0] == "Flo (Português (Brasil))", "a voice the player chose should be kept")
        c.ok(not errors, f"JS errors: {errors}")

    # 1. Silence detection + priming
    with game_page() as (page, errors):
        page.evaluate(FAKE, "never")
        in_tap = page.evaluate(START, "u0-ouvir")
        c.ok(in_tap >= 1, "the tap that starts an Ouvir run did not speak")
        c.ok("Ouça" in page.evaluate(QT), f"Ouvir should start with the text hidden: {page.evaluate(QT)}")
        page.evaluate(SILENCE)
        page.wait_for_function(f"{QH}.includes('Sem som')", timeout=20000)
        q = page.evaluate(f"(() => {{ const q = {E}.G.q; return {{full: q.full, shown: q.shown, hinted: q.hinted}}; }})()")
        qt = page.evaluate(QT)
        c.ok("Ouça" not in qt and q["full"].split(" ")[-1].rstrip("!.").lower() in qt.lower(), f"silent voice: text did not appear: {qt} / {q}")
        c.ok(q["shown"] == "silence" and q["hinted"], f"auto-shown text should count like a hint: {q}")
        c.ok(not page.is_visible("#showtxt"), "Mostrar texto still visible after the text appeared")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):
        page.evaluate(FAKE, "start")
        page.evaluate(START, "u0-ouvir")
        wait_until(page, f"{E}.TTS.started")
        c.ok(page.evaluate("window.__sil.length") > 0, "the silence timer was not set")
        page.evaluate(SILENCE)
        c.ok("Ouça" in page.evaluate(QT) and "Sem som" not in page.evaluate(QH), "a working voice should keep the text hidden")
        c.ok(page.evaluate(f"!{E}.G.q.shown && !{E}.G.q.hinted"), "a working voice should not mark the question as hinted")
        # replaying with a voice that is now blocked reveals the text too
        page.evaluate(FAKE, "never")
        page.click("#tb-say", force=True) if page.is_visible("#tb-say") else page.keyboard.press("r")
        wait_until(page, "window.__sil.length > 0")
        page.evaluate(SILENCE)
        page.wait_for_function(f"{QH}.includes('Sem som')", timeout=20000)
        c.ok(True, "")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):   # a run whose first question isn't spoken still primes speech, once
        page.evaluate(FAKE, "start")
        page.evaluate(f"{E}.ST.mode = 'text'")
        page.evaluate(START, "u0-praticar")
        sp = page.evaluate("window.__spoken")
        c.ok(len(sp) == 1 and sp[0]["vol"] == 0, f"text-only run should prime speech with one silent utterance: {sp}")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-praticar")
        c.ok(len(page.evaluate("window.__spoken")) == 1, "speech primed more than once")
        c.ok(not errors, f"JS errors: {errors}")

    # B2 (AUDIT_2026-12-02): a first line played from a recording still unlocks the device voice (its fallback on iOS)
    with game_page() as (page, errors):
        page.evaluate(FAKE, "start")
        page.evaluate(f"""() => {{ {E}.ST.rec = 1; HTMLMediaElement.prototype.play = function () {{ return Promise.resolve(); }}; }}""")
        page.evaluate(START, "u1-praticar")
        sp = page.evaluate("window.__spoken")
        c.ok(page.evaluate(f"{E}.TTS.recSpoke") is True, "the first line should have come from a recording")
        c.ok(len(sp) == 1 and sp[0]["vol"] == 0 and not sp[0]["text"].strip(),
             f"a recorded first line should still prime the device voice with one silent utterance: {sp}")
        c.ok(page.evaluate(f"{E}.TTS.primed") is True, "speech not marked primed")
        page.evaluate(f"{E}.quitRun()")
        c.ok(not errors, f"JS errors: {errors}")

    # 2 + 3. Hints, first-time line, Mostrar texto (keyboard / button)
    with game_page() as (page, errors):
        page.evaluate(FAKE, "start")
        page.evaluate(START, "u0-ouvir")
        c.ok("R / Y para repetir" in page.evaluate(QT) and "Toque" not in page.evaluate(QT), f"keyboard hint wrong: {page.evaluate(QT)}")
        c.ok("Ouça e voe até o que pedirem" in page.evaluate(QH), f"first Ouvir run should explain the task: {page.evaluate(QH)}")
        c.ok(page.evaluate(f"{E}.save.meta.ouvirTold") == 1, "first-time explanation not remembered")
        c.ok(page.is_visible("#showtxt") and "T" in page.inner_text("#showtxt"), "Mostrar texto button missing")
        f = page.evaluate(f"{E}.G.q.f")
        m0 = page.evaluate(f"JSON.stringify(({E}.save.forms['{f}'] || {{}}).m || null)")
        page.keyboard.press("t")
        c.ok("Ouça" not in page.evaluate(QT) and page.evaluate(f"{E}.G.q.shown === 'button' && {E}.G.q.hinted"), "T did not show the text as a hint")
        c.ok(not page.is_visible("#showtxt"), "Mostrar texto should hide once the text shows")
        # a right answer after Mostrar texto: no memory credit
        page.evaluate(f"(() => {{ const E = {E}, o = E.G.objs.find(x => x.isT && !x.dead) || (() => {{ throw 'no target'; }})(); E.G.lastBullet = {{aim: o}}; E.answer(o, E.G.q.act === 'shoot' ? 'shot' : 'touch'); }})()")  # K1: the order's verb
        log = page.evaluate(f"{E}.save.log.slice(-1)[0]")
        m1 = page.evaluate(f"JSON.stringify(({E}.save.forms['{f}'] || {{}}).m || null)")
        import json
        j0, j1 = json.loads(m0) or {"ivl": 0, "streak": 0}, json.loads(m1) or {}
        c.ok(log["r"] == "ok" and j1.get("ivl") == j0["ivl"] and j1.get("streak") == j0["streak"], f"hinted right answer gave memory credit: {m0} -> {m1} ({log})")
        page.evaluate(f"{E}.quitRun()")
        page.evaluate(START, "u0-ouvir")
        c.ok("Ouça e voe" not in page.evaluate(QH), "the explanation should show only the first time")
        page.click("#showtxt")
        c.ok("Ouça" not in page.evaluate(QT) and page.evaluate(f"{E}.G.q.hinted"), "the Mostrar texto button did not work")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):   # controller: LB shows the text, the key hint says LB
        page.evaluate("""(() => { window.__pad = {b: new Array(17).fill(false)};
          navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()""")
        page.evaluate(FAKE, "start")
        pad_tap(page, 13)
        page.evaluate(START, "c2-ouvir")
        page.evaluate(f"{E}.renderPanel('ask')")
        c.ok(page.inner_text("#showk") == "LB", f"controller key hint should be LB: {page.inner_text('#showk')}")
        pad_tap(page, 4)
        c.ok("Ouça" not in page.evaluate(QT) and page.evaluate(f"{E}.G.q.shown === 'button'"), "controller LB did not show the text")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, device_scale_factor=3) as (page, errors):   # touch: the hint names the 🔊 button
        page.evaluate(FAKE, "start")
        page.evaluate(START, "u0-ouvir")
        qt = page.evaluate(QT)
        c.ok("Toque 🔊 para ouvir de novo" in qt and "R / Y" not in qt, f"touch hint wrong: {qt}")
        c.ok(page.is_visible("#showtxt") and page.is_visible("#tb-say"), "touch: Mostrar texto or 🔊 not visible")
        page.tap("#showtxt")
        c.ok("Ouça" not in page.evaluate(QT), "touch: tapping Mostrar texto did not show the text")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. keep-alive: each spoken sentence in a run is followed by a silent one; the next sentence, pause and quit
    #    cancel it; it re-queues only if it lasted > 2 s; none outside a run or in Só texto
    with game_page() as (page, errors):
        page.evaluate(FAKE, "start")
        page.evaluate("window.__cancels = 0; speechSynthesis.cancel = () => { window.__cancels++; }")
        page.evaluate("() => { Object.defineProperty(speechSynthesis, 'speaking', {get: () => window.__spoken.length > 0, configurable: true}); }")
        page.evaluate(START, "u0-praticar")
        sp = page.evaluate("window.__spoken")
        c.ok(len(sp) >= 2 and sp[-1]["vol"] == 0 and sp[-2]["vol"] != 0, f"a spoken sentence should be followed by a silent one: {sp}")
        page.evaluate("window.__lastHush = null; (() => { const real = speechSynthesis.speak; speechSynthesis.speak = u => { if (u.__hush) window.__lastHush = u; real(u); }; })()")
        n0 = page.evaluate("window.__cancels")
        page.evaluate(f"{E}.replay()")
        c.ok(page.evaluate("window.__cancels") > n0 and page.evaluate("window.__spoken.slice(-1)[0].vol") == 0, "the next sentence should cancel the silent one and queue a new one")
        # ended at once (phone skipped it): no new one; ended after > 2 s: a new one
        k = page.evaluate("window.__spoken.length")
        page.evaluate("window.__lastHush.onend()")
        c.ok(page.evaluate("window.__spoken.length") == k, "a silent sentence that ended at once must not be queued again (no loop)")
        page.evaluate("(() => { const u = window.__lastHush, real = Date.now; Date.now = () => real() + 3000; u.onend(); Date.now = real; })()")
        c.ok(page.evaluate("window.__spoken.length") == k + 1 and page.evaluate("window.__spoken.slice(-1)[0].vol") == 0, "a silent sentence that ran out should be queued again")
        n1 = page.evaluate("window.__cancels")
        page.evaluate(f"{E}.pauseGame()")
        c.ok(page.evaluate("window.__cancels") > n1, "pause should stop the silent sentence")
        k = page.evaluate("window.__spoken.length")
        page.evaluate("window.__lastHush.onend()")
        c.ok(page.evaluate("window.__spoken.length") == k, "no silent sentence while paused")
        page.evaluate(f"{E}.resumeGame(); {E}.quitRun()")
        k = page.evaluate("window.__spoken.length")
        c.ok(page.evaluate("window.__spoken.length") == k, "nothing should be spoken after quitting")
        c.ok(not errors, f"JS errors: {errors}")

    with game_page() as (page, errors):   # Só texto: nothing spoken, so no silent sentence either (only the one primer)
        page.evaluate(FAKE, "start")
        page.evaluate(f"{E}.ST.mode = 'text'")
        page.evaluate(START, "u0-praticar")
        c.ok(len(page.evaluate("window.__spoken")) == 1, f"Só texto should queue no keep-alive: {page.evaluate('window.__spoken')}")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. este <-> esse
    with game_page() as (page, errors):
        v = page.evaluate(f"""(() => {{ const V = {E}.isVariant, Q = (ans, type, noun) => ({{ans, type: type || 'comp', noun: noun || null}});
          const O = (fit, noun) => ({{fit, isT: false, noun}});
          return [V(Q('este'), O('esse')), V(Q('isso'), O('isto')), V(Q('neste'), O('nesse')), V(Q('dessa'), O('desta')),
                  V(Q('neste'), O('desse')), V(Q('este'), O('essa')), V(Q('este'), O('aquele')), V(Q('esse'), O('aquele')),
                  V(Q('neste', 'instr', 'nave'), O('nesse', 'lua')), V(Q('neste', 'instr', 'nave'), O('nesse', 'nave')),
                  V(Q('o'), O('a'))]; }})()""")
        c.ok(v == [True, True, True, True, False, False, False, False, False, True, False], f"isVariant rules wrong: {v}")

        page.evaluate(FAKE, "start")
        page.evaluate(f"{E}.ST.mode = 'text'")
        page.evaluate("""async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
          E.startRun('level', 4); for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); }""")
        SETQ = """(pick) => { const E = window.__estelar, old = E.G.q, q = E.genComp('neste');
          if (!q.scene.objs.some(o => o.fit === pick)) q.scene.objs.push({kind: 'pod', color: '#fff', x: 640, y: 340, zone: 'ai', label: pick, word: pick, isT: false, fit: pick, desc: pick});
          q.scene.objs.forEach(o => { o.r = 30; o.dead = false; o.done = false; });
          Object.assign(q, {hits: 0, firstRt: null, limit: Infinity, t0: old.t0}); E.G.q = q; E.G.objs = q.scene.objs; E.G.phase = 'active';
          return E.G.objs.find(o => o.fit === pick); }"""
        before = page.evaluate(f"(() => {{ const s = {E}.sess; return {{c: s.correct, a: s.answered, score: s.score, form: JSON.stringify({E}.save.forms['neste'] || null), conf: JSON.stringify({E}.save.conf)}}; }})()")
        page.evaluate(SETQ, "nesse")
        page.evaluate(f"(() => {{ const E = {E}, o = E.G.objs.find(o => o.fit === 'nesse'); E.answer(o, 'shot', o.x); }})()")
        after = page.evaluate(f"(() => {{ const s = {E}.sess; return {{c: s.correct, a: s.answered, score: s.score, form: JSON.stringify({E}.save.forms['neste'] || null), conf: JSON.stringify({E}.save.conf), phase: {E}.G.phase, log: {E}.save.log.slice(-1)[0]}}; }})()")
        c.ok(after["c"] == before["c"] + 1 and after["a"] == before["a"] + 1 and after["score"] > before["score"], f"variant not right for the run: {before} -> {after}")
        c.ok(after["log"]["r"] == "variant" and after["log"]["ch"] == "nesse", f"variant not logged: {after['log']}")
        c.ok(after["form"] == before["form"] and after["conf"] == before["conf"], f"variant changed memory / confusions: {before} -> {after}")
        c.ok(after["phase"] == "resolved" and "também vale" in page.inner_text("#fb"), f"variant feedback missing: {page.inner_text('#fb')}")
        why = page.evaluate(f"{E}.friendly({E}.G.q)")
        c.ok("also fine" in why and "everyday Brazilian speech" in why and "textbook" not in why, "Por quê? does not explain the variant")
        # aquele is still a Portuguese error
        page.evaluate("async () => { const E = window.__estelar; E.G.phase = 'active'; }")
        page.evaluate(SETQ, "naquele")
        page.evaluate(f"(() => {{ const E = {E}, o = E.G.objs.find(o => o.fit === 'naquele'); E.answer(o, 'shot', o.x); }})()")
        log = page.evaluate(f"{E}.save.log.slice(-1)[0]")
        c.ok(log["r"] == "language" and page.evaluate(f"{E}.G.phase") == "retry", f"aquele should still be wrong: {log}")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


def main():
    c = Checker("listen")
    try:
        return run(c)
    except Exception:
        for f in c.fails:
            print("FAIL", f)
        print("listen: FAIL (crashed; traceback follows)")
        raise


if __name__ == "__main__":
    sys.exit(main())
