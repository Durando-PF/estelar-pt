"""Run the tests, several at once. Exit code 0 = all pass.

  python tests/run_all.py                 every test, 4 at a time, low priority (about 1-2 min)
  python tests/run_all.py --quick         the fast core checks (~30 s; before handing work back)
  python tests/run_all.py smoke content   only the tests whose file name contains one of these words (while working)
  python tests/run_all.py -j 1            one at a time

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


def parse(argv):
    jobs, words, quick, i = DEFAULT_JOBS, [], False, 0
    while i < len(argv):
        a = argv[i]
        if a in ("-j", "--jobs") and i + 1 < len(argv):
            jobs, i = int(argv[i + 1]), i + 2
            continue
        if a.startswith("-j") and a[2:].isdigit():
            jobs = int(a[2:])
        elif a in ("-q", "--quick"):
            quick = True
        elif a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            words.append(a.lower())
        i += 1
    tests = [t for t in (QUICK if quick else TESTS) if not words or any(w in t.lower() for w in words)]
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
