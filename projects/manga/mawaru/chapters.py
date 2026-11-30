"""Prints YouTube chapter times for MAWARU from the rendered scene audio (run after make_video.py).

  python3 projects/manga/mawaru/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel.
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "mawaru"
NAMES = {"Cold open: the 42nd confession": "The 42nd 'I love you'", "Loop 1": "December 24th, loop 1",
         "Loops": "Living the same day", "Loop 42: the notebook": "Her notebook: 359",
         "The confession at the shrine": "The red charm", "Her first December 24th": "Her first December 24th",
         "The choice": "Let's fight it together", "The night of the fire": "3:12 a.m.",
         "Tomorrow": "December 25th", "The charm": "Fifty years", "Epilogue": "Next Christmas",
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
        first[m.group(1)] = n
    elif line.startswith("    S("):
        n += 1
assert n == len(spec["scenes"]), (n, len(spec["scenes"]))
for name, i in first.items():
    t = sum(durs[:i])
    print(f"{int(t // 60)}:{int(t % 60):02d} {NAMES.get(name, name)}")
print(f"total {sum(durs) / 60:.1f} min")
