"""Comic marks for AoHaru-style thumbnails: speech bubbles with tails, coloured name tags with a pointer,
and yellow caption boxes ("TWO WEEKS LATER..."), as in the owner's reference thumbnails.

    from thumb_marks import bubble, tag, caption
    bubble(img, "TEXT", "m", cx, cy, size, width, tail=(x, y))   # tail tip points at the speaker
    tag(img, "MY DAD", x, y, tip=(x, y), bg=BLUE, fg=YELLOW)     # box at (x, y), pointer to tip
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


def tag(img, text, x, y, tip, bg=BLUE, fg=YELLOW, size=36):
    """A name tag with a pointer from the nearest side of the box to tip."""
    x0, y0, x1, y1 = _box(img, text, x, y, size, bg, fg)
    tx, ty = tip
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    half = (y1 - y0) * 0.42
    if x0 <= tx <= x1:  # pointer up or down
        side = y0 if ty < y0 else y1
        bx = min(max(tx, x0 + half + 6), x1 - half - 6)
        base = [(bx - half, side), (bx + half, side)]
    else:  # pointer left or right
        side = x0 if tx < x0 else x1
        by = min(max(ty, y0 + half + 4), y1 - half - 4)
        base = [(side, by - half), (side, by + half)]
    d = ImageDraw.Draw(img)
    # black outline, then the coloured pointer over it
    ang = math.atan2(ty - my, tx - mx)
    grow = [(p[0] - 5 * math.cos(ang), p[1] - 5 * math.sin(ang)) for p in base]
    d.polygon([grow[0], grow[1], (tx + 4 * math.cos(ang), ty + 4 * math.sin(ang))], fill=BLACK)
    d.polygon([base[0], base[1], (tx, ty)], fill=bg)
