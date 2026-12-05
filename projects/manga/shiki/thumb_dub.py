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
    "bl": (f"{C['HINAKO']} standing in a doorway on the right side of the picture, waist up, pointing to the left "
           f"with one hand that has exactly five fingers, an angry determined face, her camera swinging, the whole "
           f"left half of the picture an empty plain bridal-suite wall for speech bubbles, " + LOOK, "1024x576"),
    "r": (f"close-up of {C['HINAKO']} in front, hugging the arm of {C['HARUKI']} with a "
          f"playful teasing smile, just the small tip of her tongue peeking out between her lips, one eye winking, blushing, and just ONE bride standing behind them: {C['ERIKA_GOWN']} glaring with jealous tears, "
          f"Haruki panicking and sweating, exactly three people: one man and two women, no other women, only one bride, "
          f"only one woman with light-brown hair, a wedding hall with sunflowers, " + LOOK,
          "768x864"),
}
BUBBLES = [
    ("tl", "DO YOU STILL THINK ABOUT US?", "f", (0.24, 0.24), 34, 12),
    ("tl", "YOUR HEM IS TOO LONG...", "m", (0.78, 0.8), 32, 11),
    ("bl", "YOUR FIANCÉ IS A LIAR!", "r", (0.27, 0.3), 36, 11),
    ("bl", "WHAT!?", "m", (0.2, 0.8), 34, 8),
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
                        "--size", size, "--seed", "7900"], check=True, cwd=ROOT)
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
