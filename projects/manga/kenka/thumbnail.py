"""Comic-page YouTube thumbnail (1280x720) for KENKA, in the channel's house style (projects/manga/STYLE.md).

  python3 projects/manga/kenka/thumbnail.py          # draw the three panels (local FLUX.2 klein + Real-ESRGAN), then lay out
  python3 projects/manga/kenka/thumbnail.py text     # only redo the bubbles and layout over the art already drawn

Panels: top-left, Minato shielding little Koharu as the gang brawl rages around them; bottom-left, Rin and Tsubaki
both holding out a spoon to him; right, Rin and Tsubaki glaring at each other with Minato (cast and sling) caught
between them on the rooftop.
The art uses the video's character portraits, so the faces match the video.
Output: output/manga/kenka/thumb/thumbnail.png
"""
import contextlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "output" / "manga" / "kenka" / "thumb"
PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"
ESRGAN = Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"
sys.path.insert(0, str(ROOT / "tools"))

with contextlib.redirect_stdout(io.StringIO()):  # the video's characters and style (build.py also rewrites script.json)
    B = runpy.run_path(str(HERE / "build.py"))
C, REFS, STYLE = B["C"], B["REFS"], B["STYLE"] + ", vibrant colors, glossy, dramatic lighting"

# (prompt, size) for each panel; the right panel is tall
ART = {
    "tl": ("{MINATO} hugging {KOHARU} tightly to shield her with his body, a brick flying toward his head, a chaotic "
           "brawl of young women in black jackets and young women in red bomber jackets with dust clouds behind them on "
           "a riverbank at sunset, his face in the upper middle of the picture", "1024x576"),
    "bl": ("exactly three people: {RIN} on the left and {TSUBAKI} on the right, each holding out a spoon toward "
           "{MINATO_HOME} in the middle, both blushing and glaring at each other, a cozy room at night, faces in the "
           "upper half of the picture", "1024x576"),
    "r": ("exactly three people: {RIN} and {TSUBAKI} face to face glaring at each other with sparks between their eyes, "
          "{MINATO_CAST} squeezed between them with a nervous sweat drop, a university rooftop with a chain-link fence at "
          "sunset, all three faces in the upper half of the picture", "768x848"),
}


def draw():
    spec = json.loads((HERE / "script.json").read_text())
    (OUT / "refs").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "output" / "manga" / "kenka" / "refs").glob("*.png"):
        if not (OUT / "refs" / f.name).exists():
            shutil.copy(f, OUT / "refs" / f.name)
    for k, (prompt, size) in ART.items():
        art = OUT / f"art-{k}.png"
        if art.exists():
            continue
        work = OUT / k
        work.mkdir(exist_ok=True)
        if not (work / "refs").exists():
            shutil.copytree(OUT / "refs", work / "refs")
        import re
        refs = sorted({REFS[n] for n in re.findall(r"\{(\w+)\}", prompt)})
        script = work / "script.json"
        script.write_text(json.dumps({"style": STYLE, "characters": spec["characters"],
                                      "scenes": [{"image": prompt.format(**C) + ", " + STYLE, "refs": refs}] * 3},
                                     indent=1))
        subprocess.run([str(PY), str(ROOT / "tools" / "flux_local.py"), str(script), str(work), "--size", size,
                        "--seed", os.environ.get("SEED", "8200")], check=True, cwd=ROOT)
    # three tries per panel are drawn; the chosen one is copied to art-<panel>.png by hand (see PICK) and upscaled
    for k, n in PICK.items():
        art = OUT / f"art-{k}.png"
        if not art.exists() and (OUT / k / f"scene{n:02d}.png").exists():
            shutil.copy(OUT / k / f"scene{n:02d}.png", art)
            subprocess.run([str(PY), str(ROOT / "tools" / "upscale.py"), str(ESRGAN), str(art)], check=True, cwd=ROOT)


PICK = {"tl": 1, "bl": 1, "r": 1}  # which of the three tries to use for each panel


def text():
    from comic_thumb import page
    page({k: OUT / f"art-{k}.png" for k in ART},
         bubbles=[("tl", "LOOK OUT!", "m", (0.74, 0.74), 34, 10),
                  ("bl", "SAY AAH!", "f", (0.78, 0.8), 34, 10),
                  ("r", "CHOOSE, MINATO.", "f", (0.3, 0.13), 34, 9),
                  ("r", "ME... OR HER!", "f", (0.74, 0.86), 34, 9)],
         labels=[("tl", "I GOT CAUGHT IN THEIR WAR", (0.975, 0.04)), ("bl", "NOW THEY BOTH NURSE ME", (0.975, 0.04)),
                 ("r", "AND BOTH WANT ME", (0.975, 0.62))],
         host=ROOT / "output" / "channel" / "art-square.png", out=OUT / "thumbnail.png",
         focus={"tl": (0.5, 0.3), "bl": (0.6, 0.4), "r": (0.5, 0.2)})
    print(OUT / "thumbnail.png")


if __name__ == "__main__":
    if sys.argv[1:] != ["text"]:
        draw()
    if all((OUT / f"art-{k}.png").exists() for k in ART):
        text()
