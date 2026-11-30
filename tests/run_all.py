"""Run every test. Usage: python tests/run_all.py  (exit code 0 = all pass)."""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
TESTS = ["smoke_test.py", "test_content.py", "test_save.py", "test_errors.py", "test_mobile.py", "test_trail.py", "test_objects.py", "test_memory.py", "test_perf.py", "test_hub.py", "test_listen.py", "test_voice.py", "test_fresh.py", "test_art.py", "test_directions.py"]

failed = []
for t in TESTS:
    print(f"--- {t}")
    if subprocess.run([sys.executable, str(HERE / t)], cwd=HERE).returncode:
        failed.append(t)
print("ALL PASS" if not failed else f"FAILED: {', '.join(failed)}")
sys.exit(1 if failed else 0)
