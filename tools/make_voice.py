"""Record every line the game can say with a free, offline Piper voice (dev tool; the game itself needs nothing).

Setup once:  pip install piper-tts lameenc numpy scipy playwright && python -m playwright install chromium
             and a pt_BR Piper voice (.onnx + .onnx.json) from https://huggingface.co/rhasspy/piper-voices
Usage:       python tools/make_voice.py --voices <folder with the .onnx files> [--voice pt_BR-faber-medium]
             [--lang pt|en] [--effect comando|none] [--force]

--lang en records the English direction (index.html?lang=en) into voice/en/ (window.ESTELAR_VOICE_EN).
Writes voice/<hash>.mp3 (mono MP3), voice/index.js (window.ESTELAR_VOICE: which lines have a recording) and
voice/lines.tsv (hash, text; for people). Only new lines are recorded unless --force or the voice changes; files for
lines the game no longer says are removed. Run it after adding content; test_voice.py fails until you do."""
import argparse
import base64
import io
import json
import pathlib
import sys
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from helpers import PAGE, game_page  # noqa: E402
from voice_lines import spoken_lines, vhash  # noqa: E402

# per direction: page query, default Piper voice, folder, global name, speech language (must match the pack's meta.speech)
LANGS = {
    "pt": {"query": "", "voice": "pt_BR-faber-medium", "out": "voice", "var": "ESTELAR_VOICE", "lang": "pt-BR"},
    "en": {"query": "?lang=en", "voice": "en_US-ryan-medium", "out": "voice/en", "var": "ESTELAR_VOICE_EN", "lang": "en-US"},
}
KBPS = 32


def comando(pcm, sr):
    """The owner's pick (2026-11-30, sample "robo-2a-grave-timbre"): a deep command-robot radio voice. Same pitch and
    speed as Piper; light ring modulation (30 Hz) + an 11 ms metallic comb, band 160-3400 Hz, soft saturation."""
    import numpy as np
    from scipy.signal import butter, lfilter, sosfilt
    x = np.frombuffer(pcm, np.int16).astype(np.float64) / 32768
    norm = lambda y: y / (np.max(np.abs(y)) + 1e-9) * 0.89
    t = np.arange(len(x)) / sr
    r = 0.65 * x + 0.35 * x * np.sin(2 * np.pi * 30 * t)
    d = int(sr * 0.011)
    c = lfilter([1.0], np.r_[1.0, np.zeros(d - 1), -0.45], r)  # y[n] = x[n] + 0.45 y[n-d]
    y = 0.5 * x + 0.5 * norm(c)
    y = sosfilt(butter(4, [160, 3400], btype="band", fs=sr, output="sos"), y)
    y = norm(np.tanh(2.0 * norm(y)))
    return (y * 32767).astype(np.int16).tobytes()


EFFECTS = {"comando": comando, "none": lambda pcm, sr: pcm}


def mp3(pcm, rate):
    import lameenc
    e = lameenc.Encoder()
    e.set_bit_rate(KBPS); e.set_in_sample_rate(rate); e.set_channels(1); e.set_quality(2)
    return e.encode(pcm) + e.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voices", required=True, help="folder holding the Piper .onnx voice files")
    ap.add_argument("--lang", default="pt", choices=sorted(LANGS))
    ap.add_argument("--voice", help="Piper voice (default: per --lang)")
    ap.add_argument("--effect", default="comando", choices=sorted(EFFECTS), help="sound effect on every line")
    ap.add_argument("--force", action="store_true", help="record every line again")
    a = ap.parse_args()
    from piper import PiperVoice, SynthesisConfig

    L = LANGS[a.lang]
    a.voice = a.voice or L["voice"]
    OUT = ROOT / L["out"]
    with game_page() as (page, errors):
        if L["query"]:
            page.goto(PAGE + L["query"])
            page.wait_for_function("window.__estelar !== undefined")
        got = page.evaluate("(window.ESTELAR_CONTENT && window.ESTELAR_CONTENT.meta && window.ESTELAR_CONTENT.meta.speech) || 'pt-BR'")
        if got != L["lang"]:
            sys.exit(f"--lang {a.lang}: the game speaks {got}, expected {L['lang']}")
        lines = spoken_lines(page)
        errors = [e for e in errors if "ERR_FILE_NOT_FOUND" not in e]  # voice/index.js before the first run
        if errors:
            sys.exit(f"game errors while listing lines: {errors}")
    print(f"{len(lines)} lines")

    OUT.mkdir(parents=True, exist_ok=True)
    idx = OUT / "index.js"
    old_voice = None
    if idx.exists():
        t = idx.read_text(encoding="utf-8")
        old_voice = json.loads(t[t.index("{"):t.rindex("}") + 1]).get("voice")
    name = a.voice + ("" if a.effect == "none" else "+" + a.effect)  # stored in index.js; a change re-records all
    force = a.force or old_voice != name

    voice = PiperVoice.load(str(pathlib.Path(a.voices) / f"{a.voice}.onnx"))
    cfg = SynthesisConfig(length_scale=1.0)
    keep, made = {}, 0
    for i, line in enumerate(lines):
        h = vhash(line)
        if h in keep:
            sys.exit(f"hash clash: {line!r} / {keep[h]!r}")
        keep[h] = line
        f = OUT / f"{h}.mp3"
        if f.exists() and not force:
            continue
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            voice.synthesize_wav(line, w, syn_config=cfg)
        buf.seek(0)
        with wave.open(buf) as w:
            rate = w.getframerate()
            f.write_bytes(mp3(EFFECTS[a.effect](w.readframes(w.getnframes()), rate), rate))
        made += 1
        if made % 100 == 0:
            print(f"  {made} recorded ({i + 1}/{len(lines)})")
    gone = [f for f in OUT.glob("*.mp3") if f.stem not in keep]
    for f in gone:
        f.unlink()

    # a short silent clip: played inside the first tap so iPhone Safari lets the page play the recordings later
    silent = mp3(b"\0\0" * 2205, 22050)
    data = {"voice": name, "lang": L["lang"], "base": L["out"] + "/", "silent": "data:audio/mpeg;base64," + base64.b64encode(silent).decode(), "files": sorted(keep)}
    idx.write_text("/* Generated by tools/make_voice.py: which lines have a recording (voice/<hash>.mp3). Do not edit. */\n"
                   f"window.{L['var']}=" + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
    (OUT / "lines.tsv").write_text("".join(f"{h}\t{keep[h]}\n" for h in sorted(keep)), encoding="utf-8", newline="\n")
    size = sum(f.stat().st_size for f in OUT.glob("*.mp3"))
    print(f"recorded {made}, removed {len(gone)}, total {len(keep)} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
