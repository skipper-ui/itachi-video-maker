"""Prints YouTube chapter times for TONARI from the rendered scene audio (run after make_video.py).

  python3 projects/manga/tonari/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "tonari"
NAMES = {"Cold open: the festival": "Back off, he's my husband", "The wedding that never happened": "The bride never came",
         "Nao": "Three years later", "The doorway": "The new neighbor", "That night": "Prettier than me?",
         "The elevator": "The elevator", "The balcony": "Balcony yoga war", "The strawberries": "The last strawberries",
         "Two bentos": "Two lunches", "Sugar at midnight": "Sugar at midnight", "Nao's counter-attack": "Two can play",
         "The anniversary dinner": "The anniversary dinner", "The rooftop pool": "The pool party",
         "Karen's side": "Karen's side", "The photos": "The photos", "The stairwell": "The stairwell",
         "The festival": "The summer festival", "9:02": "9:02", "The trap": "The trap", "Ending": "The end",
         "Episode 2 door": "The new president", "Host outro": "Thanks for watching!"}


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
