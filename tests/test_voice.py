"""Recorded voice (2026-11-30): every line the game can say has a Piper recording, and the game plays it.
1. voice/index.js lists exactly the MP3s in voice/, and every line the generators can say has one
   (fails after new content until `python tools/make_voice.py` is run).
2. Questions made in a real run (makeQuestion, every form) all have recordings, both halves of comp questions too.
3. speak() plays the recording (not the device voice) and marks the voice as started (Ouvir safety net);
   comp questions play both halves with a pause; a line without a recording, ST.rec 0 (a device voice chosen),
   or a file that fails to load uses the device voice; stopVoice() stops it.
4. Configurações → Voz: "Gravada" first and chosen by default; picking a device voice turns recordings off.
5. English direction (?lang=en): voice/en/ (Piper en_US-ryan): index = files, every English line recorded (run
   `python tools/make_voice.py --lang en` after new English content), run questions covered, speak() plays voice/en/."""
import pathlib
import re
import sys

from helpers import PAGE, ROOT, Checker, game_page
from voice_lines import spoken_lines, vhash

E = "window.__estelar"
# fake media + fake device speech: record what plays; 'fail' = the next file errors
FAKE = """() => { window.__plays = []; window.__spoken = []; window.__mediaFail = false; window.__paused = 0;
  HTMLMediaElement.prototype.play = function () { const el = this, src = this.getAttribute('src') || this.src;
    window.__plays.push(src.replace(/^.*?(voice\\/)/, '$1'));
    setTimeout(() => el.dispatchEvent(new Event(window.__mediaFail ? 'error' : 'playing')), 5);
    if (!window.__mediaFail) setTimeout(() => el.dispatchEvent(new Event('ended')), 25);
    return Promise.resolve(); };
  HTMLMediaElement.prototype.pause = function () { window.__paused++; };
  speechSynthesis.cancel = () => {};
  speechSynthesis.speak = u => { window.__spoken.push(u.text); setTimeout(() => u.onstart && u.onstart(), 5); }; }"""
WAIT = "new Promise(r => setTimeout(r, 900))"


