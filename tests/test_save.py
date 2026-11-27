"""Save format tests: v1 saves migrate losslessly; bad or newer saves are backed up, never wiped."""
import json
import sys

from helpers import Checker, game_page

KEY = "estelar_pt_v1"

# A realistic v1 save (format of the game before M1).
V1 = {
    "v": 1,
    "settings": {"mode": "audio", "voice": "", "rate": 0.8, "readFull": 0, "adv": "auto", "gs": 1.1,
                 "timed": "adaptive", "mix": 0.6, "len": 30, "sfx": 0.5, "music": 0.1, "quality": "low"},
    "forms": {
        "essa": {"att": 12, "cor": 10, "box": 5, "hist": [1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1], "rtSum": 40.5, "rtN": 12},
        "nessa": {"att": 9, "cor": 6, "box": 3, "hist": [0, 1, 1, 0, 1, 1, 0, 1, 1], "rtSum": 50.1, "rtN": 9},
        "dessa": {"att": 7, "cor": 4, "box": 2, "hist": [1, 0, 1, 0, 1, 0, 1], "rtSum": 44.0, "rtN": 7},
        "esse": {"att": 3, "cor": 1, "box": 0, "hist": [0, 1, 0], "rtSum": 20.0, "rtN": 3},
    },
    "conf": {"nessa>dessa": 3, "dessa>nessa": 2, "esse>essa": 1},
    "time": 1834.2, "answered": 31, "correct": 21, "rtSum": 154.6, "rtN": 31,
    "daily": {"2026-11-20": {"q": 20, "c": 13, "t": 900.1}, "2026-11-21": {"q": 11, "c": 8, "t": 934.1}},
    "highs": [{"score": 2410, "acc": 70, "date": "2026-11-21", "mode": "Campanha · Nível 2"}],
    "unlocked": 2, "custom": ["essa", "nessa"],
}
V1_FIELDS = ["settings", "forms", "conf", "time", "answered", "correct", "rtSum", "rtN", "daily", "highs", "unlocked", "custom"]


def main():
    c = Checker("save")

    # 1. v1 save loads, migrates to v2 and keeps every field; original kept as a backup.
    raw = json.dumps(V1)
    with game_page({KEY: raw}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 2, f"expected v2, got v{st['v']}")
        EMPTY = {"att": 0, "cor": 0, "box": 0, "hist": [], "rtSum": 0, "rtN": 0}
        for k in V1_FIELDS:
            if k == "settings":  # every saved setting kept; new settings may be added with defaults
                c.ok(all(st["settings"].get(sk) == sv for sk, sv in V1["settings"].items()), "a saved setting changed in migration")
                continue
            if k == "forms":  # the menu lazily adds empty stats for forms never tried (as in v1)
                c.ok(all(st["forms"].get(f) == r for f, r in V1["forms"].items()), "form stats changed in migration")
                c.ok(all(r == EMPTY for f, r in st["forms"].items() if f not in V1["forms"]), "unexpected non-empty form stats")
                continue
            c.ok(st[k] == V1[k], f"field {k} changed in migration: {st[k]!r} vs {V1[k]!r}")
        c.ok(st["log"] == [] and st["events"]["aim"] == 0, "v2 fields missing")
        keys = page.evaluate("Object.keys(localStorage)")
        backups = [k for k in keys if k.startswith(KEY + "_backup_v1_")]
        c.ok(len(backups) == 1, f"expected one v1 backup, got {backups}")
        if backups:
            c.ok(page.evaluate(f"localStorage.getItem('{backups[0]}')") == raw, "backup is not the original save")
        stored = json.loads(page.evaluate(f"localStorage.getItem('{KEY}')"))
        c.ok(stored["v"] == 2, "upgraded save was not written back")
        # dashboard still shows the same totals
        page.evaluate("document.querySelector('[data-go=dash]').click()")
        dash = page.inner_text("#dash")
        c.ok("31" in dash and "68%" in dash, "dashboard totals differ after migration")
        c.ok("30min 34s" in dash, "practice time differs after migration")
        # reloading a v2 save makes no further backups
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        keys = page.evaluate("Object.keys(localStorage)")
        c.ok(len([k for k in keys if "_backup_" in k]) == 1, "reloading a v2 save created another backup")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. Unreadable save is backed up, game starts fresh and says so.
    with game_page({KEY: "{not json"}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 2 and st["answered"] == 0, "corrupt save did not start fresh")
        keys = page.evaluate("Object.keys(localStorage)")
        bk = [k for k in keys if k.startswith(KEY + "_backup_unreadable_")]
        c.ok(len(bk) == 1 and page.evaluate(f"localStorage.getItem('{bk[0]}')") == "{not json", "corrupt save was not backed up")
        page.wait_for_selector(".toast", timeout=3000)
        c.ok(not errors, f"JS errors: {errors}")

    # 3. A save from a newer version is backed up, not wiped.
    newer = json.dumps({"v": 99, "answered": 500})
    with game_page({KEY: newer}) as (page, errors):
        keys = page.evaluate("Object.keys(localStorage)")
        bk = [k for k in keys if k.startswith(KEY + "_backup_v99_")]
        c.ok(len(bk) == 1 and page.evaluate(f"localStorage.getItem('{bk[0]}')") == newer, "newer save was not backed up")
        c.ok(not errors, f"JS errors: {errors}")

    # 4. No save at all: fresh v2 profile, no backups.
    with game_page() as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 2 and st["unlocked"] == 1, "fresh profile wrong")
        c.ok(not [k for k in page.evaluate("Object.keys(localStorage)") if "_backup_" in k], "fresh start made a backup")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
