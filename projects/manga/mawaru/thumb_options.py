"""New poster-style thumbnail options for MAWARU (the comic-page one got few clicks).

  python3 projects/manga/mawaru/thumb_options.py    # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/mawaru/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "fire": ("only one person: close-up of {IZUMI_COAT} crying in the falling snow at night, tears streaming, "
             "reaching one hand toward the viewer, behind her an old two-story wooden apartment building on fire "
             "with orange flames in the windows, glowing embers in the air, her face large on the right side of "
             "the picture", [("SHE WATCHED", "w"), ("ME DIE", "r"), ("359 TIMES", "y")], "lt", (0.6, 0.35)),
    "shatter": ("exactly two people: {YUTO_COAT} and {IZUMI_COAT} face to face under a glowing Christmas tree at "
                "night, she is crying and smiling, the whole world around them breaking apart into flying shards "
                "of glass like a shattered mirror, snow, glowing lights, both faces large in the right two thirds",
                [("\"I LOVE YOU\"", "p"), ("= RESET", "w")], "lt", (0.6, 0.35)),
    "notebook": ("only one person: close-up of {IZUMI} crying, hugging an open notebook to her chest, the open pages "
                 "covered in hundreds of small tally marks, looking straight at the viewer with wet eyes, a dark "
                 "office at night with snow outside the window, her face large on the right side of the picture",
                 [("TOMORROW", "w"), ("HE DIES.", "r"), ("AGAIN.", "y")], "lt", (0.6, 0.35)),
    "clock": ("exactly two people: {YUTO_COAT} and {IZUMI_COAT} holding hands in the snow, seen from the waist up, "
              "behind them a giant glowing clock face with its hands spinning backwards, cracks of light across the "
              "night sky, Christmas lights, both faces large in the right two thirds of the picture",
              [("SAME DAY", "w"), ("359 TIMES", "y")], "lb", (0.6, 0.35)),
}

if __name__ == "__main__":
    for p in options("mawaru", OPTS):
        print(p)
