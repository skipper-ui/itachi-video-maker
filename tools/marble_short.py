"""Musical marble Short (1080x1920, ~23 s): a glowing ball bounces down a gray board, every peg it hits lights up
and plays one note of a tune. Three public-domain tunes in a row under "WHICH HIT HITS HARDER?".

  python3 tools/marble_short.py projects/shorts/marble/01.json output/shorts/marble/01.mp4

The spec (JSON) names the three tunes: title, colour, timbre, seconds per step and notes as [name, steps] pairs
("E5", "D#5", "R" for a rest). Everything is computed from the note times, so the ball always lands on the beat:
between two notes it flies a parabola whose length in time is exactly the gap between them.
Audio is synthesized here (numpy), so there is nothing to license. Needs numpy, Pillow and ffmpeg.
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
FONT = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
G = 5200.0          # gravity, px/s^2
LIFT = 0.32         # the ball leaves each peg upward with this share of g*dt (apex at 0.32 of the hop)
PEG_R, BALL_R = 36, 27
MIN_DY = 95        # smallest drop between two pegs
BALL_Y = 0.50       # where the ball sits on screen (camera follows it)
TOP_PAD = 0.35      # silence before the first note
NAMES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
         "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name):
    return 12 * (int(name[-1]) + 1) + NAMES[name[:-1]]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- timeline
def timeline(spec):
    """Every hit as (time, midi, section) plus the section start times."""
    hits, t, starts = [], TOP_PAD, []
    for s, song in enumerate(spec["songs"]):
        starts.append(t)
        for name, steps in song["notes"]:
            if name != "R":
                hits.append((t, midi(name), s))
            t += steps * song["step"]
        t += spec.get("gap", 0.55)
    return hits, starts, t


def layout(hits):
    """Peg centres in world pixels: a zig-zag cascade. Each peg steps sideways (turning back at the walls) and down;
    higher notes step a little further, and the drop is at least MIN_DY so the pegs never crowd."""
    lo = min(m for _, m, _ in hits)
    hi = max(m for _, m, _ in hits)
    span = max(hi - lo, 1)
    xs, ys, x, y, step = [], [], W / 2 - 200, 0.0, 1
    for i, (t, m, _) in enumerate(hits):
        if i:
            dt = t - hits[i - 1][0]
            dx = 110 + 70 * (m - lo) / span
            if not (180 < x + step * dx < W - 180):
                step = -step
            x += step * dx
            y += max((0.5 - LIFT) * G * dt * dt, MIN_DY)
        xs.append(x)
        ys.append(y)
    return xs, ys


def ball_at(t, hits, xs, ys, end_t):
    """Ball centre at time t (resting on top of the peg at each hit)."""
    top = lambda i: (xs[i], ys[i] - PEG_R - BALL_R)
    if t <= hits[0][0]:  # drops in from above
        dt = hits[0][0] - t
        x, y = top(0)
        return x, y - 0.5 * G * dt * dt
    for i in range(len(hits) - 1):
        t0, t1 = hits[i][0], hits[i + 1][0]
        if t0 <= t < t1:
            (x0, y0), (x1, y1) = top(i), top(i + 1)
            d, u = t1 - t0, t - t0
            vy = (y1 - y0 - 0.5 * G * d * d) / d
            return x0 + (x1 - x0) * u / d, y0 + vy * u + 0.5 * G * u * u
    x, y = top(len(hits) - 1)  # after the last note: a last hop off to the side and down
    u = t - hits[-1][0]
    return x + 260 * u, y - 900 * u + 0.5 * G * u * u


# ---------------------------------------------------------------- audio
def synth(spec, hits, total):
    n = int((total + 1.5) * SR)
    out = np.zeros(n)
    for (t, m, s) in hits:
        song = spec["songs"][s]
        f = 440 * 2 ** ((m - 69) / 12)
        dur = 1.4
        tt = np.arange(int(dur * SR)) / SR
        kind = song.get("timbre", "marimba")
        if kind == "marimba":
            w = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 22)
                 + 0.12 * np.sin(2 * np.pi * 10 * f * tt) * np.exp(-tt * 60))
        elif kind == "pluck":
            w = sum((0.6 ** k) * np.sin(2 * np.pi * (k + 1) * f * tt) * np.exp(-tt * (4 + 5 * k)) for k in range(6))
        else:  # bell
            w = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) + 0.5 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 6)
                 + 0.25 * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt * 12))
        w *= np.minimum(tt / 0.003, 1)  # no click at the start
        # a soft impact tick under every note
        tick = np.random.default_rng(m).standard_normal(int(0.02 * SR)) * np.exp(-np.arange(int(0.02 * SR)) / SR * 300) * 0.15
        a = int(t * SR)
        out[a:a + len(w)] += w[:n - a]
        out[a:a + len(tick)] += tick[:n - a]
    # a small room: convolve with a decaying noise tail
    ir_n = int(0.9 * SR)
    ir = np.random.default_rng(1).standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 6)
    ir /= np.sqrt((ir ** 2).sum())
    size = 1 << int(math.ceil(math.log2(n + ir_n)))
    wet = np.fft.irfft(np.fft.rfft(out, size) * np.fft.rfft(ir, size), size)[:n]
    mix = out + 0.25 * wet
    mix /= np.abs(mix).max() / 0.8
    return mix


def write_wav(path, a):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((a * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- sprites
def glow(r, colour, blur, alpha=255):
    size = int(r * 2 + blur * 6)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    d.ellipse((c - r, c - r, c + r, c + r), fill=colour + (alpha,))
    return im.filter(ImageFilter.GaussianBlur(blur))


def disc(r, base, rim, hi):
    """A shaded peg seen from the front: rim, face, a highlight."""
    s = r * 2 + 8
    im = Image.new("RGBA", (s * 4, s * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, R = s * 2, r * 4
    d.ellipse((c - R, c - R, c + R, c + R), fill=rim + (255,))
    d.ellipse((c - R + 10, c - R + 10, c + R - 10, c + R - 10), fill=base + (255,))
    d.ellipse((c - R * 0.55, c - R * 0.7, c + R * 0.05, c - R * 0.15), fill=hi + (150,))
    return im.resize((s, s), Image.LANCZOS)


def background():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    v = 58 + 12 * (1 - y) - 18 * (x ** 2) * 0.6
    noise = np.random.default_rng(3).normal(0, 2.2, (H, W))
    g = np.clip(v + noise, 0, 255)
    rgb = np.stack([g * 0.98, g * 1.0, g * 1.06], -1).astype(np.uint8)
    return Image.fromarray(rgb, "RGB").convert("RGBA")


def paste(frame, sprite, x, y, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        sprite = sprite.copy()
        sprite.putalpha(sprite.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(sprite, (int(x - sprite.width / 2), int(y - sprite.height / 2)))


def outlined(d, xy, text, font, fill, stroke=10, anchor="mt"):
    x, y = xy
    d.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)


# ---------------------------------------------------------------- render
def main(spec_path, out_path):
    spec = json.loads(Path(spec_path).read_text())
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    hits, starts, end_t = timeline(spec)
    total = end_t + spec.get("end_card", 2.0)
    xs, ys = layout(hits)
    wav = out_path.with_suffix(".wav")
    write_wav(wav, synth(spec, hits, total))

    cols = [hexrgb(s["colour"]) for s in spec["songs"]]
    peg = disc(PEG_R, (150, 154, 162), (90, 94, 102), (235, 238, 245))
    lit = [disc(PEG_R, tuple(min(255, int(v * 0.6 + 120)) for v in c), c, (255, 255, 255)) for c in cols]
    halo = [glow(PEG_R * 1.6, c, 26) for c in cols]
    ring_cache = {}
    shadow = glow(PEG_R, (0, 0, 0), 9, 150)
    ball_shadow = glow(BALL_R, (0, 0, 0), 8, 120)
    ball_glow = glow(BALL_R * 1.7, (255, 60, 50), 18)
    ball = disc(BALL_R, (255, 70, 60), (190, 20, 20), (255, 230, 220))
    bg = background()
    big = ImageFont.truetype(FONT, 78)
    mid = ImageFont.truetype(FONT, 66)

    # camera: the ball's height, smoothed so the board glides instead of shaking with every hop
    nf = int(total * FPS)
    ts = np.arange(nf) / FPS
    by = np.array([ball_at(t, hits, xs, ys, end_t)[1] for t in ts])
    k = int(FPS * 0.6)
    pad = np.pad(by, (k, k), mode="edge")
    cam = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    cam = cam - H * BALL_Y

    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-filter_complex",
                           "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)],
                          stdin=subprocess.PIPE)
    trail = []
    hit_t = [h[0] for h in hits]
    for f in range(nf):
        t = ts[f]
        cy = cam[f]
        frame = bg.copy()
        # pegs in view
        lo = np.searchsorted(ys, cy - 200)
        hi = np.searchsorted(ys, cy + H + 200)
        for i in range(lo, hi):
            x, y = xs[i], ys[i] - cy
            paste(frame, shadow, x - 9, y + 13)
            since = t - hit_t[i]
            s = hits[i][2]
            if since >= 0:
                a = math.exp(-since * 3.2)
                paste(frame, halo[s], x, y, a)
                paste(frame, lit[s] if since < 2.5 else peg, x, y)
                if since < 2.5:
                    paste(frame, peg, x, y, min(1, since / 2.5))
                if since < 0.45:  # an expanding ring
                    rr = int(PEG_R + since * 260)
                    key = (s, rr // 4)
                    if key not in ring_cache:
                        im = Image.new("RGBA", (rr * 2 + 20, rr * 2 + 20), (0, 0, 0, 0))
                        ImageDraw.Draw(im).ellipse((10, 10, rr * 2 + 10, rr * 2 + 10), outline=cols[s] + (255,), width=6)
                        ring_cache[key] = im.filter(ImageFilter.GaussianBlur(1.5))
                    paste(frame, ring_cache[key], x, y, 1 - since / 0.45)
            else:
                paste(frame, peg, x, y)
        # ball and its trail
        bx, byw = ball_at(t, hits, xs, ys, end_t)
        trail.append((bx, byw))
        trail = trail[-9:]
        for j, (tx, tyw) in enumerate(trail[:-1]):
            paste(frame, ball_glow, tx, tyw - cy, 0.12 * (j + 1) / len(trail))
        paste(frame, ball_shadow, bx - 8, byw - cy + 12)
        paste(frame, ball_glow, bx, byw - cy, 0.9)
        paste(frame, ball, bx, byw - cy)
        # words
        d = ImageDraw.Draw(frame)
        outlined(d, (W / 2, 150), "WHICH HIT HITS HARDER?", big, (255, 255, 255))
        sec = max([i for i, s0 in enumerate(starts) if t >= s0 - 0.2] or [0])
        if t < end_t:
            song = spec["songs"][sec]
            outlined(d, (W / 2, 260), f"{sec + 1} - {song['title']}", mid, cols[sec])
        else:
            a = min(1, (t - end_t) / 0.3)
            card = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * a)))
            frame.alpha_composite(card)
            d = ImageDraw.Draw(frame)
            outlined(d, (W / 2, H * 0.40), "1, 2 OR 3?", ImageFont.truetype(FONT, 130), (255, 214, 59), 14)
            outlined(d, (W / 2, H * 0.40 + 170), "COMMENT YOUR PICK!", ImageFont.truetype(FONT, 76), (255, 255, 255))
        ff.stdin.write(frame.convert("RGB").tobytes())
        if f % 90 == 0:
            print(f"  frame {f}/{nf}", flush=True)
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print(out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
