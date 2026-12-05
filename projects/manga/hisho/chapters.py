"""Prints YouTube chapter times for HISHO from the rendered scene audio (run after make_video.py).

  python3 projects/manga/tonari/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "hisho"
NAMES = {"Cold open: the makeup room": "If you do her face, you're fired", "One week earlier: the CEO's office": "One week earlier",
         "The corridor: the bribe": "A million yen", "8 a.m.: Mizuki": "Snow Plum", "1 p.m.: Akane": "Ember",
         "The elevator": "That's HIS color", "Two lunches": "Two lunches", "Meanwhile: Kensuke's office": "Meanwhile...",
         "The rooftop: Mizuki without makeup": "Don't look at me", "The vending machine: Akane": "I'm just loud",
         "The leak": "The leak", "The glass wall": "Whose side are you on?", "The makeup room: the empty slots": "The empty slots",
         "One room, two directors": "Truce", "The launch": "The launch", "Epilogue": "Two Faces",
         "Ending: dinner": "Could I eat both?", "Episode 2 door": "Exclusively?!", "Host outro": "Thanks for watching!"}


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
