"""Nave (the ship page, only with ?dev): hub card only with ?dev; roof, rooms, dragging things in and around, taking away, reload keeps it; the
game's own save is untouched; a v1 ship (fixed spots) is carried over; a broken or newer ship save is kept; export / import carry the ship; keyboard, controller; phone sizes."""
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


def items(page, key=KEY):
    return json.loads(get(page, key) or '{"items": []}').get("items", [])


def short(page):
    return sorted(f"{q['room']}.{q['thing']}" for q in items(page))


def mid(page, sel):
    b = page.locator(sel).first.bounding_box()
    return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2


def at(page, x, y):  # % of the room -> page pixels
    b = page.locator(".nv-room").bounding_box()
    return b["x"] + b["width"] * x / 100, b["y"] + b["height"] * y / 100


def drag(page, a, b):  # mouse
    page.mouse.move(*a); page.mouse.down(); page.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, steps=4)
    page.mouse.move(*b, steps=4); page.mouse.up(); page.wait_for_timeout(120)


def swipe(page, a, b):  # a real finger: the browser may take the gesture for scrolling
    t = page.context.new_cdp_session(page)
    t.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a[0], "y": a[1]}]})
    for i in range(1, 13):
        t.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a[0] + (b[0] - a[0]) * i / 12, "y": a[1] + (b[1] - a[1]) * i / 12}]})
    t.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    page.wait_for_timeout(150)


def room_tap(page, rid):  # a real tap on a part of the room nobody stands on
    for _ in range(20):  # the page may still be drawing
        p = page.evaluate("""id => { const e = document.querySelector(`[data-a="room:${id}"]`); e.scrollIntoView({block: "nearest", inline: "center"}); const r = e.getBoundingClientRect();
          for (let fy = .5; fy < 1; fy += .1) for (let fx = .1; fx < 1; fx += .1) { const x = r.left + r.width * fx, y = r.top + r.height * fy;
            if (document.elementFromPoint(x, y)?.closest('[data-a]') === e) return [x, y]; } return null; }""", rid)
        if p:
            break
        page.wait_for_timeout(150)
    page.mouse.click(*p)


def near(q, x, y, by=2.5):
    return abs(q["x"] - x) < by and abs(q["y"] - y) < by


