"""Prints YouTube chapter times for YOME from the rendered scene audio (run after make_video.py).

  python3 projects/manga/tonari/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "yome"
NAMES = {"Cold open: the engagement party": "Not good enough for my son", "The proposal": "Three months earlier",
         "Meeting the Ice Queen": "Meeting the Ice Queen", "The first dinner": "Eat mine first", "Seven a.m.": "Seven a.m.",
         "The Ice Queen comes to lunch": "One of everything", "The cousin's whisper": "The cousin", "The photo": "The photo",
         "The matchmaking photo": "Prettier than me?", "The building": "The building", "The engagement party": "The engagement party",
         "The villa pool": "The hat war", "The dress fitting": "The dress fitting", "What Hattori knows": "What Hattori knows",
         "What Tamaki knows": "What Tamaki knows", "The two of them": "Shuji.", "The plan": "The plan", "The gala": "The gala",
         "Ending": "Welcome to the family", "The wedding dinner": "The wedding dinner", "Episode 2 door": "The bride's mother",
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
