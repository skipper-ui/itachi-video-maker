"""Prints YouTube chapter times for OSHI from the rendered scene audio (run after make_video.py).

  python3 projects/manga/oshi/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "oshi"
NAMES = {"Cold open: the torn letter": "You don't get to quit", "One month earlier: who they are": "One month earlier",
         "The moral choice: Sunday": "Sunday is hers", "Small things": "Double knot",
         "The handshake event: Grandpa Shige": "Grandpa Shige", "Jealousy: the drama set": "Very jealous",
         "Why he quits": "Three hundred million", "The night of the photo": "Two more steps",
         "Meanwhile: the betrayal": "Post it at midnight", "The scandal": "Secret midnight date",
         "The low point": "He left the tea", "The turn: Grandpa Shige": "Row one, seat one",
         "Budokan": "Is that... RURI?!", "Seira breaks": "He promised me the center",
         "The show goes on": "My knot held", "Three months later": "Now you can never quit",
         "Episode 2 door": "Not Ruri. Me.", "Host outro": "Thanks for watching!"}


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
