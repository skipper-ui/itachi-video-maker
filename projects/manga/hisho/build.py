"""Builds script.json for HISHO ("assistant"), an ~11-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/hisho/build.py
Original story and characters (PITCHES.md #20, rebuilt on the panel craft in REFERENCE.md). Storyboard: SCRIPT.md;
characters: CHARACTERS.md. Itsuki Morikawa (27), a makeup artist hired by Rouge Lune Cosmetics for its spring
campaign, between two directors fighting for the Vice President's chair: ice-cold Mizuki Shirasagi and fiery Akane
Kagura. The president's nephew Kensuke tries to bribe him with a burn cream, steals the two lipsticks Itsuki mixed
for them, sells both campaigns to a rival and smears each woman's color on the other's stolen files. The card lock on
the makeup-room door and the receipt in the jar's pharmacy bag give him away at the launch.
Adult cast only (25-66). Spicy but YouTube-safe: the closeness is in the makeup scenes and the jealousy, no kisses,
Itsuki stays loyal. Fixed sides: Mizuki always on the left of the frame, Akane always on the right.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

ITSUKI_FACE = ("a slim 27-year-old Japanese man with soft messy dark brown hair falling over his forehead, gentle dark "
               "eyes and a small silver stud earring in one ear")
MIZUKI_FACE = ("a cool elegant 31-year-old Japanese woman with glossy black hair in a smooth elegant high chignon held "
               "with a silver hairpin, a few loose strands framing her face, "
               "sharp dark eyes, thin elegant eyebrows, plum lipstick and small diamond stud earrings")
AKANE_FACE = ("a vivid 30-year-old Japanese woman with big voluminous wavy dark-red curls past her shoulders, bright "
              "amber eyes, orange-red lipstick and gold hoop earrings")
KENSUKE_FACE = ("a 34-year-old Japanese man with slicked-back black hair, narrow eyes and a thin charming smile")
C = {
    "ITSUKI": (f"Itsuki ({ITSUKI_FACE}, wearing a black shirt with the sleeves rolled up and a black leather belt full "
               "of makeup brushes around his waist)"),
    "MIZUKI": (f"Mizuki ({MIZUKI_FACE}, wearing a fitted white suit jacket, a white pencil skirt, a white silk blouse "
               "buttoned high and a slim silver watch)"),
    "MIZUKI_BARE": (f"Mizuki ({MIZUKI_FACE.replace('in a smooth elegant high chignon held with a silver hairpin, a few loose strands framing her face', 'let down, long and loose past her shoulders').replace(', plum lipstick', ', no makeup at all')}, "
                    "wearing her white suit jacket and white blouse)"),
    "AKANE": (f"Akane ({AKANE_FACE}, wearing a red blazer over a black high-neck top and black fitted trousers)"),
    "KENSUKE": (f"Kensuke ({KENSUKE_FACE}, wearing a navy three-piece suit, a lavender tie and a gold watch)"),
    "PRESIDENT": ("the president (a stern 66-year-old Japanese man, mostly bald with short gray hair at the sides, thick "
                  "gray eyebrows, wearing a charcoal suit)"),
    "SEIRA": ("Seira (a confident 25-year-old Japanese woman with long straight light-brown hair, sunglasses pushed up "
              "on her head, wearing a cream trench coat)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "MAKEUP": ("in a small bright makeup room with a big mirror framed by round light bulbs, a makeup chair, a table "
               "covered with brushes, palettes and lipsticks"),
    "CEO": "in a tall modern CEO office at the top of a tower, a big desk, floor-to-ceiling windows over Tokyo",
    "CORRIDOR": "in a sleek empty office corridor with glass walls and a small side table",
    "ELEVATOR": "inside a mirrored office elevator",
    "CAFETERIA": "in a bright staff cafeteria with a glass wall looking onto the corridor",
    "KENSUKE_OFFICE": "in a dim stylish office at night, a desk, a city view through the window",
    "ROOF": "on the company rooftop at night, a railing, the Tokyo city lights all around",
    "VENDING": "in a dim office corridor at night beside a glowing drinks vending machine",
    "OFFICE_A": "in a modern marketing office at night, a big monitor on the desk",
    "OFFICE_M": "in a cool white minimalist office at night, a big monitor on the desk",
    "GLASS": "in a bright office with a glass-walled meeting room",
    "LAUNCH": ("in a glittering product launch hall, a stage with a podium and a big screen, rows of press with "
               "cameras"),
    "COUNTER": "at a bright department-store cosmetics counter",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Itsuki telling the story (about 15% of the video)
    "itsuki": "cjVigY5qzO86Huf0OWal",     # Eric: gentle, observant
    "mizuki": "Xb7hH8MSUJpSbSDYk0k2",     # Alice: crisp, cool
    "akane": "cgSgspJ2msm6clMCkdW9",      # Jessica: bright, loud, warm
    "kensuke": "iP95p4xoKVk53GoZ742B",    # Chris: easy charm
    "president": "JBFqnCBsd6RMkjVDRZzb",  # George: gruff and fair
    "seira": "pFZP5JQG7iQjIQuC4Bku",      # Lily: the daughter from Paris (episode 2 door)
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["itsuki", "kensuke", "president"]
FEMALE = ["mizuki", "akane", "seira", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "itsuki": "am_michael", "mizuki": "bf_emma", "akane": "af_nicole",
          "kensuke": "am_puck", "president": "bm_george", "seira": "af_bella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="mizuki:l,akane:r" keeps those speakers' bubbles on that side (default: the emptiest corner)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


# The panels come from the storyboard in SCRIPT.md (filled in once the reaction circles and held pictures are built
# into make_video.py). For now only the host outro, so the portraits can be drawn.
scenes = [
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "Snow Plum or Ember? And now a third lipstick?! Who should Itsuki have dinner with?", "excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "For episode two, comment HISHO!", "energetic, playful")),
]

spec = {
    "title": "The Two Most Dangerous Women in the Company Both Want Me... and Someone Wants Me to Ruin Them | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "itsuki", "mizuki", "akane", "kensuke", "president", "seira"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character.
    "characters": {REFS[k]: PORTRAIT.format(who=C[k]) for k in C if "_" not in k},
    "music": {"sound": "music_dream", "volume": 0.03},
    "sources": ["Original story and characters. Artwork drawn with AI (FLUX.2 klein, run locally)."],
    "scenes": [{"fx": [], **sc} for sc in scenes],
}
for sc in spec["scenes"]:
    sc["image"] = sc["image"].replace("{", "(").replace("}", ")")  # make_video formats prompts; keep them brace-free
for k in spec["characters"]:
    spec["characters"][k] = spec["characters"][k].replace("{", "(").replace("}", ")")

(HERE / "script.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
lines = [l for sc in spec["scenes"] for l in sc["lines"]]
words = sum(len(l[1].split()) for l in lines)
chars = sum(len(l[1]) + (len(l[2]["tone"]) + 3 if len(l) > 2 else 0) for l in lines)
print(f"{len(spec['scenes'])} scenes, {len(lines)} lines, {words} words (~{words / 150:.1f} min of speech), "
      f"~{chars} ElevenLabs characters")
