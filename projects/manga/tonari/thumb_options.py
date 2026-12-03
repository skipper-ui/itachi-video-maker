"""Poster-style thumbnail options for TONARI: one big picture and a few huge words (the comic-page style got few clicks).

  python3 projects/manga/tonari/thumb_options.py     # draws the art (local FLUX.2 klein) and lays out every option
Output: output/manga/tonari/thumb2/<option>-<try>.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / "tools"))
from poster_thumb import options  # noqa: E402

OPTS = {
    "neighbor": ("exactly three people: {KAREN} standing in an open apartment doorway on the right holding a cake box "
                 "with a sly seductive smile, {SOSUKE_HOME} in the middle frozen in shock with sweat drops, and {NAO} "
                 "on the left gripping his arm and glaring at Karen with a furious jealous face, {HALLWAY}, close-up "
                 "from the waist up, the three faces large in the right two thirds of the picture",
                 [("MY EX-FIANCÉE", "w"), ("IS MY", "w"), ("NEIGHBOR", "y")], "lt", (0.6, 0.3)),
    "war": ("extreme close-up of {NAO_PARTY} on the left and {KAREN_PARTY} on the right, nose to nose, glaring at "
            "each other with fierce jealous eyes, a crackling bolt of lightning between their eyes, and below them "
            "between their chins the small sweating face of {SOSUKE} looking up in panic, {POOL}",
            [("MY WIFE", "w"), ("VS MY EX", "p")], "lb", (0.5, 0.35)),
    "text": ("only one person: {SOSUKE_TUX} sitting alone on the steps of an empty wedding chapel altar, staring "
             "at his phone in shock and heartbreak, scattered white rose petals, {CHAPEL}, dramatic light, his face "
             "large on the right side of the picture",
             [("9:02.", "y"), ("WHO SENT", "w"), ("THIS TEXT?", "w")], "lt", (0.65, 0.35)),
    "balcony": ("exactly three people: {NAO_YOGA} on the left balcony and {KAREN_YOGA} on the right balcony leaning "
                "over the thin white partition and glaring at each other with sparks between their eyes, "
                "{SOSUKE_HOME} standing in the doorway behind them holding a coffee mug and sweating, {BALCONY}, the "
                "faces large in the right two thirds of the picture",
                [("SHE MOVED", "w"), ("IN NEXT", "w"), ("DOOR", "p")], "lt", (0.6, 0.35)),
}

if __name__ == "__main__":
    for p in options("tonari", OPTS):
        print(p)
