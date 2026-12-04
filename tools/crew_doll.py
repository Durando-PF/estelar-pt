"""Paper-doll crew for Nave: a walking body (12 poses, ../ship-plan/body-<suit>.webp) with any head on it.
Writes art/ship/crew/<suit>-<head>.webp: 12 frames of 132 x 168 in the order of art/ship/crew.webp, so the game draws
it like any walking sheet. Run after adding a head or a body:  python tools/crew_doll.py
Bodies: the 12-pose sheets below (their own head is taken off). Heads: 4 views (front, back, left, right) cut from a
walking sheet, or only the front (from the owner's team picture), then the front is used for every direction until a
turnaround picture arrives (../ship-plan/crew-walk-prompt.md)."""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

W, H, N, TALL, NECK, CHIN, TUCK = 132, 168, 12, 156, .36, .35, 1  # frame, poses, figure height; a body loses its top 36 %,
# a head is the top 35 % of its figure (no collar) and sits TUCK px lower, its neck behind the collar
VIEW = [0, 1, 2, 3, 0, 0, 1, 1, 2, 2, 3, 3]  # frame → head view (front, back, left, right)
SRC = "../ship-plan/"  # the owner's pictures (not shipped with the game)
BODIES = {"purple": SRC + "body-purple.webp", "teal": SRC + "body-teal.webp"}  # 12-pose sheets (tools/crew_cutout.py --sheet)
SHEET_HEADS = {"patrick": BODIES["purple"], "beto": BODIES["teal"]}  # 4 views from a sheet
# turnarounds from the owner (prompt in ../ship-plan/crew-walk-prompt.md): a picture, the people in it top to bottom;
# each row is front, back, left, right on white. They replace the front-only head of the same id.
CLEAR = 4  # px of the old neck under the cut line also taken off (the new head's neck fills it)
MORE = 8  # px of extra neck under a turnaround head (the collar covers it)
TURNS = [(SRC + "heads-lia-ken-ayo.webp", ["lia", "ken", "ayo"]), (SRC + "heads-ayo-rafa-mei.webp", ["ayo", "rafa", "mei"]),
         (SRC + "heads-omar-zuri.webp", ["omar", "zuri"]), (SRC + "heads-davi.webp", ["davi"])]  # a later picture wins
TEAM = (SRC + "crew-team-source.webp", ["davi", "lia", "ken", "ayo", "rafa", "mei", "omar", "zuri"])
OUT = "art/ship/crew"


def frames(path):
    im = Image.open(path).convert("RGBA")
    return [np.array(im.crop((i * W, 0, i * W + W, H))) for i in range(N)]


def rows(a):
    ys = np.nonzero((a[..., 3] > 100).any(axis=1))[0]
    return ys.min(), ys.max()


def head_of(a, hh):
    """The top hh rows of the figure in frame a (RGBA array) → (picture, centre x)."""
    top, _ = rows(a)
    h = a[top:top + hh].copy()
    xs = np.nonzero((h[..., 3] > 100).any(axis=0))[0]
    return Image.fromarray(h), (xs.min() + xs.max()) / 2


def team_heads():
    src, ids = TEAM
    im = np.array(Image.open(src).convert("RGBA"))
    cw, ch = im.shape[1] // 4, im.shape[0] // 2
    out = {}
    for n, hid in enumerate(ids):
        a = im[n // 4 * ch:(n // 4 + 1) * ch, n % 4 * cw:(n % 4 + 1) * cw].copy()
        lab, k = ndimage.label(a[..., 3] > 100)
        big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))))
        a[..., 3] = np.where(ndimage.binary_dilation(lab == big, iterations=1), a[..., 3], 0)
        p = Image.fromarray(a).crop(Image.fromarray(a).getbbox())
        p = p.resize((round(p.width * TALL / p.height), TALL), Image.LANCZOS)
        f = Image.new("RGBA", (W, H))
        f.alpha_composite(p, ((W - p.width) // 2, H - p.height))
        out[hid] = [cut_head(np.array(f))] * 4  # front only until a turnaround comes
    return out


def cut_head(frame):
    """A head as (picture, its middle x) from a standing figure in a frame: the top CHIN of the figure."""
    vt, vb = rows(frame)
    return (*head_of(frame, round((vb - vt) * CHIN)), 0)


def turn_heads(front):
    """Heads with 4 views from turnaround pictures, sized like that person's front head from the team picture."""
    import crew_cutout  # the same white-background removal
    out = {}
    for src, ids in TURNS:
        im = crew_cutout.unwhite(Image.open(src))
        cw, ch = im.width // 4, im.height // len(ids)
        for r, hid in enumerate(ids):
            ref = front[hid][0][0]
            rw = ref.getbbox()[2] - ref.getbbox()[0]
            cells = []
            for k in range(4):
                a = np.array(im.crop((k * cw, r * ch, k * cw + cw, r * ch + ch)))
                lab, n = ndimage.label(a[..., 3] > 100)
                big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
                a[..., 3] = np.where(ndimage.binary_dilation(lab == big, iterations=1), a[..., 3], 0)
                cells.append(Image.fromarray(a))
            box = cells[0].getbbox()
            k = rw / (box[2] - box[0])  # the front as wide as the team picture's front
            top = round(box[1] * k)
            views = []
            for c in cells:
                c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
                h = c.crop((0, top, c.width, top + ref.height + MORE))  # the same rows in every view; MORE neck goes behind the collar
                b = h.getbbox()
                views.append((h, (b[0] + b[2]) / 2, MORE))
            out[hid] = views
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    heads = {h: [cut_head(v) for v in frames(p)[:4]] for h, p in SHEET_HEADS.items()}
    heads.update(team_heads())
    heads.update(turn_heads(heads))
    for suit, path in BODIES.items():
        body = frames(path)
        t0, b0 = rows(body[0])
        hh = round((b0 - t0) * NECK)  # this body's head height
        for hid, views in heads.items():
            sheet = Image.new("RGBA", (W * N, H))
            for i, a in enumerate(body):
                top, _ = rows(a)
                _, cx = head_of(a, hh)
                b = a.copy()
                b[:top + hh + CLEAR, :, 3] = 0  # take the body's own head off (and CLEAR rows of its neck)
                hp, hx, more = views[VIEW[i]]
                f = Image.new("RGBA", (W, H))
                f.alpha_composite(hp, (int(round(cx - hx)), top + hh + TUCK + more - hp.height))
                f.alpha_composite(Image.fromarray(b))  # the collar goes over the neck
                sheet.paste(f, (i * W, 0))
            sheet.save(f"{OUT}/{suit}-{hid}.webp", quality=82, method=6)
        print(suit, len(heads), "heads")


if __name__ == "__main__":
    main()
