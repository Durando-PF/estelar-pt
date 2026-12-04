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
    if a.startswith("enter:"):  # tap the room on the ship, then Decorate (no need to wait for the walk)
        page.click('[data-a="room:%s"]' % a[6:], position={"x": 30, "y": 30})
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
    tap(page, "enter:garden"); tap(page, "spot:0"); tap(page, "put:plant")
    c.ok(put(page) == {"garden.0": "plant"}, "the plant is saved in the test ship")
    c.ok(get(page, REAL) is None and get(page, "estelar_pt_v1_dev") == before, "no other save changes")
    page.reload()
    c.ok(page.locator('[data-a="room:garden"] svg').count() == 1, "after a reload the plant is still there")
    tap(page, "room:shields")
    c.ok("later" in page.inner_text("#nvbar") and page.locator(".nv-go").count() == 0, "a later room says so and has no Decorate")
    tap(page, "enter:garden"); tap(page, "spot:0"); tap(page, "put:bed")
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
        tap(page, "enter:garden"); tap(page, "spot:0"); tap(page, "put:plant")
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
    c.ok(page.locator(".nv-area").count() == 14 and page.evaluate("document.activeElement.className.startsWith('nv-area')"), "arrows reach the rooms")
    c.ok(wait_until(page, "getComputedStyle(document.querySelector('.nv-roof')).opacity === '0'"), "the roof fades off by itself")
    page.focus('[data-a="room:bedroom"]'); page.keyboard.press("Enter")
    page.focus('[data-a="enter:bedroom"]'); page.keyboard.press("Enter"); page.keyboard.press("Enter")
    page.focus('[data-a="put:bed"]'); page.keyboard.press("Enter")
    c.ok(put(page) == {"bedroom.0": "bed"}, "the keyboard places a thing")
    page.keyboard.press("Escape")
    c.ok(page.locator("#nvmap").count() == 1, "Esc goes back to the ship")
    pad_tap(page, 0)
    c.ok(wait_until(page, "!!document.querySelector('.nv-room')"), "controller A opens the focused Decorate")
    pad_tap(page, 1)
    c.ok(wait_until(page, "!!document.querySelector('#nvmap')"), "controller B goes back")
    c.ok(not errs, f"errors: {errs}")

# phones, both ways: no sideways page scroll, spots don't overlap, 44 px or more
for w, h in [(375, 667), (390, 844), (844, 390), (667, 375)]:
    with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True) as ctx:
        errs = []
        page = open_nave(ctx, errs)
        for r in ["garden", "bedroom", "free1"]:
            tap(page, "enter:" + r); tap(page, "spot:0")
            m = page.evaluate("""() => { const b = [...document.querySelectorAll('.nv-spot')].map(e => e.getBoundingClientRect()), R = document.querySelector('.nv-room').getBoundingClientRect();
              let hit = 0; b.forEach((p, i) => b.slice(i + 1).forEach(q => { if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1) hit++; }));
              return {wide: document.documentElement.scrollWidth, hit, min: Math.min(...b.map(x => x.width)), out: b.some(x => x.left < R.left - 2 || x.right > R.right + 2 || x.top < R.top - 2 || x.bottom > R.bottom + 2)}; }""")
            c.ok(m["wide"] <= w and not m["hit"] and m["min"] >= 44 and not m["out"], f"{w}x{h} {r}: {m}")
            tap(page, "back")
        c.ok(not errs, f"errors: {errs}")

