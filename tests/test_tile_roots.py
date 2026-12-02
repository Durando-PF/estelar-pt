"""Look-alike word tiles (2026-12-01): the letters all of a question's word tiles share are drawn dull and the letters
that differ bright in the tile's own colour (render.js markRoots / tileText). Checks the split (any case), the words
that stay plain (only the shared part; nothing shared), and that a real Atirador question gets it and draws without
errors (Leves too)."""
import sys

from helpers import Checker, game_page, wait_until

SPLIT = """(labels) => { const objs = labels.map(l => ({kind: 'pod', label: l})); markRoots(objs); return objs.map(o => o.seg); }"""
START = """async () => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  E.save.settings.mix = 0; E.playRecommended('shooter');
  for (let i = 0; i < 2000 && E.G.phase !== 'active'; i++) await s(20); return E.G.phase; }"""


def main():
    c = Checker("tile_roots")
    with game_page() as (page, errors):
        got = page.evaluate(SPLIT, ["nessa", "essa", "esse"])
        c.ok(got == [["n", "ess", "a"], ["", "ess", "a"], ["", "ess", "e"]], f"nessa / essa / esse split: {got}")
        got = page.evaluate(SPLIT, ["Dessa", "Nessa", "Essa"])
        c.ok(got == [["D", "essa", ""], ["N", "essa", ""], None], f"capitalised, and a word that is only the shared part stays plain: {got}")
        got = page.evaluate(SPLIT, ["do", "da", "no"])
        c.ok(got == [None, None, None], f"nothing shared: all plain: {got}")
        got = page.evaluate(SPLIT, ["naquela", "aquele", "naquele"])
        c.ok(got == [["n", "aquel", "a"], ["", "aquel", "e"], ["n", "aquel", "e"]], f"naquela / aquele / naquele: {got}")
        c.ok(page.evaluate(SPLIT, ["essa"]) == [None], "a single tile should stay plain")
        # a real question: the tiles carry the split (or none), and they draw (normal and Leves)
        c.ok(page.evaluate(START) == "active", "run did not start")
        segs = page.evaluate("window.__estelar.G.objs.filter(o => o.kind === 'pod').map(o => [o.label, o.seg])")
        c.ok(segs and all(s is None or "".join(s) == l for l, s in segs), f"a tile's parts don't spell its word: {segs}")
        page.evaluate("window.__estelar.save.settings.quality = 'low'")
        wait_until(page, "false", timeout=300)  # a few frames in Leves
        c.ok(not errors, f"page errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
