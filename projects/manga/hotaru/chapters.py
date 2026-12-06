"""Prints YouTube chapter times for HOTARU from the rendered scene audio (run after make_video.py).

  python3 projects/manga/hotaru/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "hotaru"
NAMES = {"Cold open: the flower stall in the rain": "Do you still draw a heart in the ketchup?",
         "Twenty years earlier: the bus stop": "Mommy will be right back", "The bar Hotaru": "Do you like omurice?",
         "The tin can": "My school in a tin can", "The man in the trench coat": "Mr. Saeki",
         "The day they took him": "You promised!", "Now: her side of it": "Why didn't you come?",
         "Hotaru Kitchen": "Hotaru Kitchen", "The apartment": "Let me return one night",
         "The kitchen": "Head of omurice", "Small things": "Your collar's crooked",
         "Meanwhile: Saeki": "Meanwhile...", "Reina's suspicion": "You love him, don't you?",
         "The lie": "She sold you", "She leaves again": "Just like a bus stop", "The mother": "I'm his mother",
         "What Reina found": "What Reina found", "Mama Fuji": "240 letters", "The river": "The fireflies",
         "The signing": "The signing", "Epilogue": "What became of them", "Ending: omurice": "The heart means it's free",
         "Episode 2 door": "A lawyer?!", "Host outro": "Thanks for watching!"}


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
