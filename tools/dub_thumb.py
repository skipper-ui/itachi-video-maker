"""Manga-dub YouTube thumbnails in the layout the biggest rom-com dub channels use (1280x720).

Researched December 2026 on the most-viewed manga dubs (Kanon's RomCom Mangas, 642K subscribers, 1-3M views per
video; Manga Sarubedo, RomCom Manga Lab, Manga Bear): nearly every top thumbnail is the same mini-story:

- Three panels on a WHITE page with thin white gutters: two stacked on the left (the setup), one tall on the right
  (the twist or payoff). No dark frame, no headline, no caption boxes, no host portrait.
- Every panel is a CLOSE-UP of one or two characters whose faces fill it, with a strong emotion (blushing, sweating,
  tears, shock, a smug grin). No wide shots with crowds.
- Four to seven short spoken lines in white oval bubbles with a thin black outline, red or pink words for women and
  blue words for men. Read left-top, left-bottom, right, they tell the whole hook in three seconds ("YOU HIDING YOUR
  UGLY FACE?" / "HE'S SO HOT!" / "I'M GONNA KISS YOU").
- Bright saturated colours and glossy anime shading.

    from dub_thumb import page
    page({"tl": "a.png", "bl": "b.png", "r": "c.png"},
         bubbles=[("tl", "DO YOU STILL THINK ABOUT US?", "f", (0.25, 0.2)), ...],   # panel, words, m/f/n, centre
         out="thumbnail.png", focus={"r": (0.5, 0.3)})
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "ComicNeue-Bold.ttf"
W, H = 1280, 720
G = 8  # white gutter
INK = {"m": (18, 56, 224), "f": (226, 20, 120), "r": (214, 22, 34), "n": (20, 20, 20)}
# two stacked panels on the left (the setup) and a tall one on the right (the payoff)
LW = 632
PANELS = {"tl": (0, 0, LW, (H - G) // 2), "bl": (0, (H - G) // 2 + G, LW, H - (H - G) // 2 - G),
          "r": (LW + G, 0, W - LW - G, H)}


def wrap(text, width):
    rows, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            rows.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return rows + ([cur] if cur else [])


def bubble(img, text, who, cx, cy, size=38, width=12):
    """A white oval with a thin black outline and bold capitals in the speaker's colour, centred on (cx, cy)."""
    f = ImageFont.truetype(str(FONT), size)
    rows = wrap(text.upper(), width)
    lh = round(size * 1.05)
    tw = max(f.getlength(r) for r in rows)
    th = lh * len(rows)
    a, b = tw / 2 * 1.22 + size * 0.6, th / 2 * 1.3 + size * 0.55
    cx = min(max(cx, a + 10), W - a - 10)
    cy = min(max(cy, b + 10), H - b - 10)
    d = ImageDraw.Draw(img)
    d.ellipse((cx - a - 3, cy - b - 3, cx + a + 3, cy + b + 3), fill=(15, 15, 15))
    d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(255, 255, 255))
    ink = INK[who]
    for i, r in enumerate(rows):
        d.text((cx - f.getlength(r) / 2, cy - th / 2 + i * lh), r, font=f, fill=ink,
               stroke_width=max(1, size // 30), stroke_fill=ink)


def page(art, bubbles=(), out="thumbnail.png", focus=None):
    """art: {"tl"|"bl"|"r": image path}; focus: {panel: (fx, fy)} keeps that point of the picture in view.
    bubbles: (panel, words, "m"|"f"|"r"|"n", (fx, fy)[, size[, width]]), centre as a fraction of the panel."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    focus = focus or {}
    for k, (x, y, w, h) in PANELS.items():
        pic = ImageOps.fit(Image.open(art[k]).convert("RGB"), (w, h), Image.LANCZOS, centering=focus.get(k, (0.5, 0.4)))
        img.paste(pic, (x, y))
    for k, text, who, (fx, fy), *opt in bubbles:
        x, y, w, h = PANELS[k]
        bubble(img, text, who, x + fx * w, y + fy * h, *opt)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out
