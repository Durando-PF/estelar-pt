"""Run the tests, several at once. Exit code 0 = all pass.

  python tests/run_all.py                 every test, 4 at a time (before every push)
  python tests/run_all.py smoke content   only the tests whose file name contains one of these words
  python tests/run_all.py -j 1            one at a time (the old way; use it if a timing test acts up)
  python tests/run_all.py -j 6            more at a time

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
TESTS = ["smoke_test.py", "test_content.py", "test_save.py", "test_errors.py", "test_mobile.py", "test_trail.py", "test_objects.py", "test_memory.py", "test_perf.py", "test_hub.py", "test_listen.py", "test_voice.py", "test_fresh.py", "test_art.py", "test_directions.py", "test_consistency.py", "test_play_art.py"]
# started first, slowest first (2026-11-30, 4 at a time: trail 350 s, hub 226 s, listen 224 s, directions 103 s)
SLOW = ["test_trail.py", "test_hub.py", "test_listen.py", "test_directions.py", "test_memory.py", "test_mobile.py", "test_voice.py"]
DEFAULT_JOBS = 4 # some tests check timing (focus delays, speech); more at once can make them flaky on slow machines

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def parse(argv):
    jobs, words, i = DEFAULT_JOBS, [], 0
    while i < len(argv):
        a = argv[i]
        if a in ("-j", "--jobs") and i + 1 < len(argv):
            jobs, i = int(argv[i + 1]), i + 2
            continue
        if a.startswith("-j") and a[2:].isdigit():
            jobs = int(a[2:])
        elif a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            words.append(a.lower())
        i += 1
    tests = [t for t in TESTS if not words or any(w in t.lower() for w in words)]
    tests.sort(key=lambda t: SLOW.index(t) if t in SLOW else len(SLOW))  # slowest first: they set the total time
    if not tests:
        print(f"No test matches {words}. Tests: {', '.join(TESTS)}")
        sys.exit(2)
    return max(1, jobs), tests


procs, lock = set(), threading.Lock()


def run(t):
    start = time.time()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.Popen([sys.executable, str(HERE / t)], cwd=HERE, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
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
