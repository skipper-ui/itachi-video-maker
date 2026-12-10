"""Builds script.json for KIZUNA episode 2 (keyword ONII-CHAN), a ~16-minute "manga dub" story video (16:9).

Run: python3 projects/manga/kizuna2/build.py
Continues projects/manga/kizuna (episode 1, see projects/STORIES.md). Original story and characters.
Episode 1 ended with Mio at the empty boarding house by the river: her brother Haruto left three days earlier with a
small bag and the rolled-up superhero drawing, and a note, "please don't tell my sister". Not one yen of five years of
money ever reached him.
Episode 2 (the promised payoff: Mio finds her brother, and the money thief is exposed):
- The landlady heard a man in a suit tell Haruto that his sister was ashamed of him and offer him money to leave Tokyo.
  Haruto handed the envelope back and left anyway, so he wouldn't be in her way.
- Kirishima: the bank called the account's contact number when she asked about it; the number belongs to the vice
  president's office. Saijo invites Mio on stage for the day he becomes CEO; she says yes and plays along.
- Gondo, his ramen shop closed, shows the wall of clippings, and tells her Haruto asked where to get a strawberry cake
  under five hundred yen: "one more birthday to keep". March 14 is in four days.
- The money went through a company in Singapore to Saijo's horse-racing accounts: the "gambler" was Saijo himself.
  His secretary Ms. Nishino confesses: Saijo made her turn Haruto's pay-phone call away ("he said, tell her I'm proud
  of her") and sign as witness on the account papers. She kept copies.
- March 14: the old bakery has set one strawberry cake aside for him every year; he took it at dawn and went up the
  hill to the shrine where he bought her airport charm. Mio finds him alone on the shrine steps with the cake, the
  drawing and the stray cat, singing happy birthday to her. He never knew there was any money. She tells him he was
  never a burden (his own letter's words); he finally eats the strawberry.
- Surgery for his leg. Then the CEO announcement: Mio exposes Saijo on stage, Haruto walks in in his old black suit
  ("I've never been inside a pachinko parlor in my life"), Kirishima shows the money trail, Nishino the copies. Saijo
  blurts out that he was going to pay it back; he is fired and has to pay every yen back himself. Mio turns down the CEO
  chair and asks for the Tokyo office: "I have someone to make dinner for."
- One year later: Haruto walks without the cane, makes the broth at Gondo's reopened shop, and graduates from night
  high school, twenty-two years late, with Mio shouting "That's my brother!" (his sports-day line). March 14, one cake,
  two forks: "Welcome home, onii-chan." "I'm home."
- Episode 3 door: the girl he saved from the truck finds him; she has been looking for him for five years.
AoHaru format (projects/manga/AOHARU_FORMAT.md, the owner's choice for this episode): a 13-second Highlights teaser
from the climax, then the story; about 95% dialogue, the narrator only reads short time cards, and Mio's inner voice
comes as thought bubbles; oval speech bubbles (blue for male speakers, pink for female ones), every line acted with
ElevenLabs v3. Mio wears her hair loose in this
episode (never a slicked-back low ponytail) and always the small yellow star hair clip. Adult cast except the girl
(11) in the last scene. No kisses; family hugs only. Every change of place is bridged (tools/transitions.py); papers,
screens, clippings and signs never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

HARUTO_FACE = ("a Japanese man in his late thirties with short messy black hair, kind gentle dark eyes, a lean thin "
               "build and light stubble")
MIO_FACE = ("a beautiful 27-year-old Japanese woman with long straight black hair worn loose over her shoulders, not a "
            "ponytail, a small yellow star hair clip, big dark eyes")
C = {
    "HARUTO": (f"Haruto ({HARUTO_FACE}, tired eyes, wearing a faded gray hoodie and old work trousers, leaning on a "
               "wooden cane)"),
    "HARUTO_SUIT": (f"Haruto ({HARUTO_FACE}, wearing a slightly too-big old black suit and a white shirt, leaning on a "
                    "wooden cane)"),
    "HARUTO_BED": f"Haruto ({HARUTO_FACE}, wearing a pale blue hospital gown, his left leg in a white cast)",
    "HARUTO_HOME": (f"Haruto ({HARUTO_FACE}, healthier now, clean-shaven, wearing a navy knit sweater and jeans, no "
                    "cane)"),
    "HARUTO_APRON": (f"Haruto ({HARUTO_FACE}, healthier now, clean-shaven, wearing a white cook's jacket and a white "
                     "towel tied around his head, no cane)"),
    "MIO": f"Mio ({MIO_FACE}, wearing a long camel coat over a white blouse and dark trousers)",
    "MIO_EXEC": f"Mio ({MIO_FACE}, sharp confident eyes, wearing a tailored charcoal-gray business suit)",
    "MIO_HOME": f"Mio ({MIO_FACE}, a bright smile, wearing a soft cream sweater)",
    "SAIJO": ("Kaname Saijo (a handsome 36-year-old Japanese businessman with slicked-back black hair, thin "
              "silver-rimmed glasses, a charming smile and cold narrow eyes, wearing an expensive navy three-piece "
              "suit)"),
    "KIRISHIMA": ("Ms. Kirishima (a sharp 45-year-old Japanese woman private investigator with a short black bob "
                  "haircut and calm serious eyes, wearing a beige trench coat over a black turtleneck)"),
    "TANAKA": ("Mrs. Tanaka (a small kind 75-year-old Japanese landlady with gray curly hair and round glasses, "
               "wearing a green cardigan)"),
    "GONDO": ("Mr. Gondo (a gruff 67-year-old Japanese man, a retired ramen cook with a shaved head, thick gray "
              "eyebrows and a white towel tied around his head, thinner now, wearing a brown cardigan)"),
    "MORI": ("Mr. Mori (a 70-year-old Japanese teacher with neat white hair and glasses, wearing a brown suit)"),
    "NISHINO": ("Ms. Nishino (a slim 42-year-old Japanese woman secretary with neat shoulder-length dark brown hair "
                "and a nervous gentle face, wearing a gray office jacket and a white blouse)"),
    "AMANE": ("Mr. Amane (a calm 58-year-old Japanese company founder with short gray hair, a gray goatee and kind "
              "stern eyes, wearing a black suit with no tie)"),
    "BAKER": ("the baker (a round cheerful 70-year-old Japanese man with a white mustache, wearing a white baker's cap "
              "and a white apron)"),
    "GIRL": ("a 11-year-old Japanese girl with a short black bob, bright brave eyes, wearing a red school backpack "
             "and a navy coat, clearly a child"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "BOARD": ("in front of a small old wooden boarding house by a river at night, one lit window, a narrow path, a "
              "dark river"),
    "ROOM": "inside an empty little tatami room in an old boarding house at night, one bare bulb, nothing on the walls",
    "MEMORY": "in soft sepia flashback light, in front of the door of a small old boarding house room in the evening",
    "CAFE": "inside a quiet dim old coffee shop with wooden booths, rain on the window",
    "HOTEL": "inside a quiet hotel room in Tokyo at night, the city lights through a big window",
    "RAMEN": ("inside a small closed old ramen shop, a dusty wooden counter, stools turned upside down, red paper "
              "lanterns switched off, afternoon light through a half-open shutter"),
    "OFFICE": ("inside a bright modern Tokyo company office with glass walls, desks with laptops showing only blank "
               "screens"),
    "STAIRS": "in a quiet gray emergency stairwell of an office tower, one window, cold light",
    "BAKERY": ("on an old neighborhood street in front of a tiny old bakery with a glass case of small cakes, a plain "
               "cloth awning with nothing written on it"),
    "SHRINE": ("at a small old neighborhood shrine on a hill at dusk, worn stone steps, a plain red torii gate, pink "
               "plum blossoms, stone lanterns, the orange sky"),
    "HOSPITAL": "inside a bright quiet hospital room, a white bed, a window with spring sunlight",
    "HALL": ("inside a grand hotel ballroom set up for a company announcement, a stage with a podium and a huge "
             "screen showing only a plain blue glow, rows of executives in suits, camera crews at the back"),
    "HOME": ("inside a small sunny apartment, a low wooden table, plants by the window, an old faded crayon drawing "
             "of a superhero taped to the wall"),
    "SHOP": ("inside a small busy ramen shop at night, a wooden counter, steam and glowing red paper lanterns with "
             "nothing written on them"),
    "GRAD": ("inside a small school hall at night for an adult night school graduation, a simple stage, folding "
             "chairs, a few dozen adult graduates and families"),
}
STYLE = ("modern Japanese anime illustration, manga dub video style, one single continuous illustration filling the "
         "whole frame, clean thin black line art, flat cel shading, soft muted colors, detailed simple background, 2D "
         "anime, 16:9 widescreen composition, no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
SPACE = "the people in the lower two thirds of the frame, plain empty wall, sky or ceiling above their heads"
# Every panel with people leaves room for the speech bubbles, so a bubble never has to cover a face (STYLE.md).
ROOM_ = ("the people placed in the lower two thirds of the frame, slightly off center, the same place continuing "
         "across the whole frame as one unbroken scene, plain empty wall, sky or ceiling above their heads")
W = "completely blank, only faint thin gray lines, nothing written anywhere"  # never real text (STYLE.md)
# The payoff objects, drawn the same way every time.
CAKE = "one small round strawberry shortcake with a single strawberry on top, on a paper plate"
DRAWING = ("an old faded child's crayon drawing of a smiling superhero in a red cape, the paper soft and creased from "
           "being rolled up, no writing on it")
CHARM = "a small red shrine charm pouch on a string, plain, with nothing written on it"
CAT = "a skinny little orange stray cat"

# ElevenLabs v3 voices: the episode 1 cast, plus Lily, Brian, Roger and Jessica for the new faces.
CAST = {
    "narrator": "XrExE9yKIg1WjnnlVkGX",   # Matilda: grown-up Mio telling the story
    "mio": "XrExE9yKIg1WjnnlVkGX",        # Matilda
    "haruto": "iP95p4xoKVk53GoZ742B",     # Chris
    "saijo": "N2lVS1w4EtoT3dr4eOWO",      # Callum
    "kirishima": "Xb7hH8MSUJpSbSDYk0k2",  # Alice
    "tanaka": "vFLqXa8bgbofGarf6fZh",     # Grandma Oxley (ElevenLabs voice library)
    "gondo": "pqHfZKP75CvOlQylNhV4",      # Bill
    "mori": "JBFqnCBsd6RMkjVDRZzb",       # George
    "nishino": "pFZP5JQG7iQjIQuC4Bku",    # Lily: Saijo's secretary
    "amane": "nPczCjzI2devNBz1zQrb",      # Brian: the founder
    "baker": "CwhRBWXzGAHq8TQ4Fs17",      # Roger: the old baker
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: the man in the suit
    "girl": "cgSgspJ2msm6clMCkdW9",       # Jessica, acted young: the girl he saved
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["haruto", "saijo", "gondo", "mori", "amane", "baker", "guest"]
FEMALE = ["mio", "kirishima", "tanaka", "nishino", "girl", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "af_sarah", "mio": "af_sarah", "haruto": "am_michael", "saijo": "bm_george",
          "kirishima": "bf_emma", "tanaka": "bf_emma", "gondo": "am_echo", "mori": "bm_lewis", "nishino": "af_nicole",
          "amane": "am_eric", "baker": "am_adam", "guest": "am_adam", "girl": "af_sky", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on the forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "frown": "frowning sternly",
    "sad": "sad, tears in the eyes",
    "cry": "crying, tears streaming down the face",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()
LAST_PLACE = [None]


def S(image, *lines, pos=None, react=None, place=None, bridge=None):
    """One panel. Its lines all play over the same picture (a held shot).
    place: where the panel is when the prompt names no {PLACE}; bridge: how a panel that changes place tells the
    viewer where we went and why (tools/transitions.py fails the script when a change has none)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    room = ", " + ROOM_ if "{SPACE}" not in image and any(k in image for k in ("{" + c + "}" for c in C)) else ""
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, CAKE=CAKE, DRAWING=DRAWING, CHARM=CHARM, CAT=CAT)
          + room + ", " + STYLE,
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
    S("only one person: {SAIJO} at the podium on the big stage pointing at the audience with a fake pained smile, "
      "{HALL}",
      L("saijo", "Everyone, forgive her. Her brother is a gambler. He threw all her money away!", "smooth, loud"),
      react="mio:frown:r"),
    S("only one person: {HARUTO_SUIT} standing in the open ballroom doors at the back, leaning on his cane, calm, "
      "every head in the room turning, {HALL}",
      L("haruto", "I've never been inside a pachinko parlor in my life.", "calm, quiet"),
      L("saijo", "...You?!", "offscreen, shocked"), react="saijo:shock:l"),

    # ---- The Beginning ----
    S("only one person: {MIO} standing alone in the rain at night in front of the small boarding house, holding a "
      "thick brown envelope, pale and shaking, {BOARD}",
      L(N, "The boarding house by the river. Three days too late.", "quiet"),
      L("mio", "Five years I sent my brother money. Not one yen of it ever reached him.", "thinking, shaken"),
      bridge="the beginning: the night Haruto vanished, the boarding house by the river"),
    S("only one person: close-up of {MIO} kneeling on the floor of the empty room, holding a small folded note that is "
      "{W}, tears falling, {ROOM}",
      L("haruto", "If anyone ever comes looking for me... please don't tell my sister.", "offscreen, gentle, sad"),
      react="haruto:sad:r", bridge="inside his empty room"),
    S("only one person: {MIO} at the window of the empty room holding {CHARM} to her chest, the dark river outside, "
      "{ROOM}",
      L("mio", "Onii-chan... where are you?", "thinking, trembling"),
      L("mio", "I'll find you. And I'll find the man who did this to you.", "thinking, cold, resolved")),

    # ---- The man in the suit ----
    S("only two people: {TANAKA} on the left in the doorway of the empty room holding a cup of tea out to {MIO} on the "
      "right, worried, {ROOM}",
      L("tanaka", "Dear... there's something else. I didn't say it in front of the others.", "hesitant, kind"),
      L("tanaka", "Five days ago, a man in an expensive suit came for your brother.", "lowered voice"),
      pos="tanaka:l,mio:r"),
    S("only two people: a tall man in a dark expensive suit and sunglasses on the left holding out a thick white "
      "envelope, {HARUTO} on the right in the open doorway, {MEMORY}, {SPACE}",
      L("guest", "Your sister is a very important person now. Frankly, she's ashamed of you.", "cold, polite"),
      L("guest", "Take this and leave Tokyo. Don't contact her again.", "cold"),
      pos="guest:l,haruto:r", place="MEMORY", bridge="five days ago, what the landlady saw through the wall"),
    S("only one person: close-up of {HARUTO} in the doorway pushing the envelope back with a sad calm smile, {MEMORY}",
      L("haruto", "Keep your money. I don't want it.", "quiet, steady"),
      L("haruto", "...But if I'm in her way, I'll go. Tell her I'm sorry.", "breaking, quiet"),
      react="mio:cry:l"),
    S("only two people: {TANAKA} on the left wiping her eyes, {MIO} on the right clenching her fists, shaking with "
      "anger, {ROOM}",
      L("tanaka", "Two days later he paid his rent in coins and left. He bowed to me at the gate. So politely.", "sad"),
      L("mio", "Ashamed...? I was never... Who sent that man?!", "shaking, furious"),
      pos="tanaka:l,mio:r", bridge="back in the empty room that night"),

    # ---- The phone number ----
    S("only two people: {KIRISHIMA} on the left in a booth with a coffee cup, {MIO} on the right across from her, "
      "{CAFE}, {SPACE}",
      L("kirishima", "I can tell you who sent him. When I asked the bank about that account, they called the contact "
                     "number on file.", "calm, serious"),
      L("kirishima", "That number belongs to a Stellaris phone. The office of the vice president.", "flat"),
      pos="kirishima:l,mio:r", bridge="the next morning, Kirishima's coffee shop"),
    S("only one person: close-up of {MIO} frozen in the booth, eyes wide, a coffee cup trembling in her hand, {CAFE}",
      L("mio", "...Mr. Saijo.", "whisper"),
      L("mio", "The man who looked me in the eye and said, you have my word.", "thinking, bitter")),
    S("only one person: {SAIJO} smiling on the phone in a glass office high above Tokyo at night, the city lights "
      "behind him, {SPACE}",
      L("saijo", "Ms. Aoyama! I heard you're in Tokyo. You should have told me!", "charming, warm"),
      L("saijo", "Next month the board names me CEO, here in Tokyo. I want you on stage beside me.", "smooth"),
      place="SAIJO_OFFICE", bridge="that night, a phone call from Saijo's office", react="mio:frown:r"),
    S("only one person: {MIO} on the phone at the hotel window, a calm polite smile on her lips and ice-cold eyes, "
      "{HOTEL}",
      L("mio", "Of course, Mr. Saijo. I wouldn't miss it for the world.", "sweet, polite"),
      L("mio", "For the first time in my life, I'm lying to him. The way he lied to me.", "thinking, cold"),
      bridge="Mio in her hotel room, on the other end of the call", react="saijo:smirk:l"),
    S("only two people: {KIRISHIMA} on the left at the hotel room table spreading out papers that are {W}, {MIO} on "
      "the right listening, {HOTEL}, {SPACE}",
      L("kirishima", "Then we have one month. We need three things.", "businesslike"),
      L("kirishima", "Where the money went. Who answered your brother's call. And your brother.", "firm"),
      pos="kirishima:l,mio:r"),
    S("only one person: {MIO} alone on the edge of the hotel bed at night holding an old opened letter that is {W}, "
      "{HOTEL}",
      L(N, "That night.", "quiet"),
      L("mio", "His letter. The one he packed in my suitcase five years ago.", "thinking, quiet"),
      L("haruto", "You were never a burden. Not for one day.", "offscreen, gentle, memory"),
      react="haruto:smile:l"),
    S("only one person: close-up of {MIO} hugging the letter to her chest, crying silently, the city lights behind, "
      "{HOTEL}",
      L("mio", "He wrote that to me. And then someone told him I was ashamed of him.", "thinking, breaking"),
      L("mio", "Whoever did this is going to hear the truth. In front of the whole world.", "thinking, cold, resolved")),

    # ---- Gondo ----
    S("only one person: {GONDO} standing behind the dusty counter of his closed shop, arms crossed, gruff, {RAMEN}",
      L("gondo", "So. The genius sister finally came home.", "gruff, cold"),
      react="mio:sad:r", bridge="the next day, Gondo's closed ramen shop"),
    S("only two people: {MIO} on the right bowing deeply, {GONDO} on the left looking away, {RAMEN}, {SPACE}",
      L("mio", "I'm sorry. I'm so sorry, Gondo-san.", "tearful"),
      L("gondo", "Don't say it to me. Say it to him.", "gruff, softening"),
      pos="gondo:l,mio:r"),
    S("only one person: close-up of the back wall of the closed ramen shop covered with dozens of old yellowed "
      "newspaper clippings pinned up in neat rows, every clipping {W}, a few faded photos of a smiling young woman, no "
      "faces of people in the room, {RAMEN}",
      L("gondo", "He pinned up every one. Every article about you. Said you'd come back and see them someday.",
        "offscreen, rough"),
      L("mio", "Five years of my life, on one wall... He kept all of it.", "thinking, breaking"),
      react="mio:cry:r"),
    S("only one person: {HARUTO} sitting on a low stool at a steel sink washing a tall stack of bowls, his cane leaning "
      "on the wall, smiling to himself, in soft sepia flashback light, inside a small busy ramen shop kitchen at night",
      L("haruto", "Gondo-san, did you see? My sister's in the paper again. She's going to change the world.", "proud, happy"),
      L("gondo", "You told me yesterday. And the day before. Wash the bowls.", "offscreen, gruff, fond"),
      place="MEMORY", bridge="Gondo remembering the back of his shop, two years ago"),
    S("only one person: close-up of {GONDO} rubbing his eyes with a rough hand, {RAMEN}",
      L("gondo", "He came by last week. Asked me where he could get a strawberry cake for under five hundred yen.", "rough"),
      L("gondo", "Said he had one more birthday to keep.", "quiet"),
      react="mio:shock:r", bridge="back in the closed shop, now"),
    S("only one person: close-up of {MIO} with tears in her eyes, a hand over her mouth, {RAMEN}",
      L("mio", "...March fourteenth. That's four days from now.", "whisper"),
      L("mio", "Every year on my birthday, he buys one small strawberry cake. Just one.", "thinking, trembling")),

    # ---- The money ----
    S("only two people: {KIRISHIMA} on the left laying a thick folder of papers that are {W} on the table, {MIO} on the "
      "right, {CAFE}, {SPACE}",
      L("kirishima", "I followed the money. Every month it left your brother's account for a company in Singapore.",
        "calm"),
      L("kirishima", "From there, it went into the betting accounts of one man. Horse racing.", "flat"),
      pos="kirishima:l,mio:r", bridge="two days later, back at the coffee shop"),
    S("only one person: close-up of {MIO} staring in disbelief, {CAFE}",
      L("mio", "Horse racing... He told me my brother was a gambler. Pachinko. Horse racing.", "stunned"),
      L("kirishima", "He wasn't lying about the gambler, Ms. Aoyama. He was describing himself.", "offscreen, dry"),
      react="kirishima:frown:l"),
    S("only one person: close-up of {KIRISHIMA} tapping the folder, serious, {CAFE}",
      L("kirishima", "Your money paid his debts. Twenty-four million yen.", "flat"),
      L("kirishima", "But money trails can be argued. We need someone from inside his office.", "serious"),
      react="mio:frown:r"),
    S("only two people: {SAIJO} on the left in a hotel lobby with a warm smile holding a bouquet of white flowers, "
      "{MIO} on the right, surprised, a grand hotel lobby with a chandelier and marble floor at night, {SPACE}",
      L("saijo", "Ms. Aoyama. I was in the area. Welcome home.", "charming"),
      L("saijo", "Funny thing. The bank says someone's been asking questions about your brother's account.", "light, probing"),
      pos="saijo:l,mio:r", place="LOBBY", bridge="that evening, the hotel lobby"),
    S("only one person: close-up of {MIO} keeping a perfect polite smile, her hand gripping her bag strap, a hotel "
      "lobby with a chandelier behind",
      L("mio", "Really? How strange. I gave up on him a year ago, Mr. Saijo. You were there.", "light, cool"),
      react="saijo:smirk:l"),
    S("only one person: close-up of {SAIJO} leaning in with a cold smile behind his glasses, a hotel lobby with a "
      "chandelier behind",
      L("saijo", "Good. If he ever turns up, asking you for money... call me first. I'll handle it.", "soft, cold"),
      L("mio", "I'll handle it. The same words he used five years ago.", "thinking, icy"),
      react="mio:frown:r"),

    # ---- Nishino ----
    S("only two people: {NISHINO} on the left at a desk looking up with a polite nervous smile, {MIO_EXEC} on the right "
      "standing at the desk, {OFFICE}, {SPACE}",
      L("nishino", "Ms. Aoyama! Welcome back. Mr. Saijo is out until noon.", "polite, nervous"),
      L("mio", "I'm not here for him, Nishino-san. I'm here for you.", "quiet, firm"),
      pos="nishino:l,mio:r", bridge="the next morning, the Stellaris Tokyo office"),
    S("only one person: close-up of {MIO_EXEC} leaning on the desk, calm and serious, {OFFICE}",
      L("mio", "Four years ago, a man called this office from a pay phone. He asked for me.", "low"),
      L("mio", "He was my brother.", "steady"),
      react="nishino:shock:l"),
    S("only two people: {NISHINO} on the left in the stairwell, pale, holding her own arms, {MIO_EXEC} on the right, "
      "{STAIRS}, {SPACE}",
      L("nishino", "Mr. Saijo said family members were never to be put through. Tell them she's busy.", "shaking"),
      L("nishino", "Tell them she asked not to be contacted.", "ashamed, quiet"),
      pos="nishino:l,mio:r", bridge="a minute later, the empty emergency stairwell"),
    S("only one person: close-up of {NISHINO} crying and holding out a small old folded memo that is {W}, {STAIRS}",
      L("nishino", "Before he hung up, he said, please tell her I'm proud of her.", "crying"),
      L("nishino", "I wrote it down. I never gave it to you. I'm so sorry.", "crying"),
      react="mio:cry:r"),
    S("only one person: close-up of {NISHINO} wiping her tears, then looking up with new resolve, {STAIRS}",
      L("nishino", "He made me sign as a witness on the bank papers. I kept copies of everything.", "shaky"),
      L("nishino", "I've been afraid for four years.", "quiet"),
      react="mio:frown:r"),
    S("only two people: {MIO_EXEC} on the right holding both of {NISHINO}'s hands, {NISHINO} on the left nodding with "
      "tears, {STAIRS}, {SPACE}",
      L("mio", "Then stop being afraid. Stand with me.", "firm, warm"),
      L("nishino", "...Yes.", "tearful, resolved"),
      pos="nishino:l,mio:r"),
    S("only one person: {SAIJO} pushing open the stairwell door, looking in with a pleasant smile, {STAIRS}",
      L("saijo", "Nishino-san? There you are. I need the board slides by noon.", "pleasant, cold")),
    S("only two people: {NISHINO} on the left quickly hiding the papers behind her back, {MIO_EXEC} on the right "
      "smiling calmly, {STAIRS}, {SPACE}",
      L("mio", "My fault, Mr. Saijo. I was asking her about the ceremony. I want everything to be perfect.", "smooth"),
      L("mio", "He bought it... But Nishino-san's hands are still shaking.", "thinking, tense"),
      pos="nishino:l,mio:r", react="saijo:smirk:l"),

    # ---- March 14 ----
    S("only one person: {MIO} sitting alone on a bench across the street from the tiny bakery at dawn, wrapped in her "
      "coat, watching the door, {BAKERY}",
      L(N, "March fourteenth. Mio's birthday.", "quiet"),
      L("mio", "If he still keeps my birthday... he'll come to this bakery.", "thinking, hopeful, quiet"),
      bridge="March fourteenth at dawn, the little bakery from Mio's childhood"),
    S("only one person: {MIO} on the same bench at sunset, tired, the street empty, long shadows, {BAKERY}",
      L(N, "Evening.", "quiet"),
      L("mio", "Morning. Noon. Evening... He never came.", "thinking, fading hope")),
    S("only two people: {BAKER} on the left stepping out of the bakery door holding a broom, {MIO} on the right "
      "standing up from the bench, {BAKERY}, {SPACE}",
      L("baker", "Miss, you've been there all day. Are you waiting for the young man with the cane?", "kind"),
      L("baker", "I put one strawberry cake aside for him every year. He picked it up at the back door at dawn.", "warm"),
      pos="baker:l,mio:r"),
    S("only one person: close-up of {BAKER} smiling and pointing up the hill with the broom, {BAKERY}",
      L("baker", "He always says it's for his little sister's birthday. Then he walks up the hill. To the old shrine.",
        "gentle"),
      react="mio:shock:r"),
    S("only one person: close-up of {MIO}'s hand holding {CHARM}, the hill and old stone steps blurred behind, "
      "evening light",
      L("mio", "The shrine by our old house... where he bought my airport charm!", "thinking, rising"),
      place="BAKERY"),
    S("only one person: {MIO} running up the worn stone steps of the shrine at dusk, her coat flying, {SHRINE}",
      L("mio", "I haven't run like this since I was a little girl on his back.", "thinking, breathless"),
      bridge="dusk, the stone steps up to the old shrine"),

    # ---- The shrine: one cake ----
    S("only one person: a wide shot of {HARUTO} sitting alone on the top stone step under the plum blossoms, {CAKE} "
      "beside him with one tiny candle, {DRAWING} rolled up next to it, {CAT} at his feet, {SHRINE}",
      L("mio", "...He's there.", "thinking, whisper"), react="mio:cry:r"),
    S("only one person: close-up of {HARUTO} looking down at the little candle with a soft sad smile, {SHRINE}",
      L("haruto", "Happy birthday, dear Mio... happy birthday to you.", "singing softly, alone")),
    S("only one person: close-up of {HARUTO} talking to {CAT}, {SHRINE}",
      L("haruto", "Twenty-eight, huh. She's probably eating fancy cake in New York right now.", "gentle"),
      L("haruto", "...Good. That's good. Don't look at me like that. You get the sponge.", "small laugh, sad")),
    S("only one person: {MIO} hiding behind a stone lantern, both hands over her mouth, crying, {SHRINE}",
      L("mio", "I had a whole speech ready. I'm sorry. I was wrong. I'm home.", "thinking, breaking"),
      L("mio", "I can't say a single word of it.", "thinking, crying")),
    S("only one person: {MIO} stepping out from behind the stone lantern, tears on her face, {SHRINE}",
      L("mio", "...Onii-chan.", "trembling, barely a whisper"),
      react="haruto:shock:l"),
    S("only one person: close-up of {HARUTO} turning around, frozen, eyes wide, {SHRINE}",
      L("haruto", "...Mio?", "stunned whisper"),
      react="mio:cry:r"),
    S("only one person: {HARUTO} struggling up on his cane and turning his face away, ashamed, {SHRINE}",
      L("haruto", "Don't... don't look at me. You shouldn't be here. You'll get your nice coat dirty.", "panicked, ashamed"),
      L("haruto", "I'm sorry. I couldn't keep the apartment. I couldn't keep anything.", "breaking")),
    S("only one person: close-up of {HARUTO} looking down at his cane, eyes wet, {SHRINE}",
      L("haruto", "I'm not the brother you can show people anymore.", "quiet, broken"),
      react="mio:cry:r"),
    S("only two people: {MIO} hugging {HARUTO} tightly from the side, her face pressed to his shoulder, a sister "
      "holding her big brother, {SHRINE}, {SPACE}",
      L("mio", "Stop it! Stop apologizing! You never once... I'm the one who...", "sobbing"),
      L("mio", "He told me you gambled it all away. And for one second, I believed him. I'm so sorry, onii-chan.",
        "sobbing")),
    S("only one person: close-up of {HARUTO} confused, tears on his cheeks, {SHRINE}",
      L("haruto", "Gambled...? Mio... gambled what? What money?", "confused, gentle"),
      react="mio:shock:r"),
    S("only one person: close-up of {MIO} staring at him, crying, realizing, {SHRINE}",
      L("mio", "He didn't even know. Five years of money... and he never saw a single yen.", "thinking, devastated")),
    S("only one person: close-up of {HARUTO} with a small sad smile, {SHRINE}",
      L("haruto", "That man said you were ashamed of me. And I thought... if that's what she wants, it's fine.", "soft"),
      L("haruto", "As long as you're happy. That's all I ever wanted.", "soft"),
      react="mio:cry:r"),
    S("only two people: {MIO} on the right holding both of {HARUTO}'s cracked hands, {HARUTO} on the left, both "
      "crying, {SHRINE}, {SPACE}",
      L("mio", "I was never ashamed of you. Not for one day.", "firm through tears"),
      L("mio", "You were the reason I got up every morning.", "crying"),
      pos="haruto:l,mio:r"),
    S("only one person: close-up of {HARUTO} laughing and crying at the same time, {SHRINE}",
      L("haruto", "...Hey. That's my line.", "laughing through tears"),
      react="mio:smile:r"),
    S("only two people: {HARUTO} on the left and {MIO} on the right sitting side by side on the stone step, {CAKE} "
      "between them, {CAT} curled up nearby, {SHRINE}, {SPACE}",
      L("mio", "You eat the strawberry.", "soft, smiling"),
      L("haruto", "...You said that when you were seven.", "small laugh"),
      L("mio", "And you never ate it. Not once.", "teasing, teary"),
      pos="haruto:l,mio:r"),
    S("only one person: close-up of {HARUTO} eating a strawberry, eyes closed, tears running down his face, {SHRINE}",
      L("mio", "For the first time in twenty-two years... my brother ate the strawberry.", "thinking, tender, breaking"),
      react="mio:cry:r"),
    S("only one person: close-up of {HARUTO} looking up at the plum blossoms with a gentle smile, {SHRINE}",
      L("haruto", "Mom and Dad brought us here every New Year. Do you remember?", "soft, nostalgic"),
      L("haruto", "You always fell asleep on the way home. I carried you down these steps every time.", "warm"),
      react="mio:sad:r"),
    S("only one person: close-up of {MIO}'s hands carefully unrolling {DRAWING} on her lap, plum petals falling, "
      "{SHRINE}",
      L("haruto", "It's the only thing I took. Everything else, I could lose. Not that.", "offscreen, quiet")),
    S("only two people: {MIO} on the right standing and holding out her hand to {HARUTO} on the left, the sky dark "
      "blue now, {SHRINE}, {SPACE}",
      L("mio", "Onii-chan. Let's go home.", "warm"),
      L("haruto", "Home? Mio, I don't have a—", "hesitant"),
      L("mio", "Wherever you are. That's home.", "firm, gentle"),
      pos="haruto:l,mio:r"),
    S("only two people: {MIO} carrying {HARUTO}'s bag and helping him down the stone steps, his arm over her shoulder, "
      "{CAT} following them, the night sky, {SHRINE}, {SPACE}",
      L("mio", "When I was little, he carried me down these steps every time.", "thinking, soft"),
      L("mio", "This time, it's my turn.", "thinking, soft, smiling through tears")),

    # ---- The hospital ----
    S("only two people: {HARUTO_BED} in the hospital bed on the left, {MIO} on the right peeling an apple on a chair, "
      "{HOSPITAL}, {SPACE}",
      L(N, "One week later.", "warm"),
      L("haruto", "Mio, this surgery... it's too expensive...", "worried"),
      pos="haruto:l,mio:r", bridge="one week later, a hospital in Tokyo"),
    S("only one person: close-up of {MIO} pointing the fruit knife's handle at him with a stern little smile, "
      "{HOSPITAL}",
      L("mio", "Your job is to rest. Mine is to worry about money. Don't steal my job.", "playful, stern"),
      L("haruto", "...You're so stubborn.", "offscreen, laughing"),
      react="haruto:smile:l"),
    S("only two people: {GONDO} on the left in the doorway holding up a takeout bag, grinning, {HARUTO_BED} on the "
      "right, {HOSPITAL}, {SPACE}",
      L("gondo", "Hospital food's terrible. I brought you real food.", "gruff, happy"),
      L("haruto", "Gondo-san!", "delighted"),
      pos="gondo:l,haruto:r"),
    S("only one person: close-up of {HARUTO_BED} turning serious, looking at his sister, {HOSPITAL}",
      L("haruto", "Mio... that man in the suit. The money. What are you going to do?", "worried"),
      react="mio:frown:r"),
    S("only one person: close-up of {MIO} standing at the window, calm and determined, {HOSPITAL}",
      L("mio", "You taught me to finish my homework before I play, onii-chan.", "calm"),
      L("mio", "Tomorrow, I hand it in.", "cold, resolved")),
    S("only one person: close-up of {HARUTO_BED} gripping the bed sheet, determined, {HOSPITAL}",
      L("haruto", "Then take me with you.", "firm"),
      L("haruto", "I ran away once because a man in a suit told me to. I'm not running again.", "steady"),
      react="mio:shock:r"),

    # ---- The CEO announcement: the truth ----
    S("only one person: a wide shot of {AMANE} at the podium on the big stage, the audience of executives below, "
      "{HALL}",
      L(N, "The day of the CEO announcement.", "steady"),
      L("amane", "Stellaris is number one in the world. Today I hand this company to the man who built New York.", "proud"),
      bridge="the next day, the Stellaris ballroom, the CEO announcement"),
    S("only one person: {SAIJO} at the podium smiling and spreading his hands, {HALL}",
      L("saijo", "Thank you. I've always believed a company is a family.", "smooth, charming"),
      L("saijo", "And I take care of family.", "warm, fake")),
    S("only one person: {MIO_EXEC} standing up from her seat in the front row, calm and cold, {HALL}",
      L("mio", "Do you, Mr. Saijo?", "calm, cutting"),
      react="saijo:sweat:l"),
    S("only one person: close-up of {SAIJO} at the podium forcing a smile, a drop of sweat, {HALL}",
      L("saijo", "Ah... Ms. Aoyama, everyone. Our brilliant director. Please, come up.", "nervous, smooth")),
    S("only one person: {MIO_EXEC} standing at the center of the stage, facing the audience, {HALL}",
      L("mio", "Five years ago, Mr. Saijo promised to send half my salary to my brother. Every month.", "clear, steady"),
      L("mio", "My brother never received one yen.", "cold"),
      react="saijo:shock:l"),
    S("only one person: close-up of {SAIJO} stepping in front of her with a pained smile, raising a hand to the room, "
      "{HALL}",
      L("saijo", "Ms. Aoyama, this isn't the place. Everyone, forgive her. Her brother is a gambler. It's painful for "
                 "her.", "smooth, quick"),
      react="mio:frown:r"),
    S("only one person: {HARUTO_SUIT} walking in through the big ballroom doors at the back, standing straight on his "
      "cane, every head turning, {HALL}",
      L("haruto", "I've never been inside a pachinko parlor in my life.", "calm, quiet"),
      L("haruto", "I couldn't afford the train fare.", "dry")),
    S("only one person: close-up of {SAIJO} going pale, mouth open, {HALL}",
      L("saijo", "...You.", "shocked whisper"),
      react="haruto:frown:r"),
    S("only two people: {KIRISHIMA} on the left holding up a thick folder, {NISHINO} on the right holding a stack of "
      "papers that are {W}, both walking up to the stage, {HALL}, {SPACE}",
      L("kirishima", "Kirishima Investigations. The account in Haruto Aoyama's name was opened from the vice president's "
                     "office.", "crisp"),
      L("kirishima", "Every yen went to Singapore, and then to Mr. Saijo's horse-racing accounts.", "crisp"),
      pos="kirishima:l,nishino:r"),
    S("only one person: close-up of {SAIJO} pointing and shouting, {HALL}",
      L("saijo", "Lies! Anyone can forge papers!", "shouting")),
    S("only one person: close-up of {NISHINO} stepping forward, shaking but standing tall, {HALL}",
      L("nishino", "You'd know, Mr. Saijo. You had me sign them as a witness. I kept copies of everything.", "shaking, brave"),
      L("nishino", "And when Haruto-san called, you told me to say his sister didn't want him.", "firm"),
      react="saijo:sweat:l"),
    S("only one person: close-up of {HARUTO_SUIT} giving Nishino a small kind nod, {HALL}",
      L("nishino", "I'm sorry, Haruto-san.", "offscreen, tearful"),
      L("haruto", "...It's okay. You told her in the end.", "gentle"),
      react="nishino:cry:l"),
    S("only two people: {AMANE} on the left standing up from his chair, stern, {SAIJO} on the right sweating at the "
      "podium, {HALL}, {SPACE}",
      L("amane", "Saijo. Is this true?", "low, dangerous"),
      L("saijo", "Sir, I can explain! I was going to pay it back! The races, I was so close, one more—", "panicking"),
      pos="amane:l,saijo:r"),
    S("only one person: close-up of {SAIJO} freezing as he realizes what he said, the camera crews at the back aiming "
      "at him, {HALL}",
      L("mio", "He just confessed. In front of four hundred people and every camera in the room.", "thinking, cold"),
      react="mio:frown:r"),
    S("only one person: close-up of {AMANE} with ice-cold eyes, {HALL}",
      L("amane", "You're fired. And every yen you took comes back to the Aoyamas, out of your own pocket.", "cold, final"),
      react="saijo:shock:r"),
    S("only one person: close-up of {SAIJO} sneering at Mio, bitter, {HALL}",
      L("saijo", "All this... for a dishwasher with a cane?!", "bitter, spitting")),
    S("only one person: close-up of {MIO_EXEC} facing him, perfectly calm, {HALL}",
      L("mio", "That dishwasher raised a director of the number one company in the world. With three jobs and a rice "
               "cooker.", "calm, cutting"),
      L("mio", "What have you ever done?", "cold"),
      react="saijo:sweat:l"),
    S("only one person: {SAIJO} walking out of the ballroom with his head down between two hotel security guards in "
      "black suits, the audience watching in silence, {HALL}",
      L("mio", "Not one person in the room stood up for him.", "thinking, cold"), react="mio:frown:r"),
    S("only two people: {AMANE} on the left bowing deeply to {HARUTO_SUIT} on the right, {HALL}, {SPACE}",
      L("amane", "Aoyama-san. On behalf of Stellaris, I'm deeply sorry. Every yen will be returned to you.", "grave"),
      L("haruto", "Give it to Mio. It was always hers.", "simple"),
      pos="amane:l,haruto:r", react="mio:smile:r"),
    S("only one person: close-up of {MIO_EXEC} smiling softly at her brother, eyes wet, {HALL}",
      L("mio", "No, onii-chan. It was always yours.", "soft")),
    S("only two people: {AMANE} on the left with a small smile, {MIO_EXEC} on the right bowing politely, {HALL}, {SPACE}",
      L("amane", "Ms. Aoyama. The CEO chair is empty now.", "warm"),
      L("mio", "Thank you, sir. But I'd like the Tokyo office. I have someone to make dinner for.", "warm, sure"),
      pos="amane:l,mio:r"),

    # ---- What happened next ----
    S("only one person: {HARUTO_HOME} walking in through the apartment door carrying grocery bags, no cane, smiling, "
      "{HOME}",
      L(N, "One year later.", "warm"),
      L("haruto", "I'm home! Look, Mio. No cane. Two whole bags of groceries.", "proud, cheerful"),
      bridge="one year later, Mio and Haruto's new apartment"),
    S("only two people: {GONDO} on the left behind the counter grinning, {HARUTO_APRON} on the right stirring a big "
      "pot of broth, {SHOP}, {SPACE}",
      L("gondo", "I reopened the shop. The kid makes the broth now. I just yell at the customers.", "gruff, proud"),
      L("haruto", "He also eats half the chashu.", "teasing"),
      pos="gondo:l,haruto:r", bridge="Gondo's ramen shop, open again"),
    S("only two people: {KIRISHIMA} on the left and {NISHINO} on the right sitting at the counter with bowls of ramen, "
      "both smiling, {SHOP}, {SPACE}",
      L("kirishima", "My fee? Free ramen for life. I've already done the math. I'm winning.", "dry, amused"),
      L("nishino", "Ms. Aoyama made me head of compliance. Now nobody turns a family call away. Ever.", "happy, proud"),
      pos="kirishima:l,nishino:r"),
    S("only one person: {MORI} on a simple stage holding out a rolled diploma tied with a red ribbon, {GRAD}",
      L(N, "March. A night school graduation.", "warm"),
      L("mori", "Haruto Aoyama. I've waited a long time to give you this.", "warm, moved"),
      bridge="March, a night school graduation hall"),
    S("only two people: {MORI} on the left handing the diploma to {HARUTO_SUIT} on the right, who bows deeply, {GRAD}, "
      "{SPACE}",
      L("haruto", "Sorry to keep you waiting, sensei.", "moved, smiling"),
      pos="mori:l,haruto:r"),
    S("only one person: {MIO_HOME} standing up in the audience waving both arms and shouting, crying and laughing, "
      "{GRAD}",
      L("mio", "Go, onii-chan! That's my brother! That's my brother!", "shouting, joyful, crying"),
      react="haruto:smile:l"),
    S("only one person: close-up of {HARUTO_SUIT} on the stage holding his diploma, embarrassed, laughing, tears "
      "running, {GRAD}",
      L("mio", "On my sports day, he was the loudest one there. This time, it's me.", "thinking, joyful, teary"),
      react="mio:smile:r"),
    S("only two people: {HARUTO_HOME} on the left and {MIO_HOME} on the right at the low table at night, {CAKE} with "
      "two forks between them, the superhero drawing on the wall, {HOME}, {SPACE}",
      L("haruto", "Happy birthday, Mio.", "warm"),
      L("mio", "Welcome home, onii-chan.", "soft"),
      L("haruto", "...I'm home.", "moved, smiling"),
      pos="haruto:l,mio:r", bridge="March fourteenth, one year after the shrine"),
    S("only one person: close-up of the old crayon superhero drawing taped on the sunny wall, a small red shrine charm "
      "hanging beside it, {HOME}",
      L("mio", "He gave up everything for me. It took twenty-two years...", "thinking, soft"),
      L("mio", "But this time, I get to give it back.", "thinking, warm, final"), react="mio:smile:r"),

    # ---- Ending: the episode 3 door ----
    S("only one person: {GIRL} standing at the apartment's open front door in the evening, holding a small envelope "
      "that is {W}, nervous and determined, at the front door of a small apartment in the evening, {SPACE}",
      L("girl", "Excuse me... is this where Haruto Aoyama lives?", "shy, brave"),
      L("girl", "Five years ago, a man on a bicycle saved me from a truck. I've been looking for him ever since.",
        "earnest"),
      place="HOME", react="haruto:shock:r"),
    S("only one person: close-up of {MIO_HOME} in the hallway, surprised, a hand on the door, {HOME}",
      L("mio", "The girl he saved... has been looking for him too?", "thinking, surprised")),

    # ---- Host outro ----
    S("only one person: {HOST} waving with teary eyes, sitting in a cozy pink streaming room with a soft pink "
      "background, {SPACE}",
      L("host", "Waaah, I broke at the strawberry! Haruto finally ate it!", "crying, happy"),
      L("host", "Did you survive this one? Comment SURVIVED, or the exact moment you cried!", "excited"),
      pos="host:br", place="HOST", bridge="Hana, after the story"),
    S("only one person: {HOST} winking and pointing at the viewer, {SPACE}",
      L("host", "And who's that girl at the door? Comment ONII-CHAN for episode three!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "haruto": f"Haruto ({HARUTO_FACE}, wearing a faded gray hoodie)",
    "mio": f"Mio ({MIO_FACE}, wearing a white blouse)",
    "saijo": ("Kaname Saijo (a handsome 36-year-old Japanese businessman with slicked-back black hair, thin "
              "silver-rimmed glasses and cold narrow eyes, wearing a navy suit)"),
    "nishino": ("Ms. Nishino (a slim 42-year-old Japanese woman with neat shoulder-length dark brown hair and a "
                "nervous gentle face, wearing a gray office jacket)"),
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Boss Swore My Brother Gambled Away All the Money I Sent Him! But on My Birthday I Found Him "
              "Alone With One Cake…[Manga Dub Part 2]"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "mio", "haruto", "saijo", "kirishima", "nishino", "gondo", "tanaka", "amane",
                             "mori", "baker", "guest", "girl"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character (episode 1's portraits are copied into refs/).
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