def tap(page, a):
    if a.startswith("enter:"):  # tap the room on the ship, then Decorate (no need to wait for the walk)
        room_tap(page, a[6:])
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
    tap(page, "enter:garden")
    drag(page, mid(page, "[data-thing=plant]"), at(page, 30, 40))
    c.ok(len(items(page)) == 1 and near(items(page)[0], 30, 40) and items(page)[0]["thing"] == "plant", f"dragged in from the strip: {items(page)}")
    c.ok(get(page, REAL) is None and get(page, "estelar_pt_v1_dev") == before, "no other save changes")
    c.ok(page.locator(".nv-ghost").count() == 0, "nothing is left under the pointer")
    drag(page, mid(page, ".nv-thing"), at(page, 70, 60))
    c.ok(len(items(page)) == 1 and near(items(page)[0], 70, 60), f"dragged to another place: {items(page)}")
    drag(page, mid(page, ".nv-thing"), (2, 2))
    q = items(page)[0]
    c.ok(0 < q["x"] < 30 and 0 < q["y"] < 40, f"it stops at the walls: {q}")
    drag(page, mid(page, "[data-thing=bed]"), (3, 3))
    c.ok(len(items(page)) == 1, "let go outside the room: nothing is added")
    page.reload()
    c.ok(page.locator('[data-a="room:garden"] svg').count() == 1, "after a reload the plant is still there")
    c.ok(page.locator(".nv-back.home svg").count() == 1 and "Home" in page.get_attribute(".nv-back", "aria-label"), "the ship's back button is a house")
    tap(page, "room:shields")
    c.ok("Later" in page.inner_text("#nvbar") and page.locator(".nv-go").count() == 0, "a later room says so and has no Decorate")
    tap(page, "enter:garden")
    page.click("[data-thing=lamp]"); page.click("[data-thing=lamp]")
    lamps = [q for q in items(page) if q["thing"] == "lamp"]
    c.ok(len(lamps) == 2 and (lamps[0]["x"], lamps[0]["y"]) != (lamps[1]["x"], lamps[1]["y"]), "a tap adds one too, not on top of the last")
    page.click('[data-a="take"]')
    c.ok(short(page) == ["garden.lamp", "garden.plant"], "the chosen thing can be taken away")
    # another tab added and moved things meanwhile: both stay
    page.evaluate("k => { const s = JSON.parse(localStorage.getItem(k)); s.items.push({id: 'z', room: 'free1', thing: 'sofa', x: 50, y: 50}, {id: 'y', room: 'gone', thing: 'gone', x: 1, y: 1}); localStorage.setItem(k, JSON.stringify(s)); }", KEY)
    page.click("[data-thing=tree]")
    c.ok(short(page) == ["free1.sofa", "garden.lamp", "garden.plant", "garden.tree", "gone.gone"], "two tabs combine; unknown ids are kept")
    page.evaluate("k => { const s = JSON.parse(localStorage.getItem(k)); for (let i = 0; i < 24; i++) s.items.push({id: 'f' + i, room: 'bedroom', thing: 'crate', x: 50, y: 50}); localStorage.setItem(k, JSON.stringify(s)); }", KEY)
    page.reload(); tap(page, "enter:bedroom"); page.click("[data-thing=bed]")
    c.ok("full" in page.inner_text(".nv-note") and "bedroom.bed" not in short(page), "24 things fill a room")
    tap(page, "back"); tap(page, "enter:garden")
    c.ok(page.evaluate("""() => { const D = ESTELAR_NAVE, ids = a => new Set(a.map(x => x.id)).size === a.length;
      return ids(D.ROOMS) && ids(D.THINGS) && D.ROOMS.filter(r => r.open).length === 3 && D.THINGS.length >= 12; }"""), "3 open rooms, 12 things, no id twice")
    # full storage: say so, keep going
    page.evaluate("() => { Storage.prototype.setItem = () => { throw new Error('full'); }; }")
    page.click("[data-thing=rug]")
    c.ok("not saved" in page.inner_text(".nv-note") and page.locator('.nv-thing[aria-label="Rug"]').count() == 1, "a failed save says so, the thing stays on screen")
    c.ok(not errors, f"errors: {errors}")

# a v1 ship (fixed spots): everything stays where it was, a copy is kept, nothing is rewritten before the first change
V1 = json.dumps({"v": 1, "put": {"garden.0": "plant", "free1.4": "sofa", "bedroom.1": "newthing", "attic.0": "bed"}, "t": 7})
with context() as ctx:
    errs = []
    page = open_nave(ctx, errs, {KEY: V1})
    c.ok(page.locator('[data-a="room:garden"] svg').count() == 1 and page.locator('[data-a="room:free1"] svg').count() == 1, "an old ship shows its things")
    c.ok(get(page) == V1, "looking rewrites nothing")
    tap(page, "enter:garden"); page.click("[data-thing=lamp]")
    s2 = json.loads(get(page))
    by = {q["id"]: q for q in s2["items"]}
    c.ok(s2["v"] == 3 and s2["crew"] == {} and len(by) == 4 and by["garden.0"]["x"] == 20 and by["garden.0"]["y"] == 24 and by["free1.4"]["x"] == 67 and by["bedroom.1"]["thing"] == "newthing"
         and s2["old"] == {"attic.0": "bed"}, f"v1 is carried over, unknown parts too: {s2}")
    c.ok(page.evaluate("([k, w]) => Object.keys(localStorage).some(x => x.startsWith(k + '_backup_') && localStorage.getItem(x) === w)", [KEY, V1]) and not errs, "the v1 save is copied first")

# a v2 ship (before the crew could change): carried over to v3 with nobody changed, a copy first
V2 = json.dumps({"v": 2, "items": [{"id": "a", "room": "garden", "thing": "tree", "x": 40, "y": 50}], "t": 9})
with context() as ctx:
    errs = []
    page = open_nave(ctx, errs, {KEY: V2})
    c.ok(get(page) == V2 and page.locator('[data-a="room:garden"] svg').count() == 1, "a v2 ship shows its things, nothing rewritten by looking")
    page.click('.nv-face[data-a="crew:lia"]'); tap(page, "edit:lia"); tap(page, "head:omar")
    s3 = json.loads(get(page))
    c.ok(s3["v"] == 3 and s3["items"] == json.loads(V2)["items"] and s3["crew"] == {"lia": {"head": "omar"}}, f"v2 → v3 at the first change: {s3}")
    c.ok(page.evaluate("([k, w]) => Object.keys(localStorage).some(x => x.startsWith(k + '_backup_') && localStorage.getItem(x) === w)", [KEY, V2]) and not errs, "the v2 save is copied first")

