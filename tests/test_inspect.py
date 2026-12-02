"""The codebase inspector (tools/inspector.py) finds no blocking error. Warnings never fail this test: read them with
`python tools/inspector.py`. No browser: a couple of seconds."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "inspector.py")], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=120)
    out = r.stdout + r.stderr
    if r.returncode != 0:
        print(out)
        print("FAIL inspect: the inspector found blocking errors (above)")
        return 1
    print(out.strip().splitlines()[-1] if out.strip() else "")
    print("PASS inspect")
    return 0


if __name__ == "__main__":
    sys.exit(main())
