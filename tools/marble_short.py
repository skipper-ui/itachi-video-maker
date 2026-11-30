"""Musical marble Short (1080x1920, ~22 s): a glowing ball bounces down a dark neon board, every xylophone bar it
lands on lights up and plays one note, over a beat (drums, bass, chords). Three public-domain tunes in a row under
"WHICH HIT HITS HARDER?".

  python3 tools/marble_short.py projects/shorts/marble/01.json output/shorts/marble/01.mp4

The spec (JSON) names the three tunes: title, colour, timbre, seconds per step, notes as [name, steps] pairs
("E5", "D#5", "R" for a rest), chords as [name, steps] ("Am", "E", "R"), and a drum pattern ("K" kick, "S" snare,
"H"/"h" loud/soft hat, "." rest) with the length of one pattern cell in seconds. Everything comes from the note
times, so the ball always lands on the beat: between two notes it flies a parabola exactly as long as the gap.
All audio is synthesized here (numpy), so there is nothing to license. Needs numpy, Pillow and ffmpeg.
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
GS = 4                      # the glow layer is drawn at 1/GS size, blurred, scaled up and added
FONT = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
G = 3800.0                  # gravity, px/s^2
LIFT = 0.32
BAR_H, BALL_R = 30, 28
MIN_DY = 125
MAX_DY = 430
BALL_Y = 0.52
TOP_PAD = 0.45
NAMES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
         "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
RNG = np.random.default_rng(7)


def midi(name):
    return 12 * (int(name[-1]) + 1) + NAMES[name[:-1]]


def chord_notes(name):
    """'Am' -> root and triad as pitch classes."""
    root = name[:2] if len(name) > 1 and name[1] in "#b" else name[:1]
    minor = name[len(root):].startswith("m")
    r = NAMES[root]
    return r, [r, r + (3 if minor else 4), r + 7]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def freq(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- timeline
def timeline(spec):
    hits, t, starts = [], TOP_PAD, []
    for s, song in enumerate(spec["songs"]):
        starts.append(t)
        for name, steps in song["notes"]:
            if name != "R":
                hits.append((t, midi(name), s))
            t += steps * song["step"]
        t += spec.get("gap", 0.6)
    return hits, starts, t


def layout(hits):
    """A zig-zag cascade of xylophone bars: each one steps sideways (turning back at the walls) and down. Bar length
    follows pitch like a real xylophone (low notes long, high notes short)."""
    lo = min(m for _, m, _ in hits)
    hi = max(m for _, m, _ in hits)
    span = max(hi - lo, 1)
    xs, ys, ws, x, y, step = [], [], [], W / 2 - 220, 0.0, 1
    for i, (t, m, _) in enumerate(hits):
        if i:
            dt = t - hits[i - 1][0]
            dx = 150 + 90 * (m - lo) / span
            if not (200 < x + step * dx < W - 200):
                step = -step
            x += step * dx
            y += min(max((0.5 - LIFT) * G * dt * dt, MIN_DY), MAX_DY)  # long hops arc high instead of free-falling
        xs.append(x)
        ys.append(y)
        ws.append(int(230 - 120 * (m - lo) / span))
    return xs, ys, ws


def ball_at(t, hits, xs, ys):
    top = lambda i: (xs[i], ys[i] - BAR_H / 2 - BALL_R)
    if t <= hits[0][0]:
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
    x, y = top(len(hits) - 1)
    u = t - hits[-1][0]
    return x + 300 * u, y - 1100 * u + 0.5 * G * u * u


# ---------------------------------------------------------------- audio
def tone(f, dur, kind):
    tt = np.arange(int(dur * SR)) / SR
    if kind == "marimba":
        w = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 22)
             + 0.12 * np.sin(2 * np.pi * 10 * f * tt) * np.exp(-tt * 60))
    elif kind == "pluck":
        w = sum((0.6 ** k) * np.sin(2 * np.pi * (k + 1) * f * tt) * np.exp(-tt * (4 + 5 * k)) for k in range(7))
    else:  # bell
        w = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) + 0.5 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 6)
             + 0.25 * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt * 12))
    return w * np.minimum(tt / 0.003, 1)


def drum(kind):
    if kind == "K":
        n = int(0.32 * SR)
        tt = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(45 + 110 * np.exp(-tt * 30)) / SR
        return np.sin(ph) * np.exp(-tt * 9) * 1.1 + RNG.standard_normal(n) * np.exp(-tt * 400) * 0.25
    if kind == "S":
        n = int(0.22 * SR)
        tt = np.arange(n) / SR
        noise = np.diff(RNG.standard_normal(n + 1))
        return noise * np.exp(-tt * 18) * 0.45 + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 28) * 0.6
    n = int(0.06 * SR)  # hat
    tt = np.arange(n) / SR
    noise = np.diff(np.diff(RNG.standard_normal(n + 2)))
    return noise * np.exp(-tt * 70) * (0.22 if kind == "H" else 0.12)


def add(out, a, w, gain=1.0):
    a = int(a * SR)
    if a >= len(out):
        return
    out[a:a + len(w)] += gain * w[:len(out) - a]


def synth(spec, hits, starts, total):
    n = int((total + 1.5) * SR)
    mel, drums, bass, pad = (np.zeros(n) for _ in range(4))
    kicks = []
    for (t, m, s) in hits:
        add(mel, t, tone(freq(m), 1.4, spec["songs"][s].get("timbre", "marimba")))
    for s, song in enumerate(spec["songs"]):
        t0 = starts[s]
        song_end = t0 + sum(st for _, st in song["notes"]) * song["step"]
        # drums from the first downbeat to the end of the tune
        pat, cell = song["drums"], song["cell"]
        t = t0 + song.get("drum_start", 0) * song["step"]
        k = 0
        while t < song_end - 1e-6:
            c = pat[k % len(pat)]
            if c != ".":
                add(drums, t, drum(c))
                if c == "K":
                    kicks.append(t)
            t += cell
            k += 1
        add(drums, song_end, drum("K"), 1.2)  # a last hit on the final note
        kicks.append(song_end)
        # chords: a soft pad and a bass that pulses with the cells
        t = t0
        for name, steps in song["chords"]:
            d = steps * song["step"]
            if name != "R":
                root, triad = chord_notes(name)
                for pc in triad:
                    f = freq(60 + pc)
                    tt = np.arange(int((d + 0.4) * SR)) / SR
                    env = np.minimum(tt / 0.04, 1) * np.where(tt < d, 1, np.exp(-(tt - d) * 10))
                    w = sum(np.sin(2 * np.pi * (h + 1) * f * tt) / (h + 1) ** 1.6 for h in range(4)) * env
                    add(pad, t, w)
                bt = t
                while bt < t + d - 1e-6:
                    bd = min(cell * 2, t + d - bt)
                    tt = np.arange(int(bd * SR)) / SR
                    f = freq(36 + root)
                    env = np.minimum(tt / 0.005, 1) * np.exp(-tt * 3) * np.minimum((bd - tt) / 0.01, 1)
                    w = sum(np.sin(2 * np.pi * (h + 1) * f * tt) / (h + 1) for h in range(6)) * env
                    add(bass, bt, w)
                    bt += cell * 2
            t += d
    mix = mel * 1.0 + drums * 0.75 + bass * 0.32 + pad * 0.07
    # a small room on the melody and pad
    ir_n = int(0.9 * SR)
    ir = np.random.default_rng(1).standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 6)
    ir /= np.sqrt((ir ** 2).sum())
    size = 1 << int(math.ceil(math.log2(n + ir_n)))
    wet = np.fft.irfft(np.fft.rfft(mel + pad * 0.1, size) * np.fft.rfft(ir, size), size)[:n]
    mix = mix + 0.22 * wet
    mix = np.tanh(mix / np.abs(mix).max() * 1.6) * 0.85  # glue: soft saturation
    return mix, sorted(kicks)


def write_wav(path, a):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((a * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- drawing helpers
def blob(r):
    """A gaussian blob (float, peak 1) for the glow layer, radius r in glow pixels."""
    s = int(r * 3)
    y, x = np.mgrid[-s:s + 1, -s:s + 1]
    return np.exp(-(x * x + y * y) / (2 * r * r))


def add_blob(layer, k, x, y, colour, amount):
    """Add a coloured blob to the glow layer (numpy HxWx3 float) at screen pixel (x, y)."""
    if amount <= 0.01:
        return
    gx, gy = int(x / GS), int(y / GS)
    s = k.shape[0] // 2
    h, w = layer.shape[:2]
    x0, x1, y0, y1 = max(gx - s, 0), min(gx + s + 1, w), max(gy - s, 0), min(gy + s + 1, h)
    if x0 >= x1 or y0 >= y1:
        return
    kk = k[y0 - gy + s:y1 - gy + s, x0 - gx + s:x1 - gx + s]
    layer[y0:y1, x0:x1] += kk[..., None] * (np.array(colour) * amount)


def bar_sprite(w, colour, lit):
    """A 3D-looking xylophone bar: dark metal with a neon edge when idle, glowing colour when lit."""
    S = 3
    pad = 12
    im = Image.new("RGBA", ((w + pad * 2) * S, (BAR_H + pad * 2) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = pad * S, pad * S, (pad + w) * S, (pad + BAR_H) * S
    r = BAR_H * S // 2
    if lit:
        body = tuple(min(255, int(c * 0.55 + 115)) for c in colour)
        d.rounded_rectangle((x0, y0, x1, y1), r, fill=body + (255,), outline=(255, 255, 255, 255), width=3 * S)
        d.rounded_rectangle((x0 + 4 * S, y0 + 4 * S, x1 - 4 * S, y0 + 11 * S), r // 2, fill=(255, 255, 255, 190))
    else:
        d.rounded_rectangle((x0, y0, x1, y1), r, fill=(34, 38, 52, 255),
                            outline=tuple(int(c * 0.75) for c in colour) + (255,), width=3 * S)
        d.rounded_rectangle((x0 + 5 * S, y0 + 4 * S, x1 - 5 * S, y0 + 10 * S), r // 2, fill=(120, 130, 160, 110))
        for px in (x0 + 16 * S, x1 - 16 * S):  # the two mounting pins
            d.ellipse((px - 4 * S, (y0 + y1) // 2 - 4 * S, px + 4 * S, (y0 + y1) // 2 + 4 * S), fill=(150, 156, 175, 255))
    return im.resize((w + pad * 2, BAR_H + pad * 2), Image.LANCZOS)


def ball_sprite():
    S = 4
    R = BALL_R
    n = (R * 2 + 4) * S
    y, x = np.mgrid[0:n, 0:n] / S - (R + 2)
    rr = np.sqrt(x * x + y * y) / R
    inside = rr <= 1
    # lit from the top-left: diffuse + a hot specular + a rim
    nx, ny = x / R, y / R
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lx, ly, lz = -0.5, -0.6, 0.62
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    spec = diff ** 40
    base = np.array([255, 40, 40]) * (0.35 + 0.75 * diff[..., None]) + 255 * spec[..., None] * 1.2
    rim = np.clip((rr - 0.82) / 0.18, 0, 1)[..., None] * np.array([255, 150, 120]) * 0.6
    rgb = np.clip(base + rim, 0, 255)
    a = np.clip((1 - rr) * R * S / 1.5, 0, 1) * 255
    img = np.dstack([rgb, a]).astype(np.uint8)
    img[~inside] = 0
    im = Image.fromarray(img, "RGBA")
    return im.resize((R * 2 + 4, R * 2 + 4), Image.LANCZOS)


def background():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    v = 1 - 0.55 * (x ** 2) - 0.2 * (y - 0.5) ** 2
    noise = np.random.default_rng(3).normal(0, 1.5, (H, W))
    rgb = np.stack([8 + 10 * v + noise, 10 + 12 * v + noise, 22 + 26 * v + noise], -1)
    return np.clip(rgb, 0, 255).astype(np.float32)


def outlined(d, xy, text, font, fill, stroke=10, anchor="mt"):
    x, y = xy
    d.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)


def paste(frame, sprite, x, y, alpha=1.0):
    if alpha <= 0.01:
        return
    if alpha < 0.99:
        sprite = sprite.copy()
        sprite.putalpha(sprite.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(sprite, (int(round(x - sprite.width / 2)), int(round(y - sprite.height / 2))))


# ---------------------------------------------------------------- render
def main(spec_path, out_path):
    spec = json.loads(Path(spec_path).read_text())
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    hits, starts, end_t = timeline(spec)
    total = end_t + spec.get("end_card", 2.4)
    xs, ys, ws = layout(hits)
    audio, kicks = synth(spec, hits, starts, total)
    wav = out_path.with_suffix(".wav")
    write_wav(wav, audio)

    songs = spec["songs"]
    cols = [hexrgb(s["colour"]) for s in songs]
    idle, lit = {}, {}
    for i, (_, _, s) in enumerate(hits):
        idle.setdefault((ws[i], s), bar_sprite(ws[i], cols[s], False))
        lit.setdefault((ws[i], s), bar_sprite(ws[i], cols[s], True))
    ball = ball_sprite()
    k_small, k_mid, k_big = blob(5), blob(12), blob(40)
    bg = background()
    f_title = ImageFont.truetype(FONT, 80)
    f_badge = ImageFont.truetype(FONT, 44)
    f_end2 = ImageFont.truetype(FONT, 72)

    sparks = [RNG.normal(0, 1, (16, 2)) * [420, 380] + [0, -520] for _ in hits]
    dust = np.column_stack([RNG.uniform(0, W, 70), RNG.uniform(0, 6000, 70), RNG.uniform(0.25, 0.7, 70),
                            RNG.uniform(1, 3, 70)])

    nf = int(total * FPS)
    ts = np.arange(nf) / FPS
    by = np.array([ball_at(t, hits, xs, ys)[1] for t in ts])
    k = int(FPS * 0.5)
    padded = np.pad(by, (k, k), mode="edge")
    cam = np.convolve(padded, np.ones(2 * k + 1) / (2 * k + 1), mode="valid") - H * BALL_Y

    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-filter_complex",
                           "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)],
                          stdin=subprocess.PIPE)
    hit_t = np.array([h[0] for h in hits])
    kicks = np.array(kicks)
    trail = []
    gh, gw = H // GS, W // GS
    for f in range(nf):
        t = ts[f]
        sec = max([i for i, s0 in enumerate(starts) if t >= s0 - 0.25] or [0])
        col = np.array(cols[sec], dtype=np.float32)
        last = hit_t[hit_t <= t]
        shake = 7 * (1 - (t - last[-1]) / 0.15) if len(last) and t - last[-1] < 0.15 else 0.0
        sx, sy = RNG.uniform(-shake, shake), RNG.uniform(-shake, shake)
        cy = cam[f] + sy
        # background: base, a kick pulse in the tune's colour, scrolling grid, dust
        lk = kicks[kicks <= t]
        pulse = math.exp(-(t - lk[-1]) * 7) if len(lk) else 0
        frame = Image.fromarray((bg + col * (0.05 + 0.08 * pulse)).astype(np.uint8), "RGB").convert("RGBA")
        d = ImageDraw.Draw(frame)
        grid = 120
        off = (cy * 0.5) % grid
        gcol = tuple(int(c * 0.18 + 18) for c in cols[sec]) + (255,)
        for gy in np.arange(-off, H, grid):
            d.line((0, gy, W, gy), fill=gcol, width=2)
        for gx in range(int(sx) % grid, W, grid):
            d.line((gx, 0, gx, H), fill=gcol, width=2)
        for dx_, dy_, depth, size in dust:
            yy = (dy_ - cy * depth) % H
            d.ellipse((dx_ - size, yy - size, dx_ + size, yy + size), fill=(200, 220, 255, int(60 + 80 * depth)))
        glow = np.zeros((gh, gw, 3), np.float32)

        # bars in view
        lo = np.searchsorted(ys, cy - 300)
        hi = np.searchsorted(ys, cy + H + 300)
        for i in range(lo, hi):
            x, y = xs[i] + sx, ys[i] - cy
            s = hits[i][2]
            since = t - hit_t[i]
            key = (ws[i], s)
            add_blob(glow, k_small, x, y, cols[s], 0.25)  # the neon edge glows a little even when idle
            if since >= 0:
                a = math.exp(-since * 2.5)
                paste(frame, lit[key], x, y + (6 * math.exp(-since * 25) if since < 0.2 else 0))
                if since > 0.6:
                    paste(frame, idle[key], x, y, min(1, (since - 0.6) / 1.5) * 0.6)
                add_blob(glow, k_mid, x, y, cols[s], 1.6 * a + 0.3)
                add_blob(glow, k_big, x, y, cols[s], 0.55 * a)  # light spill on the board
                if since < 0.5:  # shockwave ring
                    rr = 40 + since * 520
                    al = int(255 * (1 - since / 0.5))
                    d.ellipse((x - rr, y - rr * 0.55, x + rr, y + rr * 0.55), outline=cols[s] + (al,), width=5)
                if since < 0.7:  # sparks
                    u = since
                    for vx, vy in sparks[i]:
                        px, py = x + vx * u, y + vy * u + 0.5 * 2600 * u * u
                        qx, qy = px - vx * 0.03, py - (vy + 2600 * u) * 0.03
                        al = int(255 * (1 - u / 0.7))
                        d.line((qx, qy, px, py), fill=(255, 255, 255, al), width=4)
                        add_blob(glow, k_small, px, py, cols[s], 0.9 * (1 - u / 0.7))
            else:
                paste(frame, idle[key], x, y)

        # ball: comet trail, glow, squash on impact
        bx, byw = ball_at(t, hits, xs, ys)
        bx += sx
        byy = byw - cy
        trail.append((bx, byw))
        trail = trail[-10:]
        pts = [(tx, tyw - cy) for tx, tyw in trail]
        for j in range(len(pts) - 1):
            al = int(200 * (j + 1) / len(pts))
            d.line((pts[j], pts[j + 1]), fill=(255, 120, 90, al), width=max(int(BALL_R * 1.6 * (j + 1) / len(pts)), 2))
            add_blob(glow, k_mid, pts[j][0], pts[j][1], (255, 70, 50), 0.35 * (j + 1) / len(pts))
        add_blob(glow, k_mid, bx, byy, (255, 80, 60), 1.4)
        sq = 1 - (t - last[-1]) / 0.08 if len(last) and t - last[-1] < 0.08 else 0
        bs = ball
        if sq > 0:
            bs = ball.resize((int(ball.width * (1 + 0.3 * sq)), int(ball.height * (1 - 0.25 * sq))), Image.LANCZOS)
        paste(frame, bs, bx, byy + (ball.height - bs.height) / 2)

        # glow layer: blur, scale up, add
        gl = np.clip(glow, 0, 255).astype(np.uint8)
        gimg = Image.fromarray(gl, "RGB").filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        frame = ImageChops.add(frame.convert("RGB"), gimg).convert("RGBA")
        d = ImageDraw.Draw(frame)

        # words
        outlined(d, (W / 2, 140), "WHICH HIT HITS HARDER?", f_title, (255, 255, 255))
        if t < end_t:
            u = t - (starts[sec] - 0.25)
            fs = ImageFont.truetype(FONT, int(70 * (1 + 0.5 * math.exp(-u * 14))))
            outlined(d, (W / 2, 250), f"{sec + 1} - {songs[sec]['title']}", fs, cols[sec])
            if u < 0.75:  # the big number slams in
                a = int(255 * min(1, (0.75 - u) / 0.3))
                num = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                sz = int(420 * (1 + 1.2 * math.exp(-u * 12)))
                ImageDraw.Draw(num).text((W / 2, H * 0.42), str(sec + 1), font=ImageFont.truetype(FONT, sz),
                                         fill=cols[sec] + (a,), stroke_width=16, stroke_fill=(0, 0, 0, a), anchor="mm")
                frame.alpha_composite(num)
                if u < 0.1:
                    frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - u / 0.1)))))
            d = ImageDraw.Draw(frame)
            for b in range(len(songs)):  # badges at the bottom
                cx = W / 2 + (b - 1) * 250
                on = b == sec
                d.rounded_rectangle((cx - 100, H - 250, cx + 100, H - 160), 26,
                                    fill=cols[b] + (255,) if on else (30, 34, 48, 230), outline=(0, 0, 0, 255), width=6)
                d.text((cx, H - 205), str(b + 1), font=f_badge, fill=(0, 0, 0) if on else (150, 156, 175), anchor="mm")
        else:
            u = t - end_t
            frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(170 * min(1, u / 0.3)))))
            d = ImageDraw.Draw(frame)
            sc = 1 + 0.4 * math.exp(-u * 10)
            outlined(d, (W / 2, H * 0.30), "1, 2 OR 3?", ImageFont.truetype(FONT, int(140 * sc)), (255, 214, 59), 14)
            for b, song in enumerate(songs):
                yb = H * 0.43 + b * 130
                d.rounded_rectangle((W / 2 - 400, yb, W / 2 + 400, yb + 105), 30, fill=cols[b], outline=(0, 0, 0), width=7)
                d.text((W / 2, yb + 52), f"{b + 1}  {song['title']}", font=f_badge, fill=(0, 0, 0), anchor="mm")
            outlined(d, (W / 2, H * 0.43 + 3 * 130 + 40), "COMMENT YOUR PICK!", f_end2, (255, 255, 255))
        ff.stdin.write(frame.convert("RGB").tobytes())
        if f % 120 == 0:
            print(f"  frame {f}/{nf}", flush=True)
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print(out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
