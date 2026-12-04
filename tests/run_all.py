"""Run the tests, several at once. Exit code 0 = all pass.

Pick how much to test (with no choice it only prints this help; the owner does not want long full runs):
  python tests/run_all.py --changed       picks the tests for what you changed (compared with origin/main).
                                          Looks only (css, art, docs, .md): just the smoke test. Use this by default.
  python tests/run_all.py smoke content   only the tests whose file name contains one of these words
  python tests/run_all.py --quick         the fast core checks (~30 s)
  python tests/run_all.py --full          every test, 4 at a time, low priority (1-2 min). Only for big or risky
                                          changes (saves, scoring, shared code), and tell the owner first.
  -j 1                                    one at a time (add to any of the above)

Each test file opens its own headless browser and shares nothing with the others, so they can run side by side.
A test's output is printed in one block when it finishes, with how long it took."""
import os
import pathlib
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = pathlib.Path(__file__).resolve().parent
# every smoke_test.py / test_*.py in this folder: a new test file runs without being listed here
TESTS = ["smoke_test.py"] + sorted(f.name for f in HERE.glob("test_*.py"))
# seconds each file took (2026-12-01, 8 at a time): started slowest first, since the slowest set the total
TIMES = {"test_trail.py": 28, "test_listen.py": 24, "test_hub.py": 24, "test_mobile.py": 24, "test_consistency.py": 21, "test_variety.py": 21, "test_variety_more.py": 19, "test_nouns.py": 21,
         "test_play_art.py": 20, "test_directions.py": 19, "test_mobile_touch.py": 19, "test_upright.py": 20, "test_upright_more.py": 32, "test_trail_more.py": 16, "test_perf.py": 14,
         "test_objects.py": 14, "test_memory.py": 13, "test_voice.py": 12, "test_save.py": 24, "smoke_test.py": 6, "test_fresh.py": 6, "test_settings.py": 18, "test_charge.py": 32}
# --quick: the core (questions, content, saves, misses, memory, pictures, cargo, the trail and its runs) in ~30 s
QUICK = ["smoke_test.py", "test_content.py", "test_save.py", "test_errors.py", "test_memory.py", "test_art.py", "test_objects.py", "test_trail.py"]
# Tests wait for what they check (not fixed sleeps) and play runs at 8x game speed (window.__estelar.simSpeed), so
# running many at once is safe: all 19 at once passed (2026-12-01). But each file opens its own browser, and 8 at once
# slowed the owner's PC (2026-12-04): 4 at a time, at low priority, so the owner's own apps come first.
DEFAULT_JOBS = min(4, os.cpu_count() or 4)
LOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)  # Windows; children (browsers) inherit it

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


LOOKS = ("css/", "art/", "docs/", "assets/")
LOOK_ENDS = (".md", ".webp", ".png", ".jpg", ".jpeg", ".svg", ".gif", ".mp3", ".ogg", ".wav", ".txt")


def changed_files():
    root = HERE.parent
    def git(*a):
        r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
        return [l.strip() for l in r.stdout.splitlines() if l.strip()]
    return sorted(set(git("diff", "--name-only", "origin/main") + git("ls-files", "--others", "--exclude-standard")))


def pick_changed():
    """Tests for the files changed since origin/main; prints why."""
    files = changed_files()
    if not files:
        print("No changes compared with origin/main: nothing to test.")
        sys.exit(0)
    looks = [f for f in files if f.startswith(LOOKS) or f.lower().endswith(LOOK_ENDS)]
    code = [f for f in files if f not in looks]
    picked, why = {"smoke_test.py"}, []
    for f in code:
        name = pathlib.PurePosixPath(f).name
        stem = name.rsplit(".", 1)[0].lower()
        if f.startswith("tests/"):
            if name in TESTS:
                picked.add(name)
            continue
        hits = [t for t in TESTS if stem.split("-")[0] in t.lower() or stem in t.lower()]
        if f.startswith("content/"):
            hits.append("test_content.py")
        if f == "index.html":
            hits += ["test_hub.py", "test_fresh.py"]
        if hits:
            picked.update(hits)
        else:
            picked.update(QUICK)
            why.append(f"{f}: no test of its own, so the quick set")
    print(f"Changed: {', '.join(files)}")
    if not code:
        print("Only looks changed (css, art, docs): smoke test only.")
    for w in why:
        print(w)
    return [t for t in TESTS if t in picked]


def parse(argv):
    if not argv:
        print(__doc__)
        print(); print("Choose: --changed (usual), test words, --quick, or --full (big or risky changes only).")
        sys.exit(2)
    jobs, words, quick, i = DEFAULT_JOBS, [], False, 0
    full = changed = False
    while i < len(argv):
        a = argv[i]
        if a in ("-j", "--jobs") and i + 1 < len(argv):
            jobs, i = int(argv[i + 1]), i + 2
            continue
        if a.startswith("-j") and a[2:].isdigit():
            jobs = int(a[2:])
        elif a in ("-q", "--quick"):
            quick = True
        elif a == "--full":
            full = True
        elif a == "--changed":
            changed = True
        elif a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            words.append(a.lower())
        i += 1
    if not (quick or full or changed or words):
        print("Choose which tests: --changed (usual), test words, --quick, or --full.")
        sys.exit(2)
    pool = pick_changed() if changed else QUICK if quick else TESTS
    tests = [t for t in pool if not words or any(w in t.lower() for w in words)]
    tests.sort(key=lambda t: -TIMES.get(t, 0))  # slowest first: they set the total time
    if not tests:
        print(f"No test matches {words}. Tests: {', '.join(TESTS)}")
        sys.exit(2)
    return max(1, jobs), tests


procs, lock = set(), threading.Lock()


def run(t):
    start = time.time()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.Popen([sys.executable, str(HERE / t)], cwd=HERE, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=LOW)
    with lock:
        procs.add(p)
    out = p.communicate()[0].decode("utf-8", errors="replace")
    with lock:
        procs.discard(p)
    return t, p.returncode, out, time.time() - start


def main():
    jobs, tests = parse(sys.argv[1:])
    print(f"Running {len(tests)} test file(s), {min(jobs, len(tests))} at a time")
    began, failed = time.time(), []
    try:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            for fut in as_completed([pool.submit(run, t) for t in tests]):
                t, code, out, secs = fut.result()
                print(f"--- {t} ({secs:.0f} s){'' if code == 0 else '  FAILED'}")
                if out.strip():
                    print(out.rstrip())
                sys.stdout.flush()
                if code:
                    failed.append(t)
    except KeyboardInterrupt:
        with lock:
            for p in procs:
                p.kill()
        print("Stopped.")
        sys.exit(130)
    failed.sort(key=tests.index)
    print(f"Total {time.time() - began:.0f} s")
    print("ALL PASS" if not failed else f"FAILED: {', '.join(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
