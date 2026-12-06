"""Contact sheets of every speech bubble on the frame it is shown over, to check that none covers a face.

  python3 make_video.py projects/manga/<p>/script.json --captions-only   # (re)writes captions.ass, fast
  python3 tools/bubble_audit.py output/manga/<p> [OUT_DIR] [--only=3,17,40]   # --only: just those bubbles

For each dialogue bubble in captions.ass, takes the frame from the scene's rendered clip (sceneNN.mp4: the Ken Burns
move and reaction circles included) at the moment the line starts, its middle and its end, draws the bubble on it as
the video will, and lays the frames out 12 to a sheet with the line number and time. Look at every sheet before the
video is assembled or sent (channel owner's rule: a bubble never covers a face). Needs Pillow and ffmpeg.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "assets" / "fonts" / "ComicNeue-Bold.ttf"
LABEL = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
TW, TH = 640, 360


def secs(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def bubbles(ass):
    """[(t0, t1, cx, cy, a, b, rows, ink, size)] from the oval events in captions.ass."""
    out, shape = [], None
    for line in ass.read_text().splitlines():
        if not line.startswith("Dialogue:"):
            continue
        f = line.split(",", 9)
        if f[3] == "Oval" and f[0].endswith("1"):  # the white fill: its top-left corner and the drawing's radii
            pos = re.search(r"\\pos\(([-\d.]+),([-\d.]+)\)", f[9])
            a = float(re.search(r"\\p1\}m ([\d.]+) 0", f[9]).group(1))
            pts = [float(v) for v in re.findall(r"[\d.]+", f[9].split("\\p1}")[1].split("{")[0])]
            b = max(pts[1::2]) / 2
            shape = (float(pos.group(1)) + a, float(pos.group(2)) + b, a, b)
        elif f[3] == "Say" and shape:
            ink = re.search(r"\\1c&H(?:[0-9A-F]{2})?([0-9A-F]{6})", f[9]).group(1)
            ink = (int(ink[4:6], 16), int(ink[2:4], 16), int(ink[0:2], 16))
            rows = re.sub(r"\{[^}]*\}", "", f[9]).split("\\N")
            fs = re.search(r"\\fs(\d+)", f[9])
            out.append((secs(f[1]), secs(f[2]), *shape, rows, ink, int(fs.group(1)) if fs else None))
            shape = None
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--only=")]
    only = {int(v) for a in sys.argv[1:] if a.startswith("--only=") for v in a[7:].split(",") if v}
    out_dir = Path(args[0])
    dest = Path(args[1]) if len(args) > 1 else out_dir / "review" / "bubbles"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("bubbles_*.jpg"):
        old.unlink()
    clips = sorted(out_dir.glob("scene[0-9][0-9].mp4")) + sorted(out_dir.glob("scene[0-9][0-9][0-9].mp4"))
    durs = []
    for c in clips:
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(out_dir / (c.stem + ".mp3"))], capture_output=True, text=True).stdout
        durs.append(float(d) + 0.7)
    starts = [sum(durs[:i]) for i in range(len(durs))]
    res = Image.open(out_dir / "scene00.png").size
    W, H = (int(re.search(rf"PlayRes{a}: (\d+)", (out_dir / "captions.ass").read_text()).group(1)) for a in "XY")
    font_cache = {}
    tiles = []
    for n, (t0, t1, cx, cy, a, b, rows, ink, fs) in enumerate(bubbles(out_dir / "captions.ass")):
        if only and n not in only:
            continue
        k = max(i for i, s in enumerate(starts) if s <= t0 + 0.01)
        frames = []
        for t in (t0 + 0.2, (t0 + t1) / 2, t1 - 0.2):
            local = min(max(0.0, t - starts[k]), durs[k] - 0.1)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{local:.2f}", "-i", str(clips[k]), "-frames:v", "1",
                                  "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                 capture_output=True).stdout
            if len(raw) == W * H * 3:
                frames.append(Image.frombytes("RGB", (W, H), raw))
        if not frames:
            continue
        # the frame where the picture differs most from the first (zoom end) is shown; all three are checked by eye
        im = frames[-1] if len(frames) > 1 else frames[0]
        im = Image.blend(frames[0], im, 0.5) if len(frames) > 1 else im
        d = ImageDraw.Draw(im)
        d.ellipse((cx - a - 4, cy - b - 4, cx + a + 4, cy + b + 4), fill=(20, 20, 20))
        d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(255, 255, 255))
        size = fs or round(H * 0.04 * 1.5)
        f = font_cache.setdefault(size, ImageFont.truetype(str(FONT), size))
        y = cy - len(rows) * size * 1.08 / 2
        for r in rows:
            d.text((cx - d.textlength(r, font=f) / 2, y), r, font=f, fill=ink)
            y += size * 1.08
        tile = Image.new("RGB", (TW, TH + 34), (0, 0, 0))
        tile.paste(im.resize((TW, TH)), (0, 34))  # the label sits above the picture, never over a bubble
        ImageDraw.Draw(tile).text((6, 2), f"{n}  panel {k}  {int(t0 // 60)}:{t0 % 60:04.1f}",
                                  font=ImageFont.truetype(LABEL, 24), fill=(255, 230, 0))
        tiles.append(tile)
    for s in range(0, len(tiles), 12):
        sheet = Image.new("RGB", (3 * TW, 4 * (TH + 34)), (30, 30, 30))
        for j, tile in enumerate(tiles[s:s + 12]):
            sheet.paste(tile, (j % 3 * TW, j // 3 * (TH + 34)))
        sheet.save(dest / f"bubbles_{s // 12:02d}.jpg", quality=80)
    print(f"{len(tiles)} bubbles on {(len(tiles) + 11) // 12} sheets in {dest}  (panel size {res})")


if __name__ == "__main__":
    main()
