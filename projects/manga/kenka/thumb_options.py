"""New poster-style thumbnail options for KENKA (the comic-page one got few clicks).

  python3 projects/manga/kenka/thumb_options.py     # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/kenka/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "tug": ("exactly three people: {RIN} on the left and {TSUBAKI} on the right each pulling one side of "
            "{MINATO_CAST} toward herself like a tug of war, both girls glaring at each other with angry blushing "
            "faces and lightning sparks between their eyes, Minato in the middle sweating and panicking, a university "
            "rooftop at sunset, close-up from the waist up, the three faces large in the right two thirds of the "
            "picture", [("THEY BOTH", "w"), ("WANT ME", "y")], "lb", (0.6, 0.3)),
    "faces": ("extreme close-up of {RIN} on the left and {TSUBAKI} on the right, nose to nose, glaring at each other "
              "with fierce jealous eyes, a crackling bolt of lightning between their eyes, and below them between "
              "their chins the small sweating face of {MINATO} looking up in panic, orange sunset sky",
              [("ME...", "w"), ("OR HER?!", "p")], "lb", (0.5, 0.35)),
    "gangs": ("{MINATO_CAST} standing alone in the middle of a riverbank at sunset, nervous, between two girl gangs "
              "facing off: on the left {RIN} leading a crowd of young women in long black coats, on the right "
              "{TSUBAKI} leading a crowd of young women in red bomber jackets, both leaders pointing at him, dust "
              "in the air, epic wide shot", [("2 GIRL GANGS", "w"), ("1 OF ME", "y")], "cb", (0.5, 0.55)),
    "nurse": ("exactly three people: {RIN} and {TSUBAKI} each shoving a spoon of food at the mouth of {MINATO_CAST} "
              "at the same time, both girls glaring at each other, Minato blushing bright red with a big sweat "
              "drop, a cozy small room, close-up, the faces large in the right two thirds of the picture",
              [("GANG BOSSES", "w"), ("NURSE ME?!", "y")], "lb", (0.6, 0.35)),
}

if __name__ == "__main__":
    for p in options("kenka", OPTS):
        print(p)
