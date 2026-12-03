"""Poster-style YouTube thumbnails: one full-bleed picture and a few huge words (1280x720).

The comic-page thumbnails (comic_thumb.py) hold three small panels and many words, which is hard to read on a phone.
These put one big emotional picture edge to edge and two or three short lines of very large text on its emptiest side.

    from poster_thumb import poster
    poster("art.png", [("THEY BOTH", "w"), ("WANT ME", "y")], "thumb.png", side="l", focus=(0.5, 0.35))

Each line is (words, colour): w white, y yellow, r red, p pink. Text sits on the left ("l") or right ("r") side,
at the top ("t") or bottom ("b") (side="lt", "rb" ...; default top). focus is the point of the art kept in frame
when it is cropped to 16:9. A soft dark gradient goes behind the text so it reads on any picture. host, if given,
puts the channel host's round portrait in the given corner.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1280, 720
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
INK = {"w": (255, 255, 255), "y": (255, 221, 0), "r": (255, 48, 48), "p": (255, 92, 190)}


def fit(art, focus):
    img = Image.open(art).convert("RGB")
    return ImageOps.fit(img, (W, H), Image.LANCZOS, centering=focus)


def shade(img, side):
    """Darken the text side a little so white and yellow words stand out."""
    grad = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(grad)
    left = "l" in side
    top = "b" not in side
    for x in range(W):
        u = x / W if left else 1 - x / W
        a = max(0.0, 1 - u / 0.62)
        d.line([(x, 0), (x, H)], fill=round(150 * a * a))
    vert = Image.linear_gradient("L").resize((W, H))
    if top:
        vert = ImageOps.invert(vert)
    mask = Image.composite(grad, Image.new("L", (W, H), 0), vert.point(lambda v: min(255, v * 2)))
    return Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, mask)


def poster(art, lines, out, side="lt", focus=(0.5, 0.4), size=None, host=None, host_corner="bl", tilt=-3):
    img = shade(fit(art, focus), side)
    longest = max(len(t) for t, _ in lines)
    size = size or min(150, round(560 / max(4, longest) * 1.9))
    f = ImageFont.truetype(FONT, size)
    lh = round(size * 1.04)
    tw = max(round(f.getlength(t)) for t, _ in lines) + size
    layer = Image.new("RGBA", (tw, lh * len(lines) + size // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    stroke = max(6, size // 11)
    for i, (t, c) in enumerate(lines):
        x = (tw - f.getlength(t)) / 2 if "c" in side else (size // 2 if "l" in side else tw - f.getlength(t) - size // 2)
        d.text((x, i * lh), t, font=f, fill=INK[c] + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    layer = layer.rotate(-tilt if "r" in side else tilt, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.8))
    m = 18
    x = m if "l" in side else (W - layer.width - m if "r" in side else (W - layer.width) // 2)
    y = m if "b" not in side else H - layer.height - m
    canvas = img.convert("RGBA")
    canvas.alpha_composite(shadow, (x + 8, y + 10))
    canvas.alpha_composite(layer, (x, y))
    if host:
        s = 150
        face = ImageOps.fit(Image.open(host).convert("RGB"), (s, s), Image.LANCZOS)
        ring = Image.new("RGBA", (s + 12, s + 12), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((0, 0, s + 11, s + 11), fill=(255, 255, 255, 255))
        mask = Image.new("L", (s, s), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, s - 1, s - 1), fill=255)
        ring.paste(face, (6, 6), mask)
        hx = 16 if "l" in host_corner else W - s - 28
        hy = H - s - 28 if "b" in host_corner else 16
        canvas.alpha_composite(ring, (hx, hy))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out)
    return out


def options(project, opts, tries=2, seed=7300, host=True):
    """Draw and lay out several thumbnail options for projects/manga/<project>.

    opts: {name: (prompt with {CHARACTER} keys from build.py, [(words, colour), ...], side, focus)}.
    Art goes to output/manga/<project>/thumb2/<name>/sceneNN.png (`tries` per option, drawn with the video's character
    portraits); the finished thumbnails to output/manga/<project>/thumb2/<name>-<try>.png. Existing art is kept.
    """
    import contextlib
    import io
    import json
    import re
    import runpy
    import shutil
    import subprocess
    root = Path(__file__).resolve().parents[1]
    here = root / "projects" / "manga" / project
    out = root / "output" / "manga" / project / "thumb2"
    py = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
    esrgan = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"
    with contextlib.redirect_stdout(io.StringIO()):
        b = runpy.run_path(str(here / "build.py"))
    style = b["STYLE"] + ", vibrant saturated colors, glossy, dramatic lighting, big expressive faces"
    places = b.get("P", {})
    made = []
    for name, (prompt, words, side, focus) in opts.items():
        work = out / name
        (work / "refs").mkdir(parents=True, exist_ok=True)
        for f in (root / "output" / "manga" / project / "refs").glob("*.png"):
            if not (work / "refs" / f.name).exists():
                shutil.copy(f, work / "refs" / f.name)
        refs = sorted({b["REFS"][k] for k in re.findall(r"\{(\w+)\}", prompt) if k in b["REFS"]})
        image = prompt.format(**places, **b["C"]) + ", " + style
        (work / "script.json").write_text(json.dumps({"characters": {r: r for r in refs},  # flux_local loads only listed refs
                                                  "scenes": [{"image": image, "refs": refs}] * tries}, indent=1))
        if not all((work / f"scene{i:02d}.png").exists() for i in range(tries)):
            subprocess.run([str(py), str(root / "tools" / "flux_local.py"), str(work / "script.json"), str(work),
                            "--seed", str(seed)], check=True, cwd=root)
            subprocess.run([str(py), str(root / "tools" / "upscale.py"), str(esrgan)]
                           + [str(work / f"scene{i:02d}.png") for i in range(tries)], check=True, cwd=root)
        for i in range(tries):
            made.append(poster(work / f"scene{i:02d}.png", words, out / f"{name}-{i + 1}.png", side=side, focus=focus,
                               host=root / "output" / "channel" / "art-square.png" if host else None,
                               host_corner="tl" if "b" in side and "r" not in side else "bl"))
    return made
