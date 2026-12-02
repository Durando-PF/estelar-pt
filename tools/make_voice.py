"""Record every line the game can say (dev tool; the game itself needs nothing and only plays the MP3s).

Setup once:  pip install kokoro-onnx lameenc numpy scipy playwright && python -m playwright install chromium
             pt (Azure): a free Azure Speech resource (owner's account, tier F0); its key and region in the Windows
             user environment variables AZURE_SPEECH_KEY / AZURE_SPEECH_REGION (never in the repo).
             en (Kokoro, free offline): kokoro-v1.0.onnx + voices-v1.0.bin from
             https://github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0) into one folder (--models).
             (Optional, older voices: pip install piper-tts; .onnx + .onnx.json from huggingface.co/rhasspy/piper-voices)
             Kokoro on an NVIDIA GPU (--gpu; ~3x faster: 0.7 s / line instead of 2.2 s on the owner's RTX 3050 laptop):
             a separate venv, since onnxruntime-gpu replaces onnxruntime (~2.3 GB with the CUDA / cuDNN libraries):
               python -m venv <venv>; <venv>/Scripts/python -m pip install kokoro-onnx lameenc numpy scipy playwright
               <venv>/Scripts/python -m pip uninstall -y onnxruntime
               <venv>/Scripts/python -m pip install "onnxruntime-gpu[cuda,cudnn]"
             then run this script with <venv>/Scripts/python ... --gpu. Without CUDA it says so and uses the CPU.
             (DirectML, onnxruntime-directml, can't run Kokoro v1.0: its ConvTranspose layer fails.)
Usage:       python tools/make_voice.py [--lang pt|en] [--engine azure|kokoro|piper] [--models <folder>] [--voice NAME]
             [--effect ia|comando|none] [--force] [--gpu] [--jobs N] [--rate R]
Azure (pt) runs --jobs requests at once (default 4): each HD request takes ~3 s, so one at a time was 3 s a line; 4 at
once ~0.85, 8 ~0.43 (measured 2026-12-02 on the owner's free F0 resource, no 429 up to ~140 requests a minute).
--rate R caps the requests a minute (default 0 = no cap); a 429 ("too many requests") pauses every worker together
(Retry-After, else 2, 4, 8 … s). The effect and the MP3 encoding run in the same workers. The end prints where the time went (seconds per line, request time, 429 waits,
effect + encoding). Kokoro and Piper record one line at a time (--gpu speeds up Kokoro).

Defaults (owner's picks, 2026-11-30): pt = Azure pt-BR-Thalita:DragonHDLatestNeural (Brazilian female, HD),
en = Kokoro af_heart (US female); effect "ia" (a light ship-AI shimmer) on both.
--lang en records the English direction (index.html?lang=en) into voice/en/.
Writes <folder>/<hash>.mp3 (mono MP3), index.js (window.ESTELAR_VOICE / ESTELAR_VOICE_EN: which lines have a recording)
and lines.tsv (hash, text; for people). Only new lines are recorded unless --force or the voice / effect changes;
files for lines the game no longer says are removed. Run it after adding content; test_voice.py fails until you do."""
import argparse
import base64
import io
import json
import pathlib
import sys
import threading
import time
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from helpers import PAGE, game_page  # noqa: E402
from voice_lines import spoken_lines, vhash  # noqa: E402

# per direction: page query, default voice per engine, folder, global name, speech language (= the pack's meta.speech)
LANGS = {
    "pt": {"query": "", "engine": "azure", "azure": "pt-BR-Thalita:DragonHDLatestNeural", "kokoro": "pf_dora", "kokoro_lang": "pt-br", "piper": "pt_BR-faber-medium",
           "out": "voice", "var": "ESTELAR_VOICE", "lang": "pt-BR"},
    "en": {"query": "?lang=en", "engine": "kokoro", "azure": "en-US-Ava:DragonHDLatestNeural", "kokoro": "af_heart", "kokoro_lang": "en-us", "piper": "en_US-ryan-medium",
           "out": "voice/en", "var": "ESTELAR_VOICE_EN", "lang": "en-US"},
}
KBPS = 32
KOKORO_SPEED = 0.95  # as in the samples the owner chose; the game's Velocidade da fala applies on top


