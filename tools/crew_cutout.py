"""Cut the crew members out of the owner's crew picture (4 x 2 people, front view, see-through background) into
art/ship/crew-<id>.webp: one standing picture each, 132 x 168 like one frame of art/ship/crew.webp (the commander's
walking sheet), feet on the bottom edge, about the same height.
python tools/crew_cutout.py ../ship-plan/crew-team-source.webp
A walking sheet (12 poses in one row, in the order of crew.webp, white or see-through background; prompt in
../ship-plan/crew-walk-prompt.md) becomes a body for the paper-doll crew, ../ship-plan/body-<suit>.webp, 12 frames of
132 x 168, all at one scale; then run tools/crew_doll.py (add the suit to its BODIES):
python tools/crew_cutout.py --sheet teal ../ship-plan/crew-davi-sheet-source.webp"""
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


def unwhite(im):
    """White background → see-through: only the white joined to the picture's edge (a white patch on the suit stays)."""
    a = np.array(im.convert("RGBA")).astype(np.int16)
    if (a[..., 3] < 250).mean() > .2:
        return Image.fromarray(a.astype(np.uint8))  # already see-through
    light = a[..., :3].min(axis=2) > 228
    lab, _ = ndimage.label(light)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    rim = ndimage.binary_dilation(bg, iterations=2) & ~bg  # soft edge: the lighter, the more see-through
    alpha = np.where(bg, 0, 255)
    alpha = np.where(rim, np.clip((255 - a[..., :3].min(axis=2)) * 255 // 60, 0, 255), alpha)
    a[..., 3] = alpha
    return Image.fromarray(a.astype(np.uint8))


def sheet(cid, src):
    a = unwhite(Image.open(src))
    m = np.array(a)[..., 3] > 100
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    keep = 1 + np.argsort(sizes)[::-1][:12]
    boxes = sorted((ndimage.find_objects(lab)[k - 1] for k in keep), key=lambda b: b[1].start)
    assert len(boxes) == 12, f"found {len(boxes)} people, not 12"
    tall = max(b[0].stop - b[0].start for b in boxes)
    k = TALL / tall
    out = Image.new("RGBA", (W * 12, H))
    for i, (ys, xs) in enumerate(boxes):
        p = cut(a.crop((xs.start - 2, ys.start - 2, xs.stop + 2, ys.stop + 2)))
        p = p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS)
        assert p.width <= W, f"pose {i + 1} is too wide ({p.width})"
        out.alpha_composite(p, (i * W + (W - p.width) // 2, H - p.height))
    out.save(f"../ship-plan/body-{cid}.webp", quality=90, method=6)
    print(f"../ship-plan/body-{cid}.webp", out.size, "scale", round(k, 3))


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] == "--sheet":
        sheet(sys.argv[2], sys.argv[3])
        sys.exit()
    main(sys.argv[1] if len(sys.argv) > 1 else "../ship-plan/crew-team-source.webp")
