"""Panels 52 and 53: FLUX wrote fake Japanese in Izumi's notebook. Paint the ink out and hand-write the real words
(Reenie Beanie, OFL), tilted to follow the page's ruled lines.
  python3 projects/manga/mawaru/fix_text.py   (reads rejected/sceneNN_gibberish.png, writes sceneNN.png)"""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = 'output/manga/mawaru/'
FONT = 'assets/fonts/ReenieBeanie.ttf'
INK = (30, 32, 50, 240)
PANELS = {
    53: dict(erase=[(170, 190, 860, 365)], dark=120, angle=4.8, shake=3.0, lines=[
        ("3:12 a.m.", 235, 175, 60),
        ("Tomorrow, Yuto dies. Again.", 215, 245, 72)]),
}


def blur(x, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode='edge'), axis=ax)
        x = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return x


def fix(n, erase, dark, angle, shake, lines):
    im = Image.open(D + f'rejected/scene{n:02d}_gibberish.png').convert('RGB')
    a = np.array(im).astype(float)
    g = a.mean(2)
    m = np.zeros(g.shape, bool)
    for x0, y0, x1, y1 in erase:
        m[y0:y1, x0:x1] |= g[y0:y1, x0:x1] < dark
    m = np.array(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 0
    w = (~m & (g > 200)).astype(float)  # fill from clean paper only
    num = np.stack([blur(a[..., c] * w, 40) for c in range(3)], 2)
    den = blur(w, 40)[..., None]
    paper = np.median(a[w > 0], axis=0)
    fill = np.where(den > 0.05, num / np.maximum(den, 1e-3), paper)
    a[m] = fill[m]
    im = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
    random.seed(n)
    for text, x, y, size in lines:  # (x, y): top-left of the line before tilting
        f = ImageFont.truetype(FONT, size)
        tw = int(ImageDraw.Draw(im).textlength(text, font=f)) + 20
        tile = Image.new('RGBA', (tw, size + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        cx = 5
        for ch in text:
            d.text((cx, 10 + random.uniform(-shake, shake)), ch, font=f, fill=INK)
            cx += d.textlength(ch, font=f)
        tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True).filter(ImageFilter.GaussianBlur(0.5))
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        layer.paste(tile, (x, int(y - tw * math.sin(math.radians(angle)) / 2)))
        im.alpha_composite(layer)
    im.convert('RGB').save(D + f'scene{n:02d}.png')


def page52():
    """Blank the right-hand page, rule it again and write the notes on the rules (the page is tilted 6.5 degrees)."""
    im = Image.open(D + 'rejected/scene52_gibberish.png').convert('RGB')
    a = np.array(im).astype(float)
    g = a.mean(2)
    sat = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1)
    paperish = (g > 190) & (sat < 0.2)  # paper, its shading and the ink on it; not the wood or the pen
    pm = Image.fromarray((paperish * 255).astype('uint8')).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.MinFilter(31))
    quad = Image.new('L', im.size, 0)  # the right-hand page, from the spine to the outer edge
    ImageDraw.Draw(quad).polygon([(150, 112), (560, 46), (738, 6), (1024, 520), (1024, 576), (205, 576)], fill=255)
    page = (np.array(pm) > 0) & (np.array(quad) > 0)
    w = paperish & page & (g > 215)
    num = np.stack([blur(a[..., c] * w, 40) for c in range(3)], 2)
    den = blur(w.astype(float), 40)[..., None]
    fill = np.where(den > 0.05, num / np.maximum(den, 1e-3), np.median(a[w], axis=0))
    a[page] = fill[page]
    # rules and words, drawn level on a big sheet, then tilted and laid on the page
    S = 1400
    sheet = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)
    ox, oy = S // 2 - 470, S // 2 - 300  # sheet position of image point (470, 300) before tilting
    gap = 68
    for k in range(-6, 8):
        y = oy + k * gap
        d.line((0, y, S, y), fill=(150, 150, 145, 150), width=2)
    random.seed(52)
    notes = ["Loop 212", "- Called the fire dept. at midnight.", "     He still died. A car, 4:40 a.m.",
             "- Pulled the fire alarm at two.", "     The stairs. 3:20.", "- Kept him at my place all night.",
             ]
    f = ImageFont.truetype(FONT, 44)
    for k, text in enumerate(notes):
        x, base = ox - 215 + 8 * k, oy + (k - 2) * gap - 6
        for ch in text:
            d.text((x, base + random.uniform(-1.5, 1.5)), ch, font=f, fill=INK, anchor='ls')
            x += d.textlength(ch, font=f)
    sheet = sheet.rotate(6.5, resample=Image.BICUBIC, center=(ox, oy)).filter(ImageFilter.GaussianBlur(0.5))
    layer = sheet.crop((ox - 470, oy - 300, ox - 470 + im.width, oy - 300 + im.height))
    mask = Image.fromarray((page * 255).astype('uint8')).filter(ImageFilter.MinFilter(9))
    out = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
    clipped = Image.new('RGBA', out.size, (0, 0, 0, 0))
    clipped.paste(layer, (0, 0), mask)
    out.alpha_composite(Image.composite(layer, clipped, mask))
    out.convert('RGB').save(D + 'scene52.png')


page52()
for n, cfg in PANELS.items():
    fix(n, **cfg)
