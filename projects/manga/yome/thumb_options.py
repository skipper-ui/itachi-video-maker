"""Poster-style thumbnail options for YOME: one big picture and a few huge words (as for TONARI and KAKINE).

  python3 projects/manga/yome/thumb_options.py     # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/yome/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "war": ("extreme close-up of {SETSUKO_GALA} on the left and {AOI_DRESS} on the right, nose to nose, glaring at each "
            "other with fierce furious eyes, a crackling bolt of lightning between their eyes, Aoi's hair a short "
            "chin-length bob with red streaks and no braid, only the two of them, no man, {BALLROOM}",
            [("MY MOM VS", "w"), ("MY FIANCÉE", "p")], "cb", (0.5, 0.4)),  # faces fill both sides: words along the bottom
    "between": ("exactly three people: {YUSEI_TUX_SAD} in the middle, sweating and panicking, {SETSUKO_GALA} on the left "
                "and {AOI_DRESS} on the right each pulling one of his arms toward herself and glaring at each other "
                "across him, Setsuko with her long thick black braid over her shoulder, Aoi with her short chin-length red-streaked "
                "bob, comic anime style, "
                "close-up from the waist up, the three faces in the upper half of the picture, {BALLROOM}",
                [("WHO DO", "w"), ("I CHOOSE?", "y")], "cb", (0.5, 0.35)),
    "dress": ("{SETSUKO} on the left with her arms crossed and a cold smirk, facing {AOI_GOWN} on the right in a huge "
              "frilly wedding gown, glaring back furiously, Aoi's hair a short chin-length bob with red streaks and no "
              "braid, only the two of them, both faces large in the upper half of the picture, {BOUTIQUE}",
              [("SHE EVEN PICKS", "w"), ("MY BRIDE'S DRESS", "p")], "cb", (0.5, 0.35)),
}

if __name__ == "__main__":
    for p in options("yome", OPTS):
        print(p)
