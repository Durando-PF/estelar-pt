"""Save format tests: v1, v2 and v3 saves migrate losslessly to v4; bad or newer saves are backed up, never wiped;
a failed write is reported once and never crashes play."""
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
# A realistic v2 save (format after M1 / M1.5, before the trail).
V2 = {**V1, "v": 2,
      "settings": {**V1["settings"], "touch": "follow"},
      "unlocked": 3,
      "log": [{"t": 1764230000000, "m": "shooter", "f": "essa", "k": "E1:nave:essa", "qt": "comp", "mod": "both", "r": "ok", "rt": 2.4, "ch": None},
              {"t": 1764230005000, "m": "shooter", "f": "nessa", "k": "E2:caixa:nessa", "qt": "instr", "mod": "both", "r": "aim", "rt": 3.1, "ch": "dessa"},
              {"t": 1764230009000, "m": "shooter", "f": "dessa", "k": "D1:lua:dessa", "qt": "comp", "mod": "audio", "r": "language", "rt": 5.0, "ch": "nessa"}],
      "events": {"aim": 4, "timeout": 2, "skip": 1, "action": 3},
      "modes": {"shooter": {}}, "player": {},
      "meta": {"created": 1764200000000, "migrations": ["1->2@2026-11-27T10:00:00.000Z"], "touchHinted": True}}

# A realistic v3 save (after milestone A / A2, before memory): trail progress, XP, object words.
V3 = {**V2, "v": 3, "player": {"xp": 410},
      "forms": {**V2["forms"],
                "v:carro": {"att": 9, "cor": 9, "box": 5, "hist": [1] * 9, "rtSum": 20.0, "rtN": 9},
                "v:casa": {"att": 3, "cor": 1, "box": 1, "hist": [0, 1, 0], "rtSum": 9.0, "rtN": 3}},
      "events": {**V2["events"], "destroy": 2},
      "trail": {"steps": {"u0-aprender-1": {"stars": 2, "best": 88, "plays": 1, "last": 1764240000000},
                          "u1-aprender": {"stars": 3, "best": 100, "plays": 2, "last": 1764241000000}}},
      "meta": {**V2["meta"], "migrations": V2["meta"]["migrations"] + ["2->3@2026-11-27T12:00:00.000Z"]}}
MEMKEYS = {"ivl", "due", "streak", "lapses", "last", "relearn"}


def same_stats(new, old):
    """every original per-form field kept (v4 adds the memory record m)"""
    return all(new.get(k) == v for k, v in old.items())


V1_FIELDS = ["settings", "forms", "conf", "time", "answered", "correct", "rtSum", "rtN", "daily", "highs", "unlocked", "custom"]


