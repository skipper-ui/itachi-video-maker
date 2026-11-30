"""Comic-page YouTube thumbnail (1280x720) for MAWARU, in the channel's house style (projects/manga/STYLE.md).

  python3 projects/manga/mawaru/thumbnail.py          # draw the three panels (local FLUX.2 klein + Real-ESRGAN), then lay out
  python3 projects/manga/mawaru/thumbnail.py text     # only redo the bubbles and layout over the art already drawn

Panels: top-left, Yuto confessing under the giant Christmas tree (confession number 42); bottom-left, Izumi crying
over her notebook full of tally marks (she has lived the day 359 times); right, Izumi in the snow saying "I love you
too", tears on her cheeks, while the night cracks apart like glass around her.
The art uses the video's character portraits, so the faces match the video.
Output: output/manga/mawaru/thumb/thumbnail.png
"""
import contextlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "output" / "manga" / "mawaru" / "thumb"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"
sys.path.insert(0, str(ROOT / "tools"))

with contextlib.redirect_stdout(io.StringIO()):  # the video's characters and style (build.py also rewrites script.json)
    B = runpy.run_path(str(HERE / "build.py"))
C, REFS, STYLE = B["C"], B["REFS"], B["STYLE"] + ", vibrant colors, glossy, dramatic lighting"

# (prompt, size) for each panel; the right panel is tall
ART = {
    "tl": ("close-up of {YUTO_COAT} at night confessing his love, nervous and blushing, holding his breath, a giant "
           "illuminated Christmas tree and falling snow behind him, his face in the upper middle of the picture", "1024x576"),
    "bl": ("only one person: {IZUMI} sitting at an office desk at night, hugging an open notebook whose pages are full of "
           "rows of tally marks, tears running down her face, sitting on the right half of the picture", "1024x576"),
    "r": ("close-up of {IZUMI_COAT} in falling snow at night, tears on her cheeks and a sad loving smile, the whole night "
          "scene around her cracking apart like glass into white light, her face in the upper half of the picture, "
          "Christmas lights softly blurred behind her", "768x848"),
}


def draw():
    spec = json.loads((HERE / "script.json").read_text())
    (OUT / "refs").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "output" / "manga" / "mawaru" / "refs").glob("*.png"):
        if not (OUT / "refs" / f.name).exists():
            shutil.copy(f, OUT / "refs" / f.name)
    for k, (prompt, size) in ART.items():
        art = OUT / f"art-{k}.png"
        if art.exists():
            continue
        work = OUT / k
        work.mkdir(exist_ok=True)
        if not (work / "refs").exists():
            shutil.copytree(OUT / "refs", work / "refs")
        import re
        refs = sorted({REFS[n] for n in re.findall(r"\{(\w+)\}", prompt)})
        script = work / "script.json"
        script.write_text(json.dumps({"style": STYLE, "characters": spec["characters"],
                                      "scenes": [{"image": prompt.format(**C) + ", " + STYLE, "refs": refs}] * 3},
                                     indent=1))
        subprocess.run([str(PY), str(ROOT / "tools" / "flux_local.py"), str(script), str(work), "--size", size,
                        "--seed", os.environ.get("SEED", "8200")], check=True, cwd=ROOT)
    # three tries per panel are drawn; the chosen one is copied to art-<panel>.png by hand (see PICK) and upscaled
    for k, n in PICK.items():
        art = OUT / f"art-{k}.png"
        if not art.exists() and (OUT / k / f"scene{n:02d}.png").exists():
            shutil.copy(OUT / k / f"scene{n:02d}.png", art)
            subprocess.run([str(PY), str(ROOT / "tools" / "upscale.py"), str(ESRGAN), str(art)], check=True, cwd=ROOT)


PICK = {"tl": 0, "bl": 0, "r": 0}  # which of the three tries to use for each panel


def text():
    from comic_thumb import page
    page({k: OUT / f"art-{k}.png" for k in ART},
         bubbles=[("tl", "I LOVE YOU.", "m", (0.74, 0.74), 34, 10),
                  ("bl", "359 TIMES...", "f", (0.72, 0.66), 30, 12),
                  ("r", "I LOVE YOU TOO...", "f", (0.3, 0.09), 36, 9),
                  ("r", "...I'M SORRY.", "f", (0.74, 0.86), 36, 9)],
         labels=[("tl", "CONFESSION #42", (0.975, 0.04)), ("bl", "SHE REMEMBERS", (0.975, 0.04)),
                 ("r", "THE DAY RESTARTS", (0.975, 0.62))],
         host=ROOT / "output" / "channel" / "art-square.png", out=OUT / "thumbnail.png",
         focus={"tl": (0.5, 0.3), "bl": (0.4, 0.4), "r": (0.5, 0.2)})
    print(OUT / "thumbnail.png")


if __name__ == "__main__":
    if sys.argv[1:] != ["text"]:
        draw()
    if all((OUT / f"art-{k}.png").exists() for k in ART):
        text()
