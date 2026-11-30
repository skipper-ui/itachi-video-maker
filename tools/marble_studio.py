"""Musical marble Short in a calm "studio" 3D style (1080x1920, seamless loop): a matte blue-gray wall lit by a low
sun from the right, so everything casts long soft shadows down to the left. Dark metal pucks and black domino
blocks stand off the wall on thin chrome pins, each turned so the ball really bounces off its face; long hops ride
along a chrome double-wire rail. The piece that is hit flashes the tune's colour and fades back to dark metal. The
ball is a small glowing red marble. Plain white title text with a soft shadow, nothing else on screen.

  python3 tools/marble_studio.py projects/shorts/marble/01.json output/shorts/marble/01_studio.mp4
  PREVIEW=0.5,4,9 python3 tools/marble_studio.py ...   # only save those seconds as PNGs next to the output

Same music engine, timing and loop as tools/marble3d.py (the clip is cut from the middle of three cycles, so its
end flows into its start). Tune 1 uses pucks, tune 2 domino blocks, tune 3 alternates.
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
import marble3d as T  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, M.SR
SS = 2
GS = 4
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
LIGHT = np.array([-0.8, 0.32, -0.3])     # low sun from the right: long shadows down-left
LIGHT /= np.linalg.norm(LIGHT)
BR = 24                                  # drawn ball radius
BALL_Z = 80
PUCK_R, PUCK_T = 44, 20
BLOCK = (112, 40, 28)                     # length, height, thickness
METAL = np.array([58, 60, 70], float)
WALL_TOP, WALL_BOT = np.array([142, 156, 178]), np.array([104, 118, 142])
RAIL_DT = 0.47                           # hops at least this long ride a rail
LEAD = 0.25
RNG = np.random.default_rng(5)


def norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def lambert(n):
    return max(0.0, float(-np.dot(n, LIGHT)))


def shadow_of(p):
    p = np.atleast_2d(p)
    return p + LIGHT * (p[:, 2:3] / -LIGHT[2])


def hop_velocity(hits, xs, ys, i):
    """Ball velocity leaving hit i (towards i+1) and arriving at hit i (from i-1)."""
    top = lambda j: np.array([xs[j], ys[j] - M.BAR_H / 2 - M.BALL_R])
    out = inn = None
    if i + 1 < len(hits):
        d = hits[i + 1][0] - hits[i][0]
        a, b = top(i), top(i + 1)
        out = np.array([(b[0] - a[0]) / d, (b[1] - a[1] - 0.5 * M.G * d * d) / d])
    if i > 0:
        d = hits[i][0] - hits[i - 1][0]
        a, b = top(i - 1), top(i)
        vy0 = (b[1] - a[1] - 0.5 * M.G * d * d) / d
        inn = np.array([(b[0] - a[0]) / d, vy0 + M.G * d])
    return out if out is not None else np.array([200.0, -600.0]), inn if inn is not None else np.array([0.0, 800.0])


def bezier(A, C1, C2, B, u):
    v = 1 - u
    return (v ** 3) * A + 3 * v * v * u * C1 + 3 * v * u * u * C2 + (u ** 3) * B


class BallPath:
    """The ball's centre over time. Normal hops are the ballistic arcs of marble_short; long sideways hops inside a
    tune become a ride along a wavy chrome ramp instead: the ball rolls down the rail, speeding up, and comes off
    its end onto the next piece exactly on the note."""

    def __init__(self, hits, xs, ys):
        self.hits, self.xs, self.ys = hits, xs, ys
        self.t = np.array([h[0] for h in hits])
        self.rail = {}
        self._side = {}
        for i in range(len(hits) - 1):
            d = hits[i + 1][0] - hits[i][0]
            A, B = self.top(i), self.top(i + 1)
            dx, dy = B - A
            if hits[i][2] != hits[i + 1][2]:
                # between two tunes: a long sweeping rail out to the side and back, instead of a big jump
                side = 1 if A[0] < W / 2 else -1
                C1 = A + np.array([side * 520, 140])
                C2 = B + np.array([side * 520 - dx * 0.3, -260])
                self.rail[i] = (A, C1, C2, B, d)
                continue
            if d < RAIL_DT or abs(dx) < 120:
                continue
            C1 = A + np.array([dx * 0.45, 40 + 0.08 * dy])
            C2 = B + np.array([-dx * 0.25, -max(dy * 0.35, 90)])
            self.rail[i] = (A, C1, C2, B, d)

    def top(self, i):
        return np.array([self.xs[i], self.ys[i] - M.BAR_H / 2 - M.BALL_R])

    def on_curve(self, i, u):
        A, C1, C2, B, d = self.rail[i]
        p = bezier(A, C1, C2, B, u)
        e = 1e-3
        tg = norm(bezier(A, C1, C2, B, min(u + e, 1)) - bezier(A, C1, C2, B, max(u - e, 0)))
        nrm = np.array([-tg[1], tg[0]]) * self.side(i)   # one fixed side per rail, so the wires never jump across
        return p - nrm * 22 * math.sin(2 * math.pi * u) * math.sin(math.pi * u), nrm   # a gentle wave

    def side(self, i):
        """Which side of the path the wires go on: the side that is mostly below the ball over the whole rail."""
        if i not in self._side:
            A, C1, C2, B, _ = self.rail[i]
            tot = 0.0
            for u in np.linspace(0.02, 0.98, 50):
                tg = norm(bezier(A, C1, C2, B, min(u + 1e-3, 1)) - bezier(A, C1, C2, B, u - 1e-3))
                tot += tg[0]              # (-tg[1], tg[0]) . (0, 1)
            self._side[i] = 1 if tot >= 0 else -1
        return self._side[i]

    def __call__(self, t):
        i = int(np.searchsorted(self.t, t, side="right")) - 1
        if i in self.rail:
            tau = (t - self.t[i]) / self.rail[i][4]
            return self.on_curve(i, 0.3 * tau + 0.7 * tau * tau)[0]
        return np.array(M.ball_at(t, self.hits, self.xs, self.ys))

    def wires(self, i):
        """The two chrome wires under the ball for rail i (2, N, 3) - the ball sits in the groove between them."""
        out = []
        for u in np.linspace(0.06, 0.95, 80):
            p, nrm = self.on_curve(i, u)
            q = p + nrm * BR * 0.72
            out.append([[q[0], q[1], BALL_Z - BR * 0.68], [q[0], q[1], BALL_Z + BR * 0.68]])
        return np.array(out).transpose(1, 0, 2)


def press(since):
    """How far (px) a piece is pushed in after being hit: a quick key-press down, then a springy return."""
    if since < 0:
        return 0.0
    if since < 0.035:
        return 14 * since / 0.035
    u = since - 0.035
    return 14 * math.exp(-u * 10) * math.cos(u * 16) if u < 0.6 else 0.0


def puck_mesh(c, a):
    """Faces (vertices, normal) of a short cylinder at c with axis a."""
    u = norm(np.cross(a, [0, 0, 1.0]))
    v = np.cross(a, u)
    ang = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    ring = np.array([math.cos(t) * u + math.sin(t) * v for t in ang]) * PUCK_R
    f = c + a * PUCK_T / 2 + ring
    b = c - a * PUCK_T / 2 + ring
    faces = [(f, a, "cap"), (b[::-1], -a, "back")]
    for j in range(len(ang)):
        k = (j + 1) % len(ang)
        n = norm(ring[j] + ring[k])
        faces.append((np.array([f[j], f[k], b[k], b[j]]), n, "side"))
    return faces


def block_mesh(c, a):
    u = norm(np.cross(a, [0, 0, 1.0]))
    v = np.cross(a, u)
    L, Hh, Tt = BLOCK
    corners = {}
    for su in (-1, 1):
        for sv in (-1, 1):
            for sa in (-1, 1):
                corners[(su, sv, sa)] = c + u * su * L / 2 + v * sv * Hh / 2 + a * sa * Tt / 2
    q = lambda *ks: np.array([corners[k] for k in ks])
    return [(q((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), a, "cap"),
            (q((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), -a, "back"),
            (q((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), -v, "side"),
            (q((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), v, "side"),
            (q((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), -u, "side"),
            (q((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), u, "side")]


def ball_sprite(R):
    n = R * 2 + 4
    y, x = np.mgrid[0:n, 0:n] - (R + 2) + 0.5
    rr = np.sqrt(x * x + y * y) / R
    nx, ny = x / R, y / R
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    diff = np.clip(nx * 0.6 + ny * -0.35 + nz * 0.7, 0, 1)        # lit from the right, like the scene
    core = np.exp(-(rr ** 2) / 0.25)[..., None]                    # a warm glowing core
    rgb = (np.array([200, 40, 30]) * (0.45 + 0.6 * diff[..., None]) + np.array([255, 170, 90]) * core * 0.7
           + 255 * (diff ** 60)[..., None])
    a = np.clip((1 - rr) * R / 1.2, 0, 1) * 255
    base = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), "RGBA")
    # a curved swirl stripe (rotated each frame to show the ball rolling), shaded by the same light
    band = np.exp(-((ny - 0.35 * nx * nx + 0.1) / 0.13) ** 2) * (rr < 0.97)
    st = np.dstack([np.full_like(rr, 255) * (0.55 + 0.45 * diff), 225 * (0.5 + 0.5 * diff), 200 * (0.5 + 0.5 * diff),
                    band * 200])
    stripe = Image.fromarray(np.clip(st, 0, 255).astype(np.uint8), "RGBA")
    return base, stripe


def soft_text(frame, xy, text, font, fill=(255, 255, 255)):
    x, y = xy
    sh = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 3, y + 5), text, font=font, fill=(0, 0, 0, 170), anchor="mm")
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(frame).text((x, y), text, font=font, fill=fill, anchor="mm")


def main(spec_path, out_path):
    spec = json.loads(Path(spec_path).read_text())
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    songs = spec["songs"]
    ns = len(songs)
    hits, starts, xs, ys, ws, L, nbase = T.looped(spec)
    t0 = starts[ns] - LEAD
    nf = int(round(L * FPS))
    audio, _ = M.synth(dict(spec, songs=songs * 3), hits, starts, starts[-1] + L)
    path = BallPath(hits, xs, ys)
    a0 = int(round(t0 * SR))
    clip = audio[a0:a0 + int(round(nf / FPS * SR))]
    wav = out_path.with_suffix(".wav")
    M.write_wav(wav, clip / max(np.abs(clip).max(), 1e-6) * 0.85)
    cols = [M.hexrgb(s["colour"]) for s in songs]

    # the pieces: each one turned so its face is the mirror between the ball's arrival and departure
    pieces = []
    for i in range(len(hits)):
        e = 1 / 240
        vout, vin = path(hits[i][0] + e) - path(hits[i][0]), path(hits[i][0]) - path(hits[i][0] - e)
        n2 = norm(norm(vout) - norm(vin))
        if np.linalg.norm(n2) < 1e-6:
            n2 = np.array([0.0, -1.0])
        P = np.array([xs[i], ys[i] - M.BAR_H / 2 - M.BALL_R])
        s = hits[i][2] % ns
        kind = ["puck", "block", "puck" if i % 2 else "block"][s % 3]
        thick = PUCK_T if kind == "puck" else BLOCK[2]
        c2 = P - n2 * (BR + thick / 2)
        c = np.array([c2[0], c2[1], BALL_Z])
        a = norm(np.array([n2[0], n2[1], 0.55]))   # tipped toward the camera a little, so the face shows
        mesh = puck_mesh(c, a) if kind == "puck" else block_mesh(c, a)
        base = c - a * thick / 2
        pin = (c, np.array([c[0] + RNG.uniform(-12, 12), c[1] + 85, 0.0]))
        pieces.append(dict(kind=kind, c=c, a=a, mesh=mesh, pin=pin, s=s))
    rails = [path.wires(i) for i in sorted(path.rail)]

    ball_big, stripe_big = ball_sprite(140)
    k_small, k_mid = M.blob(4), M.blob(10)
    f_t = ImageFont.truetype(FONT_B, 76)
    f_s = ImageFont.truetype(FONT_B, 70)
    yy = np.linspace(0, 1, H * SS)[:, None, None]
    xx = np.linspace(0, 1, W * SS)[None, :, None]
    wall = WALL_TOP * (1 - yy) + WALL_BOT * yy + 14 * (xx - 0.5)  # brighter towards the sun (right)
    wall = wall + np.random.default_rng(2).normal(0, 1.2, (H * SS, W * SS, 1))
    wall_img = Image.fromarray(np.clip(wall, 0, 255).astype(np.uint8), "RGB")
    shade_col = Image.new("RGB", wall_img.size, (52, 60, 84))

    k = int(FPS * 0.6)
    TR = 5
    ts_all = t0 + (np.arange(-k - TR, nf + k) / FPS)
    bpos = np.array([path(t) for t in ts_all])
    # rolling: the stripe turns with the distance travelled; scaled so a whole loop is a whole number of half-turns
    seg = bpos[k + TR:k + TR + nf + 1]
    ds = np.linalg.norm(np.diff(seg, axis=0), axis=1) * np.sign(np.diff(seg[:, 0]) + 1e-9)
    theta = np.concatenate([[0], np.cumsum(ds / BR)])
    tot = theta[-1]
    if abs(tot) > 1e-6:
        theta *= max(1, round(abs(tot) / math.pi)) * math.pi / abs(tot)
    sm = lambda a_: np.convolve(a_, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    cam_y, cam_x = sm(bpos[:, 1]), W / 2 + 0.7 * (sm(bpos[:, 0]) - W / 2)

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
    cy_arr = np.array([p["c"][1] for p in pieces])
    trail = [np.array([*bpos[k + j], BALL_Z]) for j in range(TR)]
    for fi in range(nf):
        t = t0 + fi / FPS
        ball_w = np.array([*path(t), BALL_Z])
        trail = (trail + [ball_w])[-TR:]
        if preview and fi not in preview:
            continue
        sec_g = max(i for i, s0 in enumerate(starts) if t >= s0 - LEAD)
        sec = sec_g % ns
        cy, cx = cam_y[fi + TR], cam_x[fi + TR]
        cam = T.Camera((cx, cy - 760, 1500), (cx, cy + 40, 0), 2000)
        y_lo, y_hi = cy - 1500, cy + 1500
        vis = np.nonzero((cy_arr > y_lo) & (cy_arr < y_hi))[0]

        # shadows: pieces, pins, rails, ball
        sh = Image.new("L", (W * SS // 2, H * SS // 2), 0)
        sd = ImageDraw.Draw(sh)
        half = lambda pts: [(p[0] / 2, p[1] / 2) for p in pts]
        for i in vis:
            p = pieces[i]
            off = -p["a"] * press(t - hit_t[i])
            allv = np.vstack([f[0] for f in p["mesh"]]) + off
            sp, _ = cam.project(shadow_of(allv))
            sd.polygon(half(T.hull(sp)), fill=235)
            q, _ = cam.project(shadow_of(np.array([p["pin"][0] + off, p["pin"][1]])))
            sd.line(half(q), fill=235, width=4)
        for r in rails:
            if r[0][:, 1].max() < y_lo or r[0][:, 1].min() > y_hi:
                continue
            for wire in r:
                q, _ = cam.project(shadow_of(wire))
                sd.line(half(q), fill=200, width=3)
        ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        ring = np.column_stack([ball_w[0] + BR * np.cos(ang), ball_w[1] + BR * np.sin(ang), np.full(16, BALL_Z)])
        q, _ = cam.project(shadow_of(ring))
        sd.polygon(half(q), fill=215)
        sh = sh.filter(ImageFilter.GaussianBlur(3.5)).point(lambda v: int(v * 0.62)).resize(wall_img.size, Image.BILINEAR)
        frame = Image.composite(shade_col, wall_img, sh)
        d = ImageDraw.Draw(frame, "RGBA")
        glow = np.zeros((H // GS, W // GS, 3), np.float32)

        # rails (chrome wires with posts)
        for r in rails:
            if r[0][:, 1].max() < y_lo or r[0][:, 1].min() > y_hi:
                continue
            for j in range(0, len(r[0]), 6):
                for wire in r:
                    q, _ = cam.project([wire[j], [wire[j][0] - 10, wire[j][1] + 55, 0]])
                    d.line([tuple(q[0]), tuple(q[1])], fill=(150, 156, 168), width=3 * SS)
            for wire in r:
                q, _ = cam.project(wire)
                d.line([tuple(p) for p in q], fill=(64, 68, 80), width=8 * SS, joint="curve")
                d.line([tuple(p) for p in q], fill=(160, 166, 178), width=5 * SS, joint="curve")
                d.line([tuple(p) for p in q], fill=(240, 244, 250), width=2 * SS, joint="curve")

        # pieces, far to near; each face shaded, the hit one flashing its tune's colour
        items = []
        for i in vis:
            p = pieces[i]
            off = -p["a"] * press(t - hit_t[i])     # pressed in like a piano key when hit
            q, _ = cam.project(np.array([p["pin"][0] + off, p["pin"][1]]))
            d.line([tuple(q[0]), tuple(q[1])], fill=(120, 126, 138), width=4 * SS)
            d.line([tuple(q[0]), tuple(q[1])], fill=(215, 220, 230), width=1 * SS)
            r_ = 4 * SS
            d.ellipse((q[1][0] - r_, q[1][1] - r_, q[1][0] + r_, q[1][1] + r_), fill=(190, 195, 205))
            since = t - hit_t[i]
            flash = math.exp(-since * 3.0) if since >= 0 else 0
            for verts, n, kind in p["mesh"]:
                verts = verts + off
                if np.dot(verts.mean(0) - cam.c, n) >= 0:
                    continue
                items.append((cam.project([verts.mean(0)])[1][0], verts, n, kind, i, flash))
        items.sort(key=lambda it: -it[0])
        for _, verts, n, kind, i, flash in items:
            p = pieces[i]
            colour = np.array(cols[p["s"]], float)
            lam = lambert(n)
            base = METAL * (0.55 + 0.9 * lam)
            if kind == "cap":
                base = METAL * (0.42 + 0.5 * lam)
                base = base * (1 - flash) + (colour * 0.75 + 60) * flash
            elif kind == "side":
                spec = lam ** 6 * 140
                base = base + spec
                base = base * (1 - 0.6 * flash) + colour * 0.9 * 0.6 * flash
            q, _ = cam.project(verts)
            c = tuple(int(v) for v in np.clip(base, 0, 255))
            d.polygon([tuple(v) for v in q], fill=c)
            if kind == "cap":
                d.line([tuple(v) for v in q] + [tuple(q[0])], fill=(150, 154, 166) if flash < 0.3 else tuple(int(v) for v in np.clip(colour + 80, 0, 255)), width=2 * SS)
                if p["kind"] == "block":  # three white dots
                    cen = q.mean(0)
                    ax = (q[1] - q[0]) / 4
                    for m_ in (-1, 0, 1):
                        x_, y_ = cen + ax * m_
                        rr = 4.5 * SS
                        d.ellipse((x_ - rr, y_ - rr, x_ + rr, y_ + rr), fill=(235, 238, 242))
                if flash > 0.05:
                    cen = q.mean(0) / SS
                    M.add_blob(glow, k_mid, cen[0], cen[1], cols[p["s"]], 0.9 * flash)

        frame = frame.reduce(SS).convert("RGBA")
        # ball: short trail, a warm glow, the marble
        tp, tz = cam.project(np.array(trail), scale=1)
        dd = ImageDraw.Draw(frame, "RGBA")
        for j in range(len(tp) - 1):
            a = (j + 1) / len(tp)
            dd.line([tuple(tp[j]), tuple(tp[j + 1])], fill=(255, 120, 80, int(70 * a)),
                    width=max(int(BR * 1.2 * a * cam.focal / tz[j]), 1))
        bc, bz = cam.project([ball_w], scale=1)
        M.add_blob(glow, k_small, bc[0][0], bc[0][1], (255, 90, 50), 0.9)
        gl = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(2))
        frame = ImageChops.add(frame.convert("RGB"), gl.resize((W, H), Image.BILINEAR)).convert("RGBA")
        r = BR * cam.focal / bz[0]
        size = (max(int(2 * r), 2), max(int(2 * r), 2))
        spr = ball_big.resize(size, Image.LANCZOS)
        stp = stripe_big.rotate(-math.degrees(theta[fi]), resample=Image.BICUBIC).resize(size, Image.LANCZOS)
        spr.alpha_composite(stp)
        frame.alpha_composite(spr, (int(bc[0][0] - spr.width / 2), int(bc[0][1] - spr.height / 2)))

        soft_text(frame, (W / 2, H * 0.27), "Which Hit Hits Harder?", f_t)
        soft_text(frame, (W / 2, H * 0.27 + 92), f"{sec + 1} - {songs[sec]['title'].title()}", f_s)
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