def _norm(y):
    import numpy as np
    return y / (np.max(np.abs(y)) + 1e-9) * 0.89


def ia(x, sr):
    """Owner's pick (2026-11-30, samples "pf_dora-ia" / "af_heart-ia"): a light ship-AI shimmer that keeps words clear.
    Slow chorus (8 ± 2 ms delay, 0.7 Hz) at 35 %, a faint 5.5 ms metallic comb at 20 %, low cut at 110 Hz."""
    import numpy as np
    from scipy.signal import butter, lfilter, sosfilt
    x = np.asarray(x, dtype=np.float64)
    n = np.arange(len(x))
    d = (0.008 + 0.002 * np.sin(2 * np.pi * 0.7 * n / sr)) * sr
    i = np.clip(n - d, 0, len(x) - 1)
    lo = np.floor(i).astype(int)
    fr = i - lo
    ch = x[lo] * (1 - fr) + x[np.minimum(lo + 1, len(x) - 1)] * fr
    k = int(sr * 0.0055)
    comb = lfilter([1.0], np.r_[1.0, np.zeros(k - 1), -0.3], x)
    y = x + 0.35 * ch + 0.2 * _norm(comb) * np.max(np.abs(x))
    return sosfilt(butter(2, 110, btype="high", fs=sr, output="sos"), y)


def comando(x, sr):
    """Earlier pick (sample "robo-2a-grave-timbre"): a deep command-robot radio voice. Light ring modulation (30 Hz)
    + an 11 ms metallic comb, band 160-3400 Hz, soft saturation."""
    import numpy as np
    from scipy.signal import butter, lfilter, sosfilt
    x = np.asarray(x, dtype=np.float64)
    t = np.arange(len(x)) / sr
    r = 0.65 * x + 0.35 * x * np.sin(2 * np.pi * 30 * t)
    d = int(sr * 0.011)
    c = lfilter([1.0], np.r_[1.0, np.zeros(d - 1), -0.45], r)  # y[n] = x[n] + 0.45 y[n-d]
    y = 0.5 * x + 0.5 * _norm(c)
    y = sosfilt(butter(4, [160, 3400], btype="band", fs=sr, output="sos"), y)
    return np.tanh(2.0 * _norm(y))


EFFECTS = {"ia": ia, "comando": comando, "none": lambda x, sr: x}


def mp3(x, rate):
    """float samples (any scale) → mono MP3, peak-normalized."""
    import lameenc
    import numpy as np
    x = np.asarray(x, dtype=np.float64)
    pcm = ((_norm(x) if np.any(x) else x) * 32767).astype(np.int16).tobytes()
    e = lameenc.Encoder()
    e.set_bit_rate(KBPS); e.set_in_sample_rate(rate); e.set_channels(1); e.set_quality(2)
    return e.encode(pcm) + e.flush()


def _user_env(name):
    """An environment variable, else the Windows user setting (set after this shell started)."""
    import os
    if os.environ.get(name):
        return os.environ[name]
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except (ImportError, OSError):
        return None


class Gate:
    """Shared pacing for parallel requests: at most per_min starts a minute, and a 429 pauses everyone together."""
    def __init__(self, per_min):
        self.lock, self.gap, self.next, self.pause = threading.Lock(), (60.0 / per_min if per_min else 0.0), 0.0, 0.0

    def wait(self):
        with self.lock:
            t = max(time.monotonic(), self.next, self.pause)
            self.next = t + self.gap
        time.sleep(max(0.0, t - time.monotonic()))

    def back_off(self, secs):
        with self.lock:
            self.pause = max(self.pause, time.monotonic() + secs)


STATS = {"req": 0, "req_s": 0.0, "r429": 0, "wait_s": 0.0, "fx_s": 0.0, "lines": 0}
_STAT_LOCK = threading.Lock()


def _stat(k, v):
    with _STAT_LOCK:
        STATS[k] += v


