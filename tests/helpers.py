"""Shared test helpers: open the game offline in headless Chromium.

One browser per test file (started on first use, closed at exit) and one desktop context shared by the file's cases:
each case gets a new page whose localStorage is reset before the game loads (init script, once per page), so cases
stay independent without paying for a new browser, a new context and a reload each time. The game keeps nothing
else (no cookies, IndexedDB or caches); sessionStorage is per page anyway."""
import atexit
import contextlib
import json
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()
DESKTOP = {"viewport": {"width": 1280, "height": 720}}
_pw = _browser = _desk = None

# Runs before the game's scripts on every load of the page; seeds only the first one (the old way: goto, clear, reload),
# so a test's own reload keeps what the game saved.
# window.__toasts: every toast's text since the page loaded (a toast leaves the page after 3.8 s, which a busy machine can
# take just to look). Check it instead of the .toast elements.
SEED = """(items) => { window.__toasts = [];
  // from the very start: a toast can show while the page is still loading
  new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.classList && n.classList.contains('toast')) window.__toasts.push(n.textContent); })))
    .observe(document, {childList: true, subtree: true});
  try { if (sessionStorage.getItem('__test_seeded')) return; sessionStorage.setItem('__test_seeded', '1'); } catch (e) { return; }
  localStorage.clear(); localStorage.setItem('estelar_dir', 'pt'); localStorage.setItem('estelar_welcome_pt_v1_dev', '1');
  for (const k in items) if (items[k] === null) localStorage.removeItem(k); else localStorage.setItem(k, items[k]); }"""


def _stop():
    global _pw, _browser
    try:
        if _browser:
            _browser.close()
        if _pw:
            _pw.stop()
    except Exception:
        pass
    _pw = _browser = None


def browser():
    """The file's shared headless Chromium."""
    global _pw, _browser
    if _browser is None:
        _pw = sync_playwright().start()
        _browser = _pw.chromium.launch()
        atexit.register(_stop)
    return _browser


def new_context(**opts):
    """A fresh context on the shared browser (phones: is_mobile, has_touch...). Close it when done."""
    return browser().new_context(**opts)


@contextlib.contextmanager
def context(**opts):
    """`with context(viewport=..., is_mobile=True) as ctx:` a fresh context on the shared browser, closed afterwards."""
    ctx = new_context(**opts)
    try:
        yield ctx
    finally:
        ctx.close()


def seed(page, storage=None):
    """Make this page start like game_page: localStorage cleared, estelar_dir = pt, the welcome seen, plus `storage` (None = remove), before the game loads."""
    page.add_init_script(f"({SEED})({json.dumps(storage or {})})")


@contextlib.contextmanager
def game_page(storage=None, **ctx_opts):
    """Yield (page, errors). storage: dict of localStorage items set before the game loads.
    ctx_opts: context options (viewport, is_mobile...) for a context of its own; none = the shared desktop context."""
    global _desk
    errors = []
    if ctx_opts:
        ctx = new_context(**ctx_opts)
    else:
        if _desk is None:
            _desk = new_context(**DESKTOP)
        ctx = _desk
    page = ctx.new_page()
    page.route("http*://**", lambda r: r.abort())  # offline: no web fonts
    page.on("pageerror", lambda e: errors.append(f"page error: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}")
            if m.type == "error" and "ERR_FAILED" not in m.text and not m.location.get("url", "").startswith("http") else None)  # web fonts: the net is not under test
    seed(page, storage)
    try:
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        yield page, errors
    finally:
        try:
            page.close()
        finally:
            if ctx is not _desk:
                ctx.close()


def wait_until(page, js, timeout=20000, arg=None):
    """Wait until the JavaScript condition `js` is true; True if it became true, False after `timeout` ms (no exception:
    the test's own check then reports it). Use it instead of a fixed sleep before a check: it ends as soon as the
    game gets there, and a busy machine only makes it wait longer instead of failing."""
    try:
        page.wait_for_function(js, arg=arg, timeout=timeout)
        return True
    except Exception:
        return False


GAME_WAIT = """async (secs) => { const E = window.__estelar, t = E.sess.time; E.simSpeed = 8;
  try { for (let i = 0; i < 3000 && E.sess.time < t + secs && E.G.state === 'play'; i++) await new Promise(r => setTimeout(r, 10)); }
  finally { E.simSpeed = 1; } return E.sess.time - t; }"""


def game_wait(page, secs):
    """Let `secs` seconds of game time pass during a run (sess.time), at 8x speed (window.__estelar.simSpeed): the old
    fixed sleeps of the same length, without the wait, and the same on a busy machine. Returns the game time passed."""
    return page.evaluate(GAME_WAIT, secs)


FAKE_PAD = """(() => { window.__pad = {b: new Array(17).fill(false)};
  navigator.getGamepads = () => [{connected: true, axes: [0, 0], buttons: window.__pad.b.map(p => ({pressed: p}))}]; })()"""
# The game reads the pad once per frame (pollPad) and acts on a button's change: hold it 2 frames, release it 2 frames,
# then give focus moves a moment. Frames instead of fixed 120 ms holds: a busy machine can't make a press go unseen.
PAD_TAP = """async (i) => { const frames = n => new Promise(r => { const f = () => --n > 0 ? requestAnimationFrame(f) : r(); requestAnimationFrame(f); });
  window.__pad.b[i] = true; await frames(2); window.__pad.b[i] = false; await frames(2); await new Promise(r => setTimeout(r, 60)); }"""


def pad_tap(page, i):
    """Press and release controller button i on the fake pad (FAKE_PAD must be installed)."""
    page.evaluate(PAD_TAP, i)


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
