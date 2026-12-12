"""Checks that no tag, bubble, caption or arrow on a thumbnail covers a face (the channel owner's rule).

  ~/.venvs/imagegen/bin/python tools/thumb_face_check.py BASE.png FINAL.png [--out sheet.jpg]

BASE is the thumbnail art before any marks (thumb scripts save it as thumbnail-N_base.png), FINAL the finished
thumbnail. Faces are found on BASE with the same two anime face detectors as tools/face_boxes.py; a face is
"covered" when more than 2% of its box changed in FINAL. Exits 1 if any face is covered, and writes a sheet of
every face (base | final) so the result can be looked at.
"""
import os
import sys

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import numpy as np  # noqa: E402
from huggingface_hub import hf_hub_download  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from ultralytics import YOLO  # noqa: E402

MODELS = [("Bingsu/adetailer", "face_yolov8m.pt"), ("Fuyucchi/yolov8_animeface", "yolov8x6_animeface.pt")]


def main():
    base, final = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    boxes = []
    for repo, f in MODELS:
        for b in YOLO(hf_hub_download(repo, f))(base, conf=0.25, verbose=False)[0].boxes.xyxy.tolist():
            if not any(iou(b, o) > 0.4 for o in boxes):
                boxes.append(b)
    a, z = np.asarray(base, np.int16), np.asarray(final, np.int16)
    changed = np.abs(a - z).max(axis=2) > 40
    bad, tiles = 0, []
    for x0, y0, x1, y1 in boxes:
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        frac = changed[y0:y1, x0:x1].mean()
        ok = frac <= 0.02
        bad += not ok
        print(f"face at ({x0},{y0})-({x1},{y1}): {frac:.1%} covered {'OK' if ok else 'COVERED'}")
        t = Image.new("RGB", (2 * (x1 - x0) + 10, y1 - y0 + 30), (0, 160, 0) if ok else (220, 0, 0))
        t.paste(base.crop((x0, y0, x1, y1)), (0, 30))
        t.paste(final.crop((x0, y0, x1, y1)), (x1 - x0 + 10, 30))
        ImageDraw.Draw(t).text((4, 4), f"{frac:.0%}", fill="white", font_size=20)
        tiles.append(t)
    if out and tiles:
        h = max(t.height for t in tiles)
        sheet = Image.new("RGB", (sum(t.width + 10 for t in tiles), h), "white")
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width + 10
        sheet.save(out)
    print(f"{len(boxes)} faces, {bad} covered")
    sys.exit(1 if bad else 0)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter or 1)


if __name__ == "__main__":
    main()
