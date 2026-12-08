"""Prints YouTube chapter times for OTOUTO from the rendered scene audio (run after make_video.py).

  python3 projects/manga/otouto/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "otouto"
NAMES = {"Cold open: the call": "She's carrying my baby, bro", "Twenty years earlier": "You're the big one",
         "First Monday: the ward": "The waving baby", "The family dinner": "Our first picture",
         "The cradle": "Measure twice", "Kanade at the workshop": "What's the land worth?",
         "Meanwhile: the hotel lounge": "Meanwhile...", "The soba shop": "The man in the gray suit",
         "The warning": "When is the baby due?", "The night before": "I'll make sure",
         "The wedding": "Those are the same picture", "The brothers": "I only took",
         "Three months later": "My first box", "Episode 2 door": "Your father isn't who you think",
         "Host outro": "Thanks for watching!"}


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
    t = sum(durs[:i])
    print(f"{int(t // 60)}:{int(t % 60):02d} {NAMES.get(name, name)}")
print(f"total {sum(durs) / 60:.1f} min")
