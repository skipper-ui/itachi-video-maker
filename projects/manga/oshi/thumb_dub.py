"""OSHI thumbnail in the top manga-dub layout (tools/dub_thumb.py): the torn letter and the betrayal on the left, the payoff on the right.

  python3 projects/manga/oshi/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/oshi/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/oshi/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "oshi" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['RURI']} on the right side of the picture, angry pout, glaring, tearing a blank white sheet "
           f"of paper in half with both hands, torn blank paper pieces flying, nothing written anywhere, a backstage "
           f"dressing room with a light-bulb mirror, plain wall on the left half, only one person in the whole "
           f"picture, " + LOOK, "1024x576", ["RURI"]),
    "bl": (f"close-up of {C['SEIRA']} on the right side of the picture with a cold sly smirk, half-closed eyes, holding "
           f"a smartphone with a dark blank screen near her cheek, a night office with a city skyline window, plain "
           f"dark wall on the left half, only one person in the whole picture, " + LOOK, "1024x576", ["SEIRA"]),
    "r": (f"exactly two people, each drawn once, nobody else: {C['TAKUMI_SUIT']} kneeling and smiling gently, tying the "
          f"lace of a white boot, and {C['RURI_STAGE']} standing above him blushing bright pink with a shy happy smile, "
          f"backstage of a concert arena with soft stage lights, plain dark curtain above their heads, " + LOOK,
          "768x864", ["TAKUMI_SUIT", "RURI_STAGE"]),
}
BUBBLES = [
    ("tl", "YOU DON'T GET TO QUIT.", "f", (0.25, 0.3), 34, 11),
    ("bl", "POST IT AT MIDNIGHT.", "f", (0.25, 0.3), 36, 10),
    ("bl", "I'LL PROTECT STELLAR...", "f", (0.22, 0.78), 30, 11),
    ("r", "DOUBLE KNOT.", "m", (0.3, 0.12), 36, 8),
    ("r", "WHO TIES MY SHOES WHEN I'M 30?", "f", (0.72, 0.3), 30, 11),
    ("r", "SAME GUY.", "m", (0.3, 0.9), 36, 8),
]

def draw():
    refs = ROOT / "output" / "manga" / "oshi" / "refs"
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
                        "--size", size, "--seed", "8400"], check=True, cwd=ROOT)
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
