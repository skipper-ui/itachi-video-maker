"""Comic-page YouTube thumbnail (1280x720) for FUTAGO, in the channel's house style (projects/manga/STYLE.md).

  python3 projects/manga/futago/thumbnail.py          # draw the three panels (local FLUX.2 klein + Real-ESRGAN), then lay out
  python3 projects/manga/futago/thumbnail.py text     # only redo the bubbles and layout over the art already drawn

Panels: top-left, Rei shoving Shion off the cliff in the storm; bottom-left, Kaede pouring the drugged wine with a
cold smile; right, Shion in Rei's burgundy suit and earring, smirking, now living as his twin.
The art uses the video's character portraits, so the faces match the video.
Output: output/manga/futago/thumb/thumbnail.png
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
OUT = ROOT / "output" / "manga" / "futago" / "thumb"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"
sys.path.insert(0, str(ROOT / "tools"))

with contextlib.redirect_stdout(io.StringIO()):  # the video's characters and style (build.py also rewrites script.json)
    B = runpy.run_path(str(HERE / "build.py"))
C, REFS, STYLE = B["C"], B["REFS"], B["STYLE"] + ", vibrant colors, glossy, dramatic lighting"

# (prompt, size) for each panel; the right panel is tall
ART = {
    "tl": ("{REI_RAIN} at the edge of a black cliff at night in a violent storm, shoving {SHION} backward over the edge "
           "with both hands, Rei with a cruel smile, Shion shocked and falling, lightning, both faces in the upper middle "
           "of the picture", "1024x576"),
    "bl": ("only one person: close-up of {KAEDE} pouring red wine into a glass with a cold sly smile, candlelight at "
           "night, her face on the right half of the picture", "1024x576"),
    "r": ("close-up of {SHION_ASREI} with a cold dangerous smirk, touching the silver stud earring in his left ear, dark "
          "rainy window and city lights behind him, his face in the upper half of the picture", "768x848"),
}


def draw():
    spec = json.loads((HERE / "script.json").read_text())
    (OUT / "refs").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "output" / "manga" / "futago" / "refs").glob("*.png"):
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
         bubbles=[("tl", "GOODBYE, BROTHER.", "m", (0.74, 0.74), 34, 10),
                  ("bl", "JUST A SLEEPING PILL...", "f", (0.28, 0.66), 30, 12),
                  ("r", "I AM REI NOW.", "m", (0.3, 0.13), 36, 9),
                  ("r", "MISS ME?", "m", (0.74, 0.86), 36, 9)],
         labels=[("tl", "MY TWIN BETRAYED ME", (0.975, 0.04)), ("bl", "SHE POURED THE WINE", (0.975, 0.04)),
                 ("r", "SO I BECAME HIM", (0.975, 0.62))],
         host=ROOT / "output" / "channel" / "art-square.png", out=OUT / "thumbnail.png",
         focus={"tl": (0.5, 0.3), "bl": (0.6, 0.4), "r": (0.5, 0.2)})
    print(OUT / "thumbnail.png")


if __name__ == "__main__":
    if sys.argv[1:] != ["text"]:
        draw()
    if all((OUT / f"art-{k}.png").exists() for k in ART):
        text()