for bad in ["{oops", json.dumps({"v": 3, "items": [], "crew": {"lia": {"name": 5}}}), json.dumps({"v": 99, "items": []}), json.dumps({"v": 1, "put": []}), json.dumps({"v": 2, "items": [{"id": "a", "room": "garden", "thing": "bed", "x": None, "y": 1}]})]:
    with context() as ctx:
        errs = []
        page = open_nave(ctx, errs, {KEY: bad})
        tap(page, "enter:garden"); page.click("[data-thing=plant]")
        page.reload()
        copies = page.evaluate("k => Object.keys(localStorage).filter(x => x.startsWith(k + '_backup_')).length", KEY)
        c.ok(get(page) == bad and copies == 1 and not errs, f"a refused save stays as it was, with one copy: {bad} {copies} {errs}")

# export / import (index.html, test mode)
with game_page() as (page, errors):
    one = lambda room, t: [{"id": "a", "room": room, "thing": t, "x": 40, "y": 50}]
    ship = {"v": 3, "items": one("garden", "tree"), "crew": {}, "t": 1000}
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    plain = page.evaluate("JSON.parse(EstelarSave.exportText(window.__estelar.save))")
    c.ok("ship" not in plain, "no ship: the file has no ship part")
    page.evaluate("([k, s]) => localStorage.setItem(k, JSON.stringify(s))", [KEY, ship])
    text = page.evaluate("EstelarSave.exportText(window.__estelar.save, EstelarShip.forExport(localStorage))")
    c.ok(json.loads(text)["ship"] == ship, "the file carries the ship")
    c.ok(page.evaluate("t => !EstelarSave.parseImport(t, {}).error", text), "a file with a ship still imports")
    imp = "t => EstelarShip.fromImport(localStorage, t)"
    c.ok(page.evaluate(imp, json.dumps({"ship": {"v": 2, "items": [], "t": 5}})) == "kept" and items(page) == ship["items"], "an older ship does not replace a newer one")
    newer = {"v": 2, "items": one("bedroom", "bed"), "t": 2000}
    c.ok(page.evaluate(imp, json.dumps({"ship": newer})) == "taken" and items(page) == newer["items"], "a newer ship is taken")
    c.ok(page.evaluate("([k, w]) => Object.keys(localStorage).some(x => x.startsWith(k + '_backup_') && localStorage.getItem(x) === w)",
                       [KEY, json.dumps(ship, separators=(",", ":"))]), "the replaced ship is copied first")
    c.ok(page.evaluate(imp, json.dumps({"ship": {"v": 77, "items": [], "t": 9000}})) == "none" and page.evaluate(imp, "nope") == "none"
         and items(page) == newer["items"], "a bad ship part is ignored")
    # the real import screen
    page.evaluate("t => { const o = JSON.parse(t); o.ship = {v: 1, put: {'free1.0': 'sofa'}, t: 3000}; window.__estelar.importText(JSON.stringify(o)); }", text)
    page.click("#im-go")
    c.ok(wait_until(page, f"(JSON.parse(localStorage.getItem('{KEY}')).items[0] || {{}}).room === 'free1'"), "Importar brings the ship, from an old file too")
    c.ok(not errors, f"errors: {errors}")

