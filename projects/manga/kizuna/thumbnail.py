"""Comic-page YouTube thumbnail (1280x720) for KIZUNA, in the channel's house style (projects/manga/STYLE.md).

  python3 projects/manga/kizuna/thumbnail.py          # draw the three panels (local FLUX.2 klein + Real-ESRGAN), then lay out
  python3 projects/manga/kizuna/thumbnail.py text     # only redo the bubbles and layout over the art already drawn

Panels: top-left, Saijo with his wine ("nothing to worry about"); bottom-left, Haruto limping alone in the rain
(with Hana in the corner); right, Mio crying in the rain when she learns the truth.
The art uses the video's character portraits, so the faces match the video.
Output: output/manga/kizuna/thumb/thumbnail.png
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
OUT = ROOT / "output" / "manga" / "kizuna" / "thumb"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"
sys.path.insert(0, str(ROOT / "tools"))

with contextlib.redirect_stdout(io.StringIO()):  # the video's characters and style (build.py also rewrites script.json)
    B = runpy.run_path(str(HERE / "build.py"))
C, REFS, STYLE = B["C"], B["REFS"], B["STYLE"] + ", vibrant colors, glossy, dramatic lighting"

# (prompt, size) for each panel; the right panel is tall
ART = {
    "tl": ("close-up of {SAIJO} smiling coldly and raising a glass of red wine in a dark luxury penthouse at night, "
           "city lights behind him, his face in the upper middle of the picture", "1024x576"),
    "bl": ("only one person: medium shot from the knees up of {HARUTO_OLD} standing alone in a dark rainy Tokyo street "
           "at night, leaning on a wooden cane in his right hand, soaked, sad tired face, standing on the right half of "
           "the picture, an empty street behind him with streetlights reflected on the wet road", "1024x576"),
    "r": ("close-up of {MIO_EXEC} crying in the rain at night, tears on her face, eyes wide with shock, clutching a thick "
          "brown envelope to her chest, her face in the upper half of the picture, a dark old Tokyo street behind her",
          "768x848"),
}


def draw():
    spec = json.loads((HERE / "script.json").read_text())
    (OUT / "refs").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "output" / "manga" / "kizuna" / "refs").glob("*.png"):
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
                        "--seed", os.environ.get("SEED", "8100")], check=True, cwd=ROOT)
    # three tries per panel are drawn; the chosen one is copied to art-<panel>.png by hand (see PICK) and upscaled
    for k, n in PICK.items():
        art = OUT / f"art-{k}.png"
        if not art.exists() and (OUT / k / f"scene{n:02d}.png").exists():
            shutil.copy(OUT / k / f"scene{n:02d}.png", art)
            subprocess.run([str(PY), str(ROOT / "tools" / "upscale.py"), str(ESRGAN), str(art)], check=True, cwd=ROOT)


PICK = {"tl": 0, "bl": 1, "r": 0}  # which of the three tries to use for each panel


def text():
    from comic_thumb import page
    page({k: OUT / f"art-{k}.png" for k in ART},
         bubbles=[("tl", "NOTHING TO WORRY ABOUT.", "m", (0.78, 0.74), 32, 10),
                  ("bl", "PLEASE DON'T TELL MY SISTER...", "m", (0.34, 0.42), 27, 12),
                  ("r", "NOT ONE YEN REACHED HIM?!", "f", (0.3, 0.09), 36, 11),
                  ("r", "ONII-CHAN... I'M SORRY!", "f", (0.74, 0.86), 34, 10)],
         labels=[("tl", "HER BOSS", (0.975, 0.04)), ("bl", "HER BROTHER", (0.58, 0.04)), ("r", "TRY NOT TO CRY", (0.975, 0.62))],
         host=ROOT / "output" / "channel" / "art-square.png", out=OUT / "thumbnail.png",
         focus={"tl": (0.5, 0.3), "bl": (0.6, 0.4), "r": (0.5, 0.2)})
    print(OUT / "thumbnail.png")


if __name__ == "__main__":
    if sys.argv[1:] != ["text"]:
        draw()
    if all((OUT / f"art-{k}.png").exists() for k in ART):
        text()
