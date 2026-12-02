"""Prints YouTube chapter times for KENKA from the rendered scene audio (run after make_video.py).

  python3 projects/manga/kenka/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel.
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "kenka"
NAMES = {"Cold open: the rooftop": "Choose, Minato", "The shortcut": "The shortcut home",
         "The hospital": "Two angry angels", "Two nurses": "Two nurses, one patient", "Night talks": "Night talks",
         "Eight years ago": "Eight years ago", "The letters": "Who wrote the letters?", "The festival": "The festival",
         "The trap": "The trap", "One month later": "One month later", "The rooftop": "The answer",
         "Episode 2 door": "The transfer student", "Ending": "The end", "Host outro": "Thanks for watching!"}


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
        first[m.group(1)] = n
    elif line.startswith("    S("):
        n += 1
assert n == len(spec["scenes"]), (n, len(spec["scenes"]))
for name, i in first.items():
    t = sum(durs[:i])
    print(f"{int(t // 60)}:{int(t % 60):02d} {NAMES.get(name, name)}")
print(f"total {sum(durs) / 60:.1f} min")
