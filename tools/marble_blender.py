"""Realistic musical marble Short rendered in Blender (Cycles), 1080x1920, seamless loop.

  ~/.venvs/blender/bin/python tools/marble_blender.py projects/shorts/marble/01.json output/shorts/marble/01_blender
  ... --frames 0,120,300 --samples 16      # test renders of single frames (written as test_<n>.jpg)
  ... --finish                             # after all frames: add the titles and the music, write <out>.mp4

The timing, ball path (bounces and rail rides), piece angles, loop and music are the same as
tools/marble_studio.py (imported from it), so every hit lands on its note. Here the scene is built for real:
a matte purple wall lit by a low sun, polished dark-metal pucks and domino blocks with bevelled edges on chrome
pins, chrome rails, a glass marble with a glowing swirl inside, depth of field and motion blur. A hit piece lights
up in its tune's colour and presses in like a piano key. Frames are written as JPEGs one by one (a stopped render
resumes where it left off); --finish adds the soft white titles and the audio.

World pixels (x right, y down, z out of the wall) map to Blender units as X = x/100, Y = -y/100, Z = z/100.
Needs the bpy wheel (pip install bpy) plus Pillow in that Python, and ffmpeg.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import marble_short as M  # noqa: E402
import marble3d as T  # noqa: E402
import marble_studio as S  # noqa: E402

W, H, FPS = 1080, 1920, 30
U = 0.01  # Blender units per world pixel
BAR = (170, 18, 28)  # long thin bar: length, height, thickness (px)
RES_PCT = 100  # full 1080x1920, no upscaling
ENGINE = "cycles"  # or "eevee" (--engine)
GPU = False  # --gpu: render on the graphics card (OptiX, else CUDA), e.g. on Google Colab
FONTS = Path(__file__).parent / "fonts" if (Path(__file__).parent / "fonts").exists() else Path("/usr/share/fonts/opentype/inter")


def bv(p):
    """World pixel point -> Blender coordinates."""
    return (p[0] * U, -p[1] * U, p[2] * U)


def bdir(v):
    return np.array([v[0], -v[1], v[2]])


def plan(spec):
    """Everything time-dependent, shared with the studio renderer: hits, path, pieces, rails, frames."""
    songs = spec["songs"]
    ns = len(songs)
    hits, starts, xs, ys, ws, L, nbase = T.looped(spec)
    t0 = starts[ns] - S.LEAD
    nf = int(round(L * FPS))
    path = S.BallPath(hits, xs, ys)
    rng = np.random.default_rng(5)
    pieces = []
    for i in range(len(hits)):
        e = 1 / 240
        vout = path(hits[i][0] + e) - path(hits[i][0])
        vin = path(hits[i][0]) - path(hits[i][0] - e)
        n2 = S.norm(S.norm(vout) - S.norm(vin))
        if np.linalg.norm(n2) < 1e-6:
            n2 = np.array([0.0, -1.0])
        P = np.array([xs[i], ys[i] - M.BAR_H / 2 - M.BALL_R])
        s = hits[i][2] % ns
        kind = [["puck", "puck", "bar"][i % 3], ["block", "bar"][i % 2], ["puck", "block", "bar"][i % 3]][s % 3]
        thick = S.PUCK_T if kind == "puck" else S.BLOCK[2]
        c2 = P - n2 * (S.BR + thick / 2)
        c = np.array([c2[0], c2[1], S.BALL_Z])
        a = S.norm(np.array([n2[0], n2[1], 0.55]))
        pin_end = np.array([c[0] + rng.uniform(-12, 12), c[1] + 85, 0.0])
        pieces.append(dict(kind=kind, c=c, a=a, pin_end=pin_end, s=s, t=hits[i][0]))
    rails = [path.wires(i) for i in sorted(path.rail)]
    # camera follows a smoothed ball, like the studio version
    k = int(FPS * 0.6)
    ts_all = t0 + (np.arange(-k - 3, nf + k + 3) / FPS)
    bpos = np.array([path(t) for t in ts_all])
    sm = lambda a_: np.convolve(a_, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    cam_y, cam_x = sm(bpos[:, 1]), W / 2 + 0.7 * (sm(bpos[:, 0]) - W / 2)   # frames -3 .. nf+2
    return dict(songs=songs, ns=ns, hits=hits, starts=starts, xs=xs, ys=ys, L=L, t0=t0, nf=nf, path=path,
                pieces=pieces, rails=rails, cam_y=cam_y, cam_x=cam_x)


# ------------------------------------------------------------------------------------------------ scene
def build(pl, samples):
    import bpy
    from mathutils import Matrix, Quaternion, Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE" if ENGINE == "eevee" else "CYCLES"
    if ENGINE == "eevee":
        ee = sc.eevee
        ee.taa_render_samples = 64
        for k, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 3),
                     ("shadow_step_count", 12), ("use_fast_gi", True)):
            if hasattr(ee, k):
                setattr(ee, k, v)
    sc.cycles.device = "CPU"
    if GPU:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        chosen = None
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
            except (TypeError, ValueError):
                continue
            if any(d.type == kind for d in prefs.devices):
                chosen = kind
                break
        if chosen:
            for d in prefs.devices:
                d.use = d.type == chosen
            sc.cycles.device = "GPU"
            if chosen == "OPTIX" and hasattr(sc.cycles, "denoiser"):
                sc.cycles.denoiser = "OPTIX"
            print("rendering on", chosen, [d.name for d in prefs.devices if d.use], flush=True)
        else:
            print("no GPU found, rendering on the CPU", flush=True)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = RES_PCT
    sc.render.use_persistent_data = True     # keep the scene between frames (much faster)
    sc.cycles.use_adaptive_sampling = True
    sc.render.fps = FPS
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 97
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.20, 0.17, 0.26, 1)
    bg.inputs[1].default_value = 0.35

    def principled(name, base, metallic=0.0, rough=0.5, **extra):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*base, 1)
        p.inputs["Metallic"].default_value = metallic
        p.inputs["Roughness"].default_value = rough
        for key, v in extra.items():
            p.inputs[key].default_value = v
        return m

    wall_m = principled("wall", (0.24, 0.20, 0.30), rough=0.82)
    # a subtle plaster texture on the wall: noise for tone and a fine bump
    wn = wall_m.node_tree
    noise = wn.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18
    noise.inputs["Detail"].default_value = 8
    bump = wn.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    wn.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    wn.links.new(bump.outputs["Normal"], wn.nodes["Principled BSDF"].inputs["Normal"])
    mixc = wn.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.inputs["A"].default_value = (0.21, 0.175, 0.27, 1)
    mixc.inputs["B"].default_value = (0.27, 0.225, 0.33, 1)
    wn.links.new(noise.outputs["Fac"], mixc.inputs["Factor"])
    wn.links.new(mixc.outputs["Result"], wn.nodes["Principled BSDF"].inputs["Base Color"])
    # brushed dark metal under a clear coat; crisp chrome
    metal_m = principled("metal", (0.03, 0.03, 0.04), metallic=1.0, rough=0.24, **{"Anisotropic": 0.6,
                         "Coat Weight": 0.8, "Coat Roughness": 0.04})
    chrome_m = principled("chrome", (0.95, 0.95, 0.97), metallic=1.0, rough=0.03)
    white_m = principled("dots", (0.9, 0.9, 0.9), rough=0.4)

    # the wall: one big plane around the whole path
    y_min = min(p["c"][1] for p in pl["pieces"]) - 3000
    y_max = max(p["c"][1] for p in pl["pieces"]) + 3000
    bpy.ops.mesh.primitive_plane_add(size=1, location=(W / 2 * U, -(y_min + y_max) / 2 * U, 0))
    wall = bpy.context.object
    wall.scale = (60, (y_max - y_min) * U, 1)
    wall.data.materials.append(wall_m)

    # low sun from the right (long shadows down-left) and a soft fill
    sun_d = Vector(bdir(S.LIGHT)).normalized()
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.data.energy = 4.2
    sun.data.angle = math.radians(4)
    sun.rotation_euler = sun_d.to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.light_add(type="SUN")
    fill = bpy.context.object
    fill.data.energy = 0.6
    fill.data.angle = math.radians(40)
    fill.rotation_euler = Vector((0.3, 0.2, -1)).normalized().to_track_quat("-Z", "Y").to_euler()
    rim_d = Vector((0.55, -0.6, -0.55)).normalized()       # from the upper left, grazing: catches the edges
    bpy.ops.object.light_add(type="SUN")
    rim = bpy.context.object
    rim.data.energy = 1.6
    rim.data.angle = math.radians(12)
    rim.data.color = (0.85, 0.85, 1.0)
    rim.rotation_euler = rim_d.to_track_quat("-Z", "Y").to_euler()
    rim.data.use_shadow = False

    t0, nf = pl["t0"], pl["nf"]
    y_lo = pl["cam_y"].min() - 1800
    y_hi = pl["cam_y"].max() + 2800
    cols = [M.hexrgb(s["colour"]) for s in pl["songs"]]

    def frame_of(t):
        return (t - t0) * FPS

    def basis(a):
        a = np.array(a, float)
        u = S.norm(np.cross(a, [0, 0, 1.0]))
        v = np.cross(a, u)
        return u, v

    # pieces (only those the camera can reach)
    for idx, p in enumerate(pl["pieces"]):
        if not (y_lo < p["c"][1] < y_hi):
            continue
        a = p["a"]
        u, v = basis(a)
        rot = Matrix([bdir(u), bdir(v), bdir(a)]).transposed()   # columns: local x, y, z
        if p["kind"] == "puck":
            bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=S.PUCK_R * U, depth=S.PUCK_T * U)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.object
        if p["kind"] == "block":
            ob.scale = (S.BLOCK[0] * U, S.BLOCK[1] * U, S.BLOCK[2] * U)
        elif p["kind"] == "bar":
            ob.scale = (BAR[0] * U, BAR[1] * U, BAR[2] * U)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rot.to_quaternion()
        bev = ob.modifiers.new("bevel", "BEVEL")
        bev.width = 0.025 if p["kind"] == "puck" else 0.03
        bev.segments = 3
        if p["kind"] in ("block", "bar"):
            bev.width = 0.06  # in local (scaled) units; keeps the edges soft
            bev.affect = "EDGES"
        bpy.ops.object.shade_smooth()
        m = metal_m.copy()
        ob.data.materials.append(m)
        pn = m.node_tree.nodes["Principled BSDF"]
        col = cols[p["s"]]
        pn.inputs["Emission Color"].default_value = (*(c / 255 for c in col), 1)
        # the flash and the key-press, keyed around the hit
        fh = frame_of(p["t"])
        base = Vector(bv(p["c"]))
        push = Vector(bdir(-a)) * U
        keys = [(-3, 0, 0, 0), (0, 0, 0, 0), (1.05, 1.6, 14, 1), (3, 1.1, 8, 1), (6, 0.7, -2, 0.95), (9, 0.45, 1, 0.9),
                (14, 0.25, 0, 0.8), (24, 0.1, 0, 0.55), (40, 0, 0, 0)]
        dark = np.array([0.03, 0.03, 0.04])
        tint = np.array([c / 255 for c in col]) * 0.75
        for df, glow, depth, colk in keys:
            f = fh + df
            pn.inputs["Emission Strength"].default_value = glow
            pn.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
            pn.inputs["Base Color"].default_value = (*(dark * (1 - colk) + tint * colk), 1)
            pn.inputs["Base Color"].keyframe_insert("default_value", frame=f)
            ob.location = base + push * depth
            ob.keyframe_insert("location", frame=f)
        if p["kind"] == "block":  # three white dots on the face
            for mdot in (-1, 0, 1):
                q = p["c"] + u * mdot * S.BLOCK[0] / 4 + a * (S.BLOCK[2] / 2 + 1)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=5 * U, location=bv(q), segments=16, ring_count=8)
                dot = bpy.context.object
                dot.data.materials.append(white_m)
                dot.parent = ob
                dot.matrix_parent_inverse = ob.matrix_world.inverted()
        # chrome pin to the wall, with a small foot
        p0, p1 = Vector(bv(p["c"])), Vector(bv(p["pin_end"]))
        mid, d = (p0 + p1) / 2, p1 - p0
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=2.2 * U, depth=d.length, location=mid)
        pin = bpy.context.object
        pin.rotation_mode = "QUATERNION"
        pin.rotation_quaternion = d.to_track_quat("Z", "Y")
        pin.data.materials.append(chrome_m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=6 * U, location=p1, segments=16, ring_count=8)
        bpy.context.object.data.materials.append(chrome_m)

    # rails: two chrome wires (curves with a round bevel) and posts down to the wall
    for r in pl["rails"]:
        if r[0][:, 1].max() < y_lo or r[0][:, 1].min() > y_hi:
            continue
        for wire in r:
            cu = bpy.data.curves.new("rail", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = 3.2 * U
            cu.bevel_resolution = 4
            sp = cu.splines.new("POLY")
            sp.points.add(len(wire) - 1)
            for j, q in enumerate(wire):
                sp.points[j].co = (*bv(q), 1)
            ob = bpy.data.objects.new("rail", cu)
            sc.collection.objects.link(ob)
            cu.materials.append(chrome_m)
        for j in range(3, len(r[0]), 10):
            for wire in r:
                p0 = Vector(bv(wire[j]))
                p1 = Vector(bv([wire[j][0] - 10, wire[j][1] + 55, 0]))
                d = p1 - p0
                bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=1.6 * U, depth=d.length, location=(p0 + p1) / 2)
                post = bpy.context.object
                post.rotation_mode = "QUATERNION"
                post.rotation_quaternion = d.to_track_quat("Z", "Y")
                post.data.materials.append(chrome_m)

    # the marble: clear glass with a glowing swirl inside, rolling with the distance travelled
    glass = bpy.data.materials.new("glass")
    glass.use_nodes = True
    g = glass.node_tree.nodes["Principled BSDF"]
    g.inputs["Base Color"].default_value = (0.95, 0.93, 1.0, 1)
    g.inputs["Roughness"].default_value = 0.03
    g.inputs["IOR"].default_value = 1.5
    g.inputs["Transmission Weight"].default_value = 1.0
    core = bpy.data.materials.new("core")
    core.use_nodes = True
    nt = core.node_tree
    cp = nt.nodes["Principled BSDF"]
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 1.6
    wave.inputs["Distortion"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.95, 0.35, 0.75, 1)
    ramp.color_ramp.elements[1].color = (0.25, 0.1, 0.6, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], cp.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], cp.inputs["Emission Color"])
    cp.inputs["Emission Strength"].default_value = 1.2
    cp.inputs["Roughness"].default_value = 0.4

    bpy.ops.object.empty_add(location=(0, 0, 0))
    ball = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=S.BR * U, segments=48, ring_count=24)
    shell = bpy.context.object
    bpy.ops.object.shade_smooth()
    shell.data.materials.append(glass)
    shell.parent = ball
    bpy.ops.mesh.primitive_uv_sphere_add(radius=S.BR * U * 0.72, segments=32, ring_count=16)
    inner = bpy.context.object
    bpy.ops.object.shade_smooth()
    inner.data.materials.append(core)
    inner.parent = ball

    # camera with depth of field, aimed via an empty
    bpy.ops.object.empty_add()
    aim = bpy.context.object
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    sc.camera = cam
    cam.data.lens = 32
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 3.2
    cam.rotation_mode = "QUATERNION"

    # per-frame keys (a few beyond each end, so motion blur at the loop seam matches)
    seg = np.array([pl["path"](t0 + f / FPS) for f in range(-3, nf + 3)])
    ds = np.linalg.norm(np.diff(seg, axis=0), axis=1)
    roll = np.concatenate([[0], np.cumsum(ds / S.BR)])
    i0, i1 = 3, 3 + nf
    tot = roll[i1] - roll[i0]
    if tot > 1e-6:
        roll = roll * (max(1, round(tot / (2 * math.pi))) * 2 * math.pi / tot)   # whole turns per loop
    for j, f in enumerate(range(-3, nf + 3)):
        bp = seg[j]
        ball.location = bv((bp[0], bp[1], S.BALL_Z))
        ball.rotation_euler = (0, 0, 0)
        ball.rotation_euler = (roll[j] * 0.3, -roll[j], 0)
        ball.keyframe_insert("location", frame=f)
        ball.keyframe_insert("rotation_euler", frame=f)
        cy, cx = pl["cam_y"][j], pl["cam_x"][j]
        cam.location = bv((cx + 160, cy - 1150, 1000))
        cam.keyframe_insert("location", frame=f)
        aim.location = bv((cx, cy + 120, 0))
        look = (aim.location - cam.location)
        cam.rotation_quaternion = look.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(-9))
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.focus_distance = (Vector(bv((bp[0], bp[1], S.BALL_Z))) - cam.location).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    for ob in (ball, cam, aim):
        if ob.animation_data and ob.animation_data.action:
            set_linear(ob.animation_data.action)
    if cam.data.animation_data and cam.data.animation_data.action:
        set_linear(cam.data.animation_data.action)
    sc.frame_start, sc.frame_end = 0, nf - 1
    return sc


def set_linear(action):
    """Linear interpolation on every key (works with Blender's layered actions too)."""
    curves = []
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            curves = list(action.fcurves)
        except TypeError:
            curves = []
    if not curves and hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# ------------------------------------------------------------------------------------------------ finish
def post(im):
    """A soft bloom around the bright parts (lit pieces, chrome glints, the marble) and a gentle vignette."""
    from PIL import Image, ImageFilter
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    bright = np.clip(a - 0.62, 0, 1) * 2.2
    b = Image.fromarray((np.clip(bright, 0, 1) * 255).astype(np.uint8))
    bloom = (np.asarray(b.filter(ImageFilter.GaussianBlur(28)), np.float32) / 255 * 0.55
             + np.asarray(b.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 * 0.25)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx - w / 2) / (w / 2)) ** 2 * 0.6 + ((yy - h / 2) / (h / 2)) ** 2 * 0.4
    out = (a + bloom) * (1 - 0.22 * r2)[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def finish(spec, pl, out_dir):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    out = Path(str(out_dir) + ".mp4")
    songs, ns = pl["songs"], pl["ns"]
    audio, _ = M.synth(dict(spec, songs=songs * 3), pl["hits"], pl["starts"], pl["starts"][-1] + pl["L"])
    a0 = int(round(pl["t0"] * M.SR))
    clip = audio[a0:a0 + int(round(pl["nf"] / FPS * M.SR))]
    wav = out_dir / "music.wav"
    M.write_wav(wav, clip / max(np.abs(clip).max(), 1e-6) * 0.85)
    f_t = ImageFont.truetype(str(FONTS / "Inter-BoldItalic.otf"), 80)
    f_s = ImageFont.truetype(str(FONTS / "Inter-Bold.otf"), 60)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-filter_complex",
                           "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for f in range(pl["nf"]):
        t = pl["t0"] + f / FPS
        sec = max(i for i, s0 in enumerate(pl["starts"]) if t >= s0 - S.LEAD) % ns
        im = post(Image.open(out_dir / "frames" / f"{f:04d}.jpg").resize((W, H), Image.LANCZOS)).convert("RGBA")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        lines = [("Which Hit Hits Harder?", f_t, H * 0.20), (f"{sec + 1} - {songs[sec]['title'].title()}", f_s, H * 0.20 + 100)]
        for text, font, y in lines:
            ds.text((W / 2 + 3, y + 5), text, font=font, fill=(0, 0, 0, 160), anchor="mm")
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
        for text, font, y in lines:
            d.text((W / 2, y), text, font=font, fill=(255, 255, 255), anchor="mm")
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--frames", default="")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--finish", action="store_true")
    ap.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    ap.add_argument("--gpu", action="store_true")
    args = ap.parse_args()
    global ENGINE, GPU
    ENGINE = args.engine
    GPU = args.gpu
    spec = json.loads(Path(args.spec).read_text())
    out_dir = Path(args.out)
    (out_dir / "frames").mkdir(parents=True, exist_ok=True)
    pl = plan(spec)
    if args.finish:
        finish(spec, pl, out_dir)
        return
    import bpy
    import time
    sc = build(pl, args.samples)
    frames = [int(v) for v in args.frames.split(",") if v] or range(pl["nf"])
    for f in frames:
        target = out_dir / ("frames" if not args.frames else "") / (f"{f:04d}.jpg" if not args.frames else f"test_{f}.jpg")
        if target.exists():
            continue
        t = time.time()
        sc.frame_set(f)
        sc.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        if args.frames:
            from PIL import Image
            post(Image.open(target)).save(target.with_name(target.stem + "_post.jpg"), quality=95)
        print(f"frame {f}/{pl['nf']} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