# the welcome: what each game is, then the gift (only with ?dev, once by itself, then from the ? button)
WK = "estelar_welcome_pt_v1_dev"
with context() as ctx:
    errs = []
    page = ctx.new_page(); page.route("http*://**", lambda r: r.abort()); page.on("pageerror", lambda e: errs.append(str(e)))
    seed(page, {WK: None}); page.add_init_script(FAKE_PAD)
    page.goto(PAGE); page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.locator("#s-welcome").is_hidden() and get(page, WK) is None and page.locator(".wl-help").count() == 0, "without ?dev: no welcome")
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.locator("#s-welcome").is_visible() and page.locator("#s-hub").is_hidden(), "the first visit opens the welcome")
    c.ok(page.locator(".wl-games li").count() == 4 and "Carga" in page.inner_text(".wl-games") and "Shoot the right word" in page.inner_text(".wl-games"), "one line per game, Portuguese and English")
    page.evaluate("() => { window.__gift = 0; const g = window.giftSound; window.giftSound = (...a) => { window.__gift = a[0]; g(...a); }; }")
    page.keyboard.press("Enter")
    c.ok(wait_until(page, "document.querySelectorAll('.wl-gift li').length === 12"), "Enter: the gift, 12 decorations")
    c.ok(page.evaluate("window.__gift") == 12, "the gift plays its sound, one pop per thing")
    c.ok(get(page, WK) == "1", "seen is remembered")
    pad_tap(page, 1)
    c.ok(wait_until(page, "!document.getElementById('s-hub').classList.contains('hidden')"), "controller B closes it")
    page.reload(); page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.locator("#s-welcome").is_hidden(), "the next visit goes straight to the games")
    page.click(".wl-help")
    c.ok(page.locator("#s-welcome").is_visible() and page.locator(".wl-games li").count() == 4, "the ? button opens it again")
    page.keyboard.press("Escape")
    c.ok(page.locator("#s-hub").is_visible(), "Esc closes it")
    page.click(".wl-help"); page.click("#wl-next"); page.click("#wl-ship")
    c.ok(wait_until(page, "location.pathname.endsWith('nave.html')"), "Go to the ship opens Nave")
    c.ok(get(page, KEY) is None, "the gift saves nothing in the ship")
    c.ok(not errs, f"errors: {errs}")
with context() as ctx:  # storage that can't be written: once per visit, no error
    errs = []
    page = ctx.new_page(); page.route("http*://**", lambda r: r.abort()); page.on("pageerror", lambda e: errs.append(str(e)))
    seed(page, {WK: None}); page.add_init_script("() => { const s = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k.startsWith('estelar_welcome')) throw new Error('full'); return s.call(this, k, v); }; }")
    page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
    page.click('#s-welcome [data-back]')
    page.evaluate("() => document.querySelector('[data-go=dash]').click()"); page.keyboard.press("Escape")
    c.ok(page.locator("#s-hub").is_visible() and not errs, f"can't remember it: shown once per visit {errs}")
for w, h in [(390, 844), (844, 390), (375, 667)]:
    with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True) as ctx:
        page = ctx.new_page(); page.route("http*://**", lambda r: r.abort())
        seed(page, {WK: None}); page.goto(PAGE + "?dev"); page.wait_for_function("window.__estelar !== undefined")
        for step in (1, 2):
            m = page.evaluate("""() => { const b = [...document.querySelectorAll('#s-welcome button')].map(e => e.getBoundingClientRect());
              const x = document.querySelector('.wl-x').getBoundingClientRect();
              return {wide: document.documentElement.scrollWidth, small: b.filter(r => r.width < 44 || r.height < 44).length, x: x.top >= 0 && x.right <= innerWidth && x.left >= 0}; }""")
            c.ok(m["wide"] <= w and not m["small"] and m["x"], f"welcome {step} {w}x{h}: {m}")
            if step == 1: page.click("#wl-next")
        page.wait_for_timeout(1700)
        page.locator("#wl-ship").scroll_into_view_if_needed()
        x = page.evaluate("(() => { const r = document.querySelector('.wl-x').getBoundingClientRect(); return r.top >= 0 && r.right <= innerWidth; })()")
        c.ok(page.locator("#wl-ship").is_visible() and x, f"{w}x{h}: Go to the ship can be reached, ✕ stays on screen")

