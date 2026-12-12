"""The 50-subscriber Short (1080x1920, under a minute): Hana celebrates, the channel's stories flash by as she names
them, she thanks the viewers, and asks new viewers to subscribe on the way to 100.

  uv run --extra local-audio python projects/milestone50/lines.py   # Hana's lines (once)
  python3 projects/milestone50/make.py [--preview]                  # --preview: a few stills, no video

Needs Hana's poses (output/milestone50/art/sceneNN.png, drawn from art.json with tools/flux_local.py) and the
finished panels of the earlier videos. Every frame is drawn here with PIL and piped to ffmpeg.
Output: output/milestone50/milestone50.mp4
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lines import LINES  # noqa: E402

OUT = ROOT / "output" / "milestone50"
MANGA = ROOT / "output" / "manga"
SFX = ROOT / "assets" / "sfx"
FONT = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
W, H, FPS = 1080, 1920, 30
GAP = 0.28  # silence after each line
LEAD = 0.25  # before the first line
TAIL = 0.9  # after the last line
PINK = (255, 92, 200)
HOT = (255, 32, 140)
YELLOW = (255, 212, 59)
RED = (230, 33, 23)
POSES = dict(zip(json.loads((HERE / "art_names.json").read_text()), range(5)))  # pose name -> art scene number

# the montage: the stories Hana names, one or two panels each (project, scene)
MONTAGE = {
    "muko": [("muko", 1), ("muko", 2)],
    "hoshizora": [("hoshizora", 0)],
    "futago": [("futago", 1), ("futago", 2)],
    "kenka": [("kenka", 0)],
    "mawaru": [("mawaru", 1), ("mawaru", 2)],
    "1111": [("1111", 2)],
}
# "and way too many tears": the rest of the channel, dropping onto a pile
PILE = [("koe", 3), ("kizuna", 3), ("kizuna2", 1), ("amayadori", 2), ("kakine", 1), ("tonari", 0), ("yome", 0),
        ("futari", 2), ("furusato", 0), ("kyoudai", 1), ("shacho", 0), ("noren", 0)]
# the closing wall: every story so far
WALL = [("muko", 0), ("noren", 2), ("shacho", 2), ("kyoudai", 2), ("amayadori", 1), ("furusato", 3), ("futari", 1),
        ("hoshizora", 3), ("kizuna2", 2), ("kizuna", 0), ("koe", 1), ("1111", 1), ("mawaru", 0), ("futago", 0),
        ("kenka", 3), ("kakine", 0), ("tonari", 2), ("yome", 1), ("muko", 2), ("noren", 0), ("shacho", 0),
        ("kyoudai", 1), ("amayadori", 0), ("kizuna2", 1), ("tonari", 0), ("kenka", 1), ("mawaru", 1)]


def font(size):
    return ImageFont.truetype(FONT, size)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back(x):
    """Ease out with a little overshoot (a pop)."""
    x = min(max(x, 0.0), 1.0)
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(path)], capture_output=True, text=True, check=True).stdout)


def panel(proj, n):
    return Image.open(MANGA / proj / f"scene{n:02d}.png").convert("RGB")


def cover(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def text_img(text, size, fill=(255, 255, 255), width=940, stroke=10, highlight=()):
    """A caption as an RGBA picture: wrapped, centered, black stroke and shadow; words in `highlight` in yellow."""
    f = font(size)
    words, rows, row = text.split(), [], ""
    for w in words:
        trial = (row + " " + w).strip()
        if f.getlength(trial) > width and row:
            rows.append(row)
            row = w
        else:
            row = trial
    rows.append(row)
    lh = round(size * 1.12)
    tw = int(max(f.getlength(r) for r in rows)) + 4 * stroke
    img = Image.new("RGBA", (tw, lh * len(rows) + 4 * stroke), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, r in enumerate(rows):
        x = (tw - f.getlength(r)) / 2
        y = 2 * stroke + i * lh
        d.text((x + 5, y + 7), r, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
        for w in r.split(" "):
            col = YELLOW if w.strip(".,!?:") in highlight else fill
            d.text((x, y), w, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += f.getlength(w + " ")
    return img


def paste_center(canvas, img, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy()
        img.putalpha(a)
    canvas.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))


def circle_face(src, d, ring=(255, 92, 200)):
    """Hana's head in a ringed circle, like the reaction circles in the videos."""
    side = round(min(src.size) * 0.84)
    left = (src.width - side) // 2
    face = src.crop((left, round(min(src.size) * 0.01), left + side, round(min(src.size) * 0.01) + side))
    face = face.resize((d, d), Image.LANCZOS)
    full = d + 24
    out = Image.new("RGBA", (full * 4, full * 4), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse((0, 0, full * 4 - 1, full * 4 - 1), fill=(20, 20, 20, 255))
    dr.ellipse((10, 10, full * 4 - 11, full * 4 - 11), fill=ring + (255,))
    out = out.resize((full, full), Image.LANCZOS)
    mask = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    out.paste(face, (12, 12), mask.resize((d, d), Image.LANCZOS))
    return out


def card(im, w, border=14, angle=0.0):
    """A panel as a photo card with a white border and a soft shadow, optionally tilted."""
    h = round(w * im.height / im.width)
    c = Image.new("RGBA", (w + 2 * border, h + 2 * border), (255, 255, 255, 255))
    c.paste(im.resize((w, h), Image.LANCZOS), (border, border))
    pad = 40
    sh = Image.new("RGBA", (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((pad + 6, pad + 12, pad + c.width + 6, pad + c.height + 12), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(c, (pad, pad))
    return sh.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else sh


class Confetti:
    """Falling paper confetti, the same every run."""

    def __init__(self, n, seed, burst_y=None):
        rnd = random.Random(seed)
        cols = [PINK, YELLOW, (90, 200, 255), (120, 230, 140), (255, 255, 255), HOT]
        self.p = []
        for _ in range(n):
            if burst_y is None:
                x, y, vx, vy = rnd.uniform(0, W), rnd.uniform(-H, 0), rnd.uniform(-40, 40), rnd.uniform(380, 650)
            else:  # a burst from the middle, flying up and out
                x, y = W / 2 + rnd.uniform(-80, 80), burst_y
                a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05)
                sp = rnd.uniform(900, 2100)
                vx, vy = math.cos(a) * sp, math.sin(a) * sp
            self.p.append((x, y, vx, vy, rnd.uniform(10, 22), rnd.uniform(5, 11), rnd.uniform(0, 6.28),
                           rnd.uniform(-9, 9), rnd.choice(cols), burst_y is not None))

    def draw(self, canvas, t):
        d = ImageDraw.Draw(canvas)
        for x, y, vx, vy, w, h, a0, spin, col, burst in self.p:
            if burst:
                px, py = x + vx * t, y + vy * t + 0.5 * 2600 * t * t
            else:
                px, py = x + vx * t + 30 * math.sin(t * 3 + a0), y + vy * t
            if not (-40 < px < W + 40 and -40 < py < H + 40):
                continue
            a = a0 + spin * t
            ca, sa = math.cos(a), math.sin(a) * math.cos(t * 7 + a0)  # flutter: the strip turns over as it falls
            pts = [(px + ca * dx - sa * dy, py + sa * dx + ca * dy) for dx, dy in
                   ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
            d.polygon(pts, fill=col)


def envelope(wav, sr=100):
    """Loudness of a line, 100 values a second (0..1), to bob Hana's circle while she talks."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "8000", "pipe:1"],
                         capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, dtype="<f4"))
    n = len(a) // 80
    e = a[: n * 80].reshape(n, 80).mean(axis=1)
    return e / (e.max() or 1)


class Short:
    def __init__(self):
        voice = OUT / "voice"
        self.beats = []
        t = LEAD
        for n, (beat, _, caption, pic) in enumerate(LINES):
            wav = voice / f"{n:02d}_{beat}.wav"
            d = duration(wav)
            self.beats.append(dict(beat=beat, caption=caption, pic=pic, wav=wav, start=t, voice=d,
                                   env=envelope(wav)))
            t += d + GAP
        self.beats[0]["start"] = 0.0  # the first picture is on screen from frame one; its line starts at LEAD
        self.beats[0]["vstart"] = LEAD
        for b in self.beats[1:]:
            b["vstart"] = b["start"]
        for a, b in zip(self.beats, self.beats[1:]):
            a["end"] = b["start"]
        self.beats[-1]["end"] = t - GAP + TAIL
        self.total = self.beats[-1]["end"]
        # a pose with a softened background (soften.py: the room blurred behind her) is used in place of the drawing
        pick = lambda v: next(p for p in (OUT / "art_soft" / f"scene{v:02d}.png", OUT / "art" / f"scene{v:02d}.png")
                              if p.exists())
        self.hana = {k: cover(Image.open(pick(v)).convert("RGB"), W, H) for k, v in POSES.items()}
        host = Image.open(MANGA / "muko" / "refs" / "host.png").convert("RGB")
        self.circle = circle_face(host, 300)
        self.circle_big = circle_face(host, 380)
        self.caps = {b["beat"]: text_img(b["caption"], 92 if len(b["caption"]) < 30 else 76,
                                         highlight={"50", "100!", "100", "PART", "2?", "SUBSCRIBE!", "FIFTY?!",
                                                    "THANK", "YOU!", "PRESIDENT", "TEARS"})
                     for b in self.beats}
        # montage panels: sharp window picture plus a blurred, darkened copy to fill the frame
        self.mont = {}
        for key, items in MONTAGE.items():
            self.mont[key] = []
            for proj, n in items:
                im = panel(proj, n)
                bg = cover(im, W, H).filter(ImageFilter.GaussianBlur(28))
                bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
                self.mont[key].append((im.resize((1200, 675), Image.LANCZOS), bg))
        rnd = random.Random(7)
        self.pile = []
        for proj, n in PILE:
            ang = rnd.uniform(-11, 11)
            self.pile.append((card(panel(proj, n), 820, angle=ang), rnd.uniform(-60, 60), rnd.uniform(-170, 170)))
        self.wall = [card(panel(p, n), 330, border=8) for p, n in WALL]
        self.bg_soft = self.gradient()
        self.confetti_rain = Confetti(170, 1)
        self.confetti_burst = Confetti(140, 2, burst_y=430)
        self.confetti_end = Confetti(120, 3)
        self.logo = text_img("MANGA FEVER", 54, fill=(255, 255, 255), stroke=7)

    def gradient(self):
        y = np.linspace(0, 1, H)[:, None]
        top, bot = np.array([255, 170, 220]), np.array([120, 60, 200])
        g = (top * (1 - y) + bot * y).astype(np.uint8)  # H x 3
        img = Image.fromarray(np.ascontiguousarray(np.repeat(g[:, None, :], W, axis=1)), "RGB")
        d = ImageDraw.Draw(img)
        rnd = random.Random(5)
        for _ in range(60):  # soft dots
            x, yy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 26)
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255))
        return Image.blend(img, self_blur(img), 0.5)

    def talk(self, b, t):
        """0..1 loudness of the line at time t in the beat (for the bobbing circle)."""
        i = int((t - (b["vstart"] - b["start"])) * 100)
        return float(b["env"][i]) if 0 <= i < len(b["env"]) else 0.0

    # --- the pictures for each kind of beat ---

    def hana_full(self, b, t, pose):
        z = 1.0 + 0.035 * (t / (b["end"] - b["start"]))
        im = self.hana[pose]
        if z != 1.0:
            w, h = round(W * z), round(H * z)
            im = im.resize((w, h), Image.BILINEAR).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
        return im.convert("RGBA")

    def counter(self, c, t, b):
        """The subscriber counter rolling up to 50, then a pop."""
        roll = 1.6
        v = 50 if t >= roll else int(50 * ease(t / roll))
        pop = back((t - roll) / 0.35) if t >= roll else 1.0
        num = text_img(str(v), 300, fill=YELLOW if v == 50 else (255, 255, 255), stroke=16)
        paste_center(c, num, W / 2, 270, scale=1.0 + 0.25 * (1 - pop) if t >= roll else 1.0)
        paste_center(c, text_img("SUBSCRIBERS", 78, stroke=9), W / 2, 470)

    def frame(self, t):
        b = next(x for x in self.beats if x["start"] <= t < x["end"]) if t < self.total else self.beats[-1]
        lt = t - b["start"]
        dur = b["end"] - b["start"]
        cap = self.caps[b["beat"]]
        cap_in = back(lt / 0.3)
        pic = b["pic"]
        if pic in ("surprise", "cheer"):
            c = self.hana_full(b, lt, pic)
            if pic == "surprise":
                self.counter(c, lt, b)
                if lt >= 1.6:
                    self.confetti_burst.draw(c, lt - 1.6)
            else:
                paste_center(c, text_img("50", 300, fill=YELLOW, stroke=16), W / 2, 230,
                             scale=1.0 + 0.05 * math.sin(lt * 9))
                paste_center(c, text_img("SUBSCRIBERS", 78, stroke=9), W / 2, 420)
                self.confetti_rain.draw(c, lt + 0.6)
                paste_center(c, cap, W / 2, 1700, scale=0.6 + 0.4 * cap_in)
            return c
        if pic in MONTAGE:
            items = self.mont[pic]
            k = min(len(items) - 1, int(lt / (dur / len(items))))
            st = lt - k * dur / len(items)
            im, bg = items[k]
            c = bg.convert("RGBA")
            # the panel slides in fast from the right, then drifts slowly (a little Ken Burns)
            slide = ease(st / 0.22)
            z = 1.0 + 0.06 * st / dur
            pw, ph = round(1000 * z), round(563 * z)
            win = card(im.resize((pw, ph), Image.BILINEAR), pw, border=10)
            cx = W / 2 + (1 - slide) * W * 1.1
            paste_center(c, win, cx, 930)
            paste_center(c, self.logo, W / 2, 150)
            paste_center(c, cap, W / 2, 430, scale=0.7 + 0.3 * cap_in, alpha=min(1.0, lt / 0.12))
            bob = 1.0 + 0.06 * self.talk(b, lt)
            paste_center(c, self.circle, W - 210, 1440, scale=bob)
            return c
        if pic == "flipbook":
            c = self.bg_soft.copy().convert("RGBA")
            step = (dur - 0.3) / len(self.pile)
            for i, (cd, dx, dy) in enumerate(self.pile):
                at = i * step
                if lt < at:
                    break
                p = ease((lt - at) / 0.16)
                paste_center(c, cd, W / 2 + dx, 940 + dy - (1 - p) * 260, scale=1.0 + 0.35 * (1 - p), alpha=min(1.0, p * 2))
            paste_center(c, self.logo, W / 2, 150)
            paste_center(c, cap, W / 2, 380, scale=0.7 + 0.3 * cap_in)
            paste_center(c, self.circle, W - 210, 1560, scale=1.0 + 0.06 * self.talk(b, lt))
            return c
        if pic == "bow":
            c = self.hana_full(b, lt, "bow")
            glow = Image.new("RGBA", (W, H), (255, 200, 230, int(60 * min(1, lt / 0.6))))
            c.alpha_composite(glow)
            self.hearts(c, lt)
            paste_center(c, cap, W / 2, 330, scale=0.7 + 0.3 * cap_in)
            return c
        if pic == "goal":
            c = self.bg_soft.copy().convert("RGBA")
            paste_center(c, self.logo, W / 2, 150)
            paste_center(c, cap, W / 2, 420, scale=0.6 + 0.4 * cap_in)
            self.progress(c, lt)
            paste_center(c, self.circle_big, W / 2, 1450, scale=1.0 + 0.06 * self.talk(b, lt))
            return c
        if pic == "point":
            c = self.hana_full(b, lt, "point")
            paste_center(c, cap, W / 2, 190, scale=0.7 + 0.3 * cap_in)
            self.subscribe(c, lt)
            return c
        if pic == "wall":
            c = Image.new("RGBA", (W, H), (25, 10, 40, 255))
            self.wall_draw(c, t)
            shade = Image.new("RGBA", (W, H), (20, 5, 35, 140))
            c.alpha_composite(shade)
            d = ImageDraw.Draw(c)
            d.rounded_rectangle((50, 520, W - 50, 900), 40, fill=(20, 5, 35, 235), outline=PINK, width=8)
            paste_center(c, cap, W / 2, 710, scale=0.6 + 0.4 * cap_in)
            # a bouncing arrow down to the comments
            y = 1010 + 18 * math.sin(lt * 8)
            d = ImageDraw.Draw(c)
            d.polygon([(W / 2 - 70, y), (W / 2 + 70, y), (W / 2, y + 90)], fill=YELLOW, outline=(0, 0, 0), width=6)
            paste_center(c, self.circle_big, W / 2, 1450, scale=1.0 + 0.06 * self.talk(b, lt))
            return c
        if pic == "wave":
            c = self.hana_full(b, lt, "wave")
            self.confetti_end.draw(c, lt + 0.8)
            paste_center(c, self.logo, W / 2, 150)
            paste_center(c, cap, W / 2, 330, scale=0.7 + 0.3 * cap_in)
            return c
        raise ValueError(pic)

    def hearts(self, c, t):
        rnd = random.Random(11)
        d = ImageDraw.Draw(c)
        for _ in range(16):
            # hearts rise along the sides only, never across Hana's face
            x0 = rnd.choice((rnd.uniform(60, 230), rnd.uniform(W - 230, W - 60)))
            sp, ph, r = rnd.uniform(140, 260), rnd.uniform(0, 3), rnd.uniform(18, 34)
            y = H + 60 - ((t + ph) * sp) % (H * 0.8)
            x = x0 + 25 * math.sin(t * 2 + ph)
            col = (255, 90, 160) if r > 26 else (255, 160, 200)
            d.ellipse((x - r, y - r, x, y), fill=col)
            d.ellipse((x, y - r, x + r, y), fill=col)
            d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=col)

    def progress(self, c, t):
        d = ImageDraw.Draw(c)
        x0, x1, y0, y1 = 90, W - 90, 760, 870
        d.rounded_rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), 60, fill=(15, 15, 15))
        d.rounded_rectangle((x0, y0, x1, y1), 55, fill=(255, 255, 255))
        f = 0.5 * ease((t - 0.15) / 0.9)
        if f > 0.02:
            d.rounded_rectangle((x0, y0, x0 + (x1 - x0) * f, y1), 55, fill=HOT)
        # the goal marker pulses at the far end
        r = 70 + 8 * math.sin(t * 7)
        d.ellipse((x1 - r, (y0 + y1) / 2 - r, x1 + r, (y0 + y1) / 2 + r), fill=YELLOW, outline=(15, 15, 15), width=8)
        paste_center(c, text_img("100", 62, fill=(20, 20, 20), stroke=0), x1, (y0 + y1) / 2)
        paste_center(c, text_img(f"{round(100 * f)} / 100", 70, stroke=8), W / 2, 960)

    def subscribe(self, c, t):
        """A subscribe button pops up and gets tapped: red SUBSCRIBE turns into gray SUBSCRIBED with a bell."""
        if t < 0.25:
            return
        tap = 1.15
        done = t >= tap
        label = "SUBSCRIBED" if done else "SUBSCRIBE"
        f = font(64)
        tw = f.getlength(label) + (90 if done else 0)
        bw, bh = tw + 110, 130
        img = Image.new("RGBA", (round(bw) + 20, bh + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((10, 10, 10 + bw, 10 + bh), 65, fill=(90, 90, 90) if done else RED, outline=(0, 0, 0), width=7)
        d.text((10 + 55, 10 + 24), label, font=f, fill=(255, 255, 255))
        if done:  # a little bell
            bx, by = 10 + bw - 95, 10 + 30
            d.pieslice((bx, by, bx + 60, by + 70), 180, 360, fill=(255, 255, 255))
            d.rectangle((bx, by + 34, bx + 60, by + 58), fill=(255, 255, 255))
            d.ellipse((bx + 22, by + 58, bx + 38, by + 74), fill=(255, 255, 255))
        s = back((t - 0.25) / 0.3) * (0.92 if abs(t - tap) < 0.08 else 1.0)
        paste_center(c, img, W / 2, 400, scale=s)
        if tap - 0.35 < t < tap + 0.4:  # the tap: a white ring growing from the button
            p = (t - (tap - 0.35)) / 0.75
            r = 30 + 120 * p
            dd = ImageDraw.Draw(c)
            dd.ellipse((W / 2 + 120 - r, 430 - r, W / 2 + 120 + r, 430 + r), outline=(255, 255, 255), width=10)

    def wall_draw(self, c, t):
        cols, cw, ch, gap = 3, 346, 210, 10
        scroll = 70 * t
        n = len(self.wall)
        rows = math.ceil(n / cols) + 3
        for r in range(rows):
            for k in range(cols):
                i = (r * cols + k) % n
                off = (k % 2) * 105  # brick offset between columns
                x = 6 + k * (cw + gap)
                y = (r * (ch + gap) + off - scroll) % (rows * (ch + gap)) - ch
                if -ch < y < H:
                    c.alpha_composite(self.wall[i], (round(x) - 40, round(y) - 40))

    # --- sound ---

    def audio(self, path):
        inputs, filters = [], []
        for n, b in enumerate(self.beats):
            inputs += ["-i", str(b["wav"])]
            filters.append(f"[{n}:a]adelay={round(b['vstart'] * 1000)}|{round(b['vstart'] * 1000)},aresample=44100[v{n}]")
        cues = [("levelup", 1.6 + LEAD - 0.25, 0.55), ("firework", 1.75, 0.45)]
        for b in self.beats:
            if b["pic"] in MONTAGE:
                per = (b["end"] - b["start"]) / len(MONTAGE[b["pic"]])
                cues += [("whoosh", b["start"] + i * per, 0.35) for i in range(len(MONTAGE[b["pic"]]))]
            if b["pic"] == "flipbook":
                step = (b["end"] - b["start"] - 0.3) / len(PILE)
                cues += [("pop", b["start"] + i * step, 0.3) for i in range(len(PILE))]
            if b["pic"] == "goal":
                cues.append(("levelup", b["start"] + 0.2, 0.45))
            if b["pic"] == "point":
                cues += [("pop", b["start"] + 0.25, 0.4), ("ding", b["start"] + 1.15, 0.5)]
            if b["pic"] == "wave":
                cues.append(("chime", b["start"], 0.4))
        m = len(self.beats)
        for j, (name, at, vol) in enumerate(cues):
            inputs += ["-i", str(SFX / f"{name}.mp3")]
            filters.append(f"[{m + j}:a]volume={vol},adelay={round(at * 1000)}|{round(at * 1000)},aresample=44100[s{j}]")
        k = m + len(cues)
        inputs += ["-stream_loop", "-1", "-i", str(SFX / "music_party.mp3")]
        filters.append(f"[{k}:a]atrim=0:{self.total:.3f},volume=0.16,afade=t=out:st={self.total - 1.2:.3f}:d=1.2,"
                       f"aresample=44100[mus]")
        mix = "".join(f"[v{n}]" for n in range(m)) + "".join(f"[s{j}]" for j in range(len(cues))) + "[mus]"
        filters.append(f"{mix}amix=inputs={m + len(cues) + 1}:normalize=0,alimiter=limit=0.95[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[a]",
                        "-t", f"{self.total:.3f}", "-ac", "2", "-ar", "44100", str(path)], check=True)

    def render(self):
        audio = OUT / "mix.wav"
        self.audio(audio)
        final = OUT / "milestone50.mp4"
        n = round(self.total * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "pipe:0", "-i", str(audio), "-c:v", "libx264", "-crf", "18",
                              "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                              "-movflags", "+faststart", "-shortest", str(final)], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.frame(i / FPS).convert("RGB").tobytes())
            if i % 150 == 0:
                print(f"  frame {i}/{n}", flush=True)
        p.stdin.close()
        p.wait()
        print(f"{final} ({self.total:.1f}s)")

    def preview(self):
        (OUT / "preview").mkdir(exist_ok=True)
        for b in self.beats:
            for frac in (0.15, 0.8):
                t = b["start"] + frac * (b["end"] - b["start"])
                self.frame(t).convert("RGB").resize((540, 960)).save(OUT / "preview" / f"{b['start']:05.1f}_{b['beat']}_{frac}.jpg")
        print(f"{self.total:.1f}s")


def self_blur(img):
    return img.filter(ImageFilter.GaussianBlur(30))


if __name__ == "__main__":
    s = Short()
    s.preview() if "--preview" in sys.argv else s.render()
