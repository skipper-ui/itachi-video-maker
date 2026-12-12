"""Hana's lines for the 50-subscriber Short, one per beat; each beat names what the picture shows while she says it.

  uv run --extra local-audio python projects/milestone50/lines.py      # voices any missing line (ElevenLabs v3, Aerisita)
Output: output/milestone50/voice/NN.wav
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "milestone50" / "voice"
HOST_VOICE = "vGQNBgLaiM3EdZtxIiuY"  # Aerisita, Hana's voice

# (beat, v3 text with audio tags, caption, picture)
LINES = [
    ("hook", "[gasps] Wait, wait, wait... FIFTY?!", "WAIT... FIFTY?!", "surprise"),
    ("hit", "[excited] Manga Fever just hit fifty subscribers!", "MANGA FEVER JUST HIT 50 SUBSCRIBERS!", "cheer"),
    ("m1", "Fifty of you stayed for a servant who was secretly the president,", "A SERVANT WHO WAS SECRETLY THE PRESIDENT", "muko"),
    ("m2", "a bully who booked the wrong restaurant,", "A BULLY WHO BOOKED THE WRONG RESTAURANT", "hoshizora"),
    ("m3", "a twin who stole his brother's whole life,", "A TWIN WHO STOLE HIS BROTHER'S WHOLE LIFE", "futago"),
    ("m4", "two gang leaders fighting over one guy,", "TWO GANG LEADERS FIGHTING OVER ONE GUY", "kenka"),
    ("m5", "a Christmas Eve that kept restarting,", "A CHRISTMAS EVE THAT KEPT RESTARTING", "mawaru"),
    ("m6", "and a phone call from someone who was already gone.", "A PHONE CALL FROM SOMEONE WHO WAS GONE", "1111"),
    ("tears", "[laughs] And way too many tears.", "AND WAY TOO MANY TEARS", "flipbook"),
    ("thanks", "[softly] To everyone who watched, commented the keyword, or binged us at two a.m.... thank you. Truly.",
     "TO EVERYONE WHO WATCHED, COMMENTED AND BINGED AT 2 A.M... THANK YOU!", "bow"),
    ("goal", "[cheerful] Next stop... one hundred!", "NEXT STOP: 100!", "goal"),
    ("sub", "New here? Hit subscribe, and come cry with us.", "NEW HERE? HIT SUBSCRIBE!", "point"),
    ("part2", "[playful] And comment which story deserves a part two. I read every single one!",
     "WHICH STORY DESERVES A PART 2? COMMENT!", "wall"),
    ("bye", "[cheerful] See you in the next story! Bye-bye!", "SEE YOU IN THE NEXT STORY!", "wave"),
]


def main():
    import soundfile as sf
    sys.path.insert(0, str(ROOT))
    import make_video as mv
    OUT.mkdir(parents=True, exist_ok=True)
    for n, (beat, text, _, _) in enumerate(LINES):
        path = OUT / f"{n:02d}_{beat}.wav"
        if path.exists():
            continue
        a, sr = mv.eleven_v3_line(text, HOST_VOICE)
        sf.write(path, a, sr)
        print(path.name, f"{len(a) / sr:.1f}s")


if __name__ == "__main__":
    main()
