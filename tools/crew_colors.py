"""Make the extra Nave crew members from art/ship/crew.webp (the owner's character): same drawing, other suit and hair
colours. python tools/crew_colors.py  ->  art/ship/crew-<id>.webp. Suit = the purple parts (hue 235-305); hair = dark,
warm pixels in the top third of each picture (skin is lighter, so it stays)."""
import colorsys
from PIL import Image

SRC = "art/ship/crew.webp"
# id: (suit hue 0-1, suit saturation x, suit brightness x, hair rgb or None). Light hair speckles (the outlines stay dark): dark only.
CREW = {
    "bia": (0.50, 1.0, 1.0, (35, 30, 40)),   # teal suit, black hair
    "kai": (0.99, 1.25, 1.2, None),          # red suit
    "nina": (0.36, 0.9, 1.05, (35, 30, 40)), # green suit, black hair
}


def make(hue, sat, val, hair):
    im = Image.open(SRC).convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            H, S, V = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.65 <= H <= 0.85 and S > 0.12:  # the suit
                r2, g2, b2 = colorsys.hsv_to_rgb(hue, min(1, S * sat), min(1, V * val))
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
            elif hair and y < h * 0.36 and (H < 0.12 or H > 0.95) and V < 0.5 and S > 0.25:  # the hair
                k = V / 0.42
                px[x, y] = tuple(min(255, round(c * k)) for c in hair) + (a,)
    return im


if __name__ == "__main__":
    for cid, (hue, sat, val, hair) in CREW.items():
        make(hue, sat, val, hair).save(f"art/ship/crew-{cid}.webp", lossless=False, quality=88, method=6)
        print("art/ship/crew-%s.webp" % cid)
