"""Builds script.json for SHACHO ("the boss"), a ~16-minute "manga dub" office rom-com with a betrayal (16:9), ep. 1.

Run: python3 projects/manga/shacho/build.py
Original story and characters (trend, December 2026: the office nobody whose stranger at a bar turns out to be the new
CEO; "My Boss Stole the Maid Outfit I Made" 4x, "The gorgeous woman I drank with at a bar turned out to be my
company's new CEO"). Yuma Asahina (29), the general-affairs clerk everyone at Hinata Foods calls "the copy machine
guy", refuses to shred a lab report that found peanut in the "peanut-free" Sunny Cookies meant for school lunches. He
puts the batch on hold, keeps one retained sample in the basement freezer, and is blamed and sent to the basement. His
girlfriend Yurika leaves him for his boss, Section Chief Oshima. That night at a standing bar he stops a stranger in a
gray hoodie from eating a Sunny Cookie: she has a peanut allergy. On Monday she is the new CEO, Reika Sumeragi.
Oshima and Yurika release the batch with a copy of Yuma's late father's seal; the real seal has a chip in its rim.
The truth comes out at the launch, from the retained sample, Lab Chief Sawa's test strip and the chip.
Theme: the person who quietly keeps things running, against the people who take the credit.
Made in the AoHaru format test run (AOHARU_FORMAT.md): a short Highlights teaser, about 95% dialogue,
the narrator only on time cards, the lead's inner voice as thought bubbles. Adult cast (27-62; Yuma at 8 only in a sepia memory). No kisses; Yuma stays loyal to Reika.
Fixed sides: Yurika always on the left of the frame, Reika always on the right. Every change of place is bridged
(tools/transitions.py); papers, screens, packages and seals never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

YUMA_FACE = ("a 29-year-old Japanese man with short neat black hair with a small cowlick at the back, kind sleepy dark "
             "eyes and a small mole under his right eye")
REIKA_FACE = ("a striking 31-year-old Japanese woman with long glossy black hair falling in soft elegant waves past "
              "her shoulders, long side-swept bangs, cool gray eyes, thin elegant eyebrows "
              "and a small beauty mark on her chin")
YURIKA_FACE = ("a pretty 27-year-old Japanese woman with honey-brown hair in soft curls to her shoulders, big round "
               "eyes and glossy pink lips")
C = {
    "YUMA": (f"Yuma ({YUMA_FACE}, wearing a light blue work shirt with rolled-up sleeves, a gray knit tie, an employee "
             "lanyard with a blank white card and a small black tool pouch on his belt)"),
    "YUMA_SUIT": f"Yuma ({YUMA_FACE}, wearing a navy suit, a white shirt and a gray knit tie)",
    "REIKA": (f"Reika ({REIKA_FACE}, wearing a fitted charcoal gray pantsuit and a white "
              "silk blouse buttoned high)"),
    "REIKA_HOOD": (f"Reika ({REIKA_FACE}, her waves a little messy, wearing an oversized baggy gray hoodie and "
                   "black jeans, casual clothes, not a suit, no blazer, no white blouse)"),
    "YURIKA": (f"Yurika ({YURIKA_FACE}, wearing a fitted cream blouse with a bow at the neck and a navy knee-length "
               "pencil skirt)"),
    "OSHIMA": ("Section Chief Oshima (a 45-year-old Japanese man with a heavy jaw, slicked-back black hair graying at "
               "the temples and a thin mustache, wearing a brown suit with a wide maroon tie)"),
    "SAWA": ("Lab Chief Sawa (an older Japanese woman, a small 62-year-old grandmother with a feminine face, short "
             "fluffy gray hair in a bob, thick black-framed glasses, small pearl earrings, light pink lipstick and a "
             "stern mouth, wearing a white lab coat over a pink blouse)"),
    "GEN": ("Vice Chairman Sumeragi (a tall thin 60-year-old Japanese man with silver hair combed back, a narrow face "
            "and cold eyes, wearing a black three-piece suit)"),
    "TANABE": ("Tanabe (a round-faced cheerful 32-year-old Japanese man with a buzz cut, wearing a white shirt with a "
               "loosened blue tie)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "OFFICE": ("in a busy open-plan general affairs office in the morning, rows of desks with computers showing only "
               "blank screens, a big gray office copier by the wall, potted plants, big windows"),
    "COPY": ("in a small windowless copy room at night, a big gray office copier, a paper shredder, shelves of paper "
             "reams, one buzzing fluorescent light"),
    "BAR": ("in a tiny standing bar under a railway bridge at night, a short wooden counter, red paper lanterns with no "
            "writing, bottles on a shelf, warm light"),
    "ALLEY": ("in a narrow alley under a railway bridge at night, wet pavement, a few plain smooth red paper lanterns, completely "
              "blank lanterns with no calligraphy, no marks, no signs on the walls, a train passing above"),
    "AUDITORIUM": ("in a company auditorium, a stage with a podium, rows of employees in office clothes seen from "
                   "behind, a big screen showing only a plain blue background"),
    "BASEMENT": ("in a dim basement archive room, tall metal shelves of cardboard boxes, a humming white chest "
                 "freezer, one fluorescent light, a small desk with a desk lamp"),
    "CEO": ("in a private modern CEO office at the top of a tower, nobody else in the room, a glass desk, a leather chair, floor-to-ceiling windows over "
            "Tokyo"),
    "LAB": ("in a bright food quality lab, white benches, microscopes, rows of small glass bottles with no labels"),
    "CAFETERIA": "in a bright company cafeteria at lunchtime, long tables, trays, a glass wall onto a garden",
    "ELEVATOR": "inside a mirrored office elevator with brushed steel walls",
    "CAR": "in the back seat of a black luxury car at night, leather seats, city lights through the tinted windows",
    "ROOF": ("on the quiet empty rooftop of an office tower at dusk, nobody else on the roof, no other people, a railing, a bench, the orange sky over Tokyo"),
    "LAUNCH": ("in a bright product launch hall, a stage with a long table of cookie boxes, a big plain blank white screen "
               "high on the wall, rows of reporters with cameras, white flowers"),
    "APT": "in a small tidy one-room apartment at night, a low table, a toolbox, a futon, a window with city lights",
    "COPY_DAY": ("in a busy open-plan office in the afternoon, a big gray office copier blinking with an error light, "
                 "paper jammed out of it, frustrated office workers around it"),
    "IZAKAYA": ("in a lively Japanese pub at night, a wooden table with beer mugs and small plates, plain white paper lanterns "
                "completely blank with no calligraphy, no wall scrolls, no posters, no signs, other customers blurred in the background"),
    "WAREHOUSE": ("in a cold remote warehouse office in winter, snow outside the small window, stacks of boxes, an old "
                  "beige copier"),
    "CAFE": "in a small quiet cafe by a window on a sunny afternoon, a little round table with two cups of coffee",
    "BOARD": ("in a long boardroom with dark wood paneling, a long table with leather chairs, older executives in "
              "suits seated, tall windows"),
    "MEMORY": "in warm sepia flashback light, in a tiny old wooden workshop full of carving tools, twenty years ago",
}
STYLE = ("modern Japanese anime illustration, one single continuous illustration filling the whole frame, clean thin "
         "black line art, flat cel shading, soft muted colors, detailed simple background, 2D anime, 16:9 widescreen "
         "composition, no text, no letters, no numbers, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
SPACE = "the people in the lower two thirds of the frame, plain empty wall, sky or ceiling above their heads"
# Every panel with people leaves room for the speech bubbles, so a bubble never has to cover a face (STYLE.md).
ROOM = ("the people placed in the lower two thirds of the frame, slightly off center, the same place continuing "
        "across the whole frame as one unbroken scene, plain empty wall, sky or ceiling above their heads")
W = "the paper completely blank, only faint thin gray ruled lines, nothing written anywhere"  # never real text (STYLE.md)
# The payoff objects, drawn the same way every time.
US = ("a round golden butter cookie shaped like a smiling sun in a clear plastic wrapper with no printing")
SEAL = ("a round red ink seal mark on white paper, a plain empty red circle like a drawn letter O with a tiny notch "
        "chipped out of its rim, completely empty inside, no characters, no symbols inside")

# ElevenLabs v3 voices (premade, plus the host and Sawa from the voice library)
CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Yuma telling the story
    "yuma": "TX3LPaxmHKxFdv7VOQHJ",       # Liam: calm, kind, quietly funny
    "reika": "Xb7hH8MSUJpSbSDYk0k2",      # Alice: cool, precise, soft underneath
    "yurika": "cgSgspJ2msm6clMCkdW9",     # Jessica: bright, sweet, sharp
    "oshima": "nPczCjzI2devNBz1zQrb",     # Brian: loud boss
    "sawa": "vFLqXa8bgbofGarf6fZh",       # Grandma (voice library): the gruff lab chief
    "gen": "JBFqnCBsd6RMkjVDRZzb",        # George: the uncle
    "tanabe": "IKne3meq5aSn9XLyUdCD",     # Charlie: the cheerful coworker
    "dad": "pqHfZKP75CvOlQylNhV4",        # Bill: Yuma's late father in the memory
    "master": "onwK4e9ZLuTAKqWW03F9",     # Daniel: the bar master
    "guest": "CwhRBWXzGAHq8TQ4Fs17",      # Roger: a reporter / a guest
    "staff": "FGY2WhTYpPnrIDTdsKH5",      # Laura: office ladies / a reporter
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["yuma", "oshima", "gen", "tanabe", "dad", "master", "guest"]
FEMALE = ["reika", "yurika", "sawa", "staff", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "yuma": "am_michael", "reika": "bf_emma", "yurika": "af_sky", "oshima": "am_eric",
          "sawa": "af_nicole", "gen": "bm_george", "tanabe": "am_puck", "dad": "bm_lewis", "master": "am_adam",
          "guest": "am_adam", "staff": "af_heart", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on the forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "frown": "frowning sternly",
    "pout": "pouting angrily with puffed cheeks, blushing",
    "sad": "sad, tears in the eyes",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()
LAST_PLACE = [None]


def S(image, *lines, pos=None, react=None, place=None, bridge=None):
    """One panel. Its lines all play over the same picture (a held shot).
    place: where the panel is when the prompt names no {PLACE}; bridge: how a panel that changes place tells the
    viewer where we went and why (tools/transitions.py fails the script when a change has none)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    room = ", " + ROOM if "{SPACE}" not in image and any(k in image for k in ("{" + c + "}" for c in C)) else ""
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, US=US, SEAL=SEAL) + room + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    keys = [k for k in re.findall(r"\{(\w+)\}", image) if k in P]
    sc["place"] = place or (keys[0] if keys else LAST_PLACE[0])
    LAST_PLACE[0] = sc["place"]
    if bridge:
        sc["bridge"] = bridge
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