class VoiceError(Exception):
    pass


def azure(voice, L, rate=0):
    """Azure text to speech over plain HTTPS (no SDK), safe to call from several threads. Requests are paced by a shared
    Gate (rate a minute); when Azure says to slow down (429) or fails for a moment, every worker waits together."""
    import urllib.error
    import urllib.request
    from xml.sax.saxutils import escape
    import numpy as np
    key, region = _user_env("AZURE_SPEECH_KEY"), _user_env("AZURE_SPEECH_REGION")
    if not key or not region:
        sys.exit("set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION (Windows user environment variables) first")
    url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"
    gate = Gate(rate)

    def say(line):
        ssml = f"<speak version='1.0' xml:lang='{L['lang']}'><voice name='{voice}'>{escape(line)}</voice></speak>"
        req = urllib.request.Request(url, data=ssml.encode("utf-8"), headers={
            "Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm", "User-Agent": "estelar-make-voice"})
        for attempt in range(12):
            gate.wait()
            t0 = time.monotonic()
            try:
                data = urllib.request.urlopen(req, timeout=60).read()
                _stat("req", 1); _stat("req_s", time.monotonic() - t0)
                break
            except urllib.error.HTTPError as e:
                _stat("req", 1); _stat("req_s", time.monotonic() - t0)
                if e.code not in (429, 500, 502, 503, 504):
                    raise VoiceError(f"Azure refused {line!r}: {e.code} {e.read()[:300]!r}")
                w = float(e.headers.get("Retry-After") or 0) or min(30, 2 * 2 ** attempt)
                if e.code == 429:
                    _stat("r429", 1)
                _stat("wait_s", w); gate.back_off(w)
            except urllib.error.URLError:
                w = min(30, 2 * 2 ** attempt); _stat("wait_s", w); gate.back_off(w)
        else:
            raise VoiceError(f"Azure kept failing on {line!r}")
        with wave.open(io.BytesIO(data)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768, w.getframerate()
    return say


def kokoro_session(path, gpu):
    """The Kokoro model as an ONNX Runtime session: CUDA when --gpu and available, else the CPU."""
    import onnxruntime as ort
    prov = ["CPUExecutionProvider"]
    if gpu:
        if hasattr(ort, "preload_dlls"):
            ort.preload_dlls()  # onnxruntime-gpu[cuda,cudnn]: the CUDA / cuDNN libraries installed by pip
        if "CUDAExecutionProvider" in ort.get_available_providers():
            prov = ["CUDAExecutionProvider"] + prov
        else:
            print("--gpu: CUDA not available in this Python (needs onnxruntime-gpu, see the top of this file); using the CPU")
    s = ort.InferenceSession(str(path), providers=prov)
    print("Kokoro on", s.get_providers()[0])
    return s


def engine(kind, models, voice, L, gpu=False, rate=0):
    """→ say(line) -> (float samples, sample rate)"""
    import numpy as np
    if kind == "azure":
        return azure(voice, L, rate)
    if not models:
        sys.exit(f"--engine {kind} needs --models <folder>")
    models = pathlib.Path(models)
    if kind == "kokoro":
        from kokoro_onnx import Kokoro
        k = Kokoro.from_session(kokoro_session(models / "kokoro-v1.0.onnx", gpu), str(models / "voices-v1.0.bin"))
        return lambda line: k.create(line, voice=voice, speed=KOKORO_SPEED, lang=L["kokoro_lang"])
    from piper import PiperVoice, SynthesisConfig
    v, cfg = PiperVoice.load(str(models / f"{voice}.onnx")), SynthesisConfig(length_scale=1.0)

    def say(line):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            v.synthesize_wav(line, w, syn_config=cfg)
        buf.seek(0)
        with wave.open(buf) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768, w.getframerate()
    return say


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", "--voices", help="folder with the Kokoro (or Piper) model files")
    ap.add_argument("--lang", default="pt", choices=sorted(LANGS))
    ap.add_argument("--engine", choices=["azure", "kokoro", "piper"], help="default: per --lang (pt azure, en kokoro)")
    ap.add_argument("--voice", help="voice name (default: per --lang and --engine)")
    ap.add_argument("--effect", default="ia", choices=sorted(EFFECTS), help="sound effect on every line")
    ap.add_argument("--force", action="store_true", help="record every line again")
    ap.add_argument("--gpu", action="store_true", help="Kokoro on an NVIDIA GPU (CUDA; see the setup notes above)")
    ap.add_argument("--jobs", type=int, default=4, help="Azure: requests at once (default 4; Kokoro / Piper: always 1)")
    ap.add_argument("--rate", type=float, default=0, help="Azure: at most this many requests a minute (default 0: no cap)")
    a = ap.parse_args()

    L = LANGS[a.lang]
    a.engine = a.engine or L["engine"]
    a.voice = a.voice or L[a.engine]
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
    name = ("" if a.engine == "piper" else a.engine + ":") + a.voice + ("" if a.effect == "none" else "+" + a.effect)
    force = a.force or old_voice != name  # stored in index.js; a different voice or effect re-records everything

    say = engine(a.engine, a.models, a.voice, L, a.gpu, a.rate)
    fx = EFFECTS[a.effect]
    keep, todo = {}, []
    for line in lines:
        h = vhash(line)
        if h in keep:
            sys.exit(f"hash clash: {line!r} / {keep[h]!r}")
        keep[h] = line
        f = OUT / f"{h}.mp3"
        if force or not f.exists():
            todo.append((line, f))

    def work(line, f):  # the same steps for every line, so a file is the same whichever worker makes it
        x, rate = say(line)
        t0 = time.monotonic()
        data = mp3(fx(x, rate), rate)
        _stat("fx_s", time.monotonic() - t0); _stat("lines", 1)
        f.write_bytes(data)

    jobs = max(1, a.jobs) if a.engine == "azure" else 1
    print(f"{len(todo)} to record, {jobs} at a time" + (f", at most {a.rate:g} requests a minute" if a.engine == "azure" and a.rate else ""), flush=True)
    t_start, made = time.monotonic(), 0
    with ThreadPoolExecutor(jobs) as ex:
        futs = [ex.submit(work, line, f) for line, f in todo]
        try:
            for fu in as_completed(futs):
                fu.result()
                made += 1
                if made % 25 == 0:
                    print(f"  {made}/{len(todo)} recorded, {(time.monotonic() - t_start) / made:.2f} s a line", flush=True)
        except VoiceError as e:
            for x in futs:
                x.cancel()
            sys.exit(str(e))
    if made:
        el, n = time.monotonic() - t_start, max(1, STATS["req"])
        print(f"time: {el:.0f} s for {made} lines = {el / made:.2f} s a line; {STATS['req']} requests "
              f"(avg {STATS['req_s'] / n:.2f} s each), {STATS['r429']} answered 429, back-off waits {STATS['wait_s']:.0f} s, "
              f"effect + MP3 {STATS['fx_s'] / max(1, STATS['lines']):.2f} s a line", flush=True)
    gone = [f for f in OUT.glob("*.mp3") if f.stem not in keep]
    for f in gone:
        f.unlink()

    # a short silent clip: played inside the first tap so iPhone Safari lets the page play the recordings later
    silent = mp3([0.0] * 2205, 22050)
    data = {"voice": name, "lang": L["lang"], "base": L["out"] + "/", "silent": "data:audio/mpeg;base64," + base64.b64encode(silent).decode(), "files": sorted(keep)}
    idx.write_text("/* Generated by tools/make_voice.py: which lines have a recording (voice/<hash>.mp3). Do not edit. */\n"
                   f"window.{L['var']}=" + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
    (OUT / "lines.tsv").write_text("".join(f"{h}\t{keep[h]}\n" for h in sorted(keep)), encoding="utf-8", newline="\n")
    size = sum(f.stat().st_size for f in OUT.glob("*.mp3"))
    print(f"recorded {made}, removed {len(gone)}, total {len(keep)} files, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