# keyboard and controller
with context() as ctx:
    errs = []
    page = open_nave(ctx, errs, pad=True)
    page.keyboard.press("ArrowDown"); page.keyboard.press("ArrowDown")
    c.ok(page.evaluate("document.activeElement.dataset.a") == "navigation", "after the house button, the arrows reach Navegação (the sector map)")
    page.keyboard.press("ArrowDown")
    c.ok(page.locator(".nv-area").count() == 14 and page.evaluate("document.activeElement.className.startsWith('nv-area')"), "arrows reach the rooms")
    c.ok(wait_until(page, "getComputedStyle(document.querySelector('.nv-roof')).opacity === '0'"), "the roof fades off by itself")
    page.focus('[data-a="room:bedroom"]'); page.keyboard.press("Enter")
    page.focus('[data-a="enter:bedroom"]'); page.keyboard.press("Enter")
    page.focus("[data-thing=bed]"); page.keyboard.press("Enter")
    q0 = items(page)[0]
    page.keyboard.press("ArrowRight"); page.keyboard.press("ArrowRight"); page.keyboard.press("ArrowUp")
    q1 = items(page)[0]
    c.ok(len(items(page)) == 1 and q1["x"] > q0["x"] and q1["y"] < q0["y"], f"the keyboard adds a thing and moves it: {q0} {q1}")
    page.keyboard.press("Enter")
    c.ok(len(items(page)) == 1 and page.locator(".nv-thing[aria-pressed=true]").count() == 0, "Enter puts it down")
    page.keyboard.press("ArrowRight")
    c.ok(items(page)[0] == q1, "put down, the arrows leave it alone")
    page.focus(".nv-thing")
    pad_tap(page, 0)
    c.ok(wait_until(page, "!!document.querySelector('.nv-thing[aria-pressed=true]')"), "controller A picks it up")
    pad_tap(page, 14)
    c.ok(wait_until(page, f"JSON.parse(localStorage.getItem('{KEY}')).items[0].x < {q1['x']}"), "the D-pad moves it")
    pad_tap(page, 0)
    c.ok(wait_until(page, "!document.querySelector('.nv-thing[aria-pressed=true]')"), "controller A puts it down")
    page.focus(".nv-thing"); page.keyboard.press("Enter"); page.keyboard.press("Delete")
    c.ok(items(page) == [], "Delete takes it away")
    page.focus("[data-thing=bed]"); page.keyboard.press("Enter"); page.keyboard.press("Escape")
    c.ok(page.locator(".nv-room").count() == 1 and len(items(page)) == 1, "the first Esc only puts the thing down")
    page.keyboard.press("Escape")
    c.ok(page.locator("#nvmap").count() == 1, "Esc goes back to the ship")
    pad_tap(page, 0)
    c.ok(wait_until(page, "!!document.querySelector('.nv-room')"), "controller A opens the focused Decorate")
    pad_tap(page, 1)
    c.ok(wait_until(page, "!!document.querySelector('#nvmap')"), "controller B goes back")
    c.ok(not errs, f"errors: {errs}")

# phones, both ways: no sideways page scroll, a finger drags from the strip and moves things, everything 44 px or more and inside the walls
for w, h in [(375, 667), (390, 844), (844, 390), (667, 375)]:
    with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True) as ctx:
        errs = []
        page = open_nave(ctx, errs)
        for r in ["garden", "bedroom", "free1"]:
            tap(page, "enter:" + r)
            n = len(items(page))
            m = page.evaluate("""() => { const R = document.querySelector('.nv-room').getBoundingClientRect(), b = document.querySelector('.nv-pick button').getBoundingClientRect();
              return {wide: document.documentElement.scrollWidth, top: R.top >= 0 && R.bottom <= innerHeight, strip: b.top >= 0 && b.bottom <= innerHeight && b.right <= innerWidth, h: Math.min(b.width, b.height)}; }""")
            c.ok(m["wide"] <= w and m["top"] and m["strip"] and m["h"] >= 44, f"{w}x{h} {r}: room and strip on one screen {m}")
            sel = "[data-thing=plant]"
            swipe(page, mid(page, sel), at(page, 60, 50))
            c.ok(len(items(page)) == n + 1 and near(items(page)[-1], 60, 50), f"{w}x{h} {r}: a finger drags it in {items(page)[n:]}")
            swipe(page, mid(page, ".nv-thing"), at(page, 35, 45))
            c.ok(len(items(page)) == n + 1 and near(items(page)[-1], 35, 45), f"{w}x{h} {r}: a finger moves it {items(page)[n:]}")
            # the corner: still inside, and 44 px to touch
            swipe(page, mid(page, ".nv-thing"), at(page, 120, 120))
            m = page.evaluate("""() => { const t = document.querySelector('.nv-thing'), b = t.getBoundingClientRect(), R = document.querySelector('.nv-room').getBoundingClientRect(), s = getComputedStyle(t, '::before');
              return {inside: b.left >= R.left - 1 && b.right <= R.right + 1 && b.top >= R.top - 1 && b.bottom <= R.bottom + 1, size: Math.min(parseFloat(s.width), parseFloat(s.height))}; }""")
            c.ok(m["inside"] and m["size"] >= 44, f"{w}x{h} {r}: inside the walls, big enough {m}")
            tap(page, "back")
        c.ok(not errs, f"errors: {errs}")

