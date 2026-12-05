"""Builds script.json for SHIKI ("ceremony"), an ~11-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/shiki/build.py
Original story and characters. Storyboard: SCRIPT.md; characters: CHARACTERS.md. Haruki Aoyama (28), a small-time
wedding planner who keeps every promise in a blue notebook, is hired by his ex Erika Tachibana to plan her wedding to
the charming Takuma. Her little sister Hinako, the wedding photographer, says the groom is a fraud: his family is
rented from an agency and the hotel's deed is all he wants.
Adult cast only (22-63). Spicy but YouTube-safe; no kisses, Haruki stays loyal. Fixed sides: Erika always on the left
of the frame, Hinako always on the right.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

HARUKI_FACE = "a 28-year-old Japanese man with neat short black hair and gentle dark eyes"
ERIKA_FACE = ("an elegant 28-year-old Japanese woman with long wavy light-brown hair, cool gray-brown eyes and pearl "
              "earrings")
HINAKO_FACE = ("a lively 24-year-old Japanese woman with black hair in a high ponytail tied with a yellow scrunchie and "
               "big bright eyes")
C = {
    "HARUKI": (f"Haruki ({HARUKI_FACE}, wearing a navy vest over a white shirt with the sleeves rolled up, a pencil "
               "behind his ear, a small blue notebook in his chest pocket and two safety pins on his vest)"),
    "ERIKA": f"Erika ({ERIKA_FACE}, wearing a cream silk blouse and a beige skirt)",
    "ERIKA_GOWN": f"Erika ({ERIKA_FACE}, wearing a white wedding gown with long lace sleeves and a high lace neckline)",
    "HINAKO": (f"Hinako ({HINAKO_FACE}, wearing a light denim jacket over a yellow sundress, a camera on a strap around "
               "her neck)"),
    "TAKUMA": ("Takuma (a handsome 32-year-old Japanese man with wavy dark hair and a dazzling smile, wearing a light "
               "gray suit and an expensive watch)"),
    "MOTHER": ("Mrs. Shiba (a 55-year-old Japanese woman with graying hair in a neat bun and a warm overdone smile, "
               "wearing an elegant lilac kimono)"),
    "FATHER": ("Mr. Tachibana (a stern tired 63-year-old Japanese man with gray swept-back hair, wearing a dark suit)"),
    "BUNTA": ("Bunta (a big round cheerful 22-year-old Japanese man with buzz-cut hair, wearing an orange hoodie)"),
    "KANNA": ("Kanna (a sweet 25-year-old Japanese woman with short brown hair, wearing a white-and-black waitress "
              "uniform)"),
    "DAIGO": ("Daigo (a tanned 27-year-old Japanese carpenter with a white headband, wearing gray work clothes and a "
              "tool belt)"),
    "GONDO": ("Mrs. Gondo (a rich 60-year-old Japanese woman with big curled gray hair, wearing a purple dress, a fur "
              "stole and big rings)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "SHOP": ("in a tiny cozy wedding-planning shop on a shopping street, ribbons and lace, a wedding dress on a "
             "mannequin, a small desk covered with folders"),
    "SUITE": "in a bright bridal suite at a seaside hotel, a fitting platform, a tall mirror, the sea through the window",
    "LOBBY": "in the lobby of a grand but faded old seaside hotel, worn red carpet, peeling paint, big windows on the sea",
    "TERRACE": "on a hotel terrace above the sea on a sunny day",
    "TASTING": "in a bright tasting room with a long table covered with wedding cakes",
    "CARPARK": "in a hotel car park at dusk",
    "BEACH": "on a beach by a low sea wall at sunset",
    "MEETING": "in a hotel meeting room with a big seating chart spread on the table",
    "CORRIDOR": "in a dim hotel corridor at night, a window with the moon over the sea",
    "HALL": "in a seaside wedding reception hall full of sunflowers, round tables, a big screen behind the head table",
    "CHAPEL": "in a small white chapel by the sea with big windows facing the water",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Haruki telling the story (about 15% of the video)
    "haruki": "TX3LPaxmHKxFdv7VOQHJ",     # Liam: calm, kind, quietly funny
    "erika": "pFZP5JQG7iQjIQuC4Bku",      # Lily: elegant, proud
    "hinako": "cgSgspJ2msm6clMCkdW9",     # Jessica: bright, teasing
    "takuma": "N2lVS1w4EtoT3dr4eOWO",     # Callum: slick charm
    "mother": "XrExE9yKIg1WjnnlVkGX",     # Matilda: the rented mother
    "father": "pqHfZKP75CvOlQylNhV4",     # Bill: the proud tired father
    "bunta": "IKne3meq5aSn9XLyUdCD",      # Charlie: the cheerful assistant
    "kanna": "FGY2WhTYpPnrIDTdsKH5",      # Laura: the waitress bride
    "daigo": "onwK4e9ZLuTAKqWW03F9",      # Daniel: the carpenter
    "gondo": "vFLqXa8bgbofGarf6fZh",      # Grandma: the rich client
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["haruki", "takuma", "father", "bunta", "daigo"]
FEMALE = ["erika", "hinako", "mother", "kanna", "gondo", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "haruki": "am_michael", "erika": "bf_emma", "hinako": "af_nicole",
          "takuma": "am_puck", "mother": "bf_isabella", "father": "bm_george", "bunta": "am_eric",
          "kanna": "af_sky", "daigo": "bm_lewis", "gondo": "af_bella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on his forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "glare": "glaring with narrowed jealous eyes",
    "frown": "frowning sternly",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()


def S(image, *lines, pos=None, react=None):
    """One panel. Its lines all play over the same picture (a held shot).
    pos="erika:l,hinako:r" keeps those speakers' bubbles on that side (default: the emptiest corner).
    react="haruki:sweat,takuma:smirk" adds reaction circles (the listener's face at the side of the frame)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    if react:
        sc["react"] = []
        for item in react.split(","):
            who, face = item.split(":")[:2]
            side = item.split(":")[2] if item.count(":") == 2 else None
            USED_FACES.add((who, face))
            sc["react"].append({"who": who, "face": face, **({"side": side} if side else {})})
    return sc


# The panels come from the storyboard in SCRIPT.md (filled in after the portraits are approved).
scenes = [
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "The ex who wants him back or the little sister with the camera?! Who keeps the promise?", "excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "For episode two, comment SHIKI!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": "My Ex Hired Me to Plan Her Wedding... and Her Little Sister Says the Groom Is a Fraud | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "haruki", "erika", "hinako", "takuma", "father", "mother", "bunta", "kanna", "daigo", "gondo"]},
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
    "faces": {k: {**v, "image": v["image"].replace("{", "(").replace("}", ")")} for k, v in FACES.items()},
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
