"""Writes a readable SCRIPT.md (for review) from a manga project's build.py and script.json.

  python3 tools/script_md.py projects/manga/futago "Cast line" "Hook line"

Sections come from the "# ---- name ----" comments in build.py; each S( call is one panel.
Narration is shown in italics, dialogue as **NAME:** lines.
"""
import json
import re
import sys
from pathlib import Path

proj = Path(sys.argv[1])
cast, hook = (sys.argv[2:4] + ["", ""])[:2]
src = (proj / "build.py").read_text()
spec = json.loads((proj / "script.json").read_text())

# Order of section markers and panels in the source.
marks = [(m.start(), "sec", m.group(1)) for m in re.finditer(r"^\s*# ---- (.+?) ----", src, re.M)]
marks += [(m.start(), "panel", None) for m in re.finditer(r"^\s{4}S\(", src, re.M)]
marks.sort()
assert sum(1 for m in marks if m[1] == "panel") == len(spec["scenes"]), "panel count mismatch"

name = proj.name.upper()
out = [f"# {name} — script (episode 1)", "", f"**Title:** {spec['title']}", ""]
if cast:
    out += [f"**Cast:** {cast}", ""]
out += ["*Bold names = speech bubbles ((thinking) = the speaker's thoughts, still in a bubble). "
        "Italic lines = the narration box.*", "",
        f"{len(spec['scenes'])} panels. " + hook, ""]
i = 0
for _, kind, title in marks:
    if kind == "sec":
        out += ["", f"## {title}", ""]
        continue
    sc = spec["scenes"][i]
    i += 1
    if not sc["lines"]:
        out.append("- (No dialogue)")
    for who, text, *rest in sc["lines"]:
        thought = " *(thinking)*" if rest and "thinking" in rest[0].get("tone", "") else ""
        out.append(f"- *{text}*" if who == "narrator" else f"- **{who.upper()}:**{thought} {text}")
    out.append("")
(proj / "SCRIPT.md").write_text("\n".join(out).rstrip() + "\n")
print(proj / "SCRIPT.md")
