"""Art pass tests: every picture the content files name exists in art/; the hub and map draw them; a missing
picture falls back to the vector drawing / text (nothing disappears); node pictures don't change the step buttons'
hit boxes; Gráficos: Leves turns off the glows; no JavaScript errors."""
import pathlib
import re
import sys

from helpers import ROOT, Checker, game_page

E = "window.__estelar"


def main():
    c = Checker("art")

    # 1. Every art/ path named in the content files and the hub / map code exists.
    files = ["content/hub.js", "content/trail.js", "js/hub.js", "index.html", "css/game.css", *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "js/game").glob("*.js"))]
    src = "".join((ROOT / f).read_text(encoding="utf-8") for f in files)
    paths = set(re.findall(r"art/[A-Za-z0-9_/]+\.webp", src))
    paths |= {f"art/map/asteroid_{i}.webp" for i in (1, 2, 3)}
    c.ok(len(paths) >= 25, f"expected the art pass pictures to be referenced, found {len(paths)}")
    missing = sorted(p for p in paths if not (ROOT / p).is_file())
    c.ok(not missing, f"missing pictures: {missing}")

    with game_page() as (page, errors):
        # 2. The hub draws its pictures (all loaded), the vector drawings stay hidden.
        page.evaluate(f"{E}.showScreen('hub')")
        page.wait_for_function("[...document.querySelectorAll('#s-hub img')].every(i => i.complete)")
        bad = page.evaluate("[...document.querySelectorAll('#s-hub img')].filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))")
        c.ok(not bad, f"hub pictures failed to load: {bad}")
        c.ok(page.locator("#s-hub .pl-pic").count() == page.evaluate("window.ESTELAR_CONTENT.hub.PLACES.filter(p => !p.side).length") == 3, "each hub place should show its picture")
        c.ok(not page.locator("#s-hub .noimg").count(), "no hub fallback should show when the pictures load")
        c.ok(page.evaluate("getComputedStyle(document.querySelector('[data-place=atirador] svg')).display") == "none",
             "the vector drawing should hide behind the picture")

        # 3. A missing hub picture falls back to the vector drawing; a missing logo falls back to the text.
        page.evaluate("""(() => { const P = window.ESTELAR_CONTENT.hub.PLACES; P[0] = {...P[0], img: 'art/hub/nao_existe.webp'};
          window.__estelar.showScreen('hub'); document.querySelector('.hub-logo img').src = 'art/hub/nao_existe.webp'; })()""")
        page.wait_for_selector("[data-place=atirador] .pl-art.noimg", timeout=20000)
        page.wait_for_selector(".hub-logo.noimg", timeout=20000)
        c.ok(page.is_visible("[data-place=atirador] svg"), "a missing hub picture should show the vector drawing")
        c.ok("ESTELAR" in page.inner_text(".hub-logo"), "a missing logo should show the title text")

        # 4. The trail draws node, planet and ship pictures, all loaded.
        page.evaluate(f"{E}.openMap('shooter')")
        page.wait_for_function("[...document.querySelectorAll('#path img, #upic img')].every(i => i.complete)")
        bad = page.evaluate("[...document.querySelectorAll('#path img, #upic img')].filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))")
        c.ok(not bad, f"map pictures failed to load: {bad}")
        n = page.evaluate("document.querySelectorAll('#path [data-step]').length")
        c.ok(page.locator("#path [data-step] .dot.pic").count() == n, "every step should show its node picture")
        c.ok(page.is_visible("#upic img") and not page.is_visible("#upic svg"), "the unit card should show its planet picture (H2)")
        # a missing planet picture shows the vector planet
        page.evaluate("document.querySelector('#upic img').src = 'art/map/nao_existe.webp'")
        page.wait_for_selector("#upic .u-art.noimg", timeout=20000)
        c.ok(page.is_visible("#upic svg"), "a missing planet picture should show the vector planet")
        page.evaluate(f"(() => {{ {E}.showScreen('hub'); {E}.openMap('shooter'); }})()")
        c.ok(page.is_visible("#ship img"), "the ship should be a picture")

        # 5. Node pictures leave the step buttons' hit boxes as they were (pictures ignore the pointer).
        boxes = page.evaluate("""[...document.querySelectorAll('#path [data-step]')].map(b => {
          const d = b.querySelector('.dot'), i = d.querySelector('img');
          return [b.offsetWidth, d.offsetWidth, d.offsetHeight, getComputedStyle(i).pointerEvents]; })""")
        c.ok(all(b[0] == 120 and b[1] in (64, 72) and b[2] in (64, 72) and b[3] == "none" for b in boxes),
             f"node pictures changed the hit boxes: {boxes[:3]}")

        # 6. A missing node picture shows the old circle with the step's icon.
        page.evaluate(f"""(() => {{ for (const st of {E}.STEPS) if (st.type === 'praticar') st.img = 'art/map/nao_existe.webp';
          {E}.showScreen('hub'); {E}.openMap('shooter'); }})()""")
        page.wait_for_selector("#path .dot.pic.noimg", timeout=20000)
        ico = page.evaluate("getComputedStyle(document.querySelector('#path .dot.pic.noimg i')).display")
        c.ok(ico != "none", "a missing node picture should show the step's icon")

        # 7. Gráficos: Leves: no glow filters on node pictures, no ship animation.
        page.evaluate(f"(() => {{ {E}.ST.quality = 'low'; {E}.showScreen('hub'); {E}.openMap('shooter'); }})()")
        f = page.evaluate("[...document.querySelectorAll('#path .dot.pic img')].map(i => getComputedStyle(i).filter)")
        c.ok(all(x == "none" for x in f), "Leves should turn off the node glows")
        c.ok(page.evaluate("getComputedStyle(document.querySelector('#ship img')).animationName") == "none", "Leves should stop the ship bob")

        # the deliberately missing pictures above log "file not found"; real pictures are checked in 2 and 4
        c.ok(not [e for e in errors if "ERR_FILE_NOT_FOUND" not in e], f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
