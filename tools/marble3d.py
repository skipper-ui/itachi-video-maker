"""3D version of the musical marble Short (1080x1920): the same tunes, timing and music as tools/marble_short.py,
drawn with a perspective camera that looks down a tilted neon board as the ball falls. Bars are solid blocks
(lit top, front and side faces) that cast real shadows on the board; the ball is a shaded sphere with its own
shadow; sparks fly in 3D; neon rails run along both edges; the camera follows and sways with the ball.

  python3 tools/marble3d.py projects/shorts/marble/01.json output/shorts/marble/01_3d.mp4

World units are the 2D layout's pixels: x to the right, y down the board (gravity), z out of the board toward
the camera. Everything is drawn at 2x and scaled down for smooth edges; glow is added afterwards.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import marble_short as M  # noqa: E402

W, H, FPS = 1080, 1920, 30
SS = 2                       # supersampling
GS = 4                       # glow layer scale
FONT = M.FONT
DEPTH = 70                   # how far bars stick out of the board
BALL_Z = 38                  # ball centre height above the board
LIGHT = np.array([0.35, 0.55, -1.0])  # direction the light travels (from front-top-left into the board)
LIGHT /= np.linalg.norm(LIGHT)
RAIL_X = (40, 1040)
RNG = np.random.default_rng(11)


class Camera:
    def __init__(self, pos, target, focal):
        self.c = np.array(pos, float)
        f = np.array(target, float) - self.c
        self.f = f / np.linalg.norm(f)
        up = np.array([0.0, -1.0, 0.0])
        r = np.cross(self.f, up)
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.focal = focal

    def project(self, p):
        """World points (N,3) -> screen points (N,2) at SS scale, and depth (N,)."""
        p = np.atleast_2d(np.asarray(p, float)) - self.c
        z = p @ self.f
        x = p @ self.r
        y = p @ self.u
        z = np.maximum(z, 1.0)
        sx = W * SS / 2 + self.focal * SS * x / z
        sy = H * SS / 2 - self.focal * SS * y / z
        return np.column_stack([sx, sy]), z


def shade(colour, normal, ambient=0.38, gain=0.75):
    lam = max(0.0, float(-np.dot(normal, LIGHT)))
    k = ambient + gain * lam
    return tuple(int(min(255, c * k)) for c in colour)


def hull(pts):
    pts = sorted(map(tuple, pts))
    if len(pts) <= 2:
        return pts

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
    k = p[:, 2:3] / -LIGHT[2]
    return p + LIGHT * k


def box(x, y, w, h, d):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    return np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0],
                     [x0, y0, d], [x1, y0, d], [x1, y1, d], [x0, y1, d]], float)


# faces: vertex indices and outward normal
FACES = [((4, 5, 6, 7), (0, 0, 1)),    # front
         ((0, 1, 5, 4), (0, -1, 0)),   # top
         ((3, 2, 6, 7), (0, 1, 0)),    # bottom
         ((0, 3, 7, 4), (-1, 0, 0)),   # left
         ((1, 2, 6, 5), (1, 0, 0))]    # right


def sphere_sprite(R):
    n = R * 2 + 4
    y, x = np.mgrid[0:n, 0:n] - (R + 2) + 0.5
    rr = np.sqrt(x * x + y * y) / R
    nx, ny = x / R, y / R
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lx, ly, lz = -0.45, -0.6, 0.66
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    spec = diff ** 50
    base = np.array([255, 36, 36]) * (0.25 + 0.85 * diff[..., None]) + 255 * spec[..., None] * 1.3
    rim = np.clip((rr - 0.8) / 0.2, 0, 1)[..., None] * np.array([255, 170, 140]) * 0.55
    rgb = np.clip(base + rim, 0, 255)
    a = np.clip((1 - rr) * R / 1.2, 0, 1) * 255
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA")


def outlined(d, xy, text, font, fill, stroke=10, anchor="mt"):
    M.outlined(d, xy, text, font, fill, stroke, anchor)


def main(spec_path, out_path):
    spec = json.loads(Path(spec_path).read_text())
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    hits, starts, end_t = M.timeline(spec)
    total = end_t + spec.get("end_card", 2.4)
    xs, ys, ws = M.layout(hits)
    audio, kicks = M.synth(spec, hits, starts, total)
    wav = out_path.with_suffix(".wav")
    M.write_wav(wav, audio)
    songs = spec["songs"]
    cols = [M.hexrgb(s["colour"]) for s in songs]

    ball_big = sphere_sprite(160)
    k_small, k_mid, k_big = M.blob(5), M.blob(12), M.blob(38)
    f_title = ImageFont.truetype(FONT, 80)
    f_badge = ImageFont.truetype(FONT, 44)
    f_end2 = ImageFont.truetype(FONT, 72)
    sparks = [np.column_stack([RNG.normal(0, 380, 18), RNG.normal(-480, 300, 18), RNG.uniform(80, 520, 18)])
              for _ in hits]
    # screen-space backdrop (what is seen past the board's far end) and the board's base tint
    yy = np.linspace(0, 1, H * SS)[:, None]
    sky = np.clip(np.dstack([6 + 8 * yy + 0 * yy, 8 + 10 * yy, 18 + 22 * yy]) * np.ones((1, W * SS, 1)), 0, 255)
    sky = Image.fromarray(sky.astype(np.uint8), "RGB")

    nf = int(total * FPS)
    ts = np.arange(nf) / FPS
    bpos = np.array([M.ball_at(t, hits, xs, ys) for t in ts])
    k = int(FPS * 0.6)

    def smooth(a):
        p = np.pad(a, (k, k), mode="edge")
        return np.convolve(p, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    cam_y = smooth(bpos[:, 1])
    cam_x = W / 2 + 0.35 * (smooth(bpos[:, 0]) - W / 2)

    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-filter_complex",
                           "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)],
                          stdin=subprocess.PIPE)
    hit_t = np.array([h[0] for h in hits])
    kicks = np.array(kicks)
    trail = []
    ys_arr = np.array(ys)
    import os
    preview = [int(float(v) * FPS) for v in os.environ.get("PREVIEW", "").split(",") if v]
    for fi in range(nf):
        if preview and fi not in preview:
            continue
        t = ts[fi]
        sec = max([i for i, s0 in enumerate(starts) if t >= s0 - 0.25] or [0])
        col = cols[sec]
        last = hit_t[hit_t <= t]
        since_hit = t - last[-1] if len(last) else 9
        shake = 9 * (1 - since_hit / 0.15) if since_hit < 0.15 else 0
        sway = 40 * math.sin(t * 0.9)
        cy, cx = cam_y[fi], cam_x[fi] + sway
        cam = Camera((cx + RNG.uniform(-shake, shake), cy - 560 + RNG.uniform(-shake, shake), 1250),
                     (cx * 0.85 + W / 2 * 0.15, cy + 120, 0), 1850)
        lk = kicks[kicks <= t]
        pulse = math.exp(-(t - lk[-1]) * 7) if len(lk) else 0

        frame = sky.copy()
        d = ImageDraw.Draw(frame, "RGBA")
        # the board: a big quad from the camera's feet to far ahead, tinted by the tune, pulsing on kicks
        y_near, y_far = cy - 1100, cy + 4200
        quad, _ = cam.project([[RAIL_X[0] - 300, y_near, 0], [RAIL_X[1] + 300, y_near, 0],
                               [RAIL_X[1] + 300, y_far, 0], [RAIL_X[0] - 300, y_far, 0]])
        base = tuple(int(14 + c * (0.07 + 0.08 * pulse)) for c in col)
        d.polygon([tuple(p) for p in quad], fill=base)
        # perspective grid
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
        bx, byw = M.ball_at(t, hits, xs, ys)
        ball_w = np.array([bx, byw, BALL_Z])
        bs_c, _ = cam.project(to_board(ball_w))
        ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        ring = to_board(np.column_stack([bx + M.BALL_R * np.cos(ang), byw + M.BALL_R * np.sin(ang), np.full(20, BALL_Z)]))
        rp, _ = cam.project(ring)
        sd.polygon([tuple(p / 2) for p in rp], fill=210)
        shadow = shadow.filter(ImageFilter.GaussianBlur(7)).resize(frame.size, Image.BILINEAR)
        frame = Image.composite(Image.new("RGB", frame.size, (0, 0, 0)), frame, shadow)
        d = ImageDraw.Draw(frame, "RGBA")

        # neon rails along both edges (posts and a glowing strip)
        glow_pts = []
        for rx in RAIL_X:
            p, _ = cam.project([[rx, y_near, 30], [rx, y_far, 30]])
            d.line([tuple(p[0]), tuple(p[1])], fill=tuple(int(c * 0.9) for c in col) + (255,), width=7 * SS)
            d.line([tuple(p[0]), tuple(p[1])], fill=(255, 255, 255, 200), width=2 * SS)
            for gy in np.arange(g0, y_far, 240):
                q, _ = cam.project([[rx, gy, 0], [rx, gy, 30]])
                d.line([tuple(q[0]), tuple(q[1])], fill=(90, 96, 120, 255), width=4 * SS)
                glow_pts.append((q[1] / SS, 0.35))

        # draw list: bars and ball, far to near
        items = []
        for i in vis:
            _, dz = cam.project([[xs[i], ys[i], DEPTH / 2]])
            items.append((dz[0], "bar", i))
        _, bz = cam.project([ball_w])
        items.append((bz[0] - 1, "ball", -1))
        items.sort(key=lambda it: -it[0])
        glow = np.zeros((H // GS, W // GS, 3), np.float32)
        for gp, amt in glow_pts:
            M.add_blob(glow, k_small, gp[0], gp[1], col, amt)
        for depth, kind, i in items:
            fog = max(0.35, min(1.0, 1.45 - depth / 5200))
            if kind == "bar":
                s = hits[i][2]
                since = t - hit_t[i]
                bob = 8 * math.exp(-since * 25) if 0 <= since < 0.25 else 0
                verts = box(xs[i], ys[i] + bob, ws[i], M.BAR_H, DEPTH)
                sp, _ = cam.project(verts)
                litk = math.exp(-since * 2.2) if since >= 0 else 0
                done = since >= 0
                if done:
                    body = tuple(int(c * (0.55 + 0.45 * litk) + 255 * 0.25 * litk) for c in cols[s])
                else:
                    body = (52, 56, 72)
                faces = []
                for idx, n in FACES:
                    n = np.array(n, float)
                    centre = verts[list(idx)].mean(0)
                    if np.dot(centre - cam.c, n) >= 0:  # facing away
                        continue
                    _, fz = cam.project([centre])
                    faces.append((fz[0], idx, n))
                faces.sort(key=lambda f: -f[0])
                for _, idx, n in faces:
                    c = shade(body, n, ambient=0.55 if done else 0.45)
                    c = tuple(int(v * fog) for v in c)
                    poly = [tuple(sp[j]) for j in idx]
                    d.polygon(poly, fill=c)
                    edge = (255, 255, 255, int(200 * fog)) if done else tuple(int(v * fog) for v in cols[s]) + (255,)
                    d.line(poly + [poly[0]], fill=edge, width=2 * SS)
                cx_, cy_ = sp[4:].mean(0) / SS
                M.add_blob(glow, k_small, cx_, cy_, cols[s], 0.3 * fog)
                if done:
                    M.add_blob(glow, k_mid, cx_, cy_, cols[s], (1.5 * litk + 0.35) * fog)
                    M.add_blob(glow, k_big, cx_, cy_, cols[s], 0.6 * litk * fog)
                    if since < 0.5:  # shockwave on the board
                        rr = 50 + since * 560
                        ring = np.column_stack([xs[i] + rr * np.cos(ang), ys[i] + rr * np.sin(ang) * 0.8,
                                                np.full(20, 2.0)])
                        rp, _ = cam.project(ring)
                        al = int(255 * (1 - since / 0.5))
                        d.line([tuple(p) for p in rp] + [tuple(rp[0])], fill=cols[s] + (al,), width=4 * SS)
                    if since < 0.75:  # 3D sparks
                        u = since
                        v = sparks[i]
                        p0 = np.array([xs[i], ys[i] - M.BAR_H / 2, DEPTH])
                        pos = p0 + v * u + np.array([0, 0.5 * 2600 * u * u, 0])
                        tail = pos - (v + np.array([0, 2600 * u, 0])) * 0.03
                        pp, _ = cam.project(pos)
                        tp, _ = cam.project(tail)
                        al = int(255 * (1 - u / 0.75))
                        for a_, b_ in zip(tp, pp):
                            d.line([tuple(a_), tuple(b_)], fill=(255, 255, 255, al), width=3 * SS)
                            M.add_blob(glow, k_small, b_[0] / SS, b_[1] / SS, cols[s], 0.8 * (1 - u / 0.75))
            else:
                # comet trail
                trail.append(ball_w.copy())
                trail[:] = trail[-10:]
                tp, _ = cam.project(np.array(trail))
                for j in range(len(tp) - 1):
                    a = (j + 1) / len(tp)
                    d.line([tuple(tp[j]), tuple(tp[j + 1])], fill=(255, 130, 100, int(190 * a)),
                           width=max(int(M.BALL_R * 1.4 * a * SS * cam.focal / depth), 2))
                    M.add_blob(glow, k_mid, tp[j][0] / SS, tp[j][1] / SS, (255, 70, 50), 0.3 * a)
                c, _ = cam.project([ball_w])
                r = M.BALL_R * cam.focal * SS / depth
                sq = 1 - since_hit / 0.08 if since_hit < 0.08 else 0
                spr = ball_big.resize((max(int(2 * r * (1 + 0.3 * sq)), 2), max(int(2 * r * (1 - 0.25 * sq)), 2)),
                                      Image.LANCZOS)
                frame.paste(spr, (int(c[0][0] - spr.width / 2), int(c[0][1] - spr.height / 2 + r * 0.25 * sq)), spr)
                M.add_blob(glow, k_mid, c[0][0] / SS, c[0][1] / SS, (255, 80, 60), 1.5)
                d = ImageDraw.Draw(frame, "RGBA")

        frame = frame.reduce(SS)
        gl = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(3))
        frame = ImageChops.add(frame, gl.resize((W, H), Image.BILINEAR)).convert("RGBA")
        d = ImageDraw.Draw(frame)
        # top shade so the words read
        top = Image.new("RGBA", (W, 380), (0, 0, 0, 0))
        ImageDraw.Draw(top).rectangle((0, 0, W, 380), fill=(0, 0, 0, 90))
        frame.alpha_composite(top.filter(ImageFilter.GaussianBlur(30)), (0, 0))
        d = ImageDraw.Draw(frame)
        outlined(d, (W / 2, 140), "WHICH HIT HITS HARDER?", f_title, (255, 255, 255))
        if t < end_t:
            u = t - (starts[sec] - 0.25)
            fs = ImageFont.truetype(FONT, int(70 * (1 + 0.5 * math.exp(-u * 14))))
            outlined(d, (W / 2, 250), f"{sec + 1} - {songs[sec]['title']}", fs, col)
            if u < 0.75:
                a = int(255 * min(1, (0.75 - u) / 0.3))
                num = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                sz = int(420 * (1 + 1.2 * math.exp(-u * 12)))
                ImageDraw.Draw(num).text((W / 2, H * 0.42), str(sec + 1), font=ImageFont.truetype(FONT, sz),
                                         fill=col + (a,), stroke_width=16, stroke_fill=(0, 0, 0, a), anchor="mm")
                frame.alpha_composite(num)
                if u < 0.1:
                    frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - u / 0.1)))))
            d = ImageDraw.Draw(frame)
            for b in range(len(songs)):
                bxc = W / 2 + (b - 1) * 250
                on = b == sec
                d.rounded_rectangle((bxc - 100, H - 250, bxc + 100, H - 160), 26,
                                    fill=cols[b] + (255,) if on else (30, 34, 48, 230), outline=(0, 0, 0, 255), width=6)
                d.text((bxc, H - 205), str(b + 1), font=f_badge, fill=(0, 0, 0) if on else (150, 156, 175), anchor="mm")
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
        if preview:
            frame.convert("RGB").save(out_path.with_name(f"preview_{fi}.png"))
            continue
        ff.stdin.write(frame.convert("RGB").tobytes())
        if fi % 120 == 0:
            print(f"  frame {fi}/{nf}", flush=True)
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print(out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
