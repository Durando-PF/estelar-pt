"""Fresh files after a push (js/fresh.js, 2026-11-30).
1. From disk: does nothing.
2. Served over http (fake host, files from this folder): the game starts; the check covers index.html and the game's
   own scripts / styles, not the web fonts; nothing changed → no reload.
3. A file whose cached copy differs from the server's → one reload; not again within a minute; never during a run."""
import mimetypes
import sys

from playwright.sync_api import sync_playwright

from helpers import ROOT, Checker, game_page

HOST = "http://estelar.test/"
# fetch stub: `changed` URL ends answer one ETag from the cache and another from the server
STUB = """(changed) => { window.__fetches = 0; window.__reloads = 0;
  EstelarFresh.reload = () => { window.__reloads++; };
  window.fetch = async (u, init) => { window.__fetches++;
    const diff = changed.some(c => String(u).endsWith(c)) && init && init.cache === 'force-cache';
    return new Response('x', {status: 200, headers: {etag: diff ? '"old"' : '"new"'}}); }; }"""


def serve(route):
    path = route.request.url[len(HOST):].split("?")[0].split("#")[0] or "index.html"
    f = ROOT / path
    if not f.is_file():
        return route.fulfill(status=404, body="")
    route.fulfill(status=200, body=f.read_bytes(), headers={
        "content-type": mimetypes.guess_type(f.name)[0] or "application/octet-stream", "etag": '"same"'})


def main():
    c = Checker("fresh")

    # 1. from disk
    with game_page() as (page, errors):
        c.ok(page.evaluate("EstelarFresh.check()") == "disk", "opened from disk, the check should do nothing")
        c.ok(not errors, f"JS errors: {errors}")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1280, "height": 720}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("http*://estelar.test/**", serve)
        page.route("http*://fonts.*/**", lambda r: r.abort())
        navs = []
        page.on("framenavigated", lambda f: navs.append(f.url) if f == page.main_frame else None)

        # 2. served over http, nothing changed
        page.goto(HOST + "index.html")
        page.wait_for_function("window.__estelar !== undefined")
        urls = page.evaluate("EstelarFresh.urls()")
        for need in ("index.html", "css/game.css", "js/game/screens.js", "js/fresh.js", "voice/index.js", "content/trail.js"):
            c.ok(any(u.endswith(need) for u in urls), f"the check should cover {need}: {urls}")
        c.ok(not any("fonts" in u for u in urls), f"the check should skip other sites (fonts): {urls}")
        page.wait_for_timeout(1500)  # the real check runs ~0.3 s after load
        c.ok(len(navs) == 1, f"nothing changed, so no reload: {navs}")
        c.ok(page.evaluate("EstelarFresh.check()") == "same", "real conditional requests, same ETag → 'same'")

        # 3. a changed file → one reload, not twice in a minute, never during a run
        page.evaluate("sessionStorage.clear()")
        page.evaluate(STUB, ["js/game/screens.js"])
        c.ok(page.evaluate("EstelarFresh.check()") == "reload" and page.evaluate("window.__reloads") == 1,
             "a file changed on the server should reload once")
        c.ok(page.evaluate("EstelarFresh.check()") == "recent" and page.evaluate("window.__reloads") == 1,
             "no second reload within a minute")
        page.evaluate("sessionStorage.clear(); window.__estelar.startRun('level', 1)")
        c.ok(page.evaluate("window.__estelar.G.state") == "play", "a run should have started")
        c.ok(page.evaluate("EstelarFresh.check()") == "later" and page.evaluate("window.__reloads") == 1,
             "never reload during a run")
        page.evaluate("window.__estelar.quitRun(); sessionStorage.clear()")
        page.evaluate(STUB, [])
        c.ok(page.evaluate("EstelarFresh.check()") == "same" and page.evaluate("window.__reloads") == 0,
             "no change → no reload")
        c.ok(not errors, f"JS errors: {errors}")
        browser.close()
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