def run(c):
    # 1. files on disk = index; every line the game can say has one
    idx = (ROOT / "voice/index.js").read_text(encoding="utf-8")
    listed = set(re.search(r'"files":\[(.*?)\]', idx).group(1).replace('"', "").split(","))
    on_disk = {p.stem for p in (ROOT / "voice").glob("*.mp3")}
    c.ok(listed == on_disk, f"voice/index.js and voice/*.mp3 differ: {len(listed ^ on_disk)} files")
    with game_page() as (page, errors):
        lines = spoken_lines(page)
        missing = [l for l in lines if vhash(l) not in listed]
        c.ok(len(lines) > 1000, f"expected 1000+ spoken lines, found {len(lines)}")
        c.ok(not missing, f"{len(missing)} lines have no recording (run python tools/make_voice.py): {missing[:5]}")
        c.ok(page.evaluate(f"{E}.vHash({E}.voiceKey('Atire naquela nave! O inimigo está nessa estação.'))")
             == vhash("Atire naquela nave! O inimigo está nessa estação."), "JS and Python hashes differ")

        # 2. questions from a real run, every form
        page.evaluate(FAKE)
        page.evaluate(f"{E}.startRun('level', 4)")
        bad = page.evaluate(f"""(() => {{ const E = {E}, pool = Object.keys(E.FORMS), bad = [];
          for (const f of [...pool, ...Object.keys(E.OBJ)]) for (let i = 0; i < 40; i++) {{
            const q = E.makeQuestion(f, pool, null);
            const halves = q.type === 'comp' ? (q.parts[0].trim() ? [q.parts[0].trim() + ' …', q.parts[1].trim()] : ['…', q.parts[1].trim()]) : [];
            for (const list of [[q.full], halves]) if (list.length && !E.recPlan(list)) bad.push(list.join(' | '));
          }}
          return [...new Set(bad)]; }})()""")
        c.ok(not bad, f"run questions without a recording: {bad[:5]}")
        page.evaluate(f"{E}.quitRun()")

        # 3. playback
        page.evaluate(f"(() => {{ const E = {E}; E.ST.mode = 'both'; E.ST.rec = 1; window.__plays = []; window.__spoken = []; speak(['Atire naquela nave! O inimigo está nessa estação.']); }})()")
        page.evaluate(WAIT)
        plays, spoken = page.evaluate("[window.__plays, window.__spoken]")
        c.ok(plays == [f"voice/{vhash('Atire naquela nave! O inimigo está nessa estação.')}.mp3"] and not spoken,
             f"the Testar line should play its recording only: {plays} / {spoken}")
        c.ok(page.evaluate(f"{E}.TTS.started"), "a playing recording should mark the voice as started")

        q = page.evaluate(f"""(() => {{ const E = {E}; for (let i = 0; i < 400; i++) {{ const q = genComp('no');
          if (q.parts[0].trim() && q.parts[1].trim().length > 2) return q; }} }})()""")
        page.evaluate(f"(q) => {{ window.__plays = []; speak([q.parts[0].trim() + ' …', q.parts[1].trim()]); }}", q)
        page.evaluate(WAIT)
        plays = page.evaluate("window.__plays")
        c.ok(len(plays) == 2 and plays[0] == f"voice/{vhash(' '.join(q['parts'][0].split()))}.mp3",
             f"a comp question should play both halves: {plays} / {q['parts']}")

        page.evaluate(f"window.__plays = []; window.__spoken = []; speak(['Uma frase que o jogo nunca diz.'])")
        page.evaluate(WAIT)
        c.ok(page.evaluate("window.__plays.length === 0 && window.__spoken[0] === 'Uma frase que o jogo nunca diz.'"),
             "a line without a recording should use the device voice")

        page.evaluate(f"window.__plays = []; window.__spoken = []; {E}.ST.rec = 0; speak(['Atire naquela nave! O inimigo está nessa estação.'])")
        page.evaluate(WAIT)
        c.ok(page.evaluate("window.__plays.length === 0 && window.__spoken.length === 1"), "ST.rec 0 should use the device voice")

        page.evaluate(f"window.__plays = []; window.__spoken = []; window.__mediaFail = true; {E}.ST.rec = 1; speak(['Atire naquela nave! O inimigo está nessa estação.'])")
        page.evaluate(WAIT)
        c.ok(page.evaluate("window.__plays.length === 1 && window.__spoken[0] === 'Atire naquela nave! O inimigo está nessa estação.'"),
             "a recording that fails to load should fall back to the device voice")

        page.evaluate(f"(q) => {{ window.__mediaFail = false; window.__plays = []; window.__paused = 0; speak([q.parts[0].trim() + ' …', q.parts[1].trim()]); {E}.stopVoice(); }}", q)
        page.evaluate(WAIT)
        c.ok(page.evaluate("window.__plays.length === 1 && window.__paused > 0"), "stopVoice should stop the recording before its second half")

        # 4. settings menu
        page.evaluate(f"""(() => {{ const E = {E}; E.ST.rec = 1;
          speechSynthesis.getVoices = () => [{{name: 'Luciana', lang: 'pt-BR', voiceURI: 'Luciana'}}]; E.loadVoices(); }})()""")
        sel = page.evaluate("[...document.querySelectorAll('#o-voice option')].map(o => o.value).concat([document.querySelector('#o-voice').value])")
        c.ok(sel[0] == "@rec" and sel[-1] == "@rec", f"Voz should list and choose the recorded voice first: {sel}")
        page.evaluate("(() => { const s = document.querySelector('#o-voice'); s.value = 'Luciana'; s.dispatchEvent(new Event('change')); })()")
        c.ok(page.evaluate(f"{E}.ST.rec === 0 && {E}.ST.voice === 'Luciana'"), "picking a device voice should turn recordings off")
        page.evaluate("(() => { const s = document.querySelector('#o-voice'); s.value = '@rec'; s.dispatchEvent(new Event('change')); })()")
        c.ok(page.evaluate(f"{E}.ST.rec === 1"), "picking Gravada should turn recordings back on")
        c.ok(not [e for e in errors if "ERR_FILE_NOT_FOUND" not in e], f"JS errors: {errors}")
    # 5. English direction
    idx = (ROOT / "voice/en/index.js").read_text(encoding="utf-8")
    listed = set(re.search(r'"files":\[(.*?)\]', idx).group(1).replace('"', "").split(","))
    on_disk = {p.stem for p in (ROOT / "voice/en").glob("*.mp3")}
    c.ok(listed == on_disk, f"voice/en/index.js and voice/en/*.mp3 differ: {len(listed ^ on_disk)} files")
    with game_page() as (page, errors):
        page.goto(PAGE + "?lang=en")
        page.wait_for_function("window.__estelar !== undefined")
        c.ok(page.evaluate("SPEECH_LANG") == "en-US" and page.evaluate("REC.base") == "voice/en/",
             "English mode should use the English recordings")
        lines = spoken_lines(page)
        missing = [l for l in lines if vhash(l) not in listed]
        c.ok(len(lines) > 300, f"expected 300+ English lines, found {len(lines)}")
        c.ok(not missing, f"{len(missing)} English lines have no recording (run python tools/make_voice.py --lang en): {missing[:5]}")
        page.evaluate(FAKE)
        page.evaluate(f"{E}.startRun('level', 1)")
        bad = page.evaluate(f"""(() => {{ const E = {E}, pool = Object.keys(E.FORMS), bad = [];
          for (const f of [...pool, ...Object.keys(E.OBJ)]) for (let i = 0; i < 40; i++) {{
            const q = E.makeQuestion(f, pool, null);
            const halves = q.type === 'comp' ? (q.parts[0].trim() ? [q.parts[0].trim() + ' …', q.parts[1].trim()] : ['…', q.parts[1].trim()]) : [];
            for (const list of [[q.full], halves]) if (list.length && !E.recPlan(list)) bad.push(list.join(' | '));
          }}
          return [...new Set(bad)]; }})()""")
        c.ok(not bad, f"English run questions without a recording: {bad[:5]}")
        page.evaluate(f"{E}.quitRun(); window.__plays = []; window.__spoken = []; {E}.ST.mode = 'both'; {E}.ST.rec = 1; speak([TEST_LINE])")
        page.evaluate(WAIT)
        plays, spoken, test = page.evaluate("[window.__plays, window.__spoken, TEST_LINE]")
        c.ok(plays == [f"voice/en/{vhash(test)}.mp3"] and not spoken, f"the English Testar line should play its recording: {plays} / {spoken}")
        c.ok(not [e for e in errors if "ERR_FILE_NOT_FOUND" not in e], f"JS errors: {errors}")
    return c.done()


def main():
    c = Checker("voice")
    try:
        return run(c)
    except Exception:
        for f in c.fails:
            print("FAIL", f)
        print("voice: FAIL (crashed; traceback follows)")
        raise


if __name__ == "__main__":
    sys.exit(main())
