"""Finds every face and hand in a video's panels, so make_video.py never puts a speech bubble on one.

  ~/.venvs/imagegen/bin/python tools/face_boxes.py output/manga/<project> [scene numbers...]

Writes sceneNN.faces.json next to each sceneNN.png: {"faces": [[x0, y0, x1, y1, conf], ...], "hands": [...]}, in
fractions of the picture. Two anime face detectors are combined (either one finding a face counts), because each misses
some: Bingsu/adetailer face_yolov8m and Fuyucchi/yolov8_animeface (which also catches heads seen from behind); hands
come from adetailer hand_yolov8s. The models download once into the Hugging Face cache. Runs in the image venv
(torch + ultralytics). A panel whose .faces.json is newer than its .png is skipped.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # the Xet download host is blocked here; plain HTTPS works

from huggingface_hub import hf_hub_download  # noqa: E402
from PIL import Image  # noqa: E402
from ultralytics import YOLO  # noqa: E402

MODELS = {"faces": [("Bingsu/adetailer", "face_yolov8m.pt", 0.25), ("Fuyucchi/yolov8_animeface", "yolov8x6_animeface.pt", 0.25)],
          "hands": [("Bingsu/adetailer", "hand_yolov8s.pt", 0.3)]}


def main():
    out = Path(sys.argv[1])
    only = {int(a) for a in sys.argv[2:]}
    pngs = sorted(p for p in out.glob("scene*.png") if p.stem[5:].isdigit() and (not only or int(p.stem[5:]) in only))
    todo = [p for p in pngs if not (p.with_suffix(".faces.json").exists()
                                    and p.with_suffix(".faces.json").stat().st_mtime > p.stat().st_mtime)]
    if not todo:
        return
    models = {kind: [(YOLO(hf_hub_download(repo, f)), conf) for repo, f, conf in specs] for kind, specs in MODELS.items()}
    for p in todo:
        im = Image.open(p).convert("RGB")
        w, h = im.size
        found = {}
        for kind, ms in models.items():
            boxes = []
            for m, conf in ms:
                r = m.predict(im, conf=conf, verbose=False)[0]
                for (x0, y0, x1, y1), c in zip(r.boxes.xyxy.tolist(), r.boxes.conf.tolist()):
                    boxes.append([round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4), round(c, 3)])
            found[kind] = boxes
        p.with_suffix(".faces.json").write_text(json.dumps(found))
        print(f"  {p.name}: {len(found['faces'])} faces, {len(found['hands'])} hands", flush=True)


if __name__ == "__main__":
    main()