# the crew member and the doors
with context(viewport={"width": 390, "height": 844}) as ctx:
    errs = []
    page = open_nave(ctx, errs)
    bad = page.evaluate("""() => { const W = EstelarWalk, D = ESTELAR_NAVE, out = [], ids = D.ROOMS.map(r => r.id);
      for (const d of W.DOORS) for (const r of d.rooms) if (!ids.includes(r)) out.push('door to ' + r);
      for (const a of D.ROOMS) for (const b of D.ROOMS) { const w = W.way(a.stand, a.id, b.id); let at = a.id;
        if (!w.length) out.push(a.id + ' > ' + b.id);
        for (const l of w) { if (l.room !== at && !(l.door && l.door.rooms.includes(at) && l.door.rooms.includes(l.room))) out.push('through a wall ' + a.id + ' > ' + b.id); at = l.room; }
        if (at !== b.id) out.push('wrong end ' + a.id + ' > ' + b.id); }
      return out; }""")
    c.ok(not bad, f"every room reaches every room through doors: {bad[:5]}")
    inside = page.evaluate("""() => ESTELAR_NAVE.ROOMS.filter(r => r.stand[0] < r.box[0] || r.stand[0] > r.box[2] || r.stand[1] < r.box[1] || r.stand[1] > r.box[3]).map(r => r.id)""")
    c.ok(not inside, f"people stand inside their room: {inside}")
    page.wait_for_timeout(1200)
    page.evaluate("""() => { window.__doors = new Set(); window.__most = 0; new MutationObserver(() => { const o = [...document.querySelectorAll('.nv-door.open')]; o.forEach(e => __doors.add(e.getAttribute('aria-label'))); __most = Math.max(__most, o.length); })
      .observe(document.getElementById('nave'), {subtree: true, attributes: true, attributeFilter: ['class']}); }""")
    page.click('[data-a="room:garden"]', position={"x": 30, "y": 30})
    c.ok(page.evaluate("EstelarWalk.where().walking"), "a tap on a room starts the walk")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'garden'"), "they reach the garden")
    c.ok(wait_until(page, "!document.querySelector('.nv-door.open')"), "every door is shut again")
    c.ok(page.evaluate("[...__doors]") == ["Door: Garden and Hallway"] and page.evaluate("__most") == 1, f"only the door walked through opened: {page.evaluate('[...__doors]')}")
    # change of mind halfway
    page.click('[data-a="room:weapons"]', position={"x": 30, "y": 30}); page.wait_for_timeout(500)
    page.click('[data-a="room:garden"]', position={"x": 30, "y": 30})
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'garden'"), "a new tap changes the way")
    # a tap holds a door open, the next lets it shut
    k = page.evaluate("EstelarWalk.DOORS.find(d => d.rooms.join() === 'garden,hall').i")
    tap(page, f"door:{k}")
    c.ok(page.locator(f'[data-a="door:{k}"].open.held').count() == 1, "a tap holds the door open")
    page.click('[data-a="room:weapons"]', position={"x": 30, "y": 30})
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'weapons'"), "they walk through a held door")
    page.wait_for_timeout(300)
    c.ok(page.locator(".nv-door.open").count() == 1, "the held door stays open")
    tap(page, "enter:garden"); tap(page, "back")
    c.ok(page.evaluate("EstelarWalk.where().room") == "garden" and page.locator(".nv-door.open").count() == 1, "Decorate at once: they are there afterwards, the held door still open")
    tap(page, f"door:{k}")
    c.ok(page.locator(".nv-door.open").count() == 0, "a second tap shuts it")
    c.ok(get(page) is None, "walking and doors save nothing")
    c.ok(not errs, f"errors: {errs}")

# computers: the whole ship on one screen, nothing to scroll, the crew member scales with it
for w, h in [(1920, 950), (1280, 720), (1280, 600), (1024, 560), (820, 1180)]:
    with context(viewport={"width": w, "height": h}) as ctx:
        page = open_nave(ctx, [])
        m = page.evaluate("""() => { const p = document.querySelector('.nv-pan').getBoundingClientRect(), n = document.getElementById('nvmap'), r = document.querySelector('.nv-man').getBoundingClientRect();
          return {fit: p.left >= 0 && p.right <= innerWidth && p.top >= 0 && p.bottom <= innerHeight, page: document.documentElement.scrollHeight <= innerHeight, side: n.scrollWidth <= n.clientWidth, man: Math.abs(r.width / p.width - .0512) < .003}; }""")
        c.ok(all(m.values()), f"whole ship fits {w}x{h}: {m}")

# the device asks for less motion: everything still moves (the owner's choice)
with context(reduced_motion="reduce") as ctx:
    page = open_nave(ctx, [])
    c.ok(page.evaluate("getComputedStyle(document.querySelector('.nv-roof')).opacity") == "1", "reduced motion: the roof starts on")
    c.ok(wait_until(page, "getComputedStyle(document.querySelector('.nv-roof')).opacity === '0'"), "reduced motion: the roof fades off")
    page.click('[data-a="room:bedroom"]', position={"x": 30, "y": 30})
    c.ok(page.evaluate("EstelarWalk.where().walking"), "reduced motion: they still walk")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'bedroom'"), "reduced motion: they arrive")

sys.exit(c.done())
