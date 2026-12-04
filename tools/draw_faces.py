"""Draws the faces for a manga dub's reaction circles (make_video.py "react"), with the local FLUX model.

  ~/.venvs/imagegen/bin/python tools/draw_faces.py projects/manga/<p>/script.json

The script lists them as "faces": {"itsuki_sweat": {"image": prompt, "refs": ["itsuki"]}, ...}. Each is drawn with
the character's reference portrait (output/.../refs/<who>.png) into output/.../faces/<key>.png; existing faces are
kept. Run it after the portraits and before the panels' render (never next to another FLUX job).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(script):
    spec = json.loads(script.read_text())
    rel = script.parent.resolve().relative_to((ROOT / "projects").resolve())
    out = ROOT / "output" / rel
    faces = out / "faces"
    faces.mkdir(parents=True, exist_ok=True)
    todo = {k: v for k, v in (spec.get("faces") or {}).items() if not (faces / f"{k}.png").exists()}
    if not todo:
        print("all faces drawn")
        return
    work = out / "faces_work"
    if work.exists():
        shutil.rmtree(work)
    (work / "refs").mkdir(parents=True)
    refs = sorted({r for v in todo.values() for r in v["refs"]})
    for r in refs:
        shutil.copy(out / "refs" / f"{r}.png", work / "refs" / f"{r}.png")
    keys = list(todo)
    (work / "script.json").write_text(json.dumps({"characters": {r: r for r in refs},  # flux_local loads only these refs
                                                  "scenes": [todo[k] for k in keys]}, indent=1))
    subprocess.run([sys.executable, str(ROOT / "tools" / "flux_local.py"), str(work / "script.json"), str(work),
                    "--seed", "3100", "--size", "768x768"], check=True, cwd=ROOT)
    for i, k in enumerate(keys):
        shutil.move(work / f"scene{i:02d}.png", faces / f"{k}.png")
    shutil.rmtree(work)
    print(f"drew {len(keys)} faces into {faces}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
