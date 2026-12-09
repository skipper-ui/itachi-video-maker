"""Prints YouTube chapter times for KYOUDAI from the rendered scene audio (run after make_video.py).

  python3 projects/manga/kyoudai/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "kyoudai"
# Only the key moments go in the description (channel owner's rule); sections left out of NAMES are skipped.
NAMES = {"Cold open: the birthday": "One of them is poisoning him",
         "Three months earlier: the store": "I saved a billionaire",
         "The three sisters": "Three daughters",
         "The moral choice: the first night": "Five million to spy",
         "The pattern": "The Sunday tea",
         "Meanwhile": "The doctor's blend",
         "The setup": "Framed",
         "The birthday": "The dead basil plant",
         "Three months later": "Which one do you like best?",
         "Episode 2 door": "The fourth daughter"}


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
