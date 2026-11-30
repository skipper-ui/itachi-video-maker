"""Panel 87: the wall clock must show 3:12 a.m. Paint out the drawn hands and draw new ones.
  python3 projects/manga/mawaru/fix87.py   (reads rejected/scene87_1010.png, writes scene87.png)"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = 'output/manga/mawaru/'
im = Image.open(D + 'rejected/scene87_1010.png').convert('RGB')
a = np.array(im).astype(float)
cx, cy = 692, 275
H, W = a.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]


def near(x1, y1, w):  # pixels within w of the segment from the centre to (x1, y1)
    dx, dy = x1 - cx, y1 - cy
    t = np.clip(((xx - cx) * dx + (yy - cy) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(xx - cx - t * dx, yy - cy - t * dy) < w


# old hands: clear the whole centre of the face (no numerals there), plus the long hand's tip near the "2"
rr = np.hypot(xx - cx, yy - cy)
dark = a.sum(2) < 600
m = (rr < 96) | (near(790, 198, 13) & (a.sum(2) < 700) & (rr < 130))
face = np.median(a[(rr < 90) & ~dark], axis=0)
a[m] = face
im = Image.fromarray(a.clip(0, 255).astype('uint8'))
d = ImageDraw.Draw(im)
ink = (20, 22, 28)


def hand(angle, length, width):  # a tapered hand with a short tail
    r = math.radians(angle)
    ux, uy = math.sin(r), -math.cos(r)
    px, py = -uy, ux
    tip = (cx + length * ux, cy + length * uy)
    tail = (cx - 16 * ux, cy - 16 * uy)
    w = width / 2
    d.polygon([(tail[0] + px * w * 0.7, tail[1] + py * w * 0.7), (cx + px * w, cy + py * w), tip,
               (cx - px * w, cy - py * w), (tail[0] - px * w * 0.7, tail[1] - py * w * 0.7)], fill=ink)


hand(96, 62, 11)   # hour: 3:12
hand(72, 100, 7)   # minute
d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=ink)
im.save(D + 'scene87.png')
