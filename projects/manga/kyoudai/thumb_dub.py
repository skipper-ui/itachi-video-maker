"""KYOUDAI thumbnail in the top manga-dub layout (tools/dub_thumb.py): the poisoned tea on the left, the three sisters on the right.

  python3 projects/manga/kyoudai/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/kyoudai/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/kyoudai/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "kyoudai" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['TETSUZO']} on the right side of the picture, pale and sweating, clutching his chest, a "
           f"tipped-over teacup on a white tablecloth, a candlelit dining room, plain wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["TETSUZO"]),
    "bl": (f"close-up of {C['MAI_DRESS']}, drawn as an elegant grown woman of 24 like "
           f"an office lady, a mature slender face with a defined jaw, normal-sized calm adult eyes, light lipstick, "
           f"tall adult body, not a child, not a teenager, not chibi, on the right side of the picture, a single tear on "
           f"her cheek, shocked and pale, holding a small round ceramic teapot painted with little green leaves, a candlelit dining room, plain wall on the left half, only one person in the whole picture, " + LOOK,
           "1024x576", ["MAI_DRESS"]),
    "r": (f"exactly three people, each drawn once, nobody else: {C['TAKERU']} in the middle, calm with one sweat drop, "
          f"a man only slightly taller than the women, {C['ERINA']} on the left hugging his left arm with a flirty smile, "
          f"and {C['KAORI']} on the right with a high ponytail holding his right arm with a cold jealous look, the two "
          f"women glaring at each other across him, a grand mansion hall with a chandelier, plain light wall above "
          f"their heads, " + LOOK, "768x864", ["TAKERU", "ERINA", "KAORI"]),
}
BUBBLES = [
    ("tl", "IT'S HAPPENING AGAIN...", "m", (0.25, 0.3), 32, 10),
    ("bl", "IT'S JUST CHAMOMILE!", "f", (0.25, 0.3), 32, 9),
    ("r", "NO, MINE!", "f", (0.14, 0.75), 32, 7),
    ("r", "HE'S MINE.", "f", (0.86, 0.75), 32, 7),
    ("r", "ONE OF THEM IS A POISONER.", "m", (0.5, 0.93), 28, 12),
]

def draw():
    refs = ROOT / "output" / "manga" / "kyoudai" / "refs"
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
                        "--size", size, "--seed", "9470"], check=True, cwd=ROOT)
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
