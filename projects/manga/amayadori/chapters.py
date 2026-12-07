"""Prints YouTube chapter times for AMAYADORI from the rendered scene audio (run after make_video.py).

  python3 projects/manga/amayadori/chapters.py

Sections are the "# ---- name ----" markers in build.py; each starts at its first panel (a repeated name keeps its first).
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "output" / "manga" / "amayadori"
NAMES = {"Cold open: the knock": "Are you Ren Aoki?", "Ten years earlier": "That's all you'll ever be",
         "That night: the rice ball": "Grandpa's Fridays", "The next morning: the call": "Or we report a kidnapping",
         "A day at the shop": "One cloth, two corners", "Ms. Shirakawa": "Her homeroom teacher",
         "Meanwhile: the mansion": "Meanwhile...", "The diary": "One page. Only one.", "The cat bento": "It's a cat",
         "The DNA test": "Zero percent", "Lunch anyway": "A father when I see one", "Hina knows": "You're not my dad",
         "Kurosaki comes": "Five million yen", "The social worker": "Legally, she's home",
         "Mayu at the gate": "Who do you think you are?", "The park": "I've never lost a student",
         "The court summons": "Three lawyers. One rice cooker.", "Flashback: Mr. Hayami": "Promise me",
         "Mayu at closing time": "Dad's Friday rice ball", "Meanwhile: the plan": "Children forget",
         "The night before": "Don't change a word", "The 29th: the corridor": "Your tie is crooked",
         "The hearing": "Not by blood", "The envelope": "I never opened it", "Grandma Tome and Hina": "The pink umbrella",
         "Mayu breaks": "Stop! It's true!", "The corridor after": "A price", "Epilogue": "Three months later",
         "The thirtieth": "Make a wish", "Ending: five in the morning": "Mine is lumpy",
         "Episode 2 door": "The second envelope", "Host outro": "Thanks for watching!"}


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
