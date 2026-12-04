"""Poster-style thumbnail options for KAKINE: one big picture and a few huge words (as for TONARI).

  python3 projects/manga/kakine/thumb_options.py     # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/kakine/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "engaged": ("exactly three people: {AYAKA_GOWN} in the middle with {SHO} on the right holding her arm with a smug "
                "smile, Ayaka looking back over her shoulder with teary longing eyes at {KAITO_SUIT} on the left, who "
                "stares at her with a heartbroken determined face, {PARTY}, close-up from the waist up, the three "
                "faces large in the right two thirds of the picture",
                [("ENGAGED TO", "w"), ("MY BEST", "w"), ("FRIEND", "y")], "lt", (0.62, 0.3)),
    "wall": ("{KAITO_HOME} on the left and {AYAKA_COAT} on the right on opposite sides of a tall gray concrete wall "
             "at night, each pressing one palm flat against the wall with eyes closed, sad and longing, red camellia "
             "petals falling, moonlight, only the two of them, the wall running down the middle of the picture, "
             "{WALL}",
             [("OUR MOMS", "w"), ("BUILT A", "w"), ("WALL", "r")], "lt", (0.6, 0.35)),
    "war": ("extreme close-up of {KIMIE} on the left and {SAYURI} on the right, nose to nose, glaring at each "
            "other with fierce furious eyes, a crackling bolt of lightning between their eyes, only the two of "
            "them, no man, {GALA}",
            [("OUR MOMS ARE", "w"), ("AT WAR", "r")], "cb", (0.5, 0.4)),  # faces fill both sides: words along the bottom
}

if __name__ == "__main__":
    for p in options("kakine", OPTS):
        print(p)