# the crew (the commander and two more): nobody is chosen at first; you pick who moves (face, the person, 1-3, LB / RB)
with context(viewport={"width": 390, "height": 844}) as ctx:
    errs = []
    page = open_nave(ctx, errs, pad=True)
    walking = "() => EstelarWalk.CREW.filter(c => EstelarWalk.where(c.id).walking).map(c => c.id)"
    c.ok(page.locator(".nv-face").count() == 3 and page.locator(".nv-man").count() == 3 and "Patrick" in page.inner_text(".nv-face") and "commander" in page.get_attribute(".nv-face", "aria-label") and page.locator(".nv-face.on").count() == 0, "the commander and 2 crew, nobody chosen")
    room_tap(page, "weapons")
    c.ok(page.evaluate(walking) == [] and "Weapons" in page.inner_text("#nvbar") and page.locator("#nvbar .nv-who").count() == 0, "a room alone: nobody walks, the room is picked")
    page.click('.nv-face[data-a="crew:davi"]')
    c.ok("Escolha" not in page.inner_text("#nvbar") and "Davi" in page.inner_text("#nvbar"), "the line names who is chosen")
    c.ok(page.locator('.nv-face.on').get_attribute("data-a") == "crew:davi" and page.locator('.nv-man.on').get_attribute("data-a") == "crew:davi", "a face chooses Davi, on the ship too")
    room_tap(page, "weapons")
    c.ok(page.evaluate(walking) == ["davi"], "only the chosen one walks")
    c.ok(wait_until(page, "EstelarWalk.where('davi').room === 'weapons' && !EstelarWalk.where('davi').walking"), "Davi gets there")
    page.locator('.nv-man[data-a="crew:lia"]').click()
    c.ok(page.locator('.nv-face.on').get_attribute("data-a") == "crew:lia", "tapping the person chooses them")
    room_tap(page, "weapons")
    c.ok(wait_until(page, "EstelarWalk.where('lia').room === 'weapons' && !EstelarWalk.where('lia').walking"), "Lia joins him")
    d = page.evaluate("(() => { const a = EstelarWalk.where('davi').pos, b = EstelarWalk.where('lia').pos; return Math.hypot(a[0] - b[0], a[1] - b[1]); })()")
    c.ok(d > 30, f"two in one room stand apart: {d:.0f}")
    page.click('.nv-face[data-a="crew:lia"]')
    c.ok(page.locator(".nv-face.on").count() == 0, "a second tap lets go")
    page.keyboard.press("3")
    c.ok(page.locator('.nv-face.on').get_attribute("data-a") == "crew:lia", "key 3 chooses Lia")
    pad_tap(page, 5)
    c.ok(wait_until(page, "document.querySelector('.nv-face.on')?.dataset.a === 'crew:leo'"), "controller RB: the next one (round to the first)")
    pad_tap(page, 4)
    c.ok(wait_until(page, "document.querySelector('.nv-face.on')?.dataset.a === 'crew:lia'"), "controller LB: the one before")
    tap(page, "enter:garden"); tap(page, "back")
    c.ok(page.locator('.nv-face.on').get_attribute("data-a") == "crew:lia", "Decorate and back: still chosen")
    c.ok(get(page) is None and not errs, f"choosing and walking save nothing {errs}")
    # their page: a new name and a head, saved; keys don't choose crew while typing
    tap(page, "edit:lia")
    c.ok(page.locator(".nv-head").count() == 10 and page.locator(".nv-head.on").get_attribute("data-a") == "head:lia" and page.evaluate("document.activeElement.dataset.a") == "head:lia", "Lia's page: 10 heads, hers marked and focused")
    page.fill("#nvname", "Bia 2"); page.keyboard.press("Enter")
    tap(page, "head:ken")
    c.ok(page.locator(".nv-head.on").get_attribute("data-a") == "head:ken" and "teal-ken" in page.get_attribute(".nv-doll i", "style") and page.inner_text("h1").startswith("Bia 2"), "a new head and name show at once")
    page.fill("#nvname", ""); page.keyboard.press("Escape")
    c.ok(page.locator('.nv-face.on').get_attribute("data-a") == "crew:lia" and "Bia 2" in page.inner_text(".nv-crew") and "teal-ken" in page.get_attribute('.nv-man[data-a="crew:lia"] i', "style"), "back on the ship: the list and the person changed (an empty name keeps the last)")
    c.ok(json.loads(get(page))["crew"] == {"lia": {"name": "Bia 2", "head": "ken"}}, "name and head are saved")
    page.reload(); page.wait_for_timeout(300)
    c.ok("Bia 2" in page.inner_text(".nv-crew") and "teal-ken" in page.get_attribute('.nv-man[data-a="crew:lia"] i', "style") and not errs, f"and kept after a reload {errs}")
