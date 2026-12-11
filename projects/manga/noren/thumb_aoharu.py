"""NOREN thumbnail in the AoHaru before -> after layout (see projects/manga/AOHARU_FORMAT.md).

Left of a slanted line: the injustice. Right: the payoff. A big pink curved arrow, yellow role labels and four
or five short bubbles (blue men, pink women, red villains, black-with-red for silence). Uses the finished panels,
so no drawing is needed.

  python3 projects/manga/noren/thumb_aoharu.py
Output: output/manga/noren/thumb/thumbnail-1.png
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from dub_thumb import FONT, INK, wrap  # noqa: E402
import thumb_marks as marks  # noqa: E402

ART = ROOT / "output" / "manga" / "noren"
OUT = ART / "thumb"
W, H = 1280, 720
TOP, BOT = 650, 730  # x of the slanted divide at the top and at the bottom
PINK = (255, 32, 140)
YELLOW = (255, 230, 0)

# panel: crop box in the 4096x2304 panel (left, top, right, bottom)
LEFTS = {
    1: ("scene23.png", (900, 0, 3400, 2304)),   # Dad hands Ren the shop keys on his birthday
}
RIGHT = ("thumb/right_kaito_shiori.png", (850, 0, 2993, 2304))  # new art: Kaito (eyes fixed) beside Shiori

# The bubbles tell the story as a little conversation, like the owner's reference thumbnail.
# bubble: (text, who, cx, cy, size, wrap width, tail tip pointing at the speaker)
VERSIONS = {
    1: dict(bubbles=[("REN GETS THE SHOP. YOU DELIVER BENTOS.", "m", 305, 125, 38, 12, (150, 235)),
                     ("12 YEARS OF COOKING? THANKS, BRO!", "r", 420, 625, 40, 15, (585, 455))],
            tags=[("MY DAD", 128, 290, "l", None, "blue")],
            captions=[]),
}
RIGHT_BUBBLES = [("MY DAD OWNS THE COMPANY. BE OUR HEAD CHEF!", "f", 1000, 615, 40, 15, (1120, 470))]
RIGHT_TAGS = [("PRESIDENT'S DAUGHTER", 900, 336, "u", 1120, "magenta"),
              ("TO HEAD CHEF", 690, 426, "u", 800, "blue")]
RIGHT_CAPTIONS = [("TWO WEEKS LATER...", 925, 8, 34)]
ARROW = None  # owner: no arrow on NOREN


def font(size):
    return ImageFont.truetype(str(FONT), size)


def fit(name, box, w):
    im = Image.open(ART / name).convert("RGB").crop(box)
    return im.resize((w, H), Image.LANCZOS)


def pop(im):
    """Brighter, glossier colours like the AoHaru art."""
    from PIL import ImageEnhance
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    return ImageEnhance.Brightness(im).enhance(1.04)


def bubble(img, text, who, cx, cy, size, width):
    f = font(size)
    rows = wrap(text.upper(), width)
    lh = round(size * 1.08)
    tw = max(f.getlength(r) for r in rows)
    th = lh * len(rows)
    a, b = tw / 2 * 1.2 + size * 0.7, th / 2 * 1.3 + size * 0.6
    cx = min(max(cx, a + 8), W - a - 8)
    cy = min(max(cy, b + 8), H - b - 8)
    d = ImageDraw.Draw(img)
    fill, ink, edge = (255, 255, 255), INK.get(who, (214, 22, 34)), (15, 15, 15)
    if who == "x":  # ominous silence: black bubble, red dots, red rim
        fill, ink, edge = (10, 10, 10), (235, 20, 30), (235, 20, 30)
    d.ellipse((cx - a - 4, cy - b - 4, cx + a + 4, cy + b + 4), fill=edge)
    d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=fill)
    if who == "x":  # big red dots read better than full stops
        r = size * 0.16
        for k in range(5):
            x = cx + (k - 2) * size * 0.5
            d.ellipse((x - r, cy - r, x + r, cy + r), fill=ink)
        return
    for i, r in enumerate(rows):
        d.text((cx - f.getlength(r) / 2, cy - th / 2 + i * lh), r, font=f, fill=ink,
               stroke_width=max(1, size // 22), stroke_fill=ink)


def label(img, text, x, y, size=44):
    f = font(size)
    d = ImageDraw.Draw(img)
    tw = f.getlength(text)
    pad = 14
    box = (x, y, x + tw + 2 * pad, y + size + 2 * pad - 4)
    d.rectangle((box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4), fill=(10, 10, 10))
    d.rectangle(box, fill=YELLOW)
    d.text((x + pad, y + pad - 6), text, font=f, fill=(10, 10, 10), stroke_width=2, stroke_fill=(10, 10, 10))


def arrow(img, p0, p1, ctrl, width=34):
    """A thick curved arrow from p0 to p1 bending through ctrl, pink with a white rim."""
    pts = []
    for i in range(41):
        t = i / 40 * 0.86
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * ctrl[0] + t * t * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * ctrl[1] + t * t * p1[1]
        pts.append((x, y))
    tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
    ang = math.atan2(ty, tx)
    tip = p1
    base = pts[-1]
    nx, ny = -math.sin(ang), math.cos(ang)
    head = [tip, (base[0] + nx * width * 1.5, base[1] + ny * width * 1.5),
            (base[0] - nx * width * 1.5, base[1] - ny * width * 1.5)]
    d = ImageDraw.Draw(img)
    for col, grow in (((255, 255, 255), 12), (PINK, 0)):
        d.line(pts, fill=col, width=width + grow, joint="curve")
        for p in (pts[0],):
            r = (width + grow) / 2
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)
        if grow:
            cx, cy = sum(p[0] for p in head) / 3, sum(p[1] for p in head) / 3
            big = [(cx + (p[0] - cx) * 1.25, cy + (p[1] - cy) * 1.25) for p in head]
            d.polygon(big, fill=col)
        else:
            d.polygon(head, fill=col)


def make(v):
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    lname, lbox = LEFTS[v]
    left = pop(fit(lname, lbox, BOT + 40))
    right = pop(fit(*RIGHT, W - TOP + 40))
    canvas.paste(right, (TOP - 40, 0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(0, 0), (TOP, 0), (BOT, H), (0, H)], fill=255)
    lfull = Image.new("RGB", (W, H))
    lfull.paste(left, (0, 0))
    canvas.paste(lfull, (0, 0), mask)
    d = ImageDraw.Draw(canvas)
    d.line([(TOP, -10), (BOT, H + 10)], fill=(10, 10, 10), width=20)
    d.line([(TOP, -10), (BOT, H + 10)], fill=(255, 255, 255), width=12)
    for text, x, y, point, at, col in VERSIONS[v]["tags"] + RIGHT_TAGS:
        marks.tag(canvas, text, x, y, point, bg=marks.BLUE if col == "blue" else marks.MAGENTA, size=34, at=at)
    for text, x, y, size in VERSIONS[v]["captions"] + RIGHT_CAPTIONS:
        marks.caption(canvas, text, x, y, size)
    for text, who, cx, cy, size, width, tail in VERSIONS[v]["bubbles"] + RIGHT_BUBBLES:
        marks.bubble(canvas, text, who, cx, cy, size, width, tail=tail)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"thumbnail-{v}.png"
    canvas.save(path)
    return path


if __name__ == "__main__":
    for v in VERSIONS:
        print(make(v))
