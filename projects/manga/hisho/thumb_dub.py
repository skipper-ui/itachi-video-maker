"""HISHO thumbnail in the top manga-dub layout (tools/dub_thumb.py): the two rival directors on the left, the tug of war on the right.

  python3 projects/manga/hisho/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/hisho/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/hisho/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "hisho" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['MIZUKI']} on the right side of the picture, ice-cold glare, one eyebrow raised, holding up "
           f"a plum lipstick between two fingers, a makeup room mirror with round light bulbs, plain wall on the left "
           f"half, only one person in the whole picture, " + LOOK, "1024x576", ["MIZUKI"]),
    "bl": (f"close-up of {C['AKANE']} on the right side of the picture, furious, fiery eyes, pointing straight at the "
           f"viewer, her big red curls flying, a bright office, plain wall on the left half, only one person in the "
           f"whole picture, " + LOOK, "1024x576", ["AKANE"]),
    "r": (f"exactly three people, each drawn once, nobody else: {C['ITSUKI']} in the middle panicking with a big sweat "
          f"drop, holding a makeup brush, {C['MIZUKI']} on the left grabbing his left arm and glaring, and {C['AKANE']} "
          f"on the right grabbing his right arm and glaring, the two women glaring at each other across him, a makeup "
          f"room with a light-bulb mirror, plain light wall above their heads, " + LOOK, "768x864",
          ["ITSUKI", "MIZUKI", "AKANE"]),
}
BUBBLES = [
    ("tl", "DO HER FACE AND YOU'RE FIRED.", "f", (0.25, 0.3), 32, 11),
    ("bl", "SHE SAID THE SAME THING?!", "f", (0.25, 0.3), 34, 10),
    ("bl", "NOBODY STEALS MY CAMPAIGN!", "f", (0.22, 0.78), 30, 11),
    ("r", "HE'S MINE.", "f", (0.25, 0.12), 36, 8),
    ("r", "NO. MINE!", "f", (0.75, 0.12), 36, 8),
    ("r", "I'M JUST THE MAKEUP ARTIST...", "m", (0.5, 0.9), 30, 12),
]

def draw():
    refs = ROOT / "output" / "manga" / "hisho" / "refs"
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
                        "--size", size, "--seed", "8500"], check=True, cwd=ROOT)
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
