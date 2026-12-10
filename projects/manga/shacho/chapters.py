"""Prints YouTube chapter times for SHACHO from the rendered scene audio (run after make_video.py).

  python3 projects/manga/shacho/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "shacho"
# Only the key moments go in the description (channel owner's rule); sections left out of NAMES are skipped.
NAMES = {"Highlights": "Highlights",
         "The Beginning": "The copy machine guy",
         "The moral choice: the report": "The red dot",
         "Yurika leaves": "My girlfriend dumps me",
         "The bar": "The woman at the bar",
         "Monday: the new CEO": "She's the new president",
         "Meanwhile: the plan": "The stolen seal",
         "The office stands up": "Sixty-two signatures",
         "The launch": "The launch: proof in five minutes",
         "What happened next": "What happened next",
         "Episode 2 door": "Ending"}


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


spec = json.loads((HERE / "script.json").read_text())
pad = spec.get("scene_pad", 0.7)
durs = [duration(OUT / f"scene{i:02d}.mp3") + pad for i in range(len(spec["scenes"]))]
n, first = 0, {}
for line in (HERE / "build.py").read_text().splitlines():
    m = re.match(r"\s*# ---- (.+) ----", line)
    if m:
        first.setdefault(m.group(1), n)
    elif line.startswith("    S("):
        n += 1
assert n == len(spec["scenes"]), (n, len(spec["scenes"]))
for name, i in first.items():
    if name not in NAMES:
        continue
    t = sum(durs[:i])
    print(f"{int(t // 60)}:{int(t % 60):02d} {NAMES[name]}")
print(f"total {sum(durs) / 60:.1f} min")
