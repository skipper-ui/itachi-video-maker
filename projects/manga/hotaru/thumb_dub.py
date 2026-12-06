"""HOTARU thumbnail in the top manga-dub layout (tools/dub_thumb.py): the bus stop on the left, the reunion on the right.

  python3 projects/manga/hotaru/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/hotaru/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/hotaru/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "hotaru" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "tears, rosy cheeks, close-up, faces large in the frame, emotional manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['KID']} sitting alone on a wet bus stop bench at night in heavy rain, big tears running "
           f"down his cheeks, hugging his knees, his face on the right side of the picture, the left half plain dark "
           f"rainy night sky, " + LOOK, "1024x576", ["KID"]),
    "bl": (f"close-up of {C['AKEMI_YOUNG']} crouching under a clear umbrella in the rain at night, a warm gentle "
           f"smile, holding out one hand with exactly five fingers, her face on the right side of the picture, the "
           f"left half a plain dark wet wall, " + LOOK, "1024x576", ["AKEMI_YOUNG"]),
    "r": (f"exactly two people, close-up: {C['AKEMI']} in front crying with joy, both hands over her mouth, big tears, "
          f"and {C['ASAHI']} behind her holding a black umbrella over her, smiling gently with teary eyes, a small "
          f"flower stall in the rain at night with glowing neon lights, plain dark sky above their heads, " + LOOK,
          "768x864", ["AKEMI", "ASAHI"]),
}
BUBBLES = [
    ("tl", "MOMMY SAID TO WAIT HERE...", "m", (0.25, 0.3), 32, 11),
    ("bl", "HEY, LITTLE ONE...", "f", (0.25, 0.25), 32, 10),
    ("bl", "DO YOU LIKE OMURICE?", "f", (0.25, 0.75), 34, 11),
    ("r", "...ASAHI?!", "f", (0.3, 0.12), 40, 10),
    ("r", "20 YEARS LATER... I FOUND YOU.", "m", (0.72, 0.3), 32, 11),
    ("r", "YOU NEVER CAME BACK!", "m", (0.3, 0.9), 32, 11),
]


def draw():
    refs = ROOT / "output" / "manga" / "hotaru" / "refs"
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
                        "--size", size, "--seed", "8100"], check=True, cwd=ROOT)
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
