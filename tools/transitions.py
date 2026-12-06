"""Lists every change of place in a manga script, so none goes without a bridge (channel owner's rule).

  python3 tools/transitions.py projects/manga/<p>/script.json

Each panel carries "place" (build.py sets it from the first {PLACE} in the prompt, or place="..."). For every pair of
panels where the place changes, prints the last line before the cut and the first line after it, and whether the
panel after the cut is marked as a bridge ("bridge": "..." on the scene: the narration box, a line or a picture that
tells the viewer where we are going or where we are, and why). A change without a bridge is an error: add an arrival
or departure panel, a "Meanwhile, at..." box, a phone call, a reason to go, and mark it with bridge="...".
Exit code 1 when any change has no bridge.
"""
import json
import sys
from pathlib import Path

scenes = json.loads(Path(sys.argv[1]).read_text())["scenes"]
missing = 0
for i in range(1, len(scenes)):
    a, b = scenes[i - 1], scenes[i]
    if a.get("place") == b.get("place"):
        continue
    last = a["lines"][-1][1] if a["lines"] else ""
    first = b["lines"][0][1] if b["lines"] else ""
    ok = bool(b.get("bridge"))
    missing += not ok
    print(f"{'ok ' if ok else 'NO '} panel {i - 1} -> {i}: {a.get('place')} -> {b.get('place')}")
    print(f"      before: {last[:90]}")
    print(f"      after:  {first[:90]}")
    if ok:
        print(f"      bridge: {b['bridge']}")
print(f"\n{missing} change(s) of place without a bridge")
sys.exit(1 if missing else 0)
