"""SHIKI thumbnail in the top manga-dub layout (tools/dub_thumb.py): setup on the left, payoff on the right.

  python3 projects/manga/shiki/thumb_dub.py      # draws the panel art (local FLUX.2 klein), then lays out 2 versions
Output: output/manga/shiki/thumb_dub/thumbnail-1.png, thumbnail-2.png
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
OUT = ROOT / "output" / "manga" / "shiki" / "thumb_dub"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"

with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
C = B["C"]
LOOK = ("glossy modern anime illustration, vibrant saturated colors, soft glow, big expressive anime eyes, blushing "
        "cheeks, sweat drops, close-up, faces large in the frame, romcom manga dub thumbnail art, clean line art, "
        "no text, no letters, no speech bubbles, no watermark")
PANELS = {  # panel: (prompt, size)
    "tl": (f"close-up of {C['ERIKA_GOWN']} looking down tenderly with teary eyes, and {C['HARUKI']} kneeling at her "
           f"hem with a safety pin, looking away, flustered and sweating, a bridal suite with the sea behind, " + LOOK,
           "1024x576"),
    "bl": (f"close-up of {C['HINAKO']} bursting through a door, pointing straight at the viewer with an angry "
           f"determined face, her camera swinging, a bridal suite, dramatic, " + LOOK, "1024x576"),
    "r": (f"close-up of {C['HINAKO']} in front, hugging the arm of {C['HARUKI']} and sticking her tongue out with a "
          f"smug blushing grin, {C['ERIKA_GOWN']} behind them glaring with jealous tears, Haruki in the middle "
          f"panicking and sweating, exactly three people, each only once, a wedding hall with sunflowers, " + LOOK,
          "768x864"),
}
BUBBLES = [
    ("tl", "DO YOU STILL THINK ABOUT US?", "f", (0.24, 0.24), 34, 12),
    ("tl", "YOUR HEM IS TOO LONG...", "m", (0.78, 0.8), 32, 11),
    ("bl", "YOUR FIANCÉ IS A LIAR!", "r", (0.72, 0.26), 38, 11),
    ("bl", "WHAT!?", "m", (0.16, 0.8), 36, 8),
    ("r", "HE'S MINE NOW, SIS!", "f", (0.3, 0.12), 38, 10),
    ("r", "HE WAS MY EX FIRST!", "r", (0.72, 0.36), 34, 10),
    ("r", "I'M JUST THE PLANNER!?", "m", (0.5, 0.88), 34, 12),
]


def draw():
    refs = ROOT / "output" / "manga" / "shiki" / "refs"
    for name, (prompt, size) in PANELS.items():
        work = OUT / name
        if all((work / f"scene{i:02d}.png").exists() for i in range(2)):
            continue
        (work / "refs").mkdir(parents=True, exist_ok=True)
        who = sorted({B["REFS"][k] for k in C if k in B["REFS"] and C[k] in prompt and "_" not in k})
        who = sorted(set(who) | ({"erika"} if C["ERIKA_GOWN"] in prompt else set()))
        for r in who:
            shutil.copy(refs / f"{r}.png", work / "refs" / f"{r}.png")
        (work / "script.json").write_text(json.dumps({"characters": {r: r for r in who},
                                                      "scenes": [{"image": prompt, "refs": who}] * 2}, indent=1))
        subprocess.run([str(PY), str(ROOT / "tools" / "flux_local.py"), str(work / "script.json"), str(work),
                        "--size", size, "--seed", "7700"], check=True, cwd=ROOT)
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
