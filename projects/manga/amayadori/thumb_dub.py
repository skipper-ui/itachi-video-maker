"""AMAYADORI thumbnail in the top manga-dub layout (tools/dub_thumb.py): the knock and the DNA test on the left, the payoff on the right.

  python3 projects/manga/amayadori/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/amayadori/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/amayadori/thumb_dub/thumbnail-1.png, thumbnail-2.png
"""
import contextlib
import io
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from dub_thumb import page  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = ROOT / "output" / "manga" / "amayadori" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['HINA_WET']} on the right side of the picture holding a pink umbrella, big teary eyes "
           f"looking up hopefully, heavy rain, night, a glowing paper lantern, empty dark street with no people, plain "
           f"dark wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["HINA_WET"]),
    "bl": (f"close-up of {C['REN']} on the right side of the picture in shock, eyes wide, sweating, holding up a single "
           f"sheet of paper that is completely blank with only faint thin gray ruled lines and one plain red circle, "
           f"nothing written anywhere, one hand with a thumb and four fingers, five fingers in total, a small shop "
           f"kitchen, plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["REN"]),
    "r": (f"exactly two people, each drawn once, nobody else: {C['REN']} kneeling and smiling warmly, holding out a "
          f"wrapped bento box, and {C['HINA']} hugging his arm with happy tears and a big smile, a warm bento shop "
          f"interior, plain light wall above their heads, " + LOOK, "768x864", ["REN", "HINA"]),
}
BUBBLES = [
    ("tl", "MOM SAID YOU'RE MY DAD.", "f", (0.25, 0.3), 34, 11),
    ("bl", "ZERO PERCENT?!", "m", (0.25, 0.3), 38, 9),
    ("bl", "SHE WAS NEVER YOURS.", "f", (0.22, 0.78), 30, 11),
    ("r", "I'LL MAKE YOUR LUNCH ANYWAY.", "m", (0.3, 0.12), 32, 12),
    ("r", "I CHOOSE HIM!", "f", (0.72, 0.3), 36, 8),
    ("r", "NOT MY DAD BY BLOOD...", "f", (0.3, 0.9), 32, 11),
]

def draw():
    refs = ROOT / "output" / "manga" / "amayadori" / "refs"
    for name, (prompt, size, keys) in PANELS.items():
        work = OUT / name
        if all((work / f"scene{i:02d}.png").exists() for i in range(2)):
            continue
        (work / "refs").mkdir(parents=True, exist_ok=True)
        who = sorted({B["REFS"][k] for k in keys})
        for r in who:
            shutil.copy(refs / f"{r}.png", work / "refs" / f"{r}.png")
        (work / "script.json").write_text(json.dumps({"characters": {r: r for r in who},
                                                      "scenes": [{"image": prompt, "refs": who}] * 2}, indent=1))
        subprocess.run([str(PY), str(ROOT / "tools" / "flux_local.py"), str(work / "script.json"), str(work),
                        "--size", size, "--seed", "8300"], check=True, cwd=ROOT)
        subprocess.run([str(PY), str(ROOT / "tools" / "upscale.py"), str(ESRGAN)]
                       + [str(work / f"scene{i:02d}.png") for i in range(2)], check=True, cwd=ROOT)
        shutil.rmtree(work / "flux_embeds", ignore_errors=True)


def layout():
    made = []
    for i in range(2):
        art = {k: OUT / k / f"scene{i:02d}.png" for k in PANELS}
        made.append(page(art, BUBBLES, out=OUT / f"thumbnail-{i + 1}.png",
                         focus={"tl": (0.5, 0.35), "bl": (0.5, 0.35), "r": (0.5, 0.3)}))
    return made


if __name__ == "__main__":
    if "--layout" not in sys.argv:
        draw()
    for p in layout():
        print(p)
