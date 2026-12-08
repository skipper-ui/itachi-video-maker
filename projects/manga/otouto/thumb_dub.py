"""OTOUTO thumbnail in the top manga-dub layout (tools/dub_thumb.py): the brag and the fake picture on the left, the wedding reveal on the right.

  python3 projects/manga/otouto/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/otouto/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/otouto/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "otouto" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['RYO']} on the right side of the picture grinning smugly with a phone to his ear, a flashy "
           f"apartment at night, plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["RYO"]),
    "bl": (f"close-up of {C['KANADE']} on the right side of the picture with a sly smile, holding up a small "
           f"black-and-white ultrasound picture of a tiny baby waving one hand, no text, no numbers, a dining room, "
           f"plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["KANADE"]),
    "r": (f"exactly two people, each drawn once, nobody else: {C['SHIN_SUIT']} standing calm and serious holding an old "
          f"wooden baby cradle with curved rockers, and {C['KANADE_BRIDE']} beside him in shock, eyes wide, a bright "
          f"wedding hall with white roses, plain light wall above their heads, " + LOOK, "768x864",
          ["SHIN_SUIT", "KANADE_BRIDE"]),
}
BUBBLES = [
    ("tl", "SHE'S CARRYING MY BABY, BRO!", "m", (0.25, 0.3), 30, 11),
    ("bl", "LOOK, IT'S WAVING!", "f", (0.25, 0.3), 34, 9),
    ("bl", "OUR FIRST PICTURE.", "f", (0.22, 0.78), 32, 9),
    ("r", "I'VE SEEN THAT BABY BEFORE.", "m", (0.3, 0.12), 30, 11),
    ("r", "W-WHAT?!", "f", (0.75, 0.3), 38, 8),
    ("r", "SIX YEARS AGO.", "m", (0.3, 0.9), 34, 8),
]

def draw():
    refs = ROOT / "output" / "manga" / "otouto" / "refs"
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
                        "--size", size, "--seed", "9200"], check=True, cwd=ROOT)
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
