"""Comic marks for AoHaru-style thumbnails: speech bubbles with tails, coloured name tags with a pointer,
and yellow caption boxes ("TWO WEEKS LATER..."), as in the owner's reference thumbnails.

    from thumb_marks import bubble, tag, caption
    bubble(img, "TEXT", "m", cx, cy, size, width, tail=(x, y))   # tail tip points at the speaker
    tag(img, "MY DAD", x, y, point="l", bg=BLUE)               # arrow end faces the character
    caption(img, "TWO WEEKS LATER...", x, y)
"""
import math

from PIL import ImageDraw, ImageFont

from dub_thumb import FONT, INK, wrap

YELLOW = (255, 230, 0)
BLUE = (20, 90, 230)
MAGENTA = (235, 20, 140)
RED = (214, 22, 34)
BLACK = (12, 12, 12)
WHITE = (255, 255, 255)


def font(size):
    return ImageFont.truetype(str(FONT), size)


def _tail(cx, cy, a, b, tip, half):
    """Triangle from the ellipse edge toward tip; base width 2*half, base pushed inside the ellipse."""
    ang = math.atan2((tip[1] - cy) / b, (tip[0] - cx) / a)
    ex, ey = cx + a * 0.8 * math.cos(ang), cy + b * 0.8 * math.sin(ang)
    dx, dy = tip[0] - ex, tip[1] - ey
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    return [(ex + nx * half, ey + ny * half), (ex - nx * half, ey - ny * half), tip]


def bubble(img, text, who, cx, cy, size=38, width=12, tail=None):
    W, H = img.size
    f = font(size)
    rows = wrap(text.upper(), width)
    lh = round(size * 1.08)
    tw = max(f.getlength(r) for r in rows)
    th = lh * len(rows)
    a, b = tw / 2 * 1.2 + size * 0.7, th / 2 * 1.3 + size * 0.6
    cx = min(max(cx, a + 8), W - a - 8)
    cy = min(max(cy, b + 8), H - b - 8)
    d = ImageDraw.Draw(img)
    ink = INK.get(who, RED)
    if tail:
        d.polygon(_tail(cx, cy, a + 4, b + 4, tail, size * 0.55 + 5), fill=BLACK)
    d.ellipse((cx - a - 4, cy - b - 4, cx + a + 4, cy + b + 4), fill=BLACK)
    d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=WHITE)
    if tail:
        tx, ty = tail
        # the white inside of the tail stops a few pixels short of the black tip
        ang = math.atan2(ty - cy, tx - cx)
        inner = (tx - 9 * math.cos(ang), ty - 9 * math.sin(ang))
        d.polygon(_tail(cx, cy, a, b, inner, size * 0.55 - 1), fill=WHITE)
    for i, r in enumerate(rows):
        d.text((cx - f.getlength(r) / 2, cy - th / 2 + i * lh), r, font=f, fill=ink,
               stroke_width=max(1, size // 22), stroke_fill=ink)


def _box(img, text, x, y, size, bg, fg, border=BLACK):
    f = font(size)
    d = ImageDraw.Draw(img)
    pad = round(size * 0.32)
    w, h = f.getlength(text) + 2 * pad, size + 2 * pad - 4
    W, _ = img.size
    x = min(max(x, 6), W - w - 6)
    d.rectangle((x - 5, y - 5, x + w + 5, y + h + 5), fill=border)
    d.rectangle((x, y, x + w, y + h), fill=bg)
    d.text((x + pad, y + pad - size * 0.14), text, font=f, fill=fg, stroke_width=max(1, size // 22), stroke_fill=fg)
    return x, y, x + w, y + h


def caption(img, text, x, y, size=40):
    """Yellow narration box with black capitals."""
    return _box(img, text, x, y, size, YELLOW, BLACK)


def tag(img, text, x, y, point="l", bg=BLUE, fg=YELLOW, size=36, at=None):
    """A name tag drawn as one solid shape with one outline.

    point "l"/"r": the whole left or right end becomes an arrow point (like the "MY EX" tag).
    point "u"/"d": a notch on the top or bottom edge, centred on x=at (default the middle of the tag).
    """
    f = font(size)
    pad = round(size * 0.32)
    w, h = f.getlength(text) + 2 * pad, size + 2 * pad - 4
    W, _ = img.size
    x = min(max(x, 8), W - w - 8)
    x0, y0, x1, y1 = x, y, x + w, y + h
    my = (y0 + y1) / 2
    deep = h * 0.55
    if point == "l":
        pts = [(x0 - deep, my), (x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    elif point == "r":
        pts = [(x0, y0), (x1, y0), (x1 + deep, my), (x1, y1), (x0, y1)]
    else:
        cx = min(max(at if at is not None else (x0 + x1) / 2, x0 + h * 0.6), x1 - h * 0.6)
        half = h * 0.42
        if point == "u":
            pts = [(x0, y0), (cx - half, y0), (cx, y0 - deep), (cx + half, y0), (x1, y0), (x1, y1), (x0, y1)]
        else:
            pts = [(x0, y0), (x1, y0), (x1, y1), (cx + half, y1), (cx, y1 + deep), (cx - half, y1), (x0, y1)]
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=bg, outline=BLACK, width=5)
    d.text((x0 + pad, y0 + pad - size * 0.14), text, font=f, fill=fg, stroke_width=max(1, size // 22), stroke_fill=fg)
