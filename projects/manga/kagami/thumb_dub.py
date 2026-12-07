"""KAGAMI thumbnail in the top manga-dub layout (tools/dub_thumb.py): the frame on the left, the proof on the right.

  python3 projects/manga/kagami/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
  python3 projects/manga/kagami/thumb_dub.py --layout   # lays out again from the drawn art
Output: output/manga/kagami/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "kagami" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, shining "
        "eyes, rosy cheeks, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "one single picture, no text, no letters, no watermark")
PANELS = {  # panel: (prompt, size, characters)
    "tl": (f"close-up of {C['RENA']} on the right side of the picture, leaning in with a too-sweet smile and one eye "
           f"winking, holding up a white staff ID badge on a lanyard, a dark empty bank office at night, plain dark "
           f"wall on the left half, " + LOOK, "1024x576", ["RENA"]),
    "bl": (f"close-up of {C['RENA']} on the right side of the picture crying fake tears, pointing to the left with one "
           f"hand that has exactly five fingers, mouth open shouting, a bank back office, plain gray wall on the left "
           f"half, " + LOOK, "1024x576", ["RENA"]),
    "r": (f"exactly two people, close-up: {C['KAITO']} in front holding up a small black notebook toward the viewer "
          f"with a calm determined smile, and {C['SHION']} beside him with arms crossed and a cool confident smirk, "
          f"a bank head office hall behind them, plain light wall above their heads, " + LOOK,
          "768x864", ["KAITO", "SHION"]),
}
BUBBLES = [
    ("tl", "CAN I BORROW YOUR BADGE?", "f", (0.25, 0.3), 32, 11),
    ("bl", "HE STOLE 30 MILLION!", "f", (0.25, 0.3), 36, 10),
    ("bl", "WHAT!?", "m", (0.2, 0.8), 34, 8),
    ("r", "THEN YOU'LL WANT MY NOTEBOOK.", "m", (0.3, 0.12), 32, 12),
    ("r", "I BELIEVE PAPER.", "f", (0.72, 0.3), 34, 10),
    ("r", "SIX YEARS. IN PENCIL.", "m", (0.3, 0.9), 32, 11),
]

def draw():
    refs = ROOT / "output" / "manga" / "kagami" / "refs"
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
