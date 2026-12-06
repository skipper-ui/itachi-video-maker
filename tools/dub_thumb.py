"""Manga-dub YouTube thumbnails in the layout the biggest rom-com dub channels use (1280x720).

Researched December 2026 on the most-viewed manga dubs (Kanon's RomCom Mangas, 642K subscribers, 1-3M views per
video; Manga Sarubedo, RomCom Manga Lab, Manga Bear): nearly every top thumbnail is the same mini-story:

- Three panels on a WHITE page with thin white gutters: two stacked on the left (the setup), one tall on the right
  (the twist or payoff). No dark frame, no headline, no caption boxes, no host portrait.
- Every panel is a CLOSE-UP of one or two characters whose faces fill it, with a strong emotion (blushing, sweating,
  tears, shock, a smug grin). No wide shots with crowds.
- Four to seven short spoken lines in white oval bubbles with a thin black outline, red or pink words for women and
  blue words for men. Read left-top, left-bottom, right, they tell the whole hook in three seconds ("YOU HIDING YOUR
  UGLY FACE?" / "HE'S SO HOT!" / "I'M GONNA KISS YOU").
- Bright saturated colours and glossy anime shading.

    from dub_thumb import page
    page({"tl": "a.png", "bl": "b.png", "r": "c.png"},
         bubbles=[("tl", "DO YOU STILL THINK ABOUT US?", "f", (0.25, 0.2)), ...],   # panel, words, m/f/n, centre
         out="thumbnail.png", focus={"r": (0.5, 0.3)})
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "ComicNeue-Bold.ttf"
W, H = 1280, 720
G = 8  # white gutter
INK = {"m": (18, 56, 224), "f": (226, 20, 120), "r": (214, 22, 34), "n": (20, 20, 20)}
# two stacked panels on the left (the setup) and a tall one on the right (the payoff)
LW = 632
PANELS = {"tl": (0, 0, LW, (H - G) // 2), "bl": (0, (H - G) // 2 + G, LW, H - (H - G) // 2 - G),
          "r": (LW + G, 0, W - LW - G, H)}


def wrap(text, width):
    rows, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            rows.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return rows + ([cur] if cur else [])


def bubble(img, text, who, cx, cy, size=38, width=12):
    """A white oval with a thin black outline and bold capitals in the speaker's colour, centred on (cx, cy)."""
    f = ImageFont.truetype(str(FONT), size)
    rows = wrap(text.upper(), width)
    lh = round(size * 1.05)
    tw = max(f.getlength(r) for r in rows)
    th = lh * len(rows)
    a, b = tw / 2 * 1.22 + size * 0.6, th / 2 * 1.3 + size * 0.55
    cx = min(max(cx, a + 10), W - a - 10)
    cy = min(max(cy, b + 10), H - b - 10)
    d = ImageDraw.Draw(img)
    d.ellipse((cx - a - 3, cy - b - 3, cx + a + 3, cy + b + 3), fill=(15, 15, 15))
    d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(255, 255, 255))
    ink = INK[who]
    for i, r in enumerate(rows):
        d.text((cx - f.getlength(r) / 2, cy - th / 2 + i * lh), r, font=f, fill=ink,
               stroke_width=max(1, size // 30), stroke_fill=ink)


def oval(text, size, width):
    f = ImageFont.truetype(str(FONT), size)
    rows = wrap(text.upper(), width)
    th = round(size * 1.05) * len(rows)
    tw = max(f.getlength(r) for r in rows)
    return tw / 2 * 1.22 + size * 0.6, th / 2 * 1.3 + size * 0.55


def page_faces(img):
    """Every face on the laid-out page, as pixel boxes grown to take in the hair above and the chin below
    (tools/face_boxes.py in the image venv). Empty if the detector can't run."""
    import json
    import subprocess
    import tempfile
    py = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
    if not py.exists():
        return []
    with tempfile.TemporaryDirectory() as tmp:
        img.save(Path(tmp) / "scene00.png")
        r = subprocess.run([str(py), str(ROOT / "tools" / "face_boxes.py"), tmp], capture_output=True, text=True)
        try:
            found = json.loads((Path(tmp) / "scene00.faces.json").read_text())["faces"]
        except (OSError, ValueError, KeyError):
            print("  (face detector failed; bubbles placed without it)", r.stderr[-300:])
            return []
    out = []
    for x0, y0, x1, y1, _ in found:
        w, h = x1 - x0, y1 - y0
        out.append(((x0 - 0.15 * w) * W, (y0 - 0.45 * h) * H, (x1 + 0.15 * w) * W, (y1 + 0.15 * h) * H))
    return out


def place(dmap, panel, a, b, want, taken, faces=()):
    """The centre for an oval in a panel that hides the least: faces and hands cost most (make_video's detail map of
    the finished page), then other bubbles, then distance from where the line was meant to go."""
    x, y, w, h = panel
    gh, gw = len(dmap), len(dmap[0])
    best = None
    for j in range(13):
        for i in range(13):
            cx = x + a + 6 + (w - 2 * a - 12) * i / 12
            cy = y + b + 6 + (h - 2 * b - 12) * j / 12
            cost, n = 0.0, 0
            for gy in range(max(0, int((cy - b) / H * gh)), min(gh, int((cy + b) / H * gh) + 1)):
                for gx in range(max(0, int((cx - a) / W * gw)), min(gw, int((cx + a) / W * gw) + 1)):
                    px, py = (gx + 0.5) / gw * W, (gy + 0.5) / gh * H
                    if ((px - cx) / a) ** 2 + ((py - cy) / b) ** 2 <= 1:
                        cost += dmap[gy][gx]
                        n += 1
            cost = cost / max(n, 1)
            for tx, ty, ta, tb in taken:  # keep clear of the bubbles already placed
                if abs(cx - tx) < a + ta + 8 and abs(cy - ty) < b + tb + 8:
                    cost += 100000  # never on top of another bubble
            for fx0, fy0, fx1, fy1 in faces:  # a bubble never touches a face (channel owner's rule)
                if fx0 - a < cx < fx1 + a and fy0 - b < cy < fy1 + b:
                    nx, ny = min(max(cx, fx0), fx1), min(max(cy, fy0), fy1)  # nearest point of the face box
                    if ((nx - cx) / a) ** 2 + ((ny - cy) / b) ** 2 <= 1:
                        cost += 100000
            cost += 0.05 * (abs(cx - want[0]) + abs(cy - want[1]))
            if best is None or cost < best[0]:
                best = (cost, cx, cy)
    return best[1], best[2], best[0] < 100000


def page(art, bubbles=(), out="thumbnail.png", focus=None, auto=True):
    """art: {"tl"|"bl"|"r": image path}; focus: {panel: (fx, fy)} keeps that point of the picture in view.
    bubbles: (panel, words, "m"|"f"|"r"|"n", (fx, fy)[, size[, width]]), centre as a fraction of the panel: where the
    line should go roughly. With auto, each bubble moves to the spot near it that covers no face, hand or bubble."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    focus = focus or {}
    for k, (x, y, w, h) in PANELS.items():
        pic = ImageOps.fit(Image.open(art[k]).convert("RGB"), (w, h), Image.LANCZOS, centering=focus.get(k, (0.5, 0.4)))
        img.paste(pic, (x, y))
    dmap = None
    if auto:
        import sys
        import tempfile
        sys.path.insert(0, str(ROOT))
        from make_video import detail_map
        with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
            img.save(tmp.name)
            dmap = detail_map(Path(tmp.name), 128, 72)
        faces = page_faces(img)
    taken = []
    for k, text, who, (fx, fy), *opt in bubbles:
        x, y, w, h = PANELS[k]
        size, width = (opt + [38, 12])[:2] if len(opt) < 2 else opt[:2]
        cx, cy = x + fx * w, y + fy * h
        if dmap:
            for _ in range(4):  # no free spot next to the other bubbles: try a smaller bubble
                a, b = oval(text, size, width)
                px, py, free = place(dmap, PANELS[k], a, b, (cx, cy), taken, faces)
                if free:
                    break
                size = round(size * 0.86)
            cx, cy = px, py
            taken.append((cx, cy, a, b))
        bubble(img, text, who, cx, cy, size, width)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out
