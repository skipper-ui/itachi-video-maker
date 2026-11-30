"""3D musical marble Short (1080x1920) that loops forever: the same tunes and music engine as tools/marble_short.py,
drawn with a perspective camera that looks down a tilted neon board as the ball falls. Bars are solid blocks
(lit top, front and side faces) that cast real shadows on the board; the ball is a shaded sphere with its own
shadow, always drawn on top so the glow never hides it; sparks fly in 3D; neon rails run along both edges.

  python3 tools/marble3d.py projects/shorts/marble/01.json output/shorts/marble/01_3d.mp4
  PREVIEW=0.5,4,9 python3 tools/marble3d.py ...   # only save those seconds as PNGs next to the output

Seamless loop: the three tunes form one cycle, and the board repeats every cycle (same x positions, shifted down by
one cycle's drop). The world is built for three cycles and the clip is cut from the middle one, starting a moment
before tune 1, so its last frame flows straight into its first: after tune 3 the ball drops onto tune 1's first
bar exactly as in the opening. The audio is cut from the same middle cycle, so the reverb and beat carry over too.

World units are the 2D layout's pixels: x to the right, y down the board (gravity), z out of the board toward
the camera. Everything is drawn at 2x and scaled down for smooth edges; glow is added afterwards.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import marble_short as M  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, M.SR
SS = 2                       # supersampling
GS = 4                       # glow layer scale
FONT = M.FONT
DEPTH = 70                   # how far bars stick out of the board
BALL_Z = 38                  # ball centre height above the board
LIGHT = np.array([0.35, 0.55, -1.0])  # direction the light travels (from front-top-left into the board)
LIGHT /= np.linalg.norm(LIGHT)
RAIL_X = (40, 1040)
LEAD = 0.25                  # the clip starts this long before tune 1 (as its number slams in)
RNG = np.random.default_rng(11)


class Camera:
    def __init__(self, pos, target, focal):
        self.c = np.array(pos, float)
        f = np.array(target, float) - self.c
        self.f = f / np.linalg.norm(f)
        r = np.cross(self.f, np.array([0.0, -1.0, 0.0]))
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.focal = focal

    def project(self, p, scale=SS):
        """World points (N,3) -> screen points (N,2) at the given scale, and depth (N,)."""
        p = np.atleast_2d(np.asarray(p, float)) - self.c
        z = np.maximum(p @ self.f, 1.0)
        sx = W * scale / 2 + self.focal * scale * (p @ self.r) / z
        sy = H * scale / 2 - self.focal * scale * (p @ self.u) / z
        return np.column_stack([sx, sy]), z


def shade(colour, normal, ambient=0.38, gain=0.75):
    lam = max(0.0, float(-np.dot(normal, LIGHT)))
    return tuple(int(min(255, c * (ambient + gain * lam))) for c in colour)


def hull(pts):
    pts = sorted(map(tuple, pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def to_board(p):
    """Shadow of world points on the board (z = 0) along the light."""
    p = np.atleast_2d(p)
    return p + LIGHT * (p[:, 2:3] / -LIGHT[2])


def box(x, y, w, h, d):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    return np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0],
                     [x0, y0, d], [x1, y0, d], [x1, y1, d], [x0, y1, d]], float)


FACES = [((4, 5, 6, 7), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)), ((3, 2, 6, 7), (0, 1, 0)),
         ((0, 3, 7, 4), (-1, 0, 0)), ((1, 2, 6, 5), (1, 0, 0))]


def sphere_sprite(R):
    """A shaded red sphere with a thin dark outline, so it stands out from any glow behind it."""
    n = R * 2 + 4
    y, x = np.mgrid[0:n, 0:n] - (R + 2) + 0.5
    rr = np.sqrt(x * x + y * y) / R
    nx, ny = x / R, y / R
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    diff = np.clip(nx * -0.45 + ny * -0.6 + nz * 0.66, 0, 1)
    spec = diff ** 50
    base = np.array([255, 36, 36]) * (0.25 + 0.85 * diff[..., None]) + 255 * spec[..., None] * 1.3
    rgb = np.clip(base, 0, 255)
    edge = np.clip((rr - 0.9) / 0.1, 0, 1)[..., None]
    rgb = rgb * (1 - edge) + np.array([60, 0, 0]) * edge
    a = np.clip((1 - rr) * R / 1.2, 0, 1) * 255
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA")


def looped(spec):
    """Hits, section starts, xs, ys for three back-to-back cycles, the cycle length, and the base hit count."""
    hits, starts, end_t = M.timeline(spec)
    xs, ys, ws = M.layout(hits)
    L = end_t - M.TOP_PAD                       # one cycle: tune 1 start to the next tune 1 start
    dt = hits[0][0] + L - hits[-1][0]
    Y = ys[-1] + min(max((0.5 - M.LIFT) * M.G * dt * dt, M.MIN_DY), M.MAX_DY)   # one cycle's drop
    n = len(hits)
    H3, X3, Y3, W3, S3 = [], [], [], [], []
    for c in range(3):
        for i, (t, m, s) in enumerate(hits):
            H3.append((t + c * L, m, s + 3 * c))
            X3.append(xs[i])
            Y3.append(ys[i] + c * Y)
            W3.append(ws[i])
        S3 += [s0 + c * L for s0 in starts]
    return H3, S3, X3, Y3, W3, L, n


def main(spec_path, out_path):
    spec = json.loads(Path(spec_path).read_text())
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    songs = spec["songs"]
    ns = len(songs)
    hits, starts, xs, ys, ws, L, nbase = looped(spec)
    spec3 = dict(spec, songs=songs * 3)
    t0 = starts[ns] - LEAD                      # the middle cycle, just before tune 1
    nf = int(round(L * FPS))
    audio, kicks = M.synth(spec3, hits, starts, starts[-1] + L)
    a0 = int(round(t0 * SR))
    clip = audio[a0:a0 + int(round(nf / FPS * SR))]
    wav = out_path.with_suffix(".wav")
    M.write_wav(wav, clip / max(np.abs(clip).max(), 1e-6) * 0.85)
    cols = [M.hexrgb(s["colour"]) for s in songs]

    ball_big = sphere_sprite(160)
    k_small, k_mid, k_big = M.blob(5), M.blob(12), M.blob(38)
    f_title = ImageFont.truetype(FONT, 80)
    f_badge = ImageFont.truetype(FONT, 44)
    f_cta = ImageFont.truetype(FONT, 54)
    base_sparks = [np.column_stack([RNG.normal(0, 380, 18), RNG.normal(-480, 300, 18), RNG.uniform(80, 520, 18)])
                   for _ in range(nbase)]
    yy = np.linspace(0, 1, H * SS)[:, None]
    sky = np.dstack([6 + 8 * yy, 8 + 10 * yy, 18 + 22 * yy]) * np.ones((1, W * SS, 1))
    sky = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8), "RGB")

    # ball path and a smoothed camera, computed with margins so the smoothing also wraps cleanly
    k = int(FPS * 0.6)
    TR = 10
    ts_all = t0 + (np.arange(-k - TR, nf + k) / FPS)
    bpos = np.array([M.ball_at(t, hits, xs, ys) for t in ts_all])

    def smooth(a):
        return np.convolve(a, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    cam_y = smooth(bpos[:, 1])                  # aligned with frames -TR .. nf-1
    cam_x = W / 2 + 0.35 * (smooth(bpos[:, 0]) - W / 2)

    preview = [int(float(v) * FPS) for v in os.environ.get("PREVIEW", "").split(",") if v]
    ff = None
    if not preview:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-i", str(wav), "-filter_complex",
                               "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_path)],
                              stdin=subprocess.PIPE)
    hit_t = np.array([h[0] for h in hits])
    kicks = np.array(kicks)
    ys_arr = np.array(ys)
    ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    trail = [np.array([*bpos[k + j], BALL_Z]) for j in range(TR)]   # the frames just before the clip
    for fi in range(nf):
        t = t0 + fi / FPS
        ball_w = np.array([*M.ball_at(t, hits, xs, ys), BALL_Z])
        trail = (trail + [ball_w])[-TR:]
        if preview and fi not in preview:
            continue
        sec_g = max(i for i, s0 in enumerate(starts) if t >= s0 - LEAD)
        sec = sec_g % ns
        col = cols[sec]
        last = hit_t[hit_t <= t]
        since_hit = t - last[-1] if len(last) else 9
        shake = 9 * (1 - since_hit / 0.15) if since_hit < 0.15 else 0
        cy, cx = cam_y[fi + TR], cam_x[fi + TR] + 40 * math.sin(2 * math.pi * fi / nf * 2)
        cam = Camera((cx + RNG.uniform(-shake, shake), cy - 560 + RNG.uniform(-shake, shake), 1250),
                     (cx * 0.85 + W / 2 * 0.15, cy + 120, 0), 1850)
        lk = kicks[kicks <= t]
        pulse = math.exp(-(t - lk[-1]) * 7) if len(lk) else 0

        frame = sky.copy()
        d = ImageDraw.Draw(frame, "RGBA")
        y_near, y_far = cy - 1100, cy + 4200
        quad, _ = cam.project([[RAIL_X[0] - 300, y_near, 0], [RAIL_X[1] + 300, y_near, 0],
                               [RAIL_X[1] + 300, y_far, 0], [RAIL_X[0] - 300, y_far, 0]])
        d.polygon([tuple(p) for p in quad], fill=tuple(int(14 + c * (0.07 + 0.08 * pulse)) for c in col))
        gcol = tuple(int(c * 0.28 + 20) for c in col) + (255,)
        g0 = math.floor(y_near / 120) * 120
        for gy in np.arange(g0, y_far, 120):
            p, _ = cam.project([[RAIL_X[0] - 300, gy, 0], [RAIL_X[1] + 300, gy, 0]])
            d.line([tuple(p[0]), tuple(p[1])], fill=gcol, width=2 * SS)
        for gx in range(RAIL_X[0] - 280, RAIL_X[1] + 300, 120):
            p, _ = cam.project([[gx, y_near, 0], [gx, y_far, 0]])
            d.line([tuple(p[0]), tuple(p[1])], fill=gcol, width=2 * SS)

        # shadows (blurred, multiplied onto the board)
        vis = np.nonzero((ys_arr > y_near) & (ys_arr < y_far))[0]
        shadow = Image.new("L", (W * SS // 2, H * SS // 2), 0)
        sd = ImageDraw.Draw(shadow)
        for i in vis:
            sp, _ = cam.project(to_board(box(xs[i], ys[i], ws[i], M.BAR_H, DEPTH)))
            sd.polygon([(p[0] / 2, p[1] / 2) for p in hull(sp)], fill=200)
        ring = to_board(np.column_stack([ball_w[0] + M.BALL_R * np.cos(ang), ball_w[1] + M.BALL_R * np.sin(ang),
                                         np.full(20, BALL_Z)]))
        rp, _ = cam.project(ring)
        sd.polygon([tuple(p / 2) for p in rp], fill=210)
        shadow = shadow.filter(ImageFilter.GaussianBlur(7)).resize(frame.size, Image.BILINEAR)
        frame = Image.composite(Image.new("RGB", frame.size, (0, 0, 0)), frame, shadow)
        d = ImageDraw.Draw(frame, "RGBA")

        glow = np.zeros((H // GS, W // GS, 3), np.float32)
        for rx in RAIL_X:  # neon rails
            p, _ = cam.project([[rx, y_near, 30], [rx, y_far, 30]])
            d.line([tuple(p[0]), tuple(p[1])], fill=tuple(int(c * 0.9) for c in col) + (255,), width=7 * SS)
            d.line([tuple(p[0]), tuple(p[1])], fill=(255, 255, 255, 200), width=2 * SS)
            for gy in np.arange(g0, y_far, 240):
                q, _ = cam.project([[rx, gy, 0], [rx, gy, 30]])
                d.line([tuple(q[0]), tuple(q[1])], fill=(90, 96, 120, 255), width=4 * SS)
                M.add_blob(glow, k_small, q[1][0] / SS, q[1][1] / SS, col, 0.35)

        # bars, far to near
        order = sorted(vis, key=lambda i: -cam.project([[xs[i], ys[i], DEPTH / 2]])[1][0])
        for i in order:
            depth = cam.project([[xs[i], ys[i], DEPTH / 2]])[1][0]
            fog = max(0.35, min(1.0, 1.45 - depth / 5200))
            s = hits[i][2] % ns
            since = t - hit_t[i]
            bob = 8 * math.exp(-since * 25) if 0 <= since < 0.25 else 0
            verts = box(xs[i], ys[i] + bob, ws[i], M.BAR_H, DEPTH)
            sp, _ = cam.project(verts)
            done = since >= 0
            litk = math.exp(-since * 2.2) if done else 0
            body = tuple(int(c * (0.55 + 0.45 * litk) + 255 * 0.25 * litk) for c in cols[s]) if done else (52, 56, 72)
            faces = []
            for idx, n in FACES:
                n = np.array(n, float)
                centre = verts[list(idx)].mean(0)
                if np.dot(centre - cam.c, n) < 0:
                    faces.append((cam.project([centre])[1][0], idx, n))
            for _, idx, n in sorted(faces, key=lambda f: -f[0]):
                c = tuple(int(v * fog) for v in shade(body, n, ambient=0.55 if done else 0.45))
                poly = [tuple(sp[j]) for j in idx]
                d.polygon(poly, fill=c)
                edge = (255, 255, 255, int(200 * fog)) if done else tuple(int(v * fog) for v in cols[s]) + (255,)
                d.line(poly + [poly[0]], fill=edge, width=2 * SS)
            cx_, cy_ = sp[4:].mean(0) / SS
            M.add_blob(glow, k_small, cx_, cy_, cols[s], 0.3 * fog)
            if done:
                M.add_blob(glow, k_mid, cx_, cy_, cols[s], (0.9 * litk + 0.3) * fog)
                M.add_blob(glow, k_big, cx_, cy_, cols[s], 0.4 * litk * fog)
                if since < 0.5:  # shockwave on the board
                    rr = 50 + since * 560
                    ring = np.column_stack([xs[i] + rr * np.cos(ang), ys[i] + rr * np.sin(ang) * 0.8, np.full(20, 2.0)])
                    rp, _ = cam.project(ring)
                    d.line([tuple(p) for p in rp] + [tuple(rp[0])], fill=cols[s] + (int(255 * (1 - since / 0.5)),),
                           width=4 * SS)
                if since < 0.75:  # 3D sparks
                    v = base_sparks[i % nbase]
                    p0 = np.array([xs[i], ys[i] - M.BAR_H / 2, DEPTH])
                    pos = p0 + v * since + np.array([0, 0.5 * 2600 * since ** 2, 0])
                    tail = pos - (v + np.array([0, 2600 * since, 0])) * 0.03
                    pp, _ = cam.project(pos)
                    tp, _ = cam.project(tail)
                    al = int(255 * (1 - since / 0.75))
                    for a_, b_ in zip(tp, pp):
                        d.line([tuple(a_), tuple(b_)], fill=(255, 255, 255, al), width=3 * SS)
                        M.add_blob(glow, k_small, b_[0] / SS, b_[1] / SS, cols[s], 0.6 * (1 - since / 0.75))
        # a soft halo under the ball (the ball itself is drawn after the glow)
        bc, bz = cam.project([ball_w], scale=1)
        M.add_blob(glow, k_mid, bc[0][0], bc[0][1], (255, 60, 40), 0.6)

        frame = frame.reduce(SS)
        gl = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(3))
        frame = ImageChops.add(frame, gl.resize((W, H), Image.BILINEAR)).convert("RGBA")
        d = ImageDraw.Draw(frame, "RGBA")
        # the ball on top of everything: comet trail, then the sphere (squashed just after a hit)
        tp, tz = cam.project(np.array(trail), scale=1)
        for j in range(len(tp) - 1):
            a = (j + 1) / len(tp)
            d.line([tuple(tp[j]), tuple(tp[j + 1])], fill=(255, 150, 120, int(170 * a)),
                   width=max(int(M.BALL_R * 1.3 * a * cam.focal / tz[j]), 2))
        r = M.BALL_R * cam.focal / bz[0]
        sq = 1 - since_hit / 0.08 if since_hit < 0.08 else 0
        spr = ball_big.resize((max(int(2 * r * (1 + 0.3 * sq)), 2), max(int(2 * r * (1 - 0.25 * sq)), 2)), Image.LANCZOS)
        frame.alpha_composite(spr, (int(bc[0][0] - spr.width / 2), int(bc[0][1] - spr.height / 2 + r * 0.25 * sq)))

        # words: title, tune name (pops in), the number slam, the question and the badges
        top = Image.new("RGBA", (W, 380), (0, 0, 0, 0))
        ImageDraw.Draw(top).rectangle((0, 0, W, 380), fill=(0, 0, 0, 90))
        frame.alpha_composite(top.filter(ImageFilter.GaussianBlur(30)), (0, 0))
        d = ImageDraw.Draw(frame)
        M.outlined(d, (W / 2, 140), "WHICH HIT HITS HARDER?", f_title, (255, 255, 255))
        u = t - (starts[sec_g] - LEAD)
        fs = ImageFont.truetype(FONT, int(70 * (1 + 0.5 * math.exp(-u * 14))))
        M.outlined(d, (W / 2, 250), f"{sec + 1} - {songs[sec]['title']}", fs, col)
        if u < 0.75:
            a = int(255 * min(1, (0.75 - u) / 0.3))
            num = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sz = int(420 * (1 + 1.2 * math.exp(-u * 12)))
            ImageDraw.Draw(num).text((W / 2, H * 0.42), str(sec + 1), font=ImageFont.truetype(FONT, sz),
                                     fill=col + (a,), stroke_width=16, stroke_fill=(0, 0, 0, a), anchor="mm")
            frame.alpha_composite(num)
        d = ImageDraw.Draw(frame)
        M.outlined(d, (W / 2, H - 360), "COMMENT 1, 2 OR 3!", f_cta, (255, 214, 59), 9)
        for b in range(ns):
            bxc = W / 2 + (b - (ns - 1) / 2) * 250
            on = b == sec
            d.rounded_rectangle((bxc - 100, H - 250, bxc + 100, H - 160), 26,
                                fill=cols[b] + (255,) if on else (30, 34, 48, 230), outline=(0, 0, 0, 255), width=6)
            d.text((bxc, H - 205), str(b + 1), font=f_badge, fill=(0, 0, 0) if on else (150, 156, 175), anchor="mm")
        if preview:
            frame.convert("RGB").save(out_path.with_name(f"preview_{fi}.png"))
            continue
        ff.stdin.write(frame.convert("RGB").tobytes())
        if fi % 120 == 0:
            print(f"  frame {fi}/{nf}", flush=True)
    if ff:
        ff.stdin.close()
        ff.wait()
    wav.unlink()
    print(out_path, f"{nf / FPS:.2f}s loop")


if __name__ == "__main__":
    main(*sys.argv[1:3])
