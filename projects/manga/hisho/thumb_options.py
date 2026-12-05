"""Poster-style thumbnail options for HISHO: one big picture and a few huge words.

  python3 projects/manga/hisho/thumb_options.py     # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/hisho/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "between": ("exactly three people, each one only once: {ITSUKI} in the middle sweating and panicking, {MIZUKI} on "
                "the left with her black hair in a high chignon holding a plum lipstick up toward his face, {AKANE} on the "
                "right with her red curls holding an orange-red lipstick up toward his face, the two women glaring at "
                "each other across him, comic anime style, close-up from the waist up, the three faces in the upper half "
                "of the picture, {MAKEUP}",
                [("TWO BOSSES", "w"), ("WANT ME", "p")], "cb", (0.5, 0.35)),
    "war": ("extreme close-up of {MIZUKI} on the left with her black hair in a high chignon and {AKANE} on the right with "
            "her red curls, nose to nose, glaring at each other with fierce furious eyes, a crackling bolt of lightning "
            "between their eyes, only the two of them, no man, {GLASS}",
            [("ICE VS", "w"), ("FIRE", "r")], "cb", (0.5, 0.4)),
}

if __name__ == "__main__":
    for p in options("hisho", OPTS):
        print(p)