def main():
    c = Checker("save")

    # 1. v1 save loads, migrates (v1 -> v2 -> v3 -> v4) and keeps every field; original kept as a backup.
    raw = json.dumps(V1)
    with game_page({KEY: raw}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 4, f"expected v4, got v{st['v']}")
        EMPTY = {"att": 0, "cor": 0, "box": 0, "hist": [], "rtSum": 0, "rtN": 0}
        for k in V1_FIELDS:
            if k == "settings":  # every saved setting kept; new settings may be added with defaults
                c.ok(all(st["settings"].get(sk) == sv for sk, sv in V1["settings"].items()), "a saved setting changed in migration")
                continue
            if k == "forms":  # the menu lazily adds empty stats for forms never tried (as in v1)
                c.ok(all(same_stats(st["forms"][f], r) for f, r in V1["forms"].items()), "form stats changed in migration")
                c.ok(all(set(st["forms"][f]["m"]) == MEMKEYS for f in V1["forms"]), "practised forms got no memory record")
                c.ok(all(r == EMPTY for f, r in st["forms"].items() if f not in V1["forms"]), "unexpected non-empty form stats")
                continue
            c.ok(st[k] == V1[k], f"field {k} changed in migration: {st[k]!r} vs {V1[k]!r}")
        c.ok(st["log"] == [] and st["events"]["aim"] == 0, "v2 fields missing")
        c.ok(st["trail"] == {"steps": {}} and st["player"]["xp"] == V1["correct"] * 5, f"v3 fields wrong: {st['trail']} {st['player']}")
        keys = page.evaluate("Object.keys(localStorage)")
        backups = [k for k in keys if k.startswith(KEY + "_backup_v1_")]
        c.ok(len(backups) == 1, f"expected one v1 backup, got {backups}")
        if backups:
            c.ok(page.evaluate(f"localStorage.getItem('{backups[0]}')") == raw, "backup is not the original save")
        stored = json.loads(page.evaluate(f"localStorage.getItem('{KEY}')"))
        c.ok(stored["v"] == 4, "upgraded save was not written back")
        # dashboard still shows the same totals
        page.evaluate("document.querySelector('[data-go=dash]').click()")
        dash = page.inner_text("#dash")
        c.ok("31" in dash and "68%" in dash, "dashboard totals differ after migration")
        c.ok("30min 34s" in dash, "practice time differs after migration")
        # reloading a v4 save makes no further backups
        page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        keys = page.evaluate("Object.keys(localStorage)")
        c.ok(len([k for k in keys if "_backup_" in k]) == 1, "reloading a v4 save created another backup")
        c.ok(not errors, f"JS errors: {errors}")

    # 1b. v2 save (with log, events, meta) migrates to v4 keeping every field; trail opens campaign units.
    raw2 = json.dumps(V2)
    with game_page({KEY: raw2}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 4, f"v2: expected v4, got v{st['v']}")
        for k, v in V2.items():
            if k in ("v", "player", "meta", "forms", "settings"):
                continue
            if k == "events":  # every counter kept; new counters may be added at 0
                c.ok(all(st["events"].get(e) == n for e, n in v.items()), "v2 event counters changed")
                continue
            c.ok(st[k] == v, f"v2 field {k} changed in migration")
        c.ok(all(same_stats(st["forms"][f], r) for f, r in V2["forms"].items()), "v2 form stats changed")
        c.ok(all(st["settings"].get(k) == v for k, v in V2["settings"].items()), "v2 settings changed")
        c.ok(st["meta"]["created"] == V2["meta"]["created"] and st["meta"]["touchHinted"] is True, "v2 meta lost")
        c.ok(st["meta"]["migrations"][0] == V2["meta"]["migrations"][0] and st["meta"]["migrations"][-2].startswith("2->3@") and st["meta"]["migrations"][-1].startswith("3->4@"), "migration history wrong")
        c.ok(st["player"]["xp"] == V2["correct"] * 5 and st["trail"] == {"steps": {}}, "v3 fields wrong after v2 migration")
        keys = page.evaluate("Object.keys(localStorage)")
        bk = [k for k in keys if k.startswith(KEY + "_backup_v2_")]
        c.ok(len(bk) == 1 and page.evaluate(f"localStorage.getItem('{bk[0]}')") == raw2, "v2 original not backed up")
        # campaign level 3 -> trail units 1-3 open; units 1-2 (already passed) have every step open; unit 4 locked
        # (Unidade 0, everyday objects, is open for everyone and does not change the suggested step)
        opened = page.evaluate("(() => { const E = window.__estelar; return E.UNITS.filter(u => u.game === 'shooter').map(u => [E.unitOpen(u), u.steps.filter(E.stepOpen).length, u.steps.length]); })()")
        c.ok([o[0] for o in opened[:4]] == [True, True, True, False], f"wrong units open for campaign level 3: {opened}")
        c.ok(opened[0][1] == opened[0][2] and opened[1][1] == opened[1][2], f"passed units should have all steps open: {opened}")
        c.ok(opened[2][1] == 1, f"current unit should open at its first step: {opened}")
        c.ok(page.evaluate("window.__estelar.curStep().id") == "u3-aprender", "the suggested step should be in the furthest open unit")
        # dashboard numbers unchanged
        page.evaluate("window.__estelar.showScreen('dash')")
        dash = page.inner_text("#dash")
        c.ok("31" in dash and "68%" in dash and "4 desvios" in dash, "dashboard differs after v2 migration")
        c.ok(not errors, f"JS errors: {errors}")

    # 1c. v3 save -> v4: everything kept; practised words get a starting memory from their old box.
    raw3 = json.dumps(V3)
    with game_page({KEY: raw3}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        now = page.evaluate("Date.now()")
        DAY = 864e5
        c.ok(st["v"] == 4, f"v3: expected v4, got v{st['v']}")
        for k, v in V3.items():
            if k in ("v", "forms", "meta", "settings", "events"):
                continue
            c.ok(st[k] == v, f"v3 field {k} changed in migration")
        c.ok(all(st["events"].get(e) == n for e, n in V3["events"].items()), "v3 event counters changed")
        c.ok(all(same_stats(st["forms"][f], r) for f, r in V3["forms"].items()), "v3 form stats changed")
        m = {f: st["forms"][f].get("m") for f in V3["forms"]}
        c.ok(m["essa"]["ivl"] == 4 and now + 0.9 * DAY < m["essa"]["due"] < now + 5.1 * DAY, f"well-known form should start a few days out: {m['essa']}")
        c.ok(m["v:carro"]["ivl"] == 4, f"well-known object should start in memory: {m['v:carro']}")
        c.ok(m["nessa"]["ivl"] == 1 and m["nessa"]["due"] <= now, f"box-3 form should be due now: {m['nessa']}")
        c.ok(m["dessa"]["ivl"] == 0 and m["v:casa"]["ivl"] == 0, "shaky items should still be learning")
        c.ok(st["meta"]["migrations"][-1].startswith("3->4@") and st["meta"]["migrations"][:-1] == V3["meta"]["migrations"], "migration history wrong")
        bk = [k for k in page.evaluate("Object.keys(localStorage)") if k.startswith(KEY + "_backup_v3_")]
        c.ok(len(bk) == 1 and page.evaluate(f"localStorage.getItem('{bk[0]}')") == raw3, "v3 original not backed up")
        c.ok(page.evaluate("window.__estelar.dueForms('shooter')") == ["nessa"], "Revisão de hoje should list the due form")
        c.ok(not errors, f"JS errors: {errors}")

    # 2. Unreadable save is backed up, game starts fresh and says so.
    with game_page({KEY: "{not json"}) as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 4 and st["answered"] == 0, "corrupt save did not start fresh")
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

    # 4. No save at all: fresh v4 profile, no backups.
    with game_page() as (page, errors):
        st = page.evaluate("window.__estelar.save")
        c.ok(st["v"] == 4 and st["unlocked"] == 1 and st["player"] == {"xp": 0} and st["trail"] == {"steps": {}}, "fresh profile wrong")
        c.ok(not [k for k in page.evaluate("Object.keys(localStorage)") if "_backup_" in k], "fresh start made a backup")
        c.ok(not errors, f"JS errors: {errors}")

    # 5. A failed write (storage full or blocked) never crashes play and is reported exactly once per session.
    with game_page() as (page, errors):
        page.evaluate("""() => {
          window.__saveToasts = 0;
          new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes)
            if (n.classList && n.classList.contains('toast') && n.textContent.includes('Progresso não salvo')) window.__saveToasts++; })
            .observe(document.getElementById('toasts'), {childList: true});
          window.__realSetItem = Storage.prototype.setItem;
          Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); };
        }""")
        page.evaluate("window.__estelar.quitRun()")              # a save from the game flow
        page.evaluate("""() => { const e = document.getElementById('o-sfx'); e.value = '0.3';
          e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); }""")  # a save from settings
        page.evaluate("window.__estelar.quitRun()")
        page.wait_for_timeout(200)
        c.ok(page.evaluate("window.__saveToasts") == 1, f"expected one save-failure toast, got {page.evaluate('window.__saveToasts')}")
        c.ok(page.evaluate("window.__estelar.ST.sfx") == 0.3, "setting did not apply in memory after a failed save")
        # storage works again, then fails again: still only one toast this session
        page.evaluate("Storage.prototype.setItem = window.__realSetItem; window.__estelar.quitRun()")
        c.ok(json.loads(page.evaluate(f"localStorage.getItem('{KEY}')"))["settings"]["sfx"] == 0.3, "save did not resume once storage worked")
        page.evaluate("Storage.prototype.setItem = function () { throw new Error('blocked'); }; window.__estelar.quitRun()")
        page.wait_for_timeout(200)
        n = page.evaluate("window.__saveToasts")
        c.ok(n == 1, f"save-failure toast should appear once per session, got {n}")
        page.evaluate("() => { Storage.prototype.setItem = window.__realSetItem; }")
        c.ok(not errors, f"JS errors: {errors}")

    return c.done()


if __name__ == "__main__":
    sys.exit(main())
