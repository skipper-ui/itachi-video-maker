"""YOME thumbnail in the top manga-dub layout (tools/dub_thumb.py): the mother and the fiancee on the left, the tug of war on the right.

  python3 projects/manga/yome/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/yome/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/yome/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "yome" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['SETSUKO']} on the right side of the picture with an ice-cold glare and a thin smile, "
           f"holding a glass of red wine, a luxury penthouse, plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["SETSUKO"]),
    "bl": (f"close-up of {C['AOI_CHEF']} on the right side of the picture with a confident warm determined smile, one eyebrow "
           f"raised playfully, holding a ladle, friendly and spirited, not evil, not scary, a small busy restaurant "
           f"kitchen, plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["AOI_CHEF"]),
    "r": (f"exactly three people, each drawn once, nobody else: {C['YUSEI']} in the middle, a man only slightly taller than "
          f"both women, his head just a little above theirs, normal height, panicking with one big sweat drop on his own forehead, {C['SETSUKO']} on the left, calm "
          f"and composed with no sweat at all, pulling his left arm and glaring, and {C['AOI']} on the right, no sweat, "
          f"pulling his right arm and glaring, the two women glaring at each other across him, a luxury hotel ballroom, plain light "
          f"wall above their heads, " + LOOK, "768x864", ["YUSEI", "SETSUKO", "AOI"]),
}
BUBBLES = [
    ("tl", "DISAPPEAR QUIETLY.", "f", (0.25, 0.3), 36, 9),
    ("bl", "EAT MINE FIRST.", "f", (0.25, 0.3), 38, 8),
    ("r", "HE'S MY SON.", "f", (0.16, 0.6), 34, 7),
    ("r", "HE'S MY FIANCE!", "f", (0.84, 0.6), 32, 8),
    ("r", "MOM... AOI... PLEASE!", "m", (0.5, 0.93), 32, 12),
]

def draw():
    refs = ROOT / "output" / "manga" / "yome" / "refs"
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
                        "--size", size, "--seed", "9300"], check=True, cwd=ROOT)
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
