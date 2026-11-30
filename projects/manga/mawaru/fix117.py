"""Panel 117: FLUX wrote fake Japanese in Izumi's list. Paint it out and hand-write the real list (Reenie Beanie, OFL).
  python3 projects/manga/mawaru/fix117.py   (reads rejected/scene117_gibberish.png, writes scene117.png)"""
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = 'output/manga/mawaru/'
im = Image.open(D + 'rejected/scene117_gibberish.png').convert('RGB')
a = np.array(im).astype(float)
g = a.mean(2)
m = np.zeros(g.shape, bool)
for x0, y0, x1, y1 in [(310, 110, 625, 240), (210, 245, 760, 335), (210, 335, 625, 450)]:
    m[y0:y1, x0:x1] |= g[y0:y1, x0:x1] < 150
m = np.array(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 0
w = (~m).astype(float)
r = 12


def blur(x):
    for ax in (0, 1):
        c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode='edge'), axis=ax)
        x = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return x


fill = np.stack([blur(a[..., c] * w) for c in range(3)], 2) / np.maximum(blur(w), 1e-3)[..., None]
a[m] = fill[m]
im = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
random.seed(5)
ink = (35, 35, 45, 240)


def write(text, x, y, size):
    f = ImageFont.truetype('assets/fonts/ReenieBeanie.ttf', size)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    for ch in text:
        d.text((x, y + random.uniform(-1.5, 1.5)), ch, font=f, fill=ink)
        x += d.textlength(ch, font=f)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.5)))


write("Things we haven't", 322, 112, 50)
write("done yet  <3", 322, 168, 50)
write("1. See what next Christmas looks like", 222, 248, 44)
write("2. Watch a real sunrise together", 222, 296, 44)
write("3. Teach Yuto to make coffee", 222, 344, 44)
write("4. Grow old. Together.", 222, 392, 44)
im.convert('RGB').save(D + 'scene117.png')
