"""Builds script.json for AMAYADORI ("shelter from the rain"), a ~20-minute "manga dub" family drama (16:9), episode 1.

Run: python3 projects/manga/amayadori/build.py
Original story and characters (trend: "years later, she came back"). Ten years ago Mayu left Ren Aoki, pregnant, for
his boss Kurosaki. Ren quit, opened a tiny bento shop, and every morning still sets aside the first rice ball "for
Hina", the name she said she'd give a girl. One rainy midnight a soaked 10-year-old girl with a broken pink umbrella
knocks: "Mom said you're my dad." A DNA test says he isn't. He makes her lunch anyway. Her school diary, her teacher
Ms. Shirakawa, old Grandma Tome and a sealed envelope Ren promised to keep unopened show what Mayu and Kurosaki want:
the trust her late grandfather left her, which goes to whoever she lives with on her 11th birthday.
Theme: what makes a father. The child is protected like a daughter; the only romance is between Ren (36) and
Ms. Shirakawa (33), slow, no kisses. Fixed sides: Ms. Shirakawa always on the left, Mayu always on the right.
Every change of place is bridged (tools/transitions.py); writing is drawn only as dashes (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

REN_FACE = ("a 36-year-old Japanese man with short slightly messy black hair, light stubble and warm tired dark eyes, "
            "a white towel tied around his head as a headband")
HINA_FACE = ("a small 10-year-old Japanese girl with shoulder-length black hair held by a yellow hair clip and big "
             "wary brown eyes")
SHIRA_FACE = ("a beautiful 33-year-old Japanese woman with glossy honey-brown hair in a loose elegant side braid over "
              "her shoulder with a few soft strands framing her face, bright green-hazel eyes, long lashes and small "
              "pearl earrings")
MAYU_FACE = ("a glamorous 35-year-old Japanese woman with glossy wavy chestnut shoulder-length hair, sharp cat-like eyes "
             "and red lipstick")
C = {
    "REN": f"Ren ({REN_FACE}, wearing an indigo cook's apron over a white T-shirt)",
    "REN_SUIT": ("Ren (a 36-year-old Japanese man with short neatly combed black hair, light stubble and warm tired dark "
                 "eyes, wearing a plain dark gray suit, a white shirt and no tie)"),
    "REN_YOUNG": ("26-year-old Ren (a young Japanese man with short neat black hair and warm dark eyes, clean-shaven, "
                  "wearing a white office shirt with a loosened tie)"),
    "HINA": (f"Hina ({HINA_FACE}, wearing a navy school cardigan over a white blouse and a gray pleated skirt)"),
    "HINA_WET": (f"Hina ({HINA_FACE}, soaking wet, her hair dripping, wearing a navy school cardigan over a white blouse "
                 "and a gray pleated skirt, holding a broken pink umbrella)"),
    "HINA_HOME": (f"Hina ({HINA_FACE}, wearing an oversized gray sweatshirt with the sleeves rolled up many times)"),
    "SHIRA": f"Ms. Shirakawa ({SHIRA_FACE}, wearing a soft blush-pink knit top and a long white skirt)",
    "MAYU": f"Mayu ({MAYU_FACE}, wearing a cream designer coat and pearl earrings)",
    "MAYU_YOUNG": ("25-year-old Mayu (a pretty young Japanese woman with long straight chestnut hair and sharp eyes, "
                   "wearing a loose beige knit dress over a softly rounded pregnant belly)"),
    "KURO": ("Mr. Kurosaki (a tall 52-year-old Japanese man with slicked-back black hair streaked with silver, thin "
             "rimless glasses and a cold thin smile, wearing a black three-piece suit and a gold watch)"),
    "TOME": ("Grandma Tome (a tiny 78-year-old Japanese woman with white hair in a small bun and a kind wrinkled smile, "
             "wearing a purple knitted shawl over a dark top, holding a wooden cane)"),
    "HAYAMI": ("old Mr. Hayami (a thin dignified 75-year-old Japanese man with white hair and a white mustache, wearing a "
               "gray felt hat and a long gray coat)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "DOOR": ("at the sliding glass door of a tiny old bento shop at midnight in heavy rain, a paper lantern glowing over "
             "the door, a dark wet street"),
    "SHOP": ("inside a tiny old bento shop at night, a small wooden counter, rice cookers with steam, paper lanterns, a "
             "sliding glass door with rain on it and the empty dark street behind it"),
    "SHOP_DAY": ("inside a tiny old bento shop on a bright morning, a wooden counter with rows of bento boxes, sunlight "
                 "through the sliding glass door"),
    "UPSTAIRS": "in a small tatami room above a shop, a low table, a folded futon, one window",
    "OLD_APT": "in a small modern apartment in the evening, a dining table, a window with the city behind",
    "SCHOOL": "in an empty elementary school classroom after school, small desks, a blackboard, warm afternoon light",
    "GATE": "at an elementary school gate in the afternoon, cherry trees in bloom, a quiet street",
    "MANSION": ("in a cold luxurious living room of a modern mansion at night, white marble floor, a big dark glass "
                "window, a long gray sofa"),
    "CLINIC": "in a small bright clinic waiting room, plastic chairs, a reception window, a potted plant",
    "PARK": "in a small neighborhood park at dusk, swings, a wooden bench under a street lamp",
    "STREET": "on a quiet old shopping street at night, small closed shops, wet pavement under street lamps",
    "BENCH": ("on a wooden bench across a quiet old shopping street from a tiny bento shop, on a sunny morning, the shop "
              "with its paper lantern in the background"),
    "COURT": ("in a family court hearing room, wooden tables facing a judge's bench, plain wood-paneled walls, tall "
              "windows"),
    "CORRIDOR": "in a quiet family court corridor, wooden benches along a plain wall, tall windows with soft light",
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

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "iP95p4xoKVk53GoZ742B",   # Chris: Ren telling the story
    "ren": "iP95p4xoKVk53GoZ742B",        # Chris: warm, tired, gentle
    "hina": "FGY2WhTYpPnrIDTdsKH5",       # Laura: the girl
    "shira": "EXAVITQu4vr4xnSDxMaL",      # Sarah: calm, strict, kind
    "mayu": "XrExE9yKIg1WjnnlVkGX",       # Matilda: the ex-wife
    "kuro": "N2lVS1w4EtoT3dr4eOWO",       # Callum: cold smooth (the betrayer)
    "tome": "vFLqXa8bgbofGarf6fZh",       # Grandma: Grandma Tome
    "hayami": "JBFqnCBsd6RMkjVDRZzb",     # George: old Mr. Hayami
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: lawyer / judge / social worker
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["ren", "kuro", "hayami", "guest"]
FEMALE = ["hina", "shira", "mayu", "tome", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "ren": "am_michael", "hina": "af_sky", "shira": "af_bella", "mayu": "bf_isabella",
          "kuro": "am_eric", "tome": "af_nicole", "hayami": "bm_george", "guest": "am_puck", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on the forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "frown": "frowning sternly",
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
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W) + room + ", " + STYLE,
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


SM = "shira:l,mayu:r"
scenes = [
    # ---- Cold open: the knock ----
    S("wide shot of the sliding glass door of a tiny bento shop at midnight in heavy rain, {HINA_WET} standing alone "
      "outside under the paper lantern, {DOOR}, {SPACE}",
      L(N, "Midnight. Heavy rain. I was closing the shop when someone knocked on the glass.", "quiet")),
    S("only two people: {REN} sliding the door open, {HINA_WET} looking up at him, shivering, {DOOR}, {SPACE}",
      L("hina", "Are you Ren Aoki?", "small, shivering"),
      L("ren", "...I am. Are you lost? Where are your parents?", "worried")),
    S("only one person: close-up of {HINA_WET} gripping her broken pink umbrella, rain running down her face, {DOOR}",
      L("hina", "Mom said you're my dad. Can I stay one night? Just one. I'll wash the dishes.", "trembling, brave")),
    S("only one person: close-up of {REN} frozen in the doorway, eyes wide, {DOOR}",
      L(N, "My name is Ren Aoki. Ten years ago, my wife left me. She was pregnant.", "quiet"),
      L(N, "She said if it was a girl, she'd call her Hina.", "quiet, heavy")),

    # ---- Ten years earlier ----
    S("only one person: {MAYU_YOUNG} standing by a dining table facing the viewer, her arms hanging relaxed at her "
      "sides, a small ring lying on the table, a suitcase standing on its own beside her, cold face, {OLD_APT}",
      L(N, "Ten years earlier.", "neutral"),
      L("mayu", "Mr. Kurosaki can give the baby a real life. A house. Good schools.", "cold"),
      bridge="time card: ten years earlier"),
    S("only two people: {REN_YOUNG} on the left reaching out, {MAYU_YOUNG} on the right standing "
      "facing him in three-quarter view, her nearer hand holding the handle of her suitcase beside her, her other arm "
      "relaxed at her side, cold face, {OLD_APT}, {SPACE}",
      L("ren", "Mr. Kurosaki? My boss? Mayu, I'll work harder. I'll get the promotion.", "desperate"),
      L("mayu", "You make the bento for the office party, Ren. That's all you'll ever be.", "cruel, tired"),
      pos="mayu:r"),
    S("only one person: close-up of {REN_YOUNG} alone at the window, looking down at a black car leaving in the rain, "
      "{OLD_APT}",
      L("ren", "At least tell me her name. If it's a girl.", "broken"),
      L("mayu", "...Hina. Goodbye, Ren.", "flat")),
    S("close-up of a white rice ball on a wooden counter at dawn, wrapped in a small completely blank plain white paper band, a short pencil lying beside it, a hand setting "
      "it apart from the others, no faces, {SHOP_DAY}",
      L(N, "She changed her number. I quit the company and opened a tiny bento shop in an old shopping street.",
        "quiet"),
      L(N, "And every morning, the first rice ball I made, I set aside. For Hina. A girl I'd never met.", "soft"),
      bridge="time-lapse: the shop he opened afterward"),

    # ---- That night: the rice ball ----
    S("only two people in the closed empty shop: wide shot of the tiny bento shop at midnight, {HINA_WET} wrapped in a big towel sitting at the counter, {REN} "
      "behind the counter putting a plate in front of her, {SHOP}, {SPACE}",
      L(N, "Back to that night. I didn't know what to say. So I did the only thing I know how to do.", "warm"),
      L("ren", "Eat first. Then you can tell me anything you want.", "gentle"),
      bridge="back to the present: he brings her inside"),
    S("only one person: close-up of {HINA_WET} biting into a rice ball, her eyes suddenly filling with tears, {SHOP}",
      L("hina", "...This tastes like Grandpa's Fridays.", "small, crying")),
    S("only one person: close-up of {REN} behind the counter, puzzled, {SHOP}",
      L("ren", "Grandpa's Fridays?", "confused, soft"),
      L("hina", "He brought me one every Friday. From a shop he wouldn't tell me the name of. Until he died.",
        "quiet")),
    S("close-up of an old completely blank plain cream envelope closed with a smooth plain round red wax seal tucked in a "
      "drawer under a rice cooker, nothing written anywhere, no faces, "
      "{SHOP}",
      L(N, "I knew one old man who bought two rice balls every Friday for three years. He never said who the second "
           "one was for.", "slow"),
      L(N, "Before he died, he gave me an envelope. 'If anyone ever fights over my granddaughter, give this to the "
           "judge.' I'd promised never to open it.", "quiet")),

    # ---- The next morning: the call ----
    S("only two people: {HINA_HOME} washing dishes standing on a wooden crate at the sink, {REN} beside her packing "
      "bento boxes, morning light, {SHOP_DAY}, {SPACE}",
      L(N, "The next morning, she was up before me. Washing dishes. Standing on a crate.", "warm"),
      L("hina", "I washed everything. So I can stay another night, right?", "anxious"),
      L("ren", "You can stay because you're welcome. Not because of the dishes.", "gentle"),
      bridge="the next morning in the shop"),
    S("only one person: close-up of {REN} holding a phone to his ear behind the counter, his face going hard, "
      "{SHOP_DAY}",
      L("guest", "Mr. Aoki, I represent Mr. and Mrs. Kurosaki. Send the girl home by tonight, or we report a kidnapping.",
        "cold, formal"),
      L("ren", "She was soaked and scared at midnight. She'll have breakfast first. Then your clients can come and "
               "talk to me.", "calm, firm")),
    S("only two people: close-up of {HINA_HOME} at the sink, looking over her shoulder, gripping a plate, and {REN} seen "
      "from behind in the foreground on the right, {SHOP_DAY}",
      L("hina", "...You're not sending me back?", "whisper")),
    S("only two people: {REN} kneeling down to her eye level, {HINA_HOME} looking at him, {SHOP_DAY}, {SPACE}",
      L("ren", "Not until I know why you ran away in the rain at midnight.", "gentle, serious"),
      L("hina", "...I can't tell you yet.", "small")),

    # ---- A day at the shop ----
    S("wide shot of the bento shop at noon, a line of office workers at the counter, {HINA_HOME} wrapping bento boxes "
      "in cloth with great concentration, {REN} at the rice cooker, {SHOP_DAY}, {SPACE}",
      L(N, "At lunchtime, she wouldn't sit still. She wrapped every bento in the shop.", "warm"),
      L("hina", "One cloth, two corners, tie. Is that right? Is that how you do it?", "serious"),
      L("ren", "Better than me. Don't tell the customers.", "amused")),
    S("only two people: {TOME} at the counter with her cane, smiling down at {HINA_HOME}, {SHOP_DAY}, {SPACE}",
      L("tome", "Ten years I've bought one bento a day here. First time the wrapping's been pretty.", "teasing"),
      L("hina", "...Thank you, ma'am.", "shy, happy")),
    S("only one person: close-up of {HINA_HOME} at the low table upstairs at night, writing in a small school diary "
      "with a pencil, {W}, {UPSTAIRS}",
      L(N, "That night she wrote in a little school notebook for a long time. She hid it when I came up.", "quiet"),
      bridge="that night upstairs"),

    # ---- Ms. Shirakawa ----
    S("wide shot of the bento shop in the afternoon, {SHIRA} on the left stepping in through the sliding door, {REN} "
      "behind the counter on the right, {SHOP_DAY}, {SPACE}",
      L(N, "Three days later, someone came looking for her.", "neutral"),
      L("shira", "Mr. Ren Aoki? I'm Saki Shirakawa, Hina Kurosaki's homeroom teacher. She's missed three days of school.",
        "formal, cold"), pos="shira:l", bridge="three days later, the teacher arrives at the shop"),
    S("only two people: {SHIRA} on the left with her arms crossed, {REN} across the counter, {SHOP_DAY}, {SPACE}",
      L("shira", "Her mother says you took her. Are you really her father, Mr. Aoki?", "sharp"),
      L("ren", "I don't know. But I'm the one she came to.", "quiet, honest"), pos="shira:l"),
    S("only one person: close-up of {SHIRA} pausing, her strict face softening slightly, {SHOP_DAY}",
      L("shira", "...That is the most honest answer I've heard from any parent this year.", "surprised, quiet")),
    S("only two people: {HINA_HOME} peeking out from behind {REN}'s apron, {SHIRA} on the left crouching down to her "
      "level, {SHOP_DAY}, {SPACE}",
      L("shira", "Hina Kurosaki. Your diary is overdue. Three days.", "strict, kind"),
      L("hina", "...I brought it. It's upstairs. You can read it, Sensei. Only you.", "shy"), pos="shira:l"),

    # ---- Meanwhile: the mansion ----
    S("wide shot of a cold luxurious mansion living room at night, {MAYU} on the right on a gray sofa scrolling her "
      "phone, {KURO} standing by the dark window with a glass of whisky, {MANSION}, {SPACE}",
      L(N, "Meanwhile, in a house I'd never been invited to.", "dry"),
      L("kuro", "Three days, Mayu. Your daughter is sleeping above a rice shop.", "cold"),
      pos="mayu:r", bridge="Meanwhile box: the Kurosaki mansion"),
    S("only two people: {MAYU} on the right looking up calmly, {KURO} turning from the window, {MANSION}, {SPACE}",
      L("mayu", "Relax. Ren can't even afford a lawyer. We'll have her back before the thirtieth.", "calm, bored"),
      L("kuro", "We'd better. The bank calls me every morning now.", "tense"), pos="mayu:r"),
    S("only one person: close-up of {KURO} looking at his reflection in the dark window, {MANSION}",
      L("kuro", "Eleven years old on the thirtieth. And then she finally earns her keep.", "cold, quiet")),

    # ---- The diary ----
    S("wide shot of an empty classroom after school, {SHIRA} on the left at her desk reading a small notebook, {REN} "
      "standing awkwardly by the small desks, {SCHOOL}, {SPACE}",
      L(N, "The next day, Ms. Shirakawa asked me to come to the school. Alone.", "tense"),
      L("shira", "Mr. Aoki. I need you to read one page. Only one. I won't show you the rest.", "serious"),
      pos="shira:l", bridge="the next day at school"),
    S("close-up of a child's school diary open on a desk, {W}, a small drawing of a rice ball in the corner, a "
      "woman's finger pointing at one line, no faces, {SCHOOL}",
      L("hina", "(from the diary) Mom says when I turn eleven, Grandpa's money comes to whoever I live with.",
        "small, reading"),
      L("hina", "(from the diary) Then they'll send me to a school in Switzerland. Far away. So I won't be in the way.",
        "small, reading")),
    S("only one person: close-up of {REN} reading, his hand slowly closing into a fist, {SCHOOL}",
      L("ren", "Her grandfather left her money. That's why they want her back.", "quiet, angry")),
    S("only two people: {SHIRA} on the left closing the diary, {REN} looking at her, {SCHOOL}, {SPACE}",
      L("shira", "I've been her teacher for two years. Her mother has never once come to a parent meeting.", "quiet"),
      L("shira", "I'm not supposed to take sides, Mr. Aoki. I'm telling you anyway.", "firm"), pos="shira:l"),

    # ---- The cat bento ----
    S("wide shot of the classroom at lunch time, children at their small desks, {HINA} opening a bento box with a cat "
      "drawn in seaweed on the rice, two girls leaning over to look, {SCHOOL}, {SPACE}",
      L(N, "The next day, Hina went back to school. With a bento.", "warm"),
      L("hina", "My... my dad made it. It's a cat.", "shy, proud"), bridge="the next day, lunchtime at school"),
    S("only one person: close-up of {SHIRA} at the teacher's desk, glancing at Hina's bento, a tiny smile she hides "
      "behind a book, {SCHOOL}",
      L("shira", "(to herself) Two years, and she's never once shown anyone her lunch.", "soft")),

    # ---- The DNA test ----
    S("wide shot of a small clinic waiting room, {REN} sitting alone on a plastic chair holding a white envelope, "
      "{CLINIC}, {SPACE}",
      L(N, "Kurosaki's lawyer demanded a DNA test. I agreed. I wanted to know too.", "tense"),
      bridge="a week later at the clinic for the test result"),
    S("close-up of a medical test result letter in two hands, {W}, one line circled in red, no faces, {CLINIC}",
      L("guest", "Mr. Aoki, the probability that you are the biological father is zero percent.", "neutral"),
      L(N, "Hina was born seven months after Mayu left. She wasn't mine. She was Kurosaki's.", "quiet, heavy")),
    S("only one person: close-up of {REN} staring at the letter, his eyes empty, {CLINIC}",
      L("ren", "...Zero percent.", "whisper")),

    # ---- Lunch anyway ----
    S("wide shot of the bento shop at noon, {REN} behind the counter carefully packing a small bento box with a cat "
      "drawn in seaweed on the rice, {SHOP_DAY}, {SPACE}",
      L(N, "I walked home. Then I went into the kitchen and made her lunch for tomorrow. Like every day that week.",
        "quiet"),
      bridge="he walks home to the shop"),
    S("only one person: close-up of {TOME} at the counter leaning on her cane, watching him with a knowing smile, "
      "{SHOP_DAY}",
      L("tome", "Ren-chan. You got the paper that says she isn't yours. And you're drawing a cat on her rice.", "gentle"),
      L("ren", "The paper didn't say she doesn't like cats.", "quiet, stubborn")),
    S("only two people: {TOME} patting {REN}'s hand on the counter, {SHOP_DAY}, {SPACE}",
      L("tome", "Ten years I've bought one bento a day from you. I know a father when I see one.", "warm")),

    # ---- Hina knows ----
    S("only two people: in the small tatami room upstairs at night, {HINA_HOME} sitting on a futon hugging her knees, "
      "{REN} sitting on the floor near the door, {UPSTAIRS}, {SPACE}",
      L(N, "That night, she was waiting for me upstairs.", "quiet"),
      L("hina", "You got the test back. I heard Grandma Tome. You're not my dad.", "small, scared"),
      bridge="that night upstairs"),
    S("only one person: close-up of {HINA_HOME} crying, holding her knees tighter, {UPSTAIRS}",
      L("hina", "I knew. I heard them say it. Mom said you'd believe her anyway because you're the kind of man who "
                "believes people.", "crying"),
      L("hina", "I'm sorry I lied. Now you'll send me back.", "sobbing")),
    S("only two people: {REN} sitting beside {HINA_HOME} on the futon, holding out a small bento box wrapped in a "
      "cloth, {UPSTAIRS}, {SPACE}",
      L("ren", "Tomorrow's lunch. There's a cat on the rice.", "gentle"),
      L("hina", "...Why? You're not my dad.", "confused, crying")),
    S("only one person: close-up of {REN} smiling softly, {UPSTAIRS}",
      L("ren", "For ten years, I made a rice ball every morning for a girl named Hina. You're the only Hina who ever "
               "knocked.", "soft, steady")),

    # ---- Kurosaki comes ----
    S("wide shot of the old shopping street outside the bento shop at night, a black luxury car parked in front, "
      "{KURO} stepping out, {REN} at the shop door, {STREET}, {SPACE}",
      L(N, "Two days later, a black car stopped in front of my shop.", "tense"),
      L("kuro", "Aoki. Still making rice balls. Some things never change.", "smug"),
      bridge="two days later, a black car stops outside the shop"),
    S("close-up of a legal document and a thick brown envelope of cash on a wooden counter, {W}, a hand with a gold "
      "watch pushing them forward, no faces, {SHOP}",
      L(N, "He walked into my shop like he owned it.", "dry"),
      L("kuro", "On paper, you're still her legal father. She was born before your divorce was final. Sign this "
                "denial of paternity.", "smooth"),
      L("kuro", "And this is five million yen. For your trouble. More than this shop makes in two years.", "smooth"),
      bridge="Kurosaki follows him inside the shop"),
    S("only two people: {REN} behind the counter sliding the papers back, {KURO} across from him with a cold smile, "
      "{SHOP}, {SPACE}",
      L("ren", "You want me to sign that I'm not her father. Before the thirtieth.", "calm"),
      L("ren", "Funny. For ten years I hated paper. For once I agree with it.", "dry, firm")),
    S("only one person: close-up of {KURO}, his smile gone, {SHOP}",
      L("kuro", "Then I'll see you in family court. Bring your rice balls. You'll need something to eat when you lose.",
        "cold")),
    S("only one person: close-up of {HINA_HOME} on the dark staircase at the back of the shop, listening, her hands "
      "over her mouth, {SHOP}",
      L("hina", "(whisper) He didn't sign.", "whisper, amazed")),

    # ---- The social worker ----
    S("wide shot of the bento shop in the morning, a woman in a gray suit with a clipboard standing at the counter, "
      "{REN} facing her, {HINA_HOME} hiding behind the rice cooker, {SHOP_DAY}, {SPACE}",
      L(N, "The next morning, child services came. Someone had made an anonymous report.", "tense"),
      L("guest", "A ten-year-old girl living above a shop with a man who isn't related to her. You understand why "
                 "I'm here.", "formal"), bridge="the next morning, a visitor at the shop"),
    S("close-up of an official family register document on the counter, {W}, a finger pointing at one line, no "
      "faces, {SHOP_DAY}",
      L("ren", "On the family register, I'm her father. She was born before the divorce was final.", "calm"),
      L("ren", "Kurosaki made the report. And Kurosaki's paper says I'm her father. He can't have both.", "dry")),
    S("only one person, a single woman drawn once: medium shot of a social worker, a Japanese woman in her forties with "
      "short dark hair in a gray suit, closing her clipboard, almost smiling, standing alone, a plain empty wall "
      "behind her with no signs or posters, {SHOP_DAY}",
      L("guest", "...Legally, she's home. I'll write that she's fed, clean, and very good at wrapping bento.", "dry, kind"),
      L("guest", "But a court will decide. Get ready.", "serious")),

    # ---- Mayu at the gate ----
    S("wide shot of an elementary school gate in the afternoon, {MAYU} on the right in her cream coat waiting, "
      "{HINA} walking out with her red backpack, stopping, {GATE}, {SPACE}",
      L(N, "Meanwhile, Mayu went to the one place she'd never bothered to go. Hina's school.", "dry"),
      L("mayu", "Hina, sweetheart. Mommy missed you. Get in the car. We'll go shopping.", "sweet, fake"),
      pos="mayu:r", bridge="Meanwhile box: the school gate"),
    S("only two people: {SHIRA} on the left stepping between them at the gate, {MAYU} on the right, {GATE}, {SPACE}",
      L("shira", "Mrs. Kurosaki. Pickups are arranged through the office. Hina's guardian has asked that she go home "
                 "with him.", "polite, steel"),
      L("mayu", "Her guardian? The rice man? Who do you think you are?", "sharp"), pos=SM),
    S("only one person: close-up of {SHIRA} perfectly calm, her hands folded neatly in front of her, {GATE}",
      L("shira", "Her homeroom teacher. For two years. I recognize every parent who comes to this gate, Mrs. Kurosaki.",
        "calm"),
      L("shira", "This is the first time I've seen you.", "quiet, cutting")),
    S("only one person: close-up of {MAYU} on the right, her face going red with anger, {GATE}",
      L("mayu", "You'll regret this. Both of you.", "angry")),

    # ---- The park ----
    S("only two people: {REN} on the left and {SHIRA} beside him on a park bench at dusk, a small gap between them, "
      "watching {HINA} on a swing in the distance, {PARK}, {SPACE}",
      L(N, "That evening, Ms. Shirakawa walked Hina to the park where I was waiting.", "warm"),
      L("ren", "You didn't have to do that. You could lose your job.", "worried"),
      L("shira", "I've lost jobs before. I've never lost a student.", "quiet"), pos="shira:l",
      bridge="that evening, the teacher walks Hina to the park"),
    S("only one person: close-up of {SHIRA} looking at the swings, a little sad, {PARK}",
      L("shira", "My father left when I was eight. Nobody came to my parent meetings either.", "soft"),
      L("shira", "I became a teacher so I could be the one who notices.", "soft")),
    S("only two people: {REN} and {SHIRA} on the bench, both looking at each other for a moment, then away, {PARK}, "
      "{SPACE}",
      L("ren", "Then she's lucky. Hina has a teacher who notices.", "warm"),
      L("shira", "...And a rice man who doesn't sign things.", "small smile"), pos="shira:l"),

    # ---- The court summons ----
    S("close-up of an official court summons letter on the shop counter next to a rice cooker, {W}, a plain solid "
      "red circle in the corner, no faces, {SHOP}",
      L(N, "The court letter came the next morning. Hearing on the twenty-ninth. One day before her birthday.", "tense"),
      bridge="the next morning, the court letter arrives at the shop"),
    S("only two people: {REN} sitting at the counter rubbing his face, {TOME} beside him with her cane, {SHOP}, "
      "{SPACE}",
      L("ren", "Kurosaki has three lawyers. I have a rice cooker.", "tired"),
      L("tome", "And an envelope you promised an old man you'd never open. Isn't it time?", "gentle")),
    S("only one person: close-up of {REN} looking at the drawer under the rice cooker, hesitating, {SHOP}",
      L("ren", "He said give it to the judge. Not open it. I'll keep my promise.", "firm, quiet")),

    # ---- Flashback: Mr. Hayami ----
    S("only two people: a memory in soft warm light, {HAYAMI} at the counter of the tiny bento shop holding two rice "
      "balls, {REN} behind the counter, {SHOP_DAY}, {SPACE}",
      L(N, "I remembered the old man. Mr. Hayami. Mayu's father. He'd disowned her the day she left me.", "soft"),
      L("hayami", "Two, please. The second one is for someone who doesn't know she has a dad yet.", "gentle, old"),
      place="MEMORY", bridge="flashback: Mr. Hayami at the counter, years before"),
    S("only one person: a memory in soft warm light, close-up of {HAYAMI} sliding a blank plain cream envelope with a smooth plain red wax seal "
      "across the counter, {SHOP_DAY}",
      L("hayami", "Ren-kun. If anyone ever fights over my granddaughter, give this to the judge. Don't open it. "
                  "Promise me.", "serious"),
      L("ren", "...I promise, Mr. Hayami.", "quiet"), place="MEMORY"),
    S("only one person in the whole picture, nobody else in the closed shop: close-up of {REN} back in the dark shop at night, holding the sealed envelope, eyes wet, "
      "{SHOP}",
      L(N, "Every Friday for three years, he'd carried my rice balls to Hina. She'd been eating my cooking since she "
           "was six.", "quiet, moved"),
      L(N, "Neither of us knew.", "soft"), bridge="back to the present, the shop at night"),

    # ---- Mayu at closing time ----
    S("only two people: {MAYU} on the right at the sliding glass door at closing time, rain behind her, {REN} behind "
      "the counter wiping it, {SHOP}, {SPACE}",
      L(N, "Two nights before the hearing, someone came in at closing time. Alone.", "quiet"),
      L("mayu", "...Do you still sell the plum rice ball?", "quiet, stiff"),
      L("ren", "Every day for ten years.", "quiet"), pos="mayu:r", bridge="two nights later, closing time at the shop"),
    S("only one person: close-up of {MAYU} on the right biting a rice ball, her eyes going wide, {SHOP}",
      L("mayu", "...This is Dad's Friday rice ball. He brought them home every week. He never told me where from.",
        "shocked, soft"),
      L("ren", "He bought them here. Every Friday. For three years.", "quiet")),
    S("only two people: {MAYU} on the right looking down at the counter, {REN} across from her, {SHOP}, {SPACE}",
      L("mayu", "Does she eat well?", "very quiet"),
      L("ren", "She eats like someone who's been waiting a long time for lunch.", "gentle"),
      L("mayu", "...I have to go.", "breaking"), pos="mayu:r"),

    # ---- Meanwhile: the plan ----
    S("wide shot of the cold mansion living room, {KURO} on the sofa with papers, {MAYU} on the right standing, "
      "{MANSION}, {SPACE}",
      L(N, "Meanwhile, at the mansion.", "dry"),
      L("kuro", "My lawyers have the DNA result. The judge will give her to her real parents. Then the trust is ours "
                "to manage.", "pleased"),
      pos="mayu:r", bridge="Meanwhile box: the mansion"),
    S("only one person: close-up of {MAYU} on the right hesitating, looking at a small framed photo of a little girl "
      "with a pink umbrella, {MANSION}",
      L("mayu", "...And Switzerland? Is that really necessary?", "unsure"),
      L("kuro", "She's a child, Mayu. Children forget.", "cold")),

    # ---- The night before ----
    S("wide shot of the closed bento shop at night, {SHIRA} on the left sitting at the counter with a notepad and a "
      "cup of tea, {REN} across the counter, a single lamp glowing, {SHOP}, {SPACE}",
      L(N, "The night before the hearing, Ms. Shirakawa came to the shop with a notepad. 'Witness preparation,' she "
           "called it.", "warm"),
      L("shira", "Mr. Aoki. If their lawyer asks why a bento shop owner should raise a child, what do you say?",
        "strict"), pos="shira:l", bridge="the night before the hearing, the closed shop"),
    S("only two people: {REN} thinking, {SHIRA} on the left waiting with her pen, {SHOP}, {SPACE}",
      L("ren", "That I get up at four, I'm home all day, and I know what she likes. And what she doesn't say.", "quiet"),
      L("shira", "...That's a good answer. Don't change a word.", "soft"), pos="shira:l"),
    S("only one person in the whole picture, nobody else in the closed shop: close-up of {SHIRA} looking down at her "
      "tea, a small blush, {SHOP}",
      L("shira", "For the record, I don't usually do witness preparation at eleven at night.", "flustered"),
      L("ren", "For the record, I don't usually make tea for anyone after closing.", "smiling")),

    # ---- The 29th: the corridor ----
    S("wide shot of a quiet family court corridor, {REN_SUIT} sitting on a wooden bench, {HINA} beside him swinging "
      "her legs, {SHIRA} on the left standing with a folder, {CORRIDOR}, {SPACE}",
      L(N, "The twenty-ninth. I wore the only suit I owned. It was ten years old.", "quiet"),
      L("shira", "Your tie is crooked. Hold still.", "strict, soft"), pos="shira:l",
      bridge="time card: the twenty-ninth, the family court corridor"),
    S("only one person: close-up of {HINA} looking up at Ren, nervous, holding a small cloth-wrapped bento, "
      "{CORRIDOR}",
      L("hina", "If the judge says I have to go... will you still make me lunch?", "small"),
      L("ren", "Every day. I'll deliver it to Switzerland if I have to.", "gentle, smiling")),

    # ---- The hearing ----
    S("wide shot of a family court hearing room, {KURO} and {MAYU} on the right at one table with three lawyers in "
      "suits, {REN_SUIT} alone at the other table on the left, an older judge in a black robe at the bench, {COURT}",
      L("guest", "This hearing will decide the guardianship of Hina Kurosaki. Mr. Kurosaki's counsel.", "formal"),
      pos="mayu:r", bridge="they walk into the hearing room"),
    S("only one person: close-up of {KURO} standing at his table holding up a document, a smug smile, {COURT}",
      L("kuro", "Your Honor, a DNA test. Mr. Aoki is not her father. Zero percent. I am.", "smooth"),
      L("kuro", "A man who isn't related to her is keeping my daughter above a rice shop. It's that simple.", "smooth")),
    S("only one person: close-up of {REN_SUIT} standing up at his table, calm, {COURT}",
      L("ren", "He's right. I'm not her father. Not by blood.", "calm"),
      L("ren", "I only have two things to give the court. One page from a child's diary. And a promise I kept.",
        "steady")),
    S("only two people: {SHIRA} on the left standing at the witness stand holding the small diary, the judge reading, "
      "{COURT}, {SPACE}",
      L("shira", "Your Honor, I'm Hina's homeroom teacher. With Hina's permission, one entry.", "clear"),
      L("shira", "'When I turn eleven, Grandpa's money comes to whoever I live with. Then they'll send me to "
                 "Switzerland. So I won't be in the way.'", "steady, quiet"), pos="shira:l"),
    S("only one person: close-up of {MAYU} on the right at her table, looking down, pale, {COURT}",
      L(N, "Mayu didn't look at anyone.", "quiet")),
    S("only one person: close-up of {KURO} snapping, {COURT}",
      L("kuro", "A child's fantasy! Children write all kinds of nonsense!", "angry")),

    # ---- The envelope ----
    S("close-up of a blank plain cream envelope with a smooth plain red wax seal being placed on the judge's bench, the seal unbroken, no "
      "faces, {COURT}",
      L("ren", "Three years ago, Hina's grandfather, Mr. Hayami, gave me this. Sealed. He told me to give it to a judge "
               "if anyone ever fought over her.", "calm"),
      L("ren", "I never opened it. You can see the seal.", "steady")),
    S("close-up of two old hands in black robe sleeves holding an opened letter over a wooden table, the broken red wax "
      "seal on the table, {W}, no faces, nobody else, {COURT}",
      L("guest", "It's dated three years ago. Witnessed by a notary.", "surprised, formal")),
    S("only one person: a memory in soft warm light, {HAYAMI} sitting alone at a small desk writing a letter with a "
      "fountain pen, {W}",
      L("hayami", "My daughter left a good man for a rich one. The rich one will one day spend my granddaughter's "
                  "money and send her away.", "old, firm"),
      L("hayami", "The good man has made her a rice ball every Friday for three years without knowing I gave them to "
                  "her.", "old, soft"), place="MEMORY", bridge="the letter in his voice: Mr. Hayami writing it"),
    S("only one person in the whole picture, a single old man alone at a desk: a memory in soft warm light, close-up "
      "of {HAYAMI} signing the letter, a small smile, {W}",
      L("hayami", "I name Ren Aoki the guardian of Hina's trust, and ask the court to let her stay with the man she "
                  "chooses.", "old, firm"),
      L("hayami", "She will choose the rice.", "old, warm"), place="MEMORY"),
    S("only one person: close-up of {KURO} at his table, his face pale with shock, sweating, normal skin color, {COURT}",
      L("kuro", "That's... that old man hated me. That letter is spite!", "panicking"),
      bridge="back in the hearing room"),

    # ---- Grandma Tome and Hina ----
    S("only one person: close-up of {TOME} standing up from the public benches, leaning on her cane, {COURT}",
      L("tome", "Your Honor! I'm eighty years old next month. I've bought one bento a day from that shop for ten "
                "years.", "brave"),
      L("tome", "Every Friday, that old gentleman bought two. And every Sunday last year, a little girl with a pink "
                "umbrella sat on the bench across the street, watching the shop.", "warm, firm")),
    S("only one person: close-up of {HINA} in the public benches, standing up, small but brave, {COURT}",
      L("hina", "That was me! Grandpa told me the name of the shop before he died. I went every Sunday. I was too "
                "scared to go in.", "brave, shaky"),
      L("hina", "Until it rained so hard I couldn't go home.", "small")),
    S("only one person in the whole picture, a single man drawn once: a front-facing portrait close-up of {REN_SUIT}, "
      "stunned, eyes wet, an empty wood-paneled wall behind him, {COURT}",
      L("ren", "...The rice ball on the bench.", "whisper"),
      L("ren", "Every Sunday I left one there. For whoever was waiting.", "whisper"), pos="ren:l"),
    S("wide shot of the hearing room, everyone silent, the judge looking down at {HINA} kindly, {COURT}",
      L("guest", "Hina. You're almost eleven. The court would like to hear it from you. Where do you want to live?",
        "kind")),
    S("only one person: close-up of {HINA} holding her cloth-wrapped bento to her chest, {COURT}",
      L("hina", "With Ren. He's not my dad by blood.", "shaky"),
      L("hina", "But he's the only one who ever made me lunch.", "crying, firm")),

    # ---- Mayu breaks ----
    S("only two people: {MAYU} on the right standing up suddenly, {KURO} grabbing her arm, {COURT}, {SPACE}",
      L("mayu", "Stop! It's true. The diary is true. He was going to send her away the day after the money came.",
        "breaking"),
      L("kuro", "Mayu! Sit down!", "furious"), pos="mayu:r"),
    S("only one person: close-up of {MAYU} on the right crying, pulling her arm free, {COURT}",
      L("mayu", "His company is bankrupt. He needed Dad's money. I knew. I let him.", "sobbing"),
      L("mayu", "I left the only man who ever believed me... and I did the same thing to my own daughter.", "broken")),
    S("wide shot of the hearing room, the white-haired old judge in a black robe high at the bench raising a hand for "
      "silence, {KURO} small at a side table on the left sinking into his chair, {COURT}",
      L("guest", "The court grants temporary guardianship to Mr. Ren Aoki, effective immediately.", "firm"),
      L("guest", "And the court will refer the trust question to the prosecutor's office.", "firm")),

    # ---- The corridor after ----
    S("only two people: in the court corridor after the hearing, {MAYU} on the right standing alone by the window, "
      "{REN_SUIT} stopping beside her, {CORRIDOR}, {SPACE}",
      L(N, "After the hearing, Mayu was waiting by the window.", "quiet"),
      L("mayu", "I thought he'd give us everything. A house. Good schools.", "hollow"),
      L("ren", "He gave you exactly what he gives everyone, Mayu. A price.", "quiet"), pos="mayu:r",
      bridge="after the hearing, the corridor"),
    S("only one person in the whole picture: close-up of {MAYU} alone on the right with tears, looking off to the "
      "left, the corridor behind her empty, {CORRIDOR}",
      L("mayu", "Can I... see her sometimes?", "small"),
      L("ren", "That's for Hina to decide. But I'll always set a place.", "gentle")),

    # ---- Epilogue ----
    S("only one person: {KURO} sitting alone in an empty office with bare shelves and cardboard boxes, his tie loose",
      L(N, "Three months later. Kurosaki's company went bankrupt. The prosecutor found he'd been using client funds "
           "to cover the losses.", "neutral"), place="KURO_OFFICE", bridge="time card: three months later (epilogue)"),
    S("only one person: {MAYU} in a small plain apartment, wearing a simple apron, looking at a children's drawing "
      "pinned to the wall",
      L(N, "Mayu divorced him and took a job at a flower shop. On the first Sunday of every month, Hina visits her.",
        "quiet"), place="MAYU_APT", bridge="epilogue montage"),
    S("only one person: close-up of a bank document with a gold seal on a wooden table, {W}, no faces",
      L(N, "The trust stays untouched until Hina is twenty. I signed one paper about it. In pencil first. Then pen.",
        "warm, dry"), place="TRUST", bridge="epilogue montage"),

    # ---- The thirtieth ----
    S("only three people, each one drawn once, nobody else: wide shot of the bento shop at night decorated with paper "
      "streamers, {HINA_HOME} in the middle in front of a small cake with eleven candles, {REN} behind the counter, "
      "{TOME} on the right, warm light, {SHOP}, {SPACE}",
      L(N, "The thirtieth. Hina's eleventh birthday. The first one she ever had a cake for.", "warm"),
      L("tome", "Make a wish, little one!", "cheerful"), pos="tome:br", bridge="time card: the thirtieth, her birthday at the shop"),
    S("only one person: close-up of {HINA_HOME} with her eyes closed, making a wish in candlelight, {SHOP}",
      L("hina", "...Done. I can't tell, right? Or it won't come true.", "happy, shy")),
    S("close-up of a phone screen glowing on the counter beside the cake, {W}, a single flower emoji shape, no faces, "
      "{SHOP}",
      L(N, "At nine o'clock, a message came from Mayu. Just a photo of a flower. Hina kept it as her phone background.",
        "soft")),

    # ---- Ending: five in the morning ----
    S("wide shot of the bento shop at dawn, {HINA_HOME} standing on her wooden crate shaping a rice ball, {REN} beside "
      "her, warm golden light, {SHOP_DAY}, {SPACE}",
      L(N, "And now, every morning, the first rice ball is made by Hina.", "warm"),
      L("hina", "Mine is lumpy.", "pouting"),
      L("ren", "Mine were lumpy for three years.", "laughing"), bridge="back to the shop, dawn, months later"),
    S("only two people: {SHIRA} on the left at the sliding door holding a slightly squashed bento box, {REN} behind the "
      "counter, morning light, {SHOP_DAY}, {SPACE}",
      L("shira", "Mr. Aoki. I made a bento. It's terrible. The rice is hard and the egg is burned.", "flustered, stiff"),
      L("ren", "Then why did you bring it?", "amused"), pos="shira:l"),
    S("only one person: close-up of {SHIRA} blushing, looking away, playing with the end of her braid, {SHOP_DAY}",
      L("shira", "So you'd teach me. If you have time. Which I'm sure you don't.", "embarrassed")),
    S("only one person: close-up of {REN} smiling, {SHOP_DAY}",
      L("ren", "Five o'clock. Every morning. Wear an apron.", "warm, teasing")),
    S("only two people: {HINA_HOME} peeking over the counter between them with a huge grin, {SHIRA} on the left "
      "blushing, {SHOP_DAY}, {SPACE}",
      L("hina", "Sensei, you'll need a crate. You're short too.", "cheeky"),
      L("shira", "Hina Kurosaki. Your diary is due Monday.", "flustered, strict"), pos="shira:l"),
    S("close-up of three rice balls side by side on a wooden counter in golden dawn light, one neat, one lumpy, one "
      "very lumpy, no faces, {SHOP_DAY}",
      L(N, "Three rice balls. None of them perfect. All of them made for somebody.", "soft")),

    # ---- Episode 2 door ----
    S("only two people: {TOME} at the counter holding out a small cream envelope sealed with red wax, {REN} staring at "
      "it, {SHOP_DAY}, {SPACE}",
      L("tome", "Ren-chan. I almost forgot. Mr. Hayami gave me one too.", "mysterious"),
      L("tome", "He said, open it when Hina turns twelve. Or if her mother comes back.", "serious"),
      react="ren:shock:r"),
    S("only one person: close-up of {REN} holding the second envelope, the seal unbroken, {SHOP_DAY}",
      L("ren", "...What else did you know, Mr. Hayami?", "quiet")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "Zero percent by blood, one hundred percent dad! I cried at the bench. Did you?", "teary, excited"),
      place="HOST", bridge="the host outro"),
    S("{HOST} pointing at the viewer with a small neat hand and a short natural index finger, a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "What's in the second envelope? Comment AMAYADORI for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Wife Left Me for My Boss While Pregnant... 10 Years Later, a Soaked Girl Knocked on My Shop Door "
              "Calling Me Dad | Manga Dub"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "ren", "hina", "shira", "mayu", "kuro", "tome", "hayami", "guest"]},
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
