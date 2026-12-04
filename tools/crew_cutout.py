"""Cut the crew members out of the owner's crew picture (4 x 2 people, front view, see-through background) into
art/ship/crew-<id>.webp: one standing picture each, 132 x 168 like one frame of art/ship/crew.webp (the commander's
walking sheet), feet on the bottom edge, about the same height.
python tools/crew_cutout.py ../ship-plan/crew-team-source.webp"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

IDS = ["davi", "lia", "ken", "ayo", "rafa", "mei", "omar", "zuri"]  # left to right, top row first
W, H, TALL = 132, 168, 156  # frame, person height (the commander's is about 156)


def cut(cell):
    """The picture already has a see-through background; keep only the person (the biggest piece), drop loose specks."""
    a = np.array(cell.convert("RGBA"))
    lab, n = ndimage.label(a[..., 3] > 100)
    if n:
        big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
        keep = ndimage.binary_dilation(lab == big, iterations=1)
        a[..., 3] = np.where(keep, a[..., 3], 0)
        a[..., 3] = np.where(a[..., 3] > 240, 255, a[..., 3])
    out = Image.fromarray(a)
    return out.crop(out.getbbox())


def main(src):
    im = Image.open(src)
    cw, ch = im.width // 4, im.height // 2
    for n, cid in enumerate(IDS):
        p = cut(im.crop((n % 4 * cw, n // 4 * ch, n % 4 * cw + cw, n // 4 * ch + ch)))
        p = p.resize((round(p.width * TALL / p.height), TALL), Image.LANCZOS)
        f = Image.new("RGBA", (W, H))
        f.alpha_composite(p, ((W - p.width) // 2, H - p.height))
        f.save(f"art/ship/crew-{cid}.webp", quality=90, method=6)
        print(f"art/ship/crew-{cid}.webp", p.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../ship-plan/crew-team-source.webp")
