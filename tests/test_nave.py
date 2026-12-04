"""Nave (the ship page, only with ?dev): hub card only with ?dev; roof, rooms, placing / taking away, reload keeps it; the
game's own save is untouched; a broken or newer ship save is kept; export / import carry the ship; keyboard, controller; phone sizes."""
import json
import sys

from helpers import FAKE_PAD, PAGE, Checker, context, game_page, pad_tap, seed, wait_until

NAVE = PAGE.replace("index.html", "nave.html")
KEY = "estelar_ship_pt_v1_dev"
REAL = "estelar_ship_pt_v1"


def open_nave(ctx, errors, storage=None, pad=False):
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())
    page.on("pageerror", lambda e: errors.append(str(e)))
    seed(page, storage)
    if pad:
        page.add_init_script(FAKE_PAD)
    page.goto(NAVE + "?dev")
    return page


def get(page, key=KEY):
    return page.evaluate("k => localStorage.getItem(k)", key)


def put(page, key=KEY):
    return json.loads(get(page, key) or '{"put": null}')["put"]


def tap(page, a):
    page.click(f'[data-a="{a}"]')


c = Checker("nave")

with game_page() as (page, errors):
    c.ok(page.locator("[data-place=nave]").count() == 0, "without ?dev the hub shows no Nave")
    page.goto(NAVE)
    c.ok(wait_until(page, "location.pathname.endsWith('index.html')"), "nave.html without ?dev goes back to the games")
    page.wait_for_function("window.__estelar !== undefined")
    c.ok(get(page, REAL) is None, "without ?dev no ship save is made")
    page.goto(PAGE + "?dev")
    page.wait_for_function("window.__estelar !== undefined")
    page.click("[data-place=nave]")
    c.ok(wait_until(page, "location.pathname.endsWith('nave.html') && !!document.querySelector('.nv-area')"), "the Nave card opens the ship")
    before = get(page, "estelar_pt_v1_dev")
    tap(page, "room:garden"); tap(page, "spot:0"); tap(page, "put:plant")
    c.ok(put(page) == {"garden.0": "plant"}, "the plant is saved in the test ship")
    c.ok(get(page, REAL) is None and get(page, "estelar_pt_v1_dev") == before, "no other save changes")
    page.reload()
    c.ok(page.locator('[data-a="room:garden"] svg').count() == 1, "after a reload the plant is still there")
    tap(page, "room:shields")
    c.ok("later" in page.inner_text(".nv-note"), "a later room says so and opens nothing")
    tap(page, "room:garden"); tap(page, "spot:0"); tap(page, "put:bed")
    c.ok(put(page) == {"garden.0": "bed"}, "a thing can be swapped")
    # another tab placed something meanwhile: both stay
    page.evaluate("k => { const s = JSON.parse(localStorage.getItem(k)); s.put['free1.1'] = 'sofa'; s.put['old.9'] = 'gone'; localStorage.setItem(k, JSON.stringify(s)); }", KEY)
    tap(page, "spot:1"); tap(page, "put:lamp")
    c.ok(put(page) == {"garden.0": "bed", "garden.1": "lamp", "free1.1": "sofa", "old.9": "gone"}, "two tabs combine; unknown ids are kept")
    tap(page, "spot:0"); tap(page, "put:")
    c.ok("garden.0" not in put(page), "a thing can be taken away")
    c.ok(page.evaluate("""() => { const D = ESTELAR_NAVE, ids = a => new Set(a.map(x => x.id)).size === a.length;
      return ids(D.ROOMS) && ids(D.THINGS) && D.ROOMS.filter(r => r.open).length === 3 && D.THINGS.length >= 12; }"""), "3 open rooms, 12 things, no id twice")
    # full storage: say so, keep going
    page.evaluate("() => { Storage.prototype.setItem = () => { throw new Error('full'); }; }")
    tap(page, "spot:2"); tap(page, "put:rug")
    c.ok("not saved" in page.inner_text(".nv-note"), "a failed save says so")
    c.ok(not errors, f"errors: {errors}")

for bad in ["{oops", json.dumps({"v": 99, "put": {}}), json.dumps({"v": 1, "put": []})]:
    with context() as ctx:
        errs = []
        page = open_nave(ctx, errs, {KEY: bad})
        tap(page, "room:garden"); tap(page, "spot:0"); tap(page, "put:plant")
        page.reload()
        copies = page.evaluate("k => Object.keys(localStorage).filter(x => x.startsWith(k + '_backup_')).length", KEY)
        c.ok(get(page) == bad and copies == 1 and not errs, f"a refused save stays as it was, with one copy: {bad} {copies} {errs}")

