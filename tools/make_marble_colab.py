"""Writes the Google Colab notebook that renders the realistic marble Short on Colab's free GPU.

  python3 tools/make_marble_colab.py output/shorts/marble/colab/marble_colab.ipynb

The notebook expects marble_kit.zip (tools/marble_*.py, fonts, the tune spec) to be uploaded when asked. Frames are
saved to the user's Google Drive (MyDrive/marble_render), so a disconnected session resumes where it stopped.
"""
import json
import sys
from pathlib import Path


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


RUN = '''
import subprocess, sys
def run(args):
    """Run the renderer and print its progress lines as they come."""
    p = subprocess.Popen(["/content/bl/bin/python", "tools/marble_blender.py", "projects/shorts/marble/01.json",
                          OUT] + args, cwd="/content/marble_kit", stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, bufsize=1)
    for line in p.stdout:
        if line.startswith(("frame", "rendering on", "no GPU", "Traceback", "  File", "Error")) or "Error" in line \\
                or line.strip().endswith(".mp4"):
            print(line, end="", flush=True)
    return p.wait()
'''

cells = [
    md('''
# Marble Short: realistic render on a free GPU

Run the cells **one by one, from top to bottom** (click the ▶ button on each cell and wait for it to finish).

**Before you start:** menu **Runtime → Change runtime type → T4 GPU → Save**.
'''),
    md("## 1. Check the GPU\nShould print a line with **Tesla T4**. If it says the command is not found, set the runtime type to T4 GPU (see above) and run this cell again."),
    code("!nvidia-smi -L"),
    md("## 2. Connect Google Drive\nThe frames are saved to your Drive (folder **marble_render**), so if Colab disconnects you don't lose them. Click **Connect to Google Drive** and allow it."),
    code('''
from google.colab import drive
drive.mount("/content/drive")
OUT = "/content/drive/MyDrive/marble_render/01_blender"
'''),
    md("## 3. Upload the kit\nClick **Choose files** and pick **marble_kit.zip**."),
    code('''
import zipfile, os
from google.colab import files
if not os.path.exists("/content/marble_kit"):
    up = files.upload()
    name = next(iter(up))
    zipfile.ZipFile(name).extractall("/content")
print(sorted(os.listdir("/content/marble_kit/tools")))
'''),
    md("## 4. Install Blender (about 3–5 minutes)"),
    code('''
!apt-get -qq install -y libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libxkbcommon0 > /dev/null
!pip -q install uv
!uv venv -q /content/bl --python 3.13
!uv pip install -q --python /content/bl/bin/python bpy==5.3.0 pillow
!/content/bl/bin/python -c "import bpy; print('Blender', bpy.app.version_string)"
'''),
    md("## 5. Test one frame\nRenders a single frame (about 1 minute including set-up) and shows it. It should say **rendering on OPTIX** (or CUDA)."),
    code(RUN + '''
from IPython.display import Image, display
run(["--frames", "60", "--gpu", "--samples", "64"])
display(Image(OUT + "/test_60_post.jpg", width=360))
'''),
    md('''
## 6. Render the whole Short (about 1.5–2.5 hours)
Keep this browser tab open. If Colab disconnects, reconnect, run **cells 2, 3, 4** again, then run this cell again:
it continues from the last saved frame.
'''),
    code(RUN + '''
run(["--gpu", "--samples", "64"])
print("frames done:", len(os.listdir(OUT + "/frames")))
'''),
    md("## 7. Add titles and music, then download\nWrites **01_blender.mp4** (also saved in your Drive) and downloads it."),
    code(RUN + '''
run(["--finish"])
files.download(OUT + ".mp4")
'''),
]

nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                   "kernelspec": {"display_name": "Python 3", "name": "python3"}},
      "cells": cells}
out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(nb, indent=1))
print(out)
