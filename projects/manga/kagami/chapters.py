"""Prints YouTube chapter times for KAGAMI from the rendered scene audio (run after make_video.py).

  python3 projects/manga/kagami/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "kagami"
NAMES = {"Cold open: the interview room": "Then you'll want my notebook",
         "Three weeks earlier: the 500-yen coin": "Five hundred yen", "Rena": "Teach me how",
         "Goda's favor": "Our little saint", "Small things": "A gift from my mother",
         "The night of the 14th": "Can I borrow your badge?", "The morning: thirty million short": "Thirty million yen. Gone.",
         "Fired": "Not even a letter", "Mother": "Don't come home", "Meanwhile: the restaurant": "Meanwhile...",
         "The Guillotine": "The Guillotine", "The notebook": "Not one erasure", "The deal": "Then I'll lose honestly",
         "Goda's offer": "Three million in cash", "Kaito acts: the ticket machine": "The station remembers",
         "The bench": "Believe paper", "The badge": "Who had your badge?", "Mrs. Tachibana's mandarins": "Carrying her shoes",
         "Meanwhile: the nomination": "Get that notebook", "Meanwhile: Rena's doubt": "Little stars",
         "Rena comes back": "Drink your tea first", "Shion taken off the case": "Off the case",
         "Serial numbers": "The most boring man", "The car dealer": "A gift for his niece",
         "Friday: the ceremony": "The ceremony", "The proof": "Four proofs", "Rena breaks": "He promised me!",
         "Rena's regret": "Keep the ring", "Salmon onigiri": "I made too many", "Epilogue": "Three months later", "Ending: the coin": "Will I have to count twice?",
         "Episode 2 door": "Goda had help", "Host outro": "Thanks for watching!"}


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