for w, h in [(375, 667), (667, 375), (844, 390)]:
    with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True) as ctx:
        page = open_nave(ctx, [])
        m = page.evaluate("""() => { const f = [...document.querySelectorAll('.nv-face, .nv-man')].map(e => e.getBoundingClientRect());
          return {wide: document.documentElement.scrollWidth, small: f.filter(r => r.width < 40 || r.height < 44).length}; }""")
        c.ok(m["wide"] <= w and not m["small"], f"{w}x{h}: crew list fits, faces and people big enough {m}")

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
    page.click('.nv-face[data-a="crew:leo"]')
    room_tap(page, "garden")
    c.ok(page.evaluate("EstelarWalk.where().walking"), "a tap on a room starts the walk")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'garden'"), "they reach the garden")
    c.ok(wait_until(page, "!document.querySelector('.nv-door.open')"), "every door is shut again")
    c.ok(page.evaluate("[...__doors]") == ["Door: Garden and Hallway"] and page.evaluate("__most") == 1, f"only the door walked through opened: {page.evaluate('[...__doors]')}")
    # change of mind halfway
    room_tap(page, "weapons"); page.wait_for_timeout(500)
    room_tap(page, "garden")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'garden'"), "a new tap changes the way")
    # a tap holds a door open, the next lets it shut
    k = page.evaluate("EstelarWalk.DOORS.find(d => d.rooms.join() === 'garden,hall').i")
    tap(page, f"door:{k}")
    c.ok(page.locator(f'[data-a="door:{k}"].open.held').count() == 1, "a tap holds the door open")
    room_tap(page, "weapons")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'weapons'"), "they walk through a held door")
    page.wait_for_timeout(300)
    c.ok(page.locator(".nv-door.open").count() == 1, "the held door stays open")
    tap(page, "enter:garden"); tap(page, "back")
    c.ok(page.evaluate("EstelarWalk.where().room") == "garden" and page.locator(".nv-door.open").count() == 1, "Decorate at once: they are there afterwards, the held door still open")
    tap(page, f"door:{k}")
    c.ok(page.locator(".nv-door.open").count() == 0, "a second tap shuts it")
    c.ok(get(page) is None, "walking and doors save nothing")
    c.ok(not errs, f"errors: {errs}")

# computers: the whole ship on one screen (parked in the middle of the bay, whose sides may be cut off), nothing to scroll, the crew member scales with it
for w, h in [(1920, 950), (1280, 720), (1280, 600), (1024, 560), (820, 1180)]:
    with context(viewport={"width": w, "height": h}) as ctx:
        page = open_nave(ctx, [])
        m = page.evaluate("""() => { const p = document.querySelector('.nv-pan').getBoundingClientRect(), n = document.getElementById('nvmap'), r = document.querySelector('.nv-man').getBoundingClientRect();
          return {fit: p.left >= 0 && p.right <= innerWidth && p.top >= 0 && p.bottom <= innerHeight, page: document.documentElement.scrollHeight <= innerHeight, side: getComputedStyle(n).overflowX === 'hidden' && p.left >= n.getBoundingClientRect().left && p.right <= n.getBoundingClientRect().right, man: Math.abs(r.width / p.width - .0512) < .003}; }""")
        c.ok(all(m.values()), f"whole ship fits {w}x{h}: {m}")

