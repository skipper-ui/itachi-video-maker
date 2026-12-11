"""Prints YouTube chapter times for ONII-CHAN (KIZUNA episode 2) from the rendered scene audio (run after make_video.py).

  python3 projects/manga/kizuna2/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "kizuna2"
# Only the key moments go in the description (channel owner's rule); sections left out of NAMES are skipped.
NAMES = {"Highlights": "Highlights",
         "The Beginning": "He vanished three days ago",
         "The man in the suit": "The man in the expensive suit",
         "The phone number": "Who sent him?",
         "The hospital": "The accident nobody told me about",
         "Fifty-eight letters": "Fifty-eight letters",
         "One door": "Missed him by one train door",
         "The shrine: one cake": "On my birthday, I found him",
         "The CEO announcement: the truth": "The truth, in front of everyone",
         "Ending: the episode 3 door": "Ending"}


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
