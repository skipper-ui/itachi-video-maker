"""Builds script.json for HOTARU ("firefly"), a ~15-minute "manga dub" love story with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/hotaru/build.py
Original story (the channel owner's premise). Asahi was 7 when his mother left him at a bus stop in the rain. At 2 a.m.
Akemi, a 19-year-old waitress at a tiny bar called Hotaru, took him home, fed him omurice with a ketchup heart and
saved every coin for his school in a tin can. A year later child services took him away, and she never came. Twenty
years on, Asahi is the CEO of the Hotaru Kitchen restaurant chain, and on a rainy night he finds her selling flowers
in the street. She tells him what happened: Saeki, the charming regular who promised to help her adopt him, took the
tin and her savings, and an anonymous call took the boy. Saeki is about to invest in Asahi's company, and twenty
years ago he was also the man who made Asahi's mother leave him at the bus stop.
Theme: who is family. The childhood bond is purely a carer and a child; the love story grows only between the two
adults in the present (Asahi 27, Akemi 39). YouTube-safe; no kisses. Fixed sides: Reina always on the left of the
frame, Akemi always on the right. Panels follow STYLE.md: conversations share one frame, bubbles go in the open space.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

ASAHI_FACE = ("a tall 27-year-old Japanese man with neat short black hair swept back, gentle dark eyes and a small "
              "scar on his chin")
AKEMI_FACE = ("a gentle 39-year-old Japanese woman with very long wavy black hair reaching her waist, tied loosely low "
              "at her back with a red ribbon, warm tired brown eyes and a beauty mark by her mouth")
REINA_FACE = ("a sharp 29-year-old Japanese woman with sleek dark brown hair in a neat French twist, cool hazel eyes "
              "and thin silver glasses")
C = {
    "ASAHI": f"Asahi ({ASAHI_FACE}, wearing a navy suit with a white shirt and no tie)",
    "ASAHI_HOME": f"Asahi ({ASAHI_FACE}, wearing a dark gray sweater and slacks)",
    "ASAHI_CHEF": f"Asahi ({ASAHI_FACE}, wearing a white chef's jacket with the sleeves rolled up)",
    "KID": ("7-year-old Asahi (a thin small Japanese boy with messy black hair, big sad dark eyes and a small scar on "
            "his chin, wearing a too-big yellow raincoat and muddy sneakers)"),
    "AKEMI": f"Akemi ({AKEMI_FACE}, wearing a worn beige raincoat over a simple gray sweater)",
    "AKEMI_HOME": f"Akemi ({AKEMI_FACE}, wearing a soft cream knit cardigan over a long blue skirt)",
    "AKEMI_COOK": f"Akemi ({AKEMI_FACE}, wearing a white cook's apron over a gray sweater, her sleeves pushed up)",
    "AKEMI_YOUNG": ("19-year-old Akemi (a gentle young Japanese woman with very long straight bleached blonde hair down "
                    "to her waist, tied with a red ribbon, bright brown eyes and a beauty mark by her mouth, wearing a black waitress vest and a "
                    "white blouse)"),
    "REINA": f"Reina ({REINA_FACE}, wearing a fitted white blazer, a black blouse and a slim pencil skirt)",
    "SAEKI": ("Saeki (a silver-haired 60-year-old Japanese man with a warm charming smile and a neat gray beard, "
              "wearing an expensive camel coat over a dark suit and a gold signet ring)"),
    "SAEKI_YOUNG": ("40-year-old Saeki (a handsome Japanese man with slicked-back black hair, a charming smile and a "
                    "gold signet ring, wearing a tan trench coat)"),
    "YURIKO": ("Yuriko (a thin nervous 47-year-old Japanese woman with short permed brown hair and too much makeup, "
               "wearing a cheap leopard-print coat)"),
    "YURIKO_YOUNG": ("27-year-old Yuriko (a pretty tired young Japanese woman with short brown hair, wearing a pink "
                     "coat and holding a red umbrella)"),
    "FUJI": ("Mama Fuji (a stout 70-year-old Japanese woman with silver hair in a big bun, a kind face, "
             "wearing a dark green kimono, her hands folded in front of her)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "STALL": ("at a small flower stall under a shop awning on a rainy night street in Tokyo, buckets of flowers, wet "
              "pavement reflecting neon lights"),
    "BUSSTOP": "at a lonely old bus stop in a small town at night in heavy rain, one flickering street light",
    "BAR": ("inside a tiny old bar at night, a short wooden counter with six stools, warm paper lamps, bottles on the "
            "shelves, a small firefly painting on the wall"),
    "BAR_ROOM": "in a tiny tatami room above a bar, a futon, a small low table, one window with rain on it",
    "ALLEY": "in a narrow old alley of bars at night, glowing signs, a small bar with a firefly lantern over the door",
    "RIVER": "on a grassy riverbank at night, dozens of glowing fireflies over the dark water",
    "OFFICE": "in a modern CEO office at the top of a Tokyo tower, a wooden desk, the night city skyline behind",
    "RESTAURANT": ("in a bright warm family restaurant, wooden tables, firefly lanterns, an open "
                   "kitchen"),
    "KITCHEN": "in a busy professional restaurant kitchen, steel counters, pans on the stove",
    "APARTMENT": "in a quiet modern apartment at night, a big window over the city, a small kitchen counter",
    "STREET": "on a rainy night street in Tokyo, neon signs reflected in puddles",
    "SIGNING": ("in an elegant hotel ballroom set up for a signing ceremony, a long table with a white cloth, "
                "microphones, reporters with cameras, a big screen"),
}
STYLE = ("modern Japanese anime illustration, one single continuous illustration filling the whole frame, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
SPACE = "the people in the lower two thirds of the frame, plain empty wall, sky or ceiling above their heads"
# Every panel with people leaves room for the speech bubbles, so a bubble never has to cover a face (STYLE.md).
ROOM = ("the people placed in the lower two thirds of the frame, slightly off center, the same place continuing "
        "across the whole frame as one unbroken scene, plain empty wall, sky or ceiling above their heads")

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "nPczCjzI2devNBz1zQrb",   # Brian: Asahi telling the story (about 15% of the video)
    "asahi": "nPczCjzI2devNBz1zQrb",      # Brian: calm, warm, controlled
    "kid": "FGY2WhTYpPnrIDTdsKH5",        # Laura: little Asahi
    "akemi": "EXAVITQu4vr4xnSDxMaL",      # Sarah: soft, warm, tired
    "reina": "Xb7hH8MSUJpSbSDYk0k2",      # Alice: crisp, cool
    "saeki": "JBFqnCBsd6RMkjVDRZzb",      # George: warm charm (the betrayer)
    "yuriko": "XrExE9yKIg1WjnnlVkGX",     # Matilda: the mother
    "fuji": "vFLqXa8bgbofGarf6fZh",       # Grandma: Mama Fuji
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: officer / clerk / reporter
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["asahi", "kid", "saeki", "guest"]
FEMALE = ["akemi", "reina", "yuriko", "fuji", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "asahi": "am_michael", "kid": "af_sky", "akemi": "af_bella", "reina": "bf_emma",
          "saeki": "bm_george", "yuriko": "bf_isabella", "fuji": "af_nicole", "guest": "am_eric", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on his forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "glare": "glaring with narrowed jealous eyes",
    "frown": "frowning sternly",
    "sad": "sad, tears in her eyes",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()


def S(image, *lines, pos=None, react=None):
    """One panel. Its lines all play over the same picture (a held shot).
    pos="reina:l,akemi:r" keeps those speakers' bubbles on that side (default: the emptiest corner).
    react="asahi:shock,saeki:smirk" adds reaction circles (the listener's face at the side of the frame)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    room = ", " + ROOM if "{SPACE}" not in image and any(k in image for k in ("{" + c + "}" for c in C)) else ""
    sc = {"image": image.format(**C, **P, SPACE=SPACE) + room + ", " + STYLE,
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


RA = "reina:l,akemi:r"
scenes = [
    # ---- Cold open: the flower stall in the rain ----
    S("wide shot of a small flower stall on a rainy night street, {AKEMI} under the awning on the right arranging wet "
      "flowers, a black luxury car stopped at the curb on the left, {STALL}, {SPACE}",
      L(N, "Twenty years. I searched for twenty years.", "quiet, heavy")),
    S("only two people: {ASAHI} standing in the rain under a black umbrella in front of the stall, {AKEMI} behind the "
      "buckets of flowers looking up at him, {STALL}, {SPACE}",
      L("akemi", "We're closing, sir. But take whatever you like. They'll be dead by morning anyway.", "tired, polite"),
      L("asahi", "Then I'll take all of them.", "quiet"), pos="akemi:r"),
    S("only one person: close-up of {AKEMI} blinking in surprise, rain dripping from the awning, {STALL}",
      L("akemi", "All of them? Are you sure? That's... a lot of flowers.", "surprised, embarrassed")),
    S("only two people: {ASAHI} holding out a folded bill, {AKEMI} wrapping an armful of flowers, both under the "
      "awning, {STALL}, {SPACE}",
      L("asahi", "Can I ask you something strange?", "careful"),
      L("akemi", "Everyone who buys flowers at midnight asks something strange.", "wry, gentle"),
      L("asahi", "Do you still draw a heart in the ketchup... when you make omurice?", "soft, trembling"),
      pos="akemi:r"),
    S("only one person: close-up of {AKEMI} frozen, the bundle of flowers slipping from her arms, her eyes filling "
      "with tears, {STALL}",
      L("akemi", "...", "stunned silence")),
    S("close-up of a bundle of wet flowers falling onto the rainy pavement, petals scattering, no faces",
      L("akemi", "...Asahi?", "a broken whisper")),
    S("only two people: {ASAHI} lowering his umbrella and kneeling to pick up the flowers in the rain, {AKEMI} "
      "standing over him with both hands over her mouth, {STALL}, {SPACE}",
      L("asahi", "You told me not to wait at bus stops anymore. So I came looking for you instead.", "smiling, tearful"),
      pos="akemi:r"),

    # ---- Twenty years earlier: the bus stop ----
    S("wide shot of a lonely bus stop in heavy rain at night, {YURIKO_YOUNG} under a red umbrella crouching in front "
      "of {KID}, who sits on the bench, {BUSSTOP}",
      L(N, "Twenty years earlier.", "calm"),
      L("yuriko", "Wait here, sweetie. Mommy will be right back. Don't move from this bench.", "rushed, not looking at him")),
    S("only one person: close-up of {KID} on the bench, nodding hard, clutching his raincoat, {BUSSTOP}",
      L("kid", "I'll wait. I'm good at waiting.", "small, brave")),
    S("wide shot from behind the bench: a small boy in a yellow raincoat sitting alone at the bus stop, far away a "
      "woman with a red umbrella getting into a car with a man in a tan trench coat, {BUSSTOP}",
      L(N, "I waited. The man in the car never looked at me. Neither did she.", "quiet")),
    S("close-up of a broken plastic wristwatch on a small boy's wrist on a wet bench, rain drops on it, no faces",
      L(N, "Ten o'clock. Midnight. One. Two.", "quiet, slow")),

    # ---- The bar Hotaru ----
    S("only two people: {AKEMI_YOUNG} walking past the bus stop holding a clear umbrella and a bag of groceries, "
      "stopping short at the sight of {KID} asleep on the bench, {BUSSTOP}, {SPACE}",
      L("akemi", "Hey... Hey, little one. What are you doing here at two in the morning?", "worried, gentle"),
      pos="akemi:r"),
    S("only two people: {KID} looking up with sleepy wet eyes at {AKEMI_YOUNG}, who crouches and holds her umbrella "
      "over him, {BUSSTOP}, {SPACE}",
      L("kid", "My mom said to wait. She'll be right back.", "small, sure"),
      L("akemi", "Since when?", "careful"), L("kid", "Since it was still light.", "small"), pos="akemi:r"),
    S("only one person: close-up of {AKEMI_YOUNG} biting her lip, looking down the empty road, angry and sad, {BUSSTOP}",
      L("akemi", "...Okay. Do you like omurice?", "steadying her voice")),
    S("wide shot of a tiny warm bar at night, {AKEMI_YOUNG} leading {KID} in by the hand, {FUJI} behind the counter "
      "raising her eyebrows, {BAR}, {SPACE}",
      L("fuji", "Akemi. That's a child. We sell whisky, not children's lunches.", "dry"),
      L("akemi", "Then tonight we sell one omurice, Mama Fuji. I'll pay for it.", "stubborn")),
    S("close-up of a Japanese omurice on a plate on a wooden bar counter: a smooth golden yellow omelet wrapped over rice, a red ketchup heart drawn on the yellow omelet, a small spoon, "
      "warm light, no faces",
      L("akemi", "Special of the house. The heart means it's free.", "warm, playful")),
    S("only two people: {KID} on a bar stool eating omurice with both hands, tears falling, {AKEMI_YOUNG} beside him "
      "watching with a soft smile, {BAR}, {SPACE}",
      L("kid", "It's warm.", "crying, eating"),
      L("akemi", "That's the point of omurice. Eat slowly. Nobody's taking it.", "gentle"), pos="akemi:r",
      react="fuji:sad:l"),
    S("only two people: {FUJI} behind the counter on the left and {AKEMI_YOUNG} on the right, an arm's length apart, "
      "talking quietly across the counter, the boy asleep on a stool in the "
      "background, {BAR}, {SPACE}",
      L("fuji", "No name tag, no bag, no mother. If you call the police, they'll put him in a home.", "low"),
      L("akemi", "Then I won't call. Just for tonight.", "quiet, determined"), pos="akemi:r"),
    S("only two people: {AKEMI_YOUNG} gently wrapping her own black jacket around {KID} asleep with his head on the "
      "counter, the bar empty after closing, {BAR}",
      L(N, "Just for tonight became a week. Then a month. Then a year.", "warm")),

    # ---- The tin can ----
    S("only two people: {AKEMI_YOUNG} and {KID} sitting at the bar counter in the afternoon, an open children's "
      "picture book between them, {BAR}, {SPACE}",
      L("akemi", "A, sa, hi. Asahi. The morning sun. That's you.", "teaching, smiling"),
      L("kid", "Why the morning?", "curious"),
      L("akemi", "Because you showed up after the longest night of my life.", "soft"), pos="akemi:r"),
    S("close-up of a dented old tin cookie can on a shelf behind a bar counter with a paper label, coins inside, no "
      "faces, warm light",
      L(N, "She kept a tin behind the counter. Every tip went in it. She called it my school.", "warm")),
    S("only two people: {AKEMI_YOUNG} dropping coins into a tin can on the bar while {KID} watches, {BAR}, {SPACE}",
      L("kid", "Is it enough for school yet?", "hopeful"),
      L("akemi", "Almost. And when it's full, I'll make it official. You'll be my family on paper too.", "determined"),
      pos="akemi:r"),
    S("wide shot of a grassy riverbank at night, dozens of fireflies over the water, {AKEMI_YOUNG} and {KID} sitting "
      "side by side on the grass, seen from behind, {RIVER}",
      L("kid", "Why is the bar called Hotaru?", "sleepy"),
      L("akemi", "Fireflies only live a little while. But they light the way for each other.", "soft")),
    S("only two people: close-up of {KID} holding the pinky finger of {AKEMI_YOUNG} in a pinky promise, fireflies "
      "around them, {RIVER}",
      L("kid", "Promise you won't leave me at a bus stop.", "small, serious"),
      L("akemi", "I promise. I'll never leave you anywhere.", "gentle")),

    # ---- The man in the trench coat ----
    S("only three people: wide shot of the bar at night, {SAEKI_YOUNG} sitting on a stool on the left with a charming "
      "smile, {AKEMI_YOUNG} as the only waitress, standing right in front of him and pouring whisky into his glass, "
      "{KID} alone doing homework at the far right end of the counter, {BAR}, {SPACE}",
      L(N, "Then a new regular started coming in. Mr. Saeki. Always kind. Always generous.", "uneasy")),
    S("only two people: {SAEKI_YOUNG} leaning over the counter toward {AKEMI_YOUNG}, warm smile, {BAR}, {SPACE}",
      L("saeki", "You're raising that boy alone, on tips? You need a man with a plan, Akemi.", "charming"),
      L("akemi", "I have a plan. It's in a cookie tin.", "laughing")),
    S("only one person: close-up of {KID} looking up from his homework at the man, wary, {BAR}",
      L("kid", "(whisper) I've seen him before.", "small, uneasy")),
    S("only one person: close-up of {SAEKI_YOUNG} sliding a small velvet ring box across the counter, smiling, {BAR}",
      L("saeki", "Marry me. We'll buy this bar from Mama Fuji. And I'll adopt the boy properly. A real family.",
        "warm, smooth")),
    S("only one person: close-up of {AKEMI_YOUNG} with tears of joy, both hands over her mouth, {BAR}",
      L("akemi", "...A real family. Asahi, did you hear that?", "overjoyed")),

    # ---- The day they took him ----
    S("wide shot of a cramped tatami room above the bar in the morning, two tall adult men in gray suits standing in the doorway, {KID} "
      "hiding behind the legs of {AKEMI_YOUNG}, {BAR_ROOM}",
      L("guest", "We had an anonymous report. An unregistered child living above a bar. We have to take him.",
        "formal, cold")),
    S("only one person: close-up of {AKEMI_YOUNG} pleading, shielding the boy with her arms, {BAR_ROOM}",
      L("akemi", "Please! I'm adopting him. My fiancé is doing the papers right now!", "desperate")),
    S("wide shot of a narrow alley of bars, an official leading {KID} to a white van, the boy reaching back toward "
      "{AKEMI_YOUNG}, who is held back by another official, {ALLEY}",
      L("kid", "AKEMI! You promised!", "screaming, crying"),
      L("akemi", "I'll come for you! I swear I'll come!", "screaming")),
    S("only one person: close-up of {KID} pressed against the rear window of a van, crying, rain on the glass",
      L(N, "She didn't come. Not that week. Not that year. Not in twenty years.", "flat, hurt")),
    S("only one person: a thin 15-year-old Japanese boy with messy black hair and a small scar on his chin washing a "
      "mountain of dishes in a cramped diner kitchen at night, steam rising",
      L(N, "At fifteen I left the children's home and washed dishes in a diner. Every night I made omurice.", "quiet")),
    S("close-up of a lopsided Japanese omurice (a golden yellow omelet over rice) on a chipped plate with a wobbly red ketchup heart on the egg, a cheap diner counter, no faces",
      L(N, "It never tasted like hers. I made it ten thousand times trying.", "quiet, wry")),
    S("only one person: a 21-year-old Japanese man with short black hair and a small scar on his chin hanging a small "
      "wooden sign with a firefly on it over a tiny restaurant door, proud and nervous, morning light",
      L(N, "At twenty-one I opened a tiny restaurant. I named it after the only home I'd had.", "warm")),

    # ---- Now: her side of it ----
    S("only two people: {ASAHI} and {AKEMI} sitting on a bench under the flower-stall awning in the rain, his umbrella "
      "over both of them, the flowers in his lap, {STALL}, {SPACE}",
      L("asahi", "Why didn't you come?", "quiet, not angry"),
      L("akemi", "I did. Every week. They said I had no right to see you.", "quiet"), pos="akemi:r"),
    S("only one person: close-up of {AKEMI} looking at her hands, {STALL}",
      L("akemi", "The morning they took you, Saeki didn't answer his phone. I went to the bar to get the tin.",
        "slow, steady")),
    S("close-up of an empty dented tin cookie can on a bar counter, its lid off, a gold signet ring's scratch on the "
      "lid, no faces, cold light",
      L("akemi", "It was empty. And so was Mama Fuji's safe. He'd bought nothing. He just left with everything.",
        "flat, bitter")),
    S("only two people: {ASAHI} turning to her under the umbrella, {AKEMI} with a tired sad smile, {STALL}, {SPACE}",
      L("asahi", "The anonymous call?", "low"),
      L("akemi", "I think it was him. With you gone, there was nothing to keep me from chasing him.", "quiet"),
      pos="akemi:r"),
    S("only one person: close-up of {AKEMI} wiping her eyes, almost laughing, {STALL}",
      L("akemi", "I wrote to you every month. Two hundred and forty letters. They all came back. No such child.",
        "breaking")),
    S("only one person: close-up of {ASAHI}, his jaw tight, staring at the rain, {STALL}",
      L("asahi", "I never got a single one.", "low, shaking")),
    S("only one person: close-up of {AKEMI} looking up at the night sky, {STALL}",
      L("akemi", "Mama Fuji lost the bar. I lost my room. I've sold flowers on this street for twelve years.",
        "plain, tired"),
      L("akemi", "And I still don't know where that man went. Kazuo Saeki.", "quiet")),
    S("only one person: extreme close-up of {ASAHI}'s eyes going wide, {STALL}",
      L("asahi", "...Saeki?", "frozen")),

    # ---- Hotaru Kitchen ----
    S("wide shot of a big bright restaurant with glowing firefly lanterns, families eating, plain wooden walls, {ASAHI} walking "
      "in with {AKEMI} behind him in her wet raincoat, staring around, {RESTAURANT}",
      L(N, "I never told her. I started my first restaurant at twenty-one. I named it after her bar.", "quiet")),
    S("close-up of a menu card on a restaurant table showing a picture of a Japanese omurice, a golden yellow omelet over rice with a red ketchup heart on top, no text, no "
      "faces, {RESTAURANT}",
      L("akemi", "Heart omurice...", "whispering, stunned")),
    S("only two people: {AKEMI} turning to {ASAHI} with tears in her eyes among the restaurant tables, {RESTAURANT}, "
      "{SPACE}",
      L("akemi", "You put my silly omurice on a menu?", "crying, laughing"),
      L("asahi", "Forty restaurants. It's our best seller. Every one of them is a letter to you.", "soft"),
      pos="akemi:r"),
    S("wide shot: {REINA} striding across the restaurant toward them from the left, a tablet in her hand, {ASAHI} in "
      "the middle, {AKEMI} on the right, {RESTAURANT}, {SPACE}",
      L("reina", "Asahi. You missed the Saeki dinner. He's investing three billion yen tomorrow, and you were buying "
        "flowers?", "cold, controlled"), pos=RA),
    S("only one person: close-up of {REINA} looking {AKEMI} up and down, eyes narrowed, {RESTAURANT}",
      L("reina", "...And who is this?", "icy")),
    S("only one person: close-up of {ASAHI}, calm and certain, {RESTAURANT}",
      L("asahi", "Reina, this is Akemi. The woman who raised me. She's coming home with me.", "firm, warm"),
      react="reina:shock:l,akemi:shock:r"),

    # ---- The apartment ----
    S("wide shot of a modern apartment at night, {AKEMI} standing stiffly in the doorway holding her wet raincoat, "
      "{ASAHI_HOME} setting down two cups of tea, {APARTMENT}, {SPACE}",
      L("akemi", "Asahi, I can't stay here. Look at me. I smell like wet carnations.", "embarrassed"),
      L("asahi", "You let me sleep on your futon for a year. Let me return one night.", "gentle"), pos="akemi:r"),
    S("only two people: {AKEMI} and {ASAHI_HOME} at a small kitchen counter, Akemi holding a mug in both hands, "
      "{APARTMENT}, {SPACE}",
      L("akemi", "Then let me work. I won't take charity.", "stubborn"),
      L("asahi", "You want a job? Fine. Head of omurice. Starting tomorrow.", "smiling"),
      L("akemi", "That's not a real job.", "laughing"), L("asahi", "It is now.", "smiling"), pos="akemi:r"),

    # ---- The kitchen ----
    S("wide shot of a busy restaurant kitchen, {AKEMI_COOK} at the stove flipping omurice with practiced ease, young "
      "cooks crowding around to watch, {KITCHEN}",
      L(N, "In three days, she taught my whole kitchen how to make an omurice that tastes like a promise.", "warm")),
    S("close-up of a white plate of Japanese omurice on a steel counter, a smooth golden yellow omelet over rice, a hand "
      "squeezing a red ketchup bottle to draw a heart on the egg, no "
      "faces, {KITCHEN}",
      L("akemi", "Don't press the heart. Draw it like you mean it.", "teaching, warm")),
    S("only two people: {REINA} standing at the kitchen pass on the left with folded arms, watching {AKEMI_COOK} on "
      "the right, {KITCHEN}, {SPACE}",
      L("reina", "Three days, and the staff call you Mama.", "dry"),
      L("akemi", "They call you the Iron Lady. I think both are compliments.", "gentle, teasing"), pos=RA),
    S("only one person: close-up of {REINA} with a reluctant tiny smile she quickly hides, {KITCHEN}",
      L("reina", "...It's not.", "flat, flustered")),
    S("only two people: a rainy street at night outside the restaurant, {ASAHI} putting his suit jacket around the "
      "shoulders of {AKEMI_COOK} under the awning, {STREET}",
      L("asahi", "You'll catch cold. You always gave me your jacket. My turn.", "gentle"),
      L("akemi", "Asahi, I'm thirty-nine. I can survive some rain.", "laughing"), pos=RA),
    S("only one person: close-up of {REINA} under her umbrella, watching, her grip tightening, {STREET}",
      L("reina", "(to herself) Five years. He's never once lent me his jacket.", "under her breath, hurt")),

    # ---- Small things ----
    S("only two people: {AKEMI_HOME} straightening the collar of {ASAHI} at the apartment door in the morning, "
      "{APARTMENT}, {SPACE}",
      L("akemi", "Your collar's crooked. You always ran out of the house with your collar crooked.", "fond"),
      L("asahi", "I was eight.", "smiling"), L("akemi", "You still are.", "teasing"), pos="akemi:r"),
    S("only two people: wide shot of a glass office with bare walls, {REINA} at the left looking through the glass wall at {ASAHI} arriving with a "
      "neatly fixed collar and a lunch box wrapped in cloth, {OFFICE}",
      L("reina", "(to herself) ...She packs him lunch now.", "under her breath, jealous")),
    S("only two people: {REINA} on the left handing {ASAHI} a folder, standing too close, {OFFICE}, {SPACE}",
      L("reina", "I fixed your collar for five years and you never noticed.", "quiet, stiff"),
      L("asahi", "...You did?", "surprised"),
      L("reina", "Never mind. The Saeki contract. Sign it tomorrow, or we lose the overseas expansion.", "cold again"),
      pos="reina:l"),
    S("only one person: close-up of {ASAHI} looking at a contract with a gold signet-ring logo printed on the cover, "
      "{OFFICE}",
      L("asahi", "Reina. Look into Saeki. Everything. His past, his money. Twenty years back.", "low, serious")),
    S("only one person: close-up of {REINA} with narrowed eyes, {OFFICE}",
      L("reina", "Twenty years. This is about that woman.", "suspicious")),

    # ---- Meanwhile: Saeki ----
    S("wide shot of the restaurant at night through the window, {SAEKI} standing outside in a camel coat, looking in "
      "at {AKEMI_COOK} in the open kitchen, {STREET}",
      L(N, "That night, someone was watching the kitchen.", "low, ominous")),
    S("only one person: close-up of {SAEKI} slowly smiling, his gold signet ring catching the light, {STREET}",
      L("saeki", "Akemi. Of all the kitchens in Tokyo. You always did land on your feet.", "soft, amused")),
    S("only one person: {SAEKI} in the back seat of a car on the phone, cold and calm, {SPACE}, city lights through "
      "the window",
      L("saeki", "Move the money tomorrow, right after the signing. And find me the old child-services file.", "cold"),
      L("saeki", "If the boy remembers anything, I want her gone before he does.", "flat")),

    # ---- Reina's suspicion ----
    S("only two people: {REINA} on the left and {AKEMI_HOME} on the right in the apartment kitchen at night, Reina "
      "holding a file, {APARTMENT}, {SPACE}",
      L("reina", "A woman disappears for twenty years and comes back the week before a three-billion-yen deal.",
        "cold"),
      L("akemi", "I didn't come back. He found me selling flowers.", "calm"), pos=RA),
    S("only one person: close-up of {REINA} cold, {APARTMENT}",
      L("reina", "People who need money are very good at being found.", "icy")),
    S("only one person: close-up of {AKEMI_HOME}, hurt but steady, {APARTMENT}",
      L("akemi", "You love him, don't you.", "quiet")),
    S("only one person: close-up of {REINA} caught completely off guard, blushing, {APARTMENT}",
      L("reina", "That's not... This is a professional concern.", "flustered")),
    S("only one person: close-up of {AKEMI_HOME} with a small sad smile, {APARTMENT}",
      L("akemi", "Then be professional, Reina. Look into Saeki. Not me.", "gentle, firm")),

    # ---- The lie ----
    S("wide shot of the CEO office, {SAEKI} sitting across the desk from {ASAHI}, warm and fatherly, {OFFICE}, {SPACE}",
      L("saeki", "Before we sign, son, I owe you a hard truth. About the woman in your kitchen.", "grave, kind")),
    S("close-up of a yellowed old receipt on a desk, the paper covered only in plain gray horizontal lines like a blank form, a plain solid red circle stamp mark, a plain brown envelope of cash beside it, no "
      "faces, {OFFICE}",
      L("saeki", "Twenty years ago, she sold you. Five hundred thousand yen, to an adoption broker. I was there.",
        "sorrowful")),
    S("only one person: close-up of {ASAHI} staring at the receipt, the color draining from his face, {OFFICE}",
      L("asahi", "...That's not possible.", "barely a whisper")),
    S("only one person: close-up of {SAEKI} with a gentle sad face, a cold glint in his eye, {OFFICE}",
      L("saeki", "She's sold you once. Now you're worth a great deal more. Ask yourself why she came back now.",
        "soft, poisonous")),

    # ---- She leaves again ----
    S("only two people: {ASAHI} standing in the apartment doorway holding the receipt, {AKEMI_HOME} at the counter "
      "turning, {APARTMENT}, {SPACE}",
      L("asahi", "Did you take money for me? Twenty years ago?", "shaking, low"), pos="akemi:r"),
    S("only one person: close-up of {AKEMI_HOME} alone, looking down at a paper receipt in her hands, her face going quiet, {APARTMENT}",
      L("akemi", "...If you have to ask me that, then it doesn't matter what I say.", "quiet, breaking")),
    S("only one person: {AKEMI_HOME} folding her old beige raincoat over her arm at the door, not looking back, "
      "{APARTMENT}",
      L("akemi", "Thank you for the omurice, Asahi. It was the best I ever ate.", "steady, crying")),
    S("only one person: wide shot of {ASAHI_HOME} alone in the dark apartment, the door closed, a plate of omurice "
      "with a ketchup heart on the counter, {APARTMENT}",
      L(N, "I let her walk out. Just like a bus stop.", "hollow")),

    # ---- The mother ----
    S("only two people: wide shot of the CEO office in the morning, {YURIKO} standing nervously at the door on the right, {REINA} on "
      "the left blocking her way, {OFFICE}",
      L("yuriko", "I'm his mother. I saw him on television. I think he'd want to see me.", "nervous, greedy")),
    S("only two people: {ASAHI} at his desk looking up at {YURIKO}, who smiles too widely, {OFFICE}, {SPACE}",
      L("yuriko", "Asahi! Look at you. Mommy always knew you'd be special.", "gushing"),
      L("asahi", "You told me to wait. I waited until two in the morning.", "flat, cold")),
    S("only one person: close-up of {YURIKO} faltering, her smile cracking, {OFFICE}",
      L("yuriko", "It wasn't my idea! He said a child would ruin everything. He said someone would find you.",
        "defensive, crying")),
    S("only one person: close-up of {ASAHI} going very still, {OFFICE}",
      L("asahi", "Who said?", "very quiet")),
    S("only one person: close-up of {YURIKO} with mascara running, {OFFICE}",
      L("yuriko", "Kazuo. Kazuo Saeki. He drove off with me and left me two months later, too.", "bitter")),
    S("only one person: close-up of {REINA} by the door, her tablet lowered, shocked, {OFFICE}",
      L("reina", "...The man in the car.", "whispering"), react="asahi:shock:r"),

    # ---- What Reina found ----
    S("only two people: {REINA} on the left spreading papers across the desk in front of {ASAHI}, {OFFICE}, {SPACE}",
      L("reina", "I did what you asked. The anonymous call twenty years ago came from a phone registered to Saeki.",
        "fast, focused"),
      L("reina", "And the orphanage clerk who stamped her letters 'no such child' got a new car that spring.", "grim"),
      pos="reina:l"),
    S("close-up of an old adoption-broker receipt next to a recent one under a desk lamp, the paper covered only in plain gray horizontal lines like a blank form, a plain solid red circle stamp mark on each, no "
      "faces, {OFFICE}",
      L("reina", "His receipt is a fake. The broker's stamp is from a company he opened eight years later.", "cold")),
    S("only one person: close-up of {REINA} taking off her glasses, sincere for once, {OFFICE}",
      L("reina", "I was wrong about her. She didn't sell you. He sold both of you.", "quiet")),
    S("only one person: close-up of {ASAHI} gripping the edge of the desk, eyes wet, {OFFICE}",
      L("asahi", "And I asked her if she took money for me.", "broken")),

    # ---- Mama Fuji ----
    S("wide shot of a tiny old apartment, {FUJI} much older at a low table, a big cardboard box tied with string in "
      "front of her, {ASAHI} kneeling across from her, {SPACE}, warm lamp light",
      L("fuji", "Little Asahi. You got tall. You still eat omurice with both hands?", "fond, gruff")),
    S("close-up of a cardboard box opened on a low table, full of hundreds of old envelopes tied in bundles, each "
      "with a plain red rectangle stamp mark and lines of gray dashes for the address, no faces",
      L("fuji", "Every letter that came back, she gave to me. She couldn't bear to throw them out. Two hundred and "
        "forty.", "quiet")),
    S("only one person: close-up of {ASAHI} opening a yellowed letter with trembling hands",
      L("akemi", "Dear Asahi. You'd be nine today. I made omurice and drew the heart extra big.", "soft, reading")),
    S("only one person: close-up of the old letter in his hands, tears falling on the paper, no face",
      L("akemi", "I'm still saving. The tin is almost full again. Wait for me. Not at a bus stop. Somewhere warm.",
        "soft, reading")),
    S("only one person: close-up of {ASAHI} crying silently, {SPACE}",
      L("asahi", "Where is she?", "desperate")),
    S("only one person: close-up of {FUJI} alone in her small quiet tatami room, pointing toward the window, {SPACE}",
      L("fuji", "Where she always goes when her heart breaks. The fireflies.", "gentle")),
    S("only one person: wide shot of {ASAHI} running alone through heavy rain at night past an old empty bus stop, "
      "{BUSSTOP}",
      L(N, "I ran past the bus stop where it all began. For the first time in my life, I didn't stop to wait.",
        "breathless, determined")),

    # ---- The river ----
    S("wide shot of the grassy riverbank at night with fireflies over the water, {AKEMI} sitting alone on the grass in "
      "her beige raincoat, {RIVER}, {SPACE}",
      L(N, "She was right where she'd taught me what Hotaru meant.", "quiet")),
    S("only two people: {ASAHI} running down the bank in his suit, out of breath, {AKEMI} turning in surprise, "
      "{RIVER}, {SPACE}",
      L("asahi", "Akemi!", "shouting, breathless"), L("akemi", "...You found me again.", "startled"), pos="akemi:r"),
    S("only two people: {ASAHI} kneeling in the wet grass in front of {AKEMI}, holding up a bundle of old letters, "
      "{RIVER}, {SPACE}",
      L("asahi", "I read them. Every one. You never stopped coming. I just never got the mail.", "crying, smiling"),
      pos="akemi:r"),
    S("only one person: close-up of {AKEMI} with tears running down her cheeks, fireflies around her, {RIVER}",
      L("akemi", "You asked if I sold you.", "hurt, soft")),
    S("only one person: close-up of {ASAHI}, ashamed, {RIVER}",
      L("asahi", "A man who already took everything from you told me a lie, and for one night I believed it. I'm "
        "sorry. I'll be sorry for the rest of my life.", "sincere")),
    S("only two people: {AKEMI} reaching out and fixing the crooked collar of {ASAHI}, both kneeling in the grass, "
      "fireflies around them, {RIVER}, {SPACE}",
      L("akemi", "Your collar's crooked.", "crying, laughing"),
      L("asahi", "Then come home and keep fixing it.", "soft"), pos="akemi:r"),
    S("only one person: close-up of {ASAHI} turning serious, {RIVER}",
      L("asahi", "Saeki signs with us tomorrow. Three billion yen of other people's money. I'm going to need you there.",
        "determined")),
    S("only one person: close-up of {AKEMI} wiping her eyes and nodding, fierce, {RIVER}",
      L("akemi", "Then I'm bringing the tin.", "fierce")),

    # ---- The signing ----
    S("wide shot of a hotel ballroom with reporters and cameras, a long signing table, {SAEKI} seated smiling with a "
      "fountain pen, {REINA} standing at the left end, {SIGNING}",
      L("saeki", "Today, Hotaru Kitchen goes to the world. And I'm proud to be the man who helps it fly.",
        "warm, grand")),
    S("{ASAHI} walking down the aisle between the reporters toward the table, calm, the big screen behind dark and "
      "blank, {SIGNING}",
      L("asahi", "Before I sign, I'd like to tell everyone how my company got its name.", "calm, clear")),
    S("close-up of a dented empty old tin cookie can being set down on a white tablecloth next to a contract, its writing drawn only as neat rows of short gray dashes and lines, no "
      "faces, {SIGNING}",
      L("asahi", "Twenty years ago, a nineteen-year-old waitress saved every coin she earned in this tin. For my school.",
        "steady")),
    S("only one person: close-up of {SAEKI}, his smile freezing at the sight of the tin, {SIGNING}",
      L("saeki", "...", "frozen")),
    S("wide shot of the big screen behind the stage showing an old phone record and a yellowed report, its writing drawn only as neat rows of short gray dashes and lines, reporters "
      "turning their cameras, {SIGNING}",
      L("reina", "The anonymous call that took the boy from her came from your phone, Mr. Saeki. We have the records.",
        "cold, clear")),
    S("only two people: {YURIKO} standing up in the audience, pointing at {SAEKI}, reporters turning, {SIGNING}, "
      "{SPACE}",
      L("yuriko", "You told me to leave my son at a bus stop! You said someone would find him! Someone did, and you "
        "robbed her too!", "shouting, crying")),
    S("only two people: {AKEMI} stepping out from behind the reporters on the right, in her old beige raincoat, "
      "facing {SAEKI} seated alone at the table on the left, {SIGNING}, {SPACE}",
      L("akemi", "Hello, Kazuo. You still owe Mama Fuji her bar. And me a tin full of coins.", "calm, hard"),
      pos="akemi:r", react="saeki:shock:l"),
    S("only one person: close-up of {SAEKI} standing up, his charm gone, bitter, {SIGNING}",
      L("saeki", "A bar girl and a stray kid. Who would have believed you over me?", "sneering, bitter")),
    S("only one person: close-up of {ASAHI}, calm, {SIGNING}",
      L("asahi", "Nobody, twenty years ago. But I grew up. And she kept the tin.", "quiet, steady")),
    S("only two people: {REINA} on the left handing a thick folder to a police detective in a gray coat, {SIGNING}, "
      "{SPACE}",
      L("reina", "And this is the overseas fund he wanted our three billion for. It doesn't exist. Officers?", "cold"),
      L("guest", "Kazuo Saeki, you're under arrest for fraud.", "formal")),
    S("only one person: wide shot of {SAEKI} being led out between two police officers, reporters' flashes, {SIGNING}",
      L(N, "The man in the car finally had somewhere he had to wait.", "quiet")),

    # ---- Epilogue ----
    S("wide shot of a reopened tiny bar with a firefly lantern over the door on a sunny afternoon, {FUJI} cutting a "
      "red ribbon, neighbors clapping, in a narrow old alley of small wooden bars, paper lanterns, plain wooden walls, "
      "blue sky above",
      L(N, "Saeki's assets paid back eleven people he'd robbed. Mama Fuji got her bar back. She named it Hotaru "
        "again.", "warm"),
      L(N, "My mother came to the opening. She stood at the back. That was enough, for now.", "quiet")),
    S("wide shot of the restaurant kitchen, {REINA} on the left in a white apron awkwardly trying to draw a ketchup "
      "heart, {AKEMI_COOK} on the right laughing and guiding her hand, {KITCHEN}, {SPACE}",
      L("reina", "It looks like a potato.", "frustrated"),
      L("akemi", "Draw it like you mean it, Iron Lady.", "teasing, warm"), pos=RA),

    # ---- Ending: omurice ----
    S("wide shot of the apartment kitchen at night, {ASAHI_CHEF} at the stove making omurice, {AKEMI_HOME} sitting at "
      "the counter on the right watching him, {APARTMENT}, {SPACE}",
      L("akemi", "You're cooking for me? I'm the head of omurice.", "teasing"),
      L("asahi", "Tonight, you're the customer.", "soft"), pos="akemi:r"),
    S("close-up of a man's hand drawing a big red ketchup heart on a Japanese omurice (a golden yellow omelet over rice), a little shaky, no faces, {APARTMENT}",
      L("asahi", "The heart means it's free.", "soft")),
    S("only two people: {AKEMI_HOME} looking at the plate and then up at {ASAHI_CHEF} across the counter, tears in "
      "her eyes, {APARTMENT}, {SPACE}",
      L("akemi", "Asahi. You were seven.", "soft, shaky"),
      L("asahi", "I'm twenty-seven. I've been looking for you for twenty years. I'm not looking anymore.", "steady"),
      pos="akemi:r"),
    S("only one person: close-up of {AKEMI_HOME} blushing, flustered, looking away, {APARTMENT}",
      L("akemi", "I'm twelve years older than you.", "flustered")),
    S("only one person: close-up of {ASAHI_CHEF} smiling, {APARTMENT}",
      L("asahi", "Then you'll have twelve more years of fixing my collar. Come home, Akemi. For real this time.",
        "warm")),
    S("close-up of a white plate of Japanese omurice (a golden yellow omelet over rice) with a red ketchup heart on a "
      "kitchen counter, two cups of tea beside it, a firefly lantern glowing nearby, warm night light, no faces",
      L("akemi", "...I promised I'd never leave you anywhere.", "soft, smiling, crying")),

    # ---- Episode 2 door ----
    S("only two people: {REINA} on the left at the apartment door holding a new contract, {AKEMI_HOME} on the right "
      "opening the door, {APARTMENT}, {SPACE}",
      L("reina", "Good news. A TV station wants a show about the real story behind the heart omurice.", "brisk"),
      L("reina", "Bad news. Your mother already agreed to appear. And she's bringing a lawyer.", "dry"), pos=RA),
    S("only one person: close-up of {AKEMI_HOME} horrified, comic anime style, {APARTMENT}",
      L("akemi", "...A lawyer?!", "horrified")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "Twenty years, two hundred and forty letters, and one ketchup heart! Did you cry? I cried.", "teary, excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Want episode two? Comment HOTARU!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": "My Mother Left Me at a Bus Stop When I Was 7... 20 Years Later I Found the Bar Girl Who Raised Me Selling Flowers in the Rain | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "asahi", "akemi", "reina", "saeki", "yuriko", "fuji", "kid", "guest"]},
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
