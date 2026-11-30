"""Shared test helpers: open the game offline in headless Chromium."""
import contextlib
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()


@contextlib.contextmanager
def game_page(storage=None):
    """Yield (page, errors). storage: dict of localStorage items set before the game loads."""
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        page = ctx.new_page()
        page.route("http*://**", lambda r: r.abort())  # offline: no web fonts
        page.on("pageerror", lambda e: errors.append(f"page error: {e}"))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}")
                if m.type == "error" and "ERR_FAILED" not in m.text else None)
        if storage is not None:
            page.goto(PAGE)
            page.evaluate("(items) => { localStorage.clear(); localStorage.setItem('estelar_dir', 'pt'); for (const k in items) localStorage.setItem(k, items[k]); }", storage)
            page.reload()
        else:
            page.goto(PAGE)
            page.evaluate("localStorage.clear(); localStorage.setItem('estelar_dir', 'pt')")
            page.reload()
        page.wait_for_function("window.__estelar !== undefined")
        try:
            yield page, errors
        finally:
            browser.close()


class Checker:
    def __init__(self, name):
        self.name, self.fails = name, []

    def ok(self, cond, msg):
        if not cond:
            self.fails.append(msg)

    def done(self):
        for f in self.fails:
            print("FAIL", f)
        print(f"{self.name}: {'PASS' if not self.fails else 'FAIL'}")
        return 0 if not self.fails else 1
