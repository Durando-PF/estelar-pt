"""Make the play-screen pictures (art/play/*.webp) from the painted source art. Dev tool, optional (needs Pillow).

  python tools/make_play_art.py                 source folder: ../assets (next to this repo)
  python tools/make_play_art.py --src D:/art    another source folder

Each source picture is cropped to its visible part (transparent edges removed), shrunk so its longer side is SIZE px
and saved as WebP. The game draws them in js/game/render.js (PLAYART), with the vector drawing as the fallback.
Run it again after changing a source picture; the output is committed, the game never needs this script."""
import argparse
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZE = 256
# output name -> source path inside the assets folder
ART = {
    "enemy_ship": "hires/enemy_ship.webp",
    "rocket": "hires/rocket_a.webp",
    "space_station": "hires/space_station.webp",
    "landing_base": "hires/landing_base.webp",
    "crate": "hires/crate.webp",
    "crate_tech": "kit/props/crate_tech.png",
    "crate_large": "kit/props/crate_large.png",
    "satellite": "hires/satellite_cargo.webp",
    "probe": "hires/robot.webp",
    "ring": "hires/ring_station.webp",
    "portal": "hires/portal.webp",
    "tunnel": "hires/tunnel.webp",
    "nebula": "hires/nebula.webp",
    "anomaly": "hires/anomaly.webp",
    "comet": "hires/comet.webp",
    "orb": "hires/orb_green.webp",
    "crystal": "kit/props/crystal_blue.png",
    "fuel": "hires/fuel_cell.webp",
    # word tiles and the question bar: painted frames, stretched by their corners (9-slice)
    "frame_cyan": "kit/ui/card_panel_cyan.png",
    "frame_gold": "kit/ui/card_panel_gold.png",
    "frame_pink": "kit/ui/panel_pink.png",
    "frame_grey": "kit/ui/panel_grey.png",
    # background, baked once under the stars
    "bg_nebula": "gameplay/background/bg_nebula.png",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT.parent / "assets"))
    a = ap.parse_args()
    src, out = pathlib.Path(a.src), ROOT / "art" / "play"
    out.mkdir(parents=True, exist_ok=True)
    missing = [p for p in ART.values() if not (src / p).is_file()]
    if missing:
        print("missing source pictures:", missing)
        return 1
    for name, p in ART.items():
        im = Image.open(src / p).convert("RGBA")
        box = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()  # ignore faint haze at the edges
        im = im.crop(box)
        im.thumbnail((SIZE, SIZE), Image.LANCZOS)
        f = out / f"{name}.webp"
        im.save(f, "WEBP", quality=84, method=6)
        print(f"{f.relative_to(ROOT)}  {im.width}x{im.height}  {f.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