# export / import (index.html, test mode)
with game_page() as (page, errors):
    ship = {"v": 1, "put": {"garden.0": "tree"}, "t": 1000}
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    plain = page.evaluate("JSON.parse(EstelarSave.exportText(window.__estelar.save))")
    c.ok("ship" not in plain, "no ship: the file has no ship part")
    page.evaluate("([k, s]) => localStorage.setItem(k, JSON.stringify(s))", [KEY, ship])
    text = page.evaluate("EstelarSave.exportText(window.__estelar.save, EstelarShip.forExport(localStorage))")
    c.ok(json.loads(text)["ship"] == ship, "the file carries the ship")
    c.ok(page.evaluate("t => !EstelarSave.parseImport(t, {}).error", text), "a file with a ship still imports")
    imp = "t => EstelarShip.fromImport(localStorage, t)"
    c.ok(page.evaluate(imp, json.dumps({"ship": {"v": 1, "put": {}, "t": 5}})) == "kept" and put(page) == ship["put"], "an older ship does not replace a newer one")
    newer = {"v": 1, "put": {"bedroom.0": "bed"}, "t": 2000}
    c.ok(page.evaluate(imp, json.dumps({"ship": newer})) == "taken" and put(page) == newer["put"], "a newer ship is taken")
    c.ok(page.evaluate("([k, w]) => Object.keys(localStorage).some(x => x.startsWith(k + '_backup_') && localStorage.getItem(x) === w)",
                       [KEY, json.dumps(ship, separators=(",", ":"))]), "the replaced ship is copied first")
    c.ok(page.evaluate(imp, json.dumps({"ship": {"v": 77, "put": {}, "t": 9000}})) == "none" and page.evaluate(imp, "nope") == "none"
         and put(page) == newer["put"], "a bad ship part is ignored")
    # the real import screen
    page.evaluate("t => { const o = JSON.parse(t); o.ship = {v: 1, put: {'free1.0': 'sofa'}, t: 3000}; window.__estelar.importText(JSON.stringify(o)); }", text)
    page.click("#im-go")
    c.ok(wait_until(page, f"(JSON.parse(localStorage.getItem('{KEY}')) || {{put: {{}}}}).put['free1.0'] === 'sofa'"), "Importar brings the ship")
    c.ok(not errors, f"errors: {errors}")

# keyboard and controller
with context() as ctx:
    errs = []
    page = open_nave(ctx, errs, pad=True)
    page.keyboard.press("ArrowDown"); page.keyboard.press("ArrowDown")
    c.ok(page.locator(".nv-area").count() == 13 and page.evaluate("document.activeElement.className.startsWith('nv-area')"), "arrows reach the rooms")
    c.ok(wait_until(page, "getComputedStyle(document.querySelector('.nv-roof')).opacity === '0'"), "the roof fades off by itself")
    page.focus('[data-a="room:bedroom"]'); page.keyboard.press("Enter"); page.keyboard.press("Enter")
    page.focus('[data-a="put:bed"]'); page.keyboard.press("Enter")
    c.ok(put(page) == {"bedroom.0": "bed"}, "the keyboard places a thing")
    page.keyboard.press("Escape")
    c.ok(page.locator("#nvmap").count() == 1, "Esc goes back to the ship")
    pad_tap(page, 0)
    c.ok(wait_until(page, "!!document.querySelector('.nv-room')"), "controller A enters the focused room")
    pad_tap(page, 1)
    c.ok(wait_until(page, "!!document.querySelector('#nvmap')"), "controller B goes back")
    c.ok(not errs, f"errors: {errs}")

# phones, both ways: no sideways page scroll, spots don't overlap, 44 px or more
for w, h in [(375, 667), (390, 844), (844, 390), (667, 375)]:
    with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True) as ctx:
        errs = []
        page = open_nave(ctx, errs)
        for r in ["garden", "bedroom", "free1"]:
            tap(page, "room:" + r); tap(page, "spot:0")
            m = page.evaluate("""() => { const b = [...document.querySelectorAll('.nv-spot')].map(e => e.getBoundingClientRect()), R = document.querySelector('.nv-room').getBoundingClientRect();
              let hit = 0; b.forEach((p, i) => b.slice(i + 1).forEach(q => { if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit++; }));
              return {wide: document.documentElement.scrollWidth, hit, min: Math.min(...b.map(x => x.width)), out: b.some(x => x.left < R.left - 2 || x.right > R.right + 2 || x.top < R.top - 2 || x.bottom > R.bottom + 2)}; }""")
            c.ok(m["wide"] <= w and not m["hit"] and m["min"] >= 44 and not m["out"], f"{w}x{h} {r}: {m}")
            tap(page, "back")
        c.ok(not errs, f"errors: {errs}")

with context(reduced_motion="reduce") as ctx:
    page = open_nave(ctx, [])
    c.ok(page.evaluate("getComputedStyle(document.querySelector('.nv-roof')).opacity") == "0", "reduced motion: no roof fade")

sys.exit(c.done())