# the device asks for less motion: everything still moves (the owner's choice)
with context(reduced_motion="reduce") as ctx:
    page = open_nave(ctx, [])
    c.ok(page.evaluate("getComputedStyle(document.querySelector('.nv-roof')).opacity") == "1", "reduced motion: the roof starts on")
    c.ok(page.evaluate("(() => { const z = e => +getComputedStyle(e).zIndex || 0, r = z(document.querySelector('.nv-roof')); return [...document.querySelectorAll('.nv-man, .nv-door, .nv-area, .nv-area b')].every(e => z(e) < r); })()"), "the roof covers the crew and doors while it is on")
    c.ok(page.evaluate("(() => { const z = e => +getComputedStyle(e).zIndex || 0, low = Math.min(...[...document.querySelectorAll('.nv-man')].map(z)); return [...document.querySelectorAll('.nv-area')].every(e => z(e) === 1 && z(e) < low); })()"), "a room and its things sit under the people (and the roof)")
    c.ok(wait_until(page, "getComputedStyle(document.querySelector('.nv-roof')).opacity === '0'"), "reduced motion: the roof fades off")
    page.click('.nv-face[data-a="crew:leo"]')
    room_tap(page, "bedroom")
    c.ok(page.evaluate("EstelarWalk.where().walking"), "reduced motion: they still walk")
    c.ok(wait_until(page, "!EstelarWalk.where().walking && EstelarWalk.where().room === 'bedroom'"), "reduced motion: they arrive")

# two fingers on the phone: pinch the ship smaller (down to the map's width) and back bigger
def pinch(page, cx, cy, d0, d1):
    t = page.context.new_cdp_session(page)
    pts = lambda d: [{"x": cx - d / 2, "y": cy, "id": 0}, {"x": cx + d / 2, "y": cy, "id": 1}]
    t.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pts(d0)})
    for i in range(1, 11):
        t.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": pts(d0 + (d1 - d0) * i / 10)})
    t.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    page.wait_for_timeout(150)


with context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) as ctx:
    page = open_nave(ctx, [])
    pw = "document.querySelector('.nv-pan').offsetWidth"
    w0 = page.evaluate(pw)
    r = page.evaluate("(() => { const b = document.getElementById('nvmap').getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2, b.width]; })()")
    pinch(page, r[0], r[1], 220, 60)
    w1 = page.evaluate(pw)
    c.ok(w1 < w0 * .7 and w1 >= r[2] * .9, f"pinch in: the ship gets smaller, the whole width fits ({w0} -> {w1}, map {r[2]})")
    pinch(page, r[0], r[1], 60, 200)
    c.ok(page.evaluate(pw) > w1 * 1.5, "pinch out: the ship gets bigger again")
    page.click('.nv-face[data-a="crew:leo"]')
    c.ok(page.evaluate(pw) > w1 * 1.5, "the zoom stays after choosing someone")

# Navegação: the sector map (nave-sector.html, test only)
with context() as ctx:
    errs = []
    page = open_nave(ctx, errs)
    page.click('[data-a="navigation"]')
    page.wait_for_selector("#jump")
    c.ok("nave-sector.html?dev" in page.url, "Navegação opens the sector map, still in test mode")
    c.ok(page.locator(".beacon").count() == 18 and page.is_disabled("#jump"), "18 signals, Saltar waits for a choice")
    c.ok(page.evaluate("document.querySelectorAll('.beacon')[0].classList.contains('visited')"), "the starting signal is already visited (green)")
    near = page.evaluate("""() => { const b = [...document.querySelectorAll('.beacon')];
        const xy = g => g.getAttribute('transform').match(/[0-9.]+/g).map(Number);
        const [hx, hy] = xy(b[0]); return b.findIndex((g, i) => i && Math.hypot(xy(g)[0] - hx, xy(g)[1] - hy) <= 180); }""")
    page.locator(".beacon").nth(near).click()
    c.ok(page.is_enabled("#jump"), "a signal in range can be chosen")
    page.click("#jump")
    c.ok("Salto concluído" in page.inner_text("#status"), "Saltar jumps there")
    c.ok(page.evaluate(f"document.querySelectorAll('.beacon')[{near}].classList.contains('visited')"), "a visited signal turns green")
    page.reload(); page.wait_for_selector("#jump")
    c.ok(page.evaluate(f"document.querySelectorAll('.beacon')[{near}].classList.contains('visited')"), "visited signals are remembered until the app closes (sessionStorage)")
    c.ok(page.get_attribute("#ship", "href") == "nave.html?dev", "Voltar à nave keeps test mode")
    c.ok(not errs, f"sector map: no errors {errs}")

sys.exit(c.done())
