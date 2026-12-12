"""Blur the room behind Hana in her poses (the bookshelf spines carry fake lettering; the channel rule is no text in
the art). Hana is cut out with skytnt/anime-seg (isnetis.onnx, Apache 2.0) and laid over a blurred copy.

  uv run --extra local-audio python projects/milestone50/soften.py MODEL.onnx [scene numbers...]
Output: output/milestone50/art_soft/sceneNN.png (and sceneNN_mask.png)
"""
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
ART, OUT = ROOT / "output" / "milestone50" / "art", ROOT / "output" / "milestone50" / "art_soft"


def mask_of(sess, im, size=1024):
    w, h = im.size
    k = size / max(w, h)
    nw, nh = round(w * k), round(h * k)
    pad = np.zeros((size, size, 3), np.float32)
    x0, y0 = (size - nw) // 2, (size - nh) // 2
    pad[y0:y0 + nh, x0:x0 + nw] = np.asarray(im.resize((nw, nh), Image.LANCZOS), np.float32) / 255
    out = sess.run(None, {sess.get_inputs()[0].name: pad.transpose(2, 0, 1)[None]})[0][0, 0]
    m = Image.fromarray((np.clip(out[y0:y0 + nh, x0:x0 + nw], 0, 1) * 255).astype(np.uint8))
    return m.resize((w, h), Image.LANCZOS)


def main():
    sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
    OUT.mkdir(parents=True, exist_ok=True)
    nums = [int(a) for a in sys.argv[2:]] or [0, 1, 3, 4]
    for n in nums:
        im = Image.open(ART / f"scene{n:02d}.png").convert("RGB")
        m = mask_of(sess, im).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        bg = im.filter(ImageFilter.GaussianBlur(22))
        Image.composite(im, bg, m).save(OUT / f"scene{n:02d}.png")
        m.save(OUT / f"scene{n:02d}_mask.png")
        print(n)


if __name__ == "__main__":
    main()