scenes = [
    # ---- Highlights ----
    S("only one person: close-up of {OSHIMA} at a podium on stage spreading his arms proudly, holding up {US}, "
      "{LAUNCH}",
      L("oshima", "Sunny Cookies! One hundred percent peanut-free! In every school lunch in Japan from Monday!",
        "booming, proud")),
    S("only one person: {YUMA_SUIT} pushing through a row of reporters at the front of the hall, carrying a small white "
      "cooler box with a blue lid, out of breath, {LAUNCH}, {SPACE}",
      L("yuma", "Please! Don't open those boxes!", "urgent, breathless")),
    S("only one person: close-up of {REIKA} standing at the side of the stage, cool gray eyes fixed on the crowd, one "
      "hand raised, {LAUNCH}",
      L("reika", "...Let him speak.", "calm, cold"), react="oshima:shock:l"),

    # ---- The Beginning ----
    S("only two people: {YUMA} kneeling and pulling a jammed sheet of paper out of a big office copier, {TANABE} "
      "behind him holding a coffee and grinning, {W}, {OFFICE}, {SPACE}",
      L("staff", "Asahina! The copier's eating my slides again!", "offscreen, desperate"),
      L(N, "Three weeks earlier.", "neutral"), bridge="time card: three weeks earlier, the general affairs office"),
    S("only one person: close-up of {TANABE} laughing with a coffee mug, {OFFICE}",
      L("tanabe", "Twelve years he's kept this place running, and they still call him the copy machine guy!",
        "cheerful"),
      L("yuma", "The copy machine likes me. That's more than I can say for the printer.", "deadpan")),
    S("only one person: {YURIKA} walking past the copier with a stack of folders, giving a small cool wave, {OFFICE}, "
      "{SPACE}",
      L("yuma", "Yurika. My girlfriend of two years. At work, she pretends she doesn't know me.", "thinking, quiet"),
      L("yurika", "Asahina-san. The coffee machine on six is broken. Again.", "polite, distant")),
    S("only one person: close-up of {OSHIMA} leaning on a desk with a thick folder, smiling greasily, {OFFICE}",
      L("tanabe", "Chief Oshima's in a good mood. If Sunny Cookies go into every school lunch, he's a director.", "whisper"),
      L("oshima", "Asahina! Stay late tonight. I have a little job for you.", "jovial, loud")),

    # ---- The moral choice: the report ----
    S("only two people: {OSHIMA} on the left holding out one sheet of paper with a small red dot sticker in its "
      "corner, {YUMA} on the right beside a paper shredder, {W}, {COPY}, {SPACE}",
      L("oshima", "Shred this. Lab's being fussy. A rerun said it's clean.", "casual"),
      L("yuma", "A quality lab report... with a red dot in the corner?", "thinking, slow"), pos="oshima:l",
      bridge="that night, the copy room"),
    S("extreme close-up of a hand holding one sheet of paper with a small round red dot sticker in its top corner, "
      "{W}, a paper shredder below it, no faces, {COPY}",
      L("yuma", "Twelve years I've filed these. A red dot only means one thing.", "thinking, low"),
      L("yuma", "Peanut. In the peanut-free cookies.", "thinking, cold")),
    S("only one person: close-up of {YUMA} looking up from the paper, calm and firm, {COPY}",
      L("yuma", "Chief. This batch failed. These are going into school lunches.", "steady"),
      react="oshima:frown:l"),
    S("only one person: close-up of {OSHIMA} leaning in close with a cold smile, {COPY}",
      L("oshima", "The rerun was clean. Shred it, or tomorrow you're the copy machine guy in the basement.", "menacing"),
      L("oshima", "Your choice, Asahina.", "smiling")),
    S("only one person: close-up of {YUMA} alone at a desk at night typing on a computer with a blank screen, his face "
      "lit by the monitor, {OFFICE}",
      L("yuma", "I can't shred this. Batch on hold... done. Anyone can press this button. Nobody ever does.", "thinking, quiet"),
      bridge="later that night, back at his desk"),
    S("only one person: {YUMA} opening a white chest freezer in a dim basement and placing one small sealed box inside, "
      "{BASEMENT}, {SPACE}",
      L("yuma", "Company rule: one retained sample from every batch. Nobody follows it.", "thinking, quiet"),
      L("yuma", "One box. Sealed. Just in case.", "thinking, quiet"),
      bridge="after midnight, the basement freezer"),
    S("only three people: {OSHIMA} pointing angrily at {YUMA} in front of the office, coworkers at their desks "
      "staring, {OFFICE}, {SPACE}",
      L("oshima", "Asahina LOST the lab report! Twelve years and he can't keep one piece of paper!", "shouting"),
      L("oshima", "Basement archive. Starting today.", "smug"), bridge="the next morning, the office"),
    S("only one person: close-up of {YURIKA} at her desk looking away, saying nothing, {OFFICE}",
      L("yuma", "Yurika... you're not even going to look at me?", "thinking, quiet"), react="yuma:sad:r"),

    # ---- Yurika leaves ----
    S("only two people: {YURIKA} on the left holding out a small silver key, {YUMA} on the right looking at it, the "
      "rooftop at dusk, {ROOF}, {SPACE}",
      L("yurika", "Chief Oshima is going to be a director. You're going to the basement.", "matter-of-fact"),
      L("yurika", "I can't date the basement, Yuma. Here. Your spare key.", "cool"), pos="yurika:l",
      bridge="that evening, the rooftop"),
    S("only one person: close-up of {YUMA} taking the key quietly, a tired small smile, {ROOF}",
      L("yuma", "...I hope he fixes your coffee machine.", "quiet, dry")),
    S("only one person: close-up of {YURIKA} alone turning away with a little smirk, the rooftop empty behind her, nobody else on the roof, no crowd at the railing, {ROOF}",
      L("yurika", "He won't have to. Directors have people for that.", "smug")),

    # ---- Meanwhile: the office without him ----
    S("only two people: {TANABE} on the left kneeling by a big copier with paper jammed out of it, {OSHIMA} on the right "
      "shouting with his fists clenched, {COPY_DAY}, {SPACE}",
      L(N, "Meanwhile, upstairs.", "neutral"),
      L("oshima", "Why is the copier eating my presentation?! The board meeting is in ten minutes!", "furious"),
      L("tanabe", "Asahina always cleared it. There's a trick with the second tray. Nobody else knows it.", "helpless"),
      pos="tanabe:l", bridge="meanwhile, the general affairs office upstairs"),
    S("only one person: close-up of {OSHIMA} red-faced with a vein on his forehead, {COPY_DAY}",
      L("oshima", "Then call him up from the basement!", "shouting"),
      L("tanabe", "You told us nobody's allowed to talk to him, Chief.", "deadpan"), react="tanabe:smirk:l"),
    S("only one person: close-up of {TANABE} sighing and looking at a broken coffee machine, {COPY_DAY}",
      L("tanabe", "The coffee machine on six. The chairs in room B. The fax for the warehouse. He fixed all of it.",
        "quietly"),
      L("tanabe", "Twelve years, and nobody ever said thank you.", "sad")),
    # ---- The bar ----
    S("side view of only two people standing at the same side of a short wooden counter: {YUMA} on the left with a "
      "beer, {REIKA_HOOD} on the right staring into a glass, the space behind the counter empty, no bartender, no "
      "third person, nobody in the background, in a tiny standing bar under a railway bridge at night, red paper "
      "lanterns with no writing, a plain wooden wall behind the counter, warm light, {SPACE}",
      L(N, "That night.", "neutral"),
      L("yuma", "Only one other customer. She's drinking like she lost a war.", "thinking, dry"),
      place="BAR", bridge="that night, a standing bar under the railway"),
    S("only one person: an old bar master in a black apron setting a small plate on the counter with {US}, "
      "{BAR}, {SPACE}",
      L("master", "On the house. Some salesman left a box. Peanut-free, he said. For kids.", "gruff")),
    S("only two people: {YUMA} on the left grabbing the wrist of {REIKA_HOOD} on the right just as she lifts {US}, "
      "{BAR}, {SPACE}",
      L("yuma", "Don't eat that.", "sharp"),
      L("yuma", "...Sorry. Are you allergic to peanuts?", "urgent"), pos="yuma:l"),
    S("only one person: close-up of {REIKA_HOOD} staring at him wide-eyed, the cookie frozen in her hand, she wears the baggy gray hoodie, not a suit, no blazer, no white shirt, {BAR}",
      L("reika", "...Very. Since I was six. How did you know?", "stunned")),
    S("only one person: close-up of {YUMA} letting go and looking down at the cookie, {BAR}",
      L("yuma", "I didn't. But that batch failed a peanut test. And I'm the only one who didn't shred the report.",
        "quiet")),
    S("only one person: close-up of {REIKA_HOOD} putting the cookie down slowly, her eyes sharp now, {BAR}",
      L("reika", "...Tell me everything. I'm buying.", "intense")),
    S("only two people: {YUMA} and {REIKA_HOOD} leaning on the counter side by side, talking, empty glasses between "
      "them, {BAR}, {SPACE}",
      L("reika", "A red dot, a freezer and a basement. That's quite a week.", "quiet"),
      L("reika", "You didn't shred it. Even knowing it would cost you everything.", "soft")),
    S("only one person: close-up of {YUMA} shrugging with a small smile, {BAR}",
      L("yuma", "Somebody's kid eats those. The copier can wait.", "simple")),
    S("only two people: {YUMA} fixing a bent spoke of a black umbrella with a tiny screwdriver from his tool pouch, "
      "{REIKA_HOOD} watching him with her chin on her hand, the wet alley, {ALLEY}, {SPACE}",
      L("reika", "You carry a screwdriver to a bar?", "amused"),
      L("yuma", "I carry a screwdriver everywhere. Things break everywhere.", "deadpan"), pos="yuma:l",
      bridge="outside, in the rain, under the railway"),
    S("only one person: medium shot of {REIKA_HOOD} smiling softly for the first time, her right hand gripping the curved handle of a black umbrella at chest height, the straight shaft running up from her fist to the open canopy above her head, the umbrella clearly held in her hand, {ALLEY}",
      L("reika", "I start a new job on Monday. I was dreading it. Not anymore.", "soft"),
      L("reika", "Call me Rei.", "warm")),
    S("only two people: {REIKA_HOOD} and {YUMA} side by side walking slowly down the alley in the rain, "
      "Yuma holding one black umbrella over both of them, his right hand gripping the curved handle at chest height, the "
      "straight shaft running up from his fist to the open canopy above their heads, the umbrella clearly held in his "
      "hand, {ALLEY}, {SPACE}",
      L("reika", "Do you know why I was drinking? Everyone at my new job thinks I'm only there because of my family.",
        "quiet"),
      L("reika", "My own uncle told the board I'd ruin the company in a month.", "bitter"),
      L("yuma", "Then don't ruin it. Read every page. Check every label. It's boring, but it works.", "gentle")),
    S("only one person: medium shot of {REIKA_HOOD} laughing softly, her right hand gripping the curved handle of a black umbrella at chest height, the straight shaft running up from her fist to the open canopy above her head, the umbrella clearly held in her hand, {ALLEY}",
      L("reika", "That's the worst pep talk I've ever heard.", "laughing"),
      L("reika", "...Thank you. I needed the boring version.", "soft")),

    # ---- Tanabe ----
    S("only two people: {TANABE} on the left raising a beer mug, {YUMA} on the right with a small smile, {IZAKAYA}, "
      "{SPACE}",
      L("tanabe", "To the basement king! Seriously, Asahina, the whole floor's falling apart without you.", "loud"),
      L("yuma", "It's only been two days.", "dry"), pos="tanabe:l", bridge="Sunday night, a pub near the office"),
    S("only one person: close-up of {TANABE} leaning in, serious for once, {IZAKAYA}",
      L("tanabe", "And Yurika... she's eating lunch with Oshima now. Every day. In front of everybody.", "low"),
      L("tanabe", "I'm sorry, man. If I'd known, I would have said something.", "sincere")),
    S("only one person: close-up of {YUMA} looking into his beer, calm, {IZAKAYA}",
      L("yuma", "It's fine. She told me herself. People take what they think is worth more.", "quiet"),
      L("yuma", "Things like that... when they break, it's better to know early.", "steady")),
    S("only one person: close-up of {TANABE} grinning and slapping the table, {IZAKAYA}",
      L("tanabe", "That's it, I'm finding you a girlfriend. Someone with taste.", "cheerful"),
      L("yuma", "I met someone at a bar on Friday. I don't even know her name. Just Rei.", "faint smile")),
    # ---- Monday: the new CEO ----
    S("wide shot of the company auditorium full of employees, {REIKA} walking onto the stage to the podium, "
      "{AUDITORIUM}",
      L(N, "Monday. The all-hands meeting.", "neutral"),
      bridge="Monday morning, the company auditorium"),
    S("only one person: close-up of {REIKA} at the podium, cool and composed, {AUDITORIUM}",
      L("reika", "I'm Reika Sumeragi. I don't like speeches. I like people who do their jobs when nobody's watching.",
        "cool")),
    S("only one person: close-up of {YUMA} in the back row with his mouth open, a paper coffee cup tipping out of his "
      "hand, {AUDITORIUM}",
      L("yuma", "R... Rei?!", "thinking, stunned"),
      L("staff", "Asahina! My shoes! You spilled coffee all over my shoes!", "dry")),
    S("only one person: close-up of {OSHIMA} in the front row clapping loudly with a fawning smile, {AUDITORIUM}",
      L("oshima", "Welcome, President! Sunny Cookies launch in three weeks. You'll love them!", "fawning"),
      react="reika:frown:r"),
    S("only one person: close-up of {REIKA} at the podium, her eyes finding someone at the back of the hall, "
      "{AUDITORIUM}",
      L("reika", "I'm sure I will, Chief Oshima. I'm sure I will.", "cool, meaningful")),

    # ---- The basement ----
    S("only two people: {YUMA} on the left at a small desk with a desk lamp, {REIKA} on the right standing between the "
      "metal shelves, {BASEMENT}, {SPACE}",
      L(N, "That afternoon.", "neutral"),
      L("reika", "So. The copy machine guy.", "dry"), pos="yuma:l", bridge="that afternoon, the basement archive"),
    S("only two people: {YUMA} on the left bowing deeply and sweating, {REIKA} on the right with her arms folded, looking at him calmly, {BASEMENT}, {SPACE}",
      L("yuma", "President. About Friday. I'm sorry I grabbed your wrist.", "nervous"),
      L("reika", "You stopped me eating our own cookie. I know what you did.", "quiet")),
    S("only one person: close-up of {REIKA} laying her hand flat on the lid of the white chest freezer, {BASEMENT}",
      L("reika", "Is it still in there?", "low"),
      L("yuma", "One box. Sealed. Nobody's touched it.", "quiet"), react="yuma:frown:r"),
    S("only one person: close-up of {REIKA} looking at him with a faint smile, arms crossed, {BASEMENT}",
      L("reika", "Then I need you upstairs. My assistant. Officially... the CEO's copy machine guy.", "dry"),
      react="yuma:shock:l"),
    S("only one person: close-up of {YUMA} glancing back at the humming freezer, {BASEMENT}",
      L("yuma", "If I go upstairs, who watches the freezer?", "serious")),
    S("only one person: close-up of {REIKA} raising one eyebrow, {BASEMENT}",
      L("reika", "Then the freezer comes with you.", "deadpan"),
      L("yuma", "...And that's how a chest freezer ended up in the president's office.", "thinking, dry")),

    # ---- Small things ----
    S("only two people: {YUMA} on the left kneeling and tightening the base of a leather office chair with a "
      "screwdriver, {REIKA} on the right at her glass desk reading a blank document, {W}, {CEO}, {SPACE}",
      L(N, "The next week.", "neutral"),
      L("reika", "Chair. Squeaks. Left side.", "without looking up"), pos="yuma:l",
      bridge="the next week, the president's office"),
    S("only one person: close-up of {REIKA} at her desk at night eating a convenience-store pudding with a plastic "
      "spoon, caught, cheeks puffed, {CEO}",
      L("yuma", "President. It's three in the morning. Is that pudding?", "thinking, teasing"),
      L("reika", "This is a business dinner.", "defensive, mouth full")),
    S("close-up of a small handwritten list card pinned to a glass desk beside a cup of pudding, {W}, a small drawing of "
      "a smiling sun crossed out with a red line, no faces, {CEO}",
      L("yuma", "I checked every snack in the building. Every one of these is safe for her.", "thinking, quiet")),
    S("only two people: {REIKA} sitting at the glass desk holding the little card, her cheeks turning pink, {YUMA} "
      "standing beside the desk smiling gently at her, nobody else in the office, {CEO}, {SPACE}",
      L("reika", "...Nobody has ever checked for me. I always check alone.", "soft"),
      L("yuma", "Now there are two of us. Measure twice.", "gentle")),
    S("only three people: three young office women crowding around {YUMA} in the cafeteria holding out a broken "
      "umbrella, a phone and a stapler, {CAFETERIA}, {SPACE}",
      L("staff", "Asahina-san! Since you went upstairs you're so cool! Can you fix my umbrella? And my heart?",
        "flirty, giggling"), bridge="lunchtime, the cafeteria"),
    S("only one person: close-up of {REIKA} watching from the cafeteria doorway with a dark scowl, holding a tray, "
      "{CAFETERIA}",
      L("reika", "Asahina. My office. Now. The chair squeaks.", "icy"),
      L("yuma", "I fixed it this morning.", "confused"),
      L("reika", "It squeaks NOW.", "jealous")),
    S("only one person: close-up of {YURIKA} at a cafeteria table watching them with narrowed eyes, {CAFETERIA}",
      L("yurika", "...So that's how it is.", "thinking, cold"), react="yurika:frown:l"),

    S("only two people: {REIKA} on the right at a meeting table looking at a thick blank report, {YUMA} on the left "
      "pointing at a page, {W}, {CEO}, {SPACE}",
      L("yuma", "President, page forty. The supplier changed the oil in batch four. Nobody updated the label.", "calm"),
      L("reika", "...Three directors read this report. You found it in five minutes.", "stunned"), pos="reika:r",
      bridge="a few days later, the president's office"),
    S("only one person: close-up of {REIKA} looking at him with narrowed eyes and a faint blush, {CEO}",
      L("reika", "Who taught you to read reports like that?", "curious"),
      L("yuma", "Nobody. When you fix copiers, you read every page that comes out. Somebody has to.", "simple"),
      react="yuma:smile:r"),
    S("only one person: close-up of {REIKA} turning away, hiding a smile behind a cup of coffee, {CEO}",
      L("reika", "...Asahina. Lunch. My treat. That's an order.", "flustered, stiff"),
      L("yuma", "Is it peanut-free?", "deadpan"),
      L("reika", "I checked. Twice.", "smug"), react="yuma:smile:l"),
    # ---- Yurika comes back ----
    S("only two people: {YURIKA} on the left leaning against the copier close to {YUMA} on the right, who steps back, "
      "{COPY}, {SPACE}",
      L("yurika", "Yuma. I made a mistake. Oshima's a pig. You were always the sweet one.", "soft, sultry"),
      L("yurika", "Take me back? The CEO's assistant needs a girlfriend.", "whisper"), pos="yurika:l",
      bridge="that evening, the copy room"),
    S("only one person: close-up of {YUMA} calm, holding up a small silver key, {COPY}",
      L("yuma", "You gave this back, remember? I changed the lock the same day.", "calm"),
      L("yuma", "Fixing things is my job. Some things you don't fix. You replace.", "quiet")),
    S("only one person: close-up of {YURIKA} with a flash of anger, {COPY}",
      L("yurika", "You'll regret this. Basement boys don't get second chances.", "hissing")),
    S("only one person: close-up of {REIKA} standing just outside the copy room door, listening, a tiny satisfied smile, "
      "{COPY}",
      L("reika", "...Good answer.", "thinking, satisfied")),
    S("only two people: {YURIKA} on the left and {REIKA} on the right standing side by side facing the elevator doors, "
      "not looking at each other, both with crossed arms, {ELEVATOR}, {SPACE}",
      L("yurika", "He'll get bored of you, President. He likes things that are broken.", "sweet, poisonous"),
      L("reika", "Then why did he throw you out?", "cool"), pos="yurika:l",
      bridge="the next morning, the elevator"),
    S("only one person: close-up of {YURIKA} gritting her teeth, cheeks red with anger, {ELEVATOR}",
      L("yurika", "...!", "furious silence"), react="reika:smirk:r"),

    # ---- Meanwhile: the plan ----
    S("only two people: {OSHIMA} on the left and {YURIKA} on the right in the back seat of a black car, her hand on his "
      "arm, {CAR}, {SPACE}",
      L(N, "Meanwhile.", "neutral"),
      L("yurika", "He turned me down. In a copy room. Me.", "seething"), pos="oshima:l",
      bridge="meanwhile, a black car outside the building"),
    S("only one person: close-up of {OSHIMA} smiling and patting a thick folder on his knee, {CAR}",
      L("oshima", "Good. Let him play assistant. The release form for that batch is signed. With HIS seal.", "smug"),
      L("oshima", "If one kid gets sick, it's Asahina's batch. Not mine.", "cold")),
    S("only one person: close-up of {YURIKA} sitting in the back seat of the car, her face clearly visible, holding "
      "up a small new plastic seal stamp between two fingers, smiling, {CAR}",
      L("yurika", "He kept his late father's seal in his desk drawer. I had a copy made while he slept.", "proud"),
      L("yurika", "Two years of dating him had to be good for something.", "cruel")),
    S("only one person: {OSHIMA} sitting in the back seat seen from the side at waist height, leaning back and laughing, both hands resting on the thick folder on his lap, normal sized hands, {CAR}",
      L("oshima", "And the vice chairman will be very happy when his niece's first launch is a disaster.", "laughing")),

    S("only two people: {YURIKA} on the left with her arms crossed, {OSHIMA} on the right shouting at a phone, "
      "{OFFICE}, {SPACE}",
      L("oshima", "What do you mean the order was mislabeled?! Asahina used to check those!", "panicking"),
      L("yurika", "You said he was useless. You said the basement was where he belonged.", "cold"),
      pos="yurika:l", bridge="the next day, the sales office"),
    S("only one person: close-up of {YURIKA} biting her nail, uneasy, {OFFICE}",
      L("yurika", "If this falls apart... I picked the wrong man.", "thinking, worried"), react="oshima:frown:r"),
    # ---- Memory: the chipped seal ----
    S("an 8-year-old Japanese boy with short black hair dropping a small wooden seal stamp on a workshop floor, a "
      "gentle middle-aged craftsman with a towel around his neck turning toward him, {MEMORY}, {SPACE}",
      L(N, "Twenty years earlier.", "neutral"),
      bridge="memory: twenty years earlier, his father's workshop"),
    S("extreme close-up of an old wooden seal stamp in a man's palm, a tiny notch chipped out of its round rim, warm "
      "sepia light, no characters visible, {MEMORY}",
      L("dad", "Don't cry. A seal anyone can copy. A chip like this, nobody can.", "warm"),
      L("dad", "Now it's really yours.", "gentle")),
    S("only one person: close-up of {YUMA} at his apartment table at night holding the same old wooden seal, thinking, "
      "{APT}",
      L("yuma", "Dad... I've stamped my name with this chip for twenty years.", "thinking, quiet"),
      bridge="back to today, Yuma's apartment"),

    # ---- The setup ----
    S("only three people: {OSHIMA} slapping a form down on a glass desk in front of {REIKA}, {YUMA} standing beside "
      "the desk, {W}, {CEO}, {SPACE}",
      L("oshima", "President! The failed batch was released. And look whose seal is on it!", "triumphant"),
      L("oshima", "Asahina approved it! Then he 'lost' the report to cover himself!", "shouting"),
      bridge="two days later, the president's office"),
    S("close-up of a white form on a glass desk with {SEAL}, {W}, no faces, {CEO}",
      L("yuma", "My seal? On a release I've never seen?", "thinking, cold")),
    S("only one person: close-up of {GEN} standing in the doorway with folded hands and a thin smile, {CEO}",
      L("gen", "Reika. The board is concerned. Your assistant must be suspended. Today.", "smooth"),
      L("reika", "...Uncle.", "thinking, tense")),
    S("only one person: close-up of {REIKA} with her hands pressed flat on the desk, jaw tight, {CEO}",
      L("reika", "...Asahina. You're suspended until the review.", "strained"), react="yuma:sad:l"),
    S("only one person: close-up of {YUMA} bowing calmly, {CEO}",
      L("yuma", "Understood, President. I'll keep the freezer cold.", "calm")),

    # ---- The low point ----
    S("only one person: {YUMA} sitting alone on the floor of the dark basement with his back against the white chest "
      "freezer, {BASEMENT}, {SPACE}",
      L(N, "That night.", "neutral"),
      bridge="that night, the basement"),
    S("only two people: {REIKA_HOOD} sitting down on the floor next to {YUMA}, holding out a convenience-store pudding, "
      "{BASEMENT}, {SPACE}",
      L("reika", "Business dinner.", "small"),
      L("reika", "I know it isn't you. I can't prove it in a board room.", "frustrated"), pos="yuma:l"),
    S("only one person: close-up of {REIKA_HOOD} with tears in her eyes, angry at herself, {BASEMENT}",
      L("reika", "I suspended the only person who told me the truth. I hate this job.", "breaking")),
    S("only one person: close-up of {YUMA} smiling gently, holding up a small old wooden seal stamp, a plain smooth round wooden cylinder the size of a lipstick, no handle, no carving on its sides, {BASEMENT}",
      L("yuma", "You don't have to prove it, Rei. The freezer will. And my father will.", "warm, certain")),

    # ---- The office stands up ----
    S("only three people: {TANABE} in the middle holding out a thick stack of blank papers, two young office women "
      "beside him, in the basement doorway, {W}, {BASEMENT}, {SPACE}",
      L("tanabe", "Asahina! Sixty-two signatures. The whole floor. Even the guys from the warehouse.", "excited"),
      L("staff", "You fixed my chair three times. You never let me pay for the parts.", "earnest"),
      bridge="the next morning, the basement"),
    S("only one person: close-up of {YUMA} holding the stack of papers, eyes a little wet, {BASEMENT}",
      L("yuma", "...You didn't have to do this.", "moved"),
      L("tanabe", "Twelve years, man. It's about time somebody said thank you.", "warm")),
    S("only two people: {GEN} at the head of a long table with folded hands, {REIKA} standing at the other end holding "
      "the stack of papers, {BOARD}, {SPACE}",
      L("reika", "Sixty-two employees vouch for him. Suspension stays until the review. Not one day longer.", "firm"),
      L("gen", "Sentiment is not evidence, Reika. Your grandfather would be ashamed.", "smooth, cold"), pos="reika:r",
      bridge="that afternoon, the boardroom"),
    S("only one person: close-up of {REIKA} gripping the papers, jaw set, {BOARD}",
      L("reika", "My grandfather started this company to feed children safely. Saturday, I'll prove it.",
        "steady, fierce"), react="gen:smirk:l"),
    # ---- Lab Chief Sawa ----
    S("only two people: {YUMA} on the left and {SAWA} on the right at a white lab bench, Sawa scowling over her thick "
      "glasses, {LAB}, {SPACE}",
      L("sawa", "The suspended boy. In my lab. Do you want me fired too?", "gruff"),
      L("yuma", "You put the red dot on that report, Chief Sawa. Didn't you?", "quiet"), pos="yuma:l",
      bridge="the next morning, the quality lab"),
    S("only one person: close-up of {SAWA} taking off her glasses and rubbing her eyes, {LAB}",
      L("sawa", "Oshima made me run it again with a 'cleaner' sample. Then told me to forget the first one.", "bitter"),
      L("sawa", "Thirty years I've tested cookies. I never forgot a single one.", "fierce")),
    S("only one person: close-up of {SAWA} holding up a small white test strip, {LAB}",
      L("yuma", "The launch is Saturday. If I bring the retained sample from that batch...", "steady"),
      L("sawa", "Then I bring a strip. Five minutes. Red line means peanut. In front of everybody.", "grim"),
      react="yuma:frown:l"),

    # ---- The launch ----
    S("wide shot of the launch hall, reporters with cameras, {OSHIMA} at the podium beside a long table of cookie "
      "boxes, {LAUNCH}",
      L(N, "Saturday. The launch.", "neutral"),
      L("guest", "Three hundred schools signed up. The first boxes ship tonight!", "tense"),
      bridge="Saturday, the launch hall"),
    S("only two people: {GEN} on the left in the front row smiling thinly, {YURIKA} on the right in the second row "
      "smiling, {LAUNCH}, {SPACE}",
      L("yurika", "Relax, Vice Chairman. By tonight, it's all on Asahina.", "whisper, smug"), pos="yurika:r"),
    S("only one person: close-up of {OSHIMA} at a podium on stage spreading his arms proudly, holding up {US}, "
      "{LAUNCH}",
      L("oshima", "Sunny Cookies! One hundred percent peanut-free! In every school lunch in Japan from Monday!",
        "booming"),
      ),
    S("only two people: {YUMA_SUIT} on the left setting a small white cooler box with a blue lid on the long table, "
      "{REIKA} on the right on stage watching him, {LAUNCH}, {SPACE}",
      L("yuma", "This is the retained sample from batch three. The batch on that table.", "clear"),
      L("yuma", "The lab found peanut in it. Someone told them to forget.", "clear"), pos="yuma:l"),
    S("only one person: close-up of {OSHIMA} red-faced, pointing, {LAUNCH}",
      L("oshima", "He's suspended! He's a liar who lost a report! Security!", "panicking")),
    S("only one person: close-up of {REIKA} stepping to the front of the stage, cold, {LAUNCH}",
      L("reika", "Nobody touches that box. Chief Sawa. Please.", "iron")),
    S("only one person: {SAWA} walking up onto the stage in her white lab coat carrying a small test kit, reporters "
      "turning their cameras toward her, {LAUNCH}, {SPACE}",
      L("sawa", "Five minutes. Somebody time it.", "gruff")),
    S("extreme close-up: a hand in a white lab glove holding up a thin white paper test strip with one bright red line "
      "across it, a cookie broken in half on a small white plate below, no text, no numbers, no faces, {LAUNCH}",
      L("guest", "Look! The strip... a red line!", "slow"),
      L("sawa", "Red. Peanut. Same as the first time.", "flat")),
    S("only one person: close-up of a shocked female reporter lowering her camera, {LAUNCH}",
      L("staff", "In a school lunch?! Three hundred schools?!", "shocked")),
    S("only one person: close-up of {OSHIMA} sweating, waving a white form with {SEAL}, {W}, {LAUNCH}",
      L("oshima", "Then he's guilty! His seal is on the release! HIS!", "desperate")),
    S("only one person: close-up of {YUMA_SUIT} holding up a small old wooden seal stamp, a plain smooth round wooden cylinder the size of a lipstick, no handle, no carving on its sides between two fingers, calm, "
      "{LAUNCH}",
      L("yuma", "My father carved my seal. I dropped it when I was eight. It has a chip in the rim.", "calm")),
    S("extreme close-up filling the whole frame: two white sheets of paper lying side by side on a wooden table, each "
      "with one small round red stamp ring in its lower corner, the left ring perfect, the right ring with a tiny notch "
      "chipped out of its rim, faint gray lines on the paper and no readable text, no characters, no people, plain "
      "table around the papers",
      L("yuma", "Mine has the chip. The one on that form doesn't. It's a copy.", "clear"),
      L("staff", "He's right... the one on the form has no chip!", "tense")),
    S("only one person: close-up of {YURIKA} going pale in her seat, both hands over her mouth, {LAUNCH}",
      L("yuma", "Only one person ever had my desk drawer key, Yurika.", "quiet"), react="yuma:frown:r"),
    S("only one person: close-up of {YURIKA} standing up from her seat, pointing toward the stage in panic, both feet on the floor, {LAUNCH}",
      L("yurika", "He told me to! Oshima said Yuma would take the fall! He said nobody would ever check!", "panicking")),
    S("only one person: close-up of {OSHIMA} turning on her, furious, {LAUNCH}",
      L("oshima", "Shut up, you idiot!", "roaring"), react="yurika:shock:l"),
    S("only one person: close-up of {SAWA} folding her arms, glaring at Oshima over her thick glasses, {LAUNCH}",
      L("sawa", "And for the record, Chief. I remember the first test. You told me to forget it. I didn't.", "iron")),
    S("only one person: close-up of {REIKA} at the front of the stage, calm and absolute, {LAUNCH}",
      L("reika", "Batch three is recalled. Today. Every box. Chief Oshima, you're relieved of duty.", "absolute"),
      L("reika", "Miss Hanazawa, so are you.", "cold")),
    S("only one person: close-up of {GEN} in the front row standing up quietly and buttoning his jacket, his thin "
      "smile gone, {LAUNCH}",
      L("gen", "...This isn't over, Reika.", "cold, quiet"), react="reika:frown:r"),
    S("only one person: close-up of {REIKA} turning to the cameras with one hand toward Yuma, {LAUNCH}",
      L("reika", "This man is the only reason no child got hurt. Write that down.", "fierce"),
      react="yuma:shock:l"),

    # ---- After ----
    S("wide shot of {OSHIMA} and {YURIKA} being walked out of the hall by two security guards, reporters' flashes, "
      "{LAUNCH}",
      L(N, "A week later.", "neutral"),
      L("tanabe", "Oshima got sent to the warehouse in Wakkanai. And Yurika's new job lasted one day. News travels!", "dry")),
    S("only two people: {TANABE} on the left lifting a white chest freezer with both arms, grinning, {YUMA} on the "
      "right holding the door open, {CEO}, {SPACE}",
      L("tanabe", "Twelve years, and the copy machine guy brings down a section chief! I'm framing this freezer!",
        "laughing"), pos="tanabe:l", bridge="the next Monday, the president's office"),

    # ---- What happened next ----
    S("only one person: {OSHIMA} alone in a cold warehouse office in a thick jacket, kneeling and fighting with an old "
      "beige copier jammed with paper, {WAREHOUSE}, {SPACE}",
      L(N, "One month later.", "neutral"),
      L("oshima", "Why won't you work?! Somebody! Who fixes the copier here?!", "desperate"),
      L("guest", "You do, Chief. You're the only one here.", "offscreen, dry"),
      bridge="one month later, a warehouse in the far north"),
    S("only two people: {YURIKA} on the right at a cafe table looking down, {YUMA_SUIT} on the left standing politely, "
      "{CAFE}, {SPACE}",
      L("yurika", "Yuma... I was wrong. About everything. Could we start over? Just coffee?", "small, pleading"),
      L("yuma", "I hope you find someone you won't trade for a promotion, Yurika. It won't be me.", "calm, kind"),
      pos="yurika:r", bridge="that afternoon, a cafe near the office"),
    S("only one person: close-up of {YURIKA} alone at the cafe table, staring at two cups of coffee, {CAFE}",
      L("yurika", "...He used to bring me coffee every morning. Black, two sugars. I never once said thank you.",
        "thinking, regretful")),
    S("only two people: {SAWA} on the left in her lab coat with her arms crossed, {TANABE} on the right grinning, "
      "{LAB}, {SPACE}",
      L("sawa", "The president doubled my lab budget. And she made a rule. Red dot means the batch stops. No discussion.",
        "satisfied"),
      L("tanabe", "They're calling it the Asahina Rule. He's furious. He hates attention.", "laughing"), pos="sawa:l",
      bridge="the quality lab, the same week"),
    # ---- The roof ----
    S("only two people: {YUMA_SUIT} and {REIKA} leaning on the railing side by side at dusk, the city glowing below, "
      "{ROOF}, {SPACE}",
      L("reika", "Director of Quality. Your own team. Your own lab. Say yes.", "dry, nervous"),
      L("yuma", "Can I keep the basement?", "serious"), bridge="that evening, the rooftop"),
    S("only one person: close-up of {REIKA} laughing for the first time, hand over her mouth, {ROOF}",
      L("reika", "Only if I can visit. With pudding.", "laughing")),
    S("only one person: close-up of {YUMA_SUIT} smiling gently at her, {ROOF}",
      L("yuma", "Rei. Is that still allowed? Calling you Rei?", "shy")),
    S("only one person: close-up of {REIKA} blushing hard, holding the sleeve of his jacket, looking away, {ROOF}",
      L("reika", "...Only you. Nobody else. That's an order.", "flustered")),
    S("only two people: {YUMA_SUIT} and {REIKA} standing side by side as the first raindrops fall, "
      "Yuma holding one black umbrella over both of them, his right hand gripping the curved handle at chest height, the "
      "straight shaft running up from his fist to the open canopy above their heads, the umbrella clearly held in his "
      "hand, her hand on his sleeve, {ROOF}, {SPACE}",
      L("yuma", "Twelve years of fixing things. Turns out I was waiting for one thing worth keeping.", "thinking, warm")),

    # ---- Episode 2 door ----
    S("only one person: {GEN} sitting alone in the back of a dark car at night holding an old faded photograph, {CAR}, "
      "{SPACE}",
      L(N, "That night.", "neutral"),
      bridge="that night, the vice chairman's car"),
    S("close-up of an old faded photograph in a gloved hand: two young men in work clothes smiling in front of a small "
      "wooden workshop, one holding a carving knife, no text, {CAR}",
      L("gen", "Asahina... the seal carver's son. So you came back after all.", "cold, quiet"),
      L("gen", "Your father knew my secret. Let's see if you do.", "menacing")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "The chip in the seal! I knew that dad was a genius!", "teary, excited"),
      L("host", "And Rei only for him? I'm screaming!", "excited"), pos="host:br", place="HOST",
      bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "What is the uncle's secret? Comment SHACHO for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "yuma": f"Yuma ({YUMA_FACE}, wearing a light blue work shirt and a gray knit tie)",
    "reika": f"Reika ({REIKA_FACE}, wearing a charcoal gray suit jacket)",
    "yurika": f"Yurika ({YURIKA_FACE}, wearing a cream blouse with a bow at the neck)",
    "oshima": "Section Chief Oshima (a 45-year-old Japanese man with a heavy jaw, slicked-back black hair graying at "
              "the temples and a thin mustache, wearing a brown suit and a maroon tie)",
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("Everyone Called Me the Copy Machine Guy & My Boss Stole My GF! But the Woman I Saved at a Bar…"
              "[RomCom Manga Dub]"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "yuma", "reika", "yurika", "oshima", "sawa", "gen", "tanabe", "dad", "master",
                             "guest", "staff"]},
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
narr = sum(len(l[1].split()) for l in lines if l[0] == N)
print(f"{len(spec['scenes'])} scenes, {len(lines)} lines, {words} words (~{words / 137:.1f} min of video), "
      f"narration {narr / words:.0%}, ~{chars} ElevenLabs characters")
