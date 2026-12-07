"""Builds script.json for KAGAMI ("mirror"), a ~20-minute "manga dub" story of a framed bank teller (16:9), episode 1.

Run: python3 projects/manga/kagami/build.py
Original story and characters (trend: "cheated on and falsely accused, then everything turns around"). Kaito Mizushima
(28) is a bank teller who writes the vault count in a pencil notebook every night, because "the system can be wrong".
His fiancée Rena and his branch manager Goda, secretly lovers, steal 30 million yen and put his login on it. The only
one who listens is Shion Kurosawa, the head office auditor everyone calls the Guillotine, whose own father once took
the blame for his boss. The truth comes out through Kaito's honest habits: the pencil notebook, his commuter card
history, and the serial numbers he writes down for every fresh bundle of notes.
Theme: is honesty a weakness? Adult cast. YouTube-safe; no kisses; Kaito stays loyal. Fixed sides: Shion always on the
left of the frame, Rena always on the right. Panels follow STYLE.md: conversations share one frame, room for bubbles,
writing drawn only as dashes and lines. The channel owner asked for a longer video when the story earns it (~20 min).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

KAITO_FACE = ("a 28-year-old Japanese man with neat short dark brown hair, kind tired brown eyes and thin black-framed "
              "glasses")
SHION_FACE = ("a cool 30-year-old Japanese woman with black hair in a neat elegant low bun with a few loose strands "
              "framing her face and side-swept bangs, sharp gray eyes and a small silver earring in each ear")
RENA_FACE = ("a sweet 27-year-old Japanese woman with soft wavy honey-brown shoulder-length hair, big brown eyes and pink "
             "lipstick")
C = {
    "KAITO": (f"Kaito ({KAITO_FACE}, wearing a white shirt, a navy tie and a gray bank teller vest, a small black "
              "notebook in his breast pocket)"),
    "KAITO_HOME": f"Kaito ({KAITO_FACE}, wearing a plain gray hoodie and jeans)",
    "KAITO_SUIT": f"Kaito ({KAITO_FACE}, wearing a buttoned dark charcoal suit jacket, a white shirt and a navy tie)",
    "KAITO_SUN": f"Kaito ({KAITO_FACE}, wearing a casual navy cardigan over a white shirt and beige trousers)",
    "SHION": f"Shion ({SHION_FACE}, wearing a sharp black pantsuit, a white blouse and a silver pen clipped to her jacket)",
    "SHION_COAT": f"Shion ({SHION_FACE}, wearing a long black wool coat over a black pantsuit)",
    "RENA": (f"Rena ({RENA_FACE}, wearing a navy bank uniform vest and skirt, a white blouse and a pink neck scarf, a "
             "diamond engagement ring on her finger)"),
    "RENA_DATE": f"Rena ({RENA_FACE}, wearing an elegant red dress and a shiny gold bracelet)",
    "RENA_COAT": f"Rena ({RENA_FACE}, wearing a beige trench coat and a shiny gold bracelet)",
    "RENA_SUN": f"Rena ({RENA_FACE}, wearing a light pink cardigan over a white dress, a diamond engagement ring)",
    "RENA_PLAIN": f"Rena ({RENA_FACE}, tired and sad, wearing a plain gray wool coat, bare wrists)",
    "GODA": ("Mr. Goda (a handsome tanned middle-aged 45-year-old Japanese man with slicked-back black hair graying at "
             "the temples, smile lines and a sly smug smile, wearing a dark blue three-piece suit and gold cufflinks)"),
    "GODA_PRISON": ("Mr. Goda (a handsome tanned middle-aged 45-year-old Japanese man with slicked-back black hair graying at "
             "the temples, smile lines and a sly smug smile, wearing a plain gray prison uniform)"),
    "TACHI": ("Mrs. Tachibana (a small cheerful 62-year-old Japanese woman with a short gray bob and round glasses, "
              "wearing a beige cardigan over a navy bank uniform)"),
    "MOTHER": ("Kaito's mother (a 56-year-old Japanese woman with a smooth face, dark brown hair with a few gray strands "
               "in a low bun and tired gentle eyes, wearing a simple apron over a brown sweater)"),
    "OKUMA": ("Director Okuma (a stern 62-year-old Japanese man with short white hair and thick white eyebrows, wearing "
              "a dark gray suit)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "BRANCH": ("inside a small Japanese bank branch, teller counters behind glass partitions, a waiting area with sofas, "
               "bright clean light"),
    "BRANCH_NIGHT": ("inside a small bank branch after closing, the shutters down, desk lamps glowing over empty teller "
                     "counters"),
    "BACKOFFICE": "in the back office of a small bank branch, gray desks, cabinets, a wall clock, fluorescent light",
    "VAULT": "in a bank vault corridor, a heavy round steel vault door, gray walls, a card reader beside the door",
    "INTERVIEW": "in a small plain meeting room, a gray table and two chairs, a window with half-closed blinds",
    "STATION": ("outside a small Tokyo train station at night, a wooden bench under a street lamp, the ticket gates "
                "glowing behind"),
    "APARTMENT": "in a small tidy one-room apartment at night, a low table, a tiny kitchenette, one window",
    "RESTAURANT": "in an expensive French restaurant at night, candles, white tablecloths, the city lights behind",
    "HQ": "in the lobby of a bank head office, marble floor, glass walls, a long reception desk",
    "HALL": ("in a bank head office hall set up for an awards ceremony, a stage with a podium and a big screen, rows of "
             "staff in suits"),
    "MOTHER_HOME": "in a small old Japanese house kitchen, a wall phone, a rice cooker, a calendar on the wall",
    "WEDDING": "in a bright wedding hall showroom, white flowers, a small sample chapel with stained glass",
    "OFFICE": "in a quiet audit office at night, desks with stacked files, one desk lamp, the city behind the window",
    "DEALER": "in a shiny car showroom, a new white sports car on display, glass walls",
}
STYLE = ("modern Japanese anime illustration, one single continuous illustration filling the whole frame, clean thin "
         "black line art, flat cel shading, soft muted colors, detailed simple background, 2D anime, 16:9 widescreen "
         "composition, no text, no letters, no numbers, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
SPACE = "the people in the lower two thirds of the frame, plain empty wall, sky or ceiling above their heads"
# Every panel with people leaves room for the speech bubbles, so a bubble never has to cover a face (STYLE.md).
ROOM = ("the people placed in the lower two thirds of the frame, slightly off center, the same place continuing "
        "across the whole frame as one unbroken scene, plain empty wall, sky or ceiling above their heads")
W = "its writing drawn only as neat rows of short gray dashes and lines"  # never real text (STYLE.md)

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Kaito telling the story (about 15% of the video)
    "kaito": "TX3LPaxmHKxFdv7VOQHJ",      # Liam: earnest, quiet, steady
    "shion": "pFZP5JQG7iQjIQuC4Bku",      # Lily: cool, precise
    "rena": "cgSgspJ2msm6clMCkdW9",       # Jessica: sweet in public, cold underneath
    "goda": "CwhRBWXzGAHq8TQ4Fs17",       # Roger: confident charm (the betrayer)
    "tachi": "vFLqXa8bgbofGarf6fZh",      # Grandma: Mrs. Tachibana
    "mother": "XrExE9yKIg1WjnnlVkGX",     # Matilda: Kaito's mother
    "okuma": "JBFqnCBsd6RMkjVDRZzb",      # George: the director
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: detective / clerk / dealer
    "oldman": "pqHfZKP75CvOlQylNhV4",     # Bill: Mr. Sato, the old customer
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["kaito", "goda", "okuma", "guest", "oldman"]
FEMALE = ["shion", "rena", "tachi", "mother", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "kaito": "am_michael", "shion": "bf_emma", "rena": "af_bella", "goda": "am_eric",
          "tachi": "af_nicole", "mother": "bf_isabella", "okuma": "bm_george", "guest": "am_puck",
          "oldman": "bm_lewis", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on the forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "glare": "glaring with narrowed cold eyes",
    "frown": "frowning sternly",
    "sad": "sad, tears in the eyes",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()


LAST_PLACE = [None]


def S(image, *lines, pos=None, react=None, place=None, bridge=None):
    """One panel. Its lines all play over the same picture (a held shot).
    pos="shion:l,rena:r" keeps those speakers' bubbles on that side (default: the emptiest place).
    react="kaito:shock,goda:smirk" adds reaction circles (the listener's face at the side of the frame)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    tr = [x for x in TRANSITIONS if x[0] in image]
    assert len(tr) <= 1, [x[0] for x in tr]
    if tr:
        USED_TRANSITIONS.append(tr[0][0])
        _, place, bridge, opener = tr[0]
        place, bridge = place or None, bridge or None
        if opener:
            lines.insert(0, opener)
    room = ", " + ROOM if "{SPACE}" not in image and any(k in image for k in ("{" + c + "}" for c in C)) else ""
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W) + room + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    keys = [k for k in re.findall(r"\{(\w+)\}", image) if k in P]
    sc["place"] = place or (keys[0] if keys else LAST_PLACE[0])  # tools/transitions.py checks every change of place
    LAST_PLACE[0] = sc["place"]
    if bridge:
        sc["bridge"] = bridge  # how this panel tells the viewer where we went and why (tools/transitions.py)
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


# Every change of place gets a bridge the viewer can follow (channel owner's rule; tools/transitions.py checks it):
# (words unique to the panel's prompt, place when the prompt names it only in words, how the panel bridges, a
# narration line that opens the panel).
TRANSITIONS = [
    ("a small bank branch at closing time", None, "time card: three weeks earlier, at his branch", None),
    ("on the steps outside the bank handing a 500-yen coin", "BANK_STEPS",
     "he runs out after Mr. Sato, who is always in a hurry", None),
    ("a small black notebook open on a teller counter under a desk lamp", None, "that night, after closing",
     L(N, "That night, like every night, I stayed after closing.", "quiet")),
    ("a memory in soft warm light", "MEMORY", "time card: two years ago, her first day", None),
    ("at his window looking at Rena across the branch", "MEMORY", None, None),
    ("standing in a bright wedding hall showroom", None, "that Sunday she takes him to the wedding hall",
     L(N, "That Sunday, Rena took me to the wedding hall to look at flowers.", "warm")),
    ("wide shot of the back office, {GODA} sitting on the edge", None, "on Monday Goda calls him to the back office",
     None),
    ("wide shot of the branch at lunch", None, "at lunch the next day, back at the counters",
     L(N, "At lunch the next day, Rena came back from her break with something new on her wrist.", "neutral")),
    ("at the door of his small apartment holding two bowls of curry", None, "that night she comes to his apartment",
     L(N, "That night she came over for dinner. For about ten minutes.", "dry")),
    ("wide shot of the branch after closing, {KAITO} at the vault corridor door", None,
     "time card: the night of the fourteenth", None),
    ("wide shot of the back office in the morning", None, "the next morning he comes in at eight",
     L(N, "The next morning, I came in at eight, like always. Everyone was already there.", "tense")),
    ("walking alone out of a police station at night", "POLICE", "eleven hours of questions at the police station",
     None),
    ("a diamond engagement ring lying in a torn white envelope", None, "at home: the envelope under his door", None),
    ("sitting on the floor of his dark apartment, dialing his phone", None, None, None),
    ("{MOTHER} in her small kitchen holding the wall phone", None, "the phone call: his mother answers", None),
    ("holding his phone to his ear in a dark room, the call ended", None, "the same call, back on his side", None),
    ("sitting alone on a wooden bench at night under a street lamp", None, "he can't stay in the room and walks to the "
     "station", L(N, "I couldn't stay in that room. I walked to the station and sat on the bench outside.", "quiet")),
    ("wide shot of an expensive French restaurant", None, "Meanwhile box: a restaurant he could never afford", None),
    ("in a glass meeting room, {SHION} on the left placing a single sheet", None, "the next morning at head office",
     L(N, "The next morning, at Sakura Trust's head office, my case landed on one desk.", "neutral")),
    ("across a gray table from {KAITO_HOME}, the thick file", None, "she calls him in: back to the opening room",
     L(N, "That afternoon, she called me in. Which is where you came in.", "dry")),
    ("outside Kaito's apartment building at night, {GODA}", "APT_STREET", "that night Goda waits outside his building",
     L(N, "That night, someone was waiting outside my building.", "uneasy")),
    ("a thick brown envelope of cash", "APT_STREET", None, None),
    ("looking at the envelope, then up at Goda", "APT_STREET", None, None),
    ("close-up of {GODA} pulling the envelope back", "APT_STREET", None, None),
    ("alone on the stairs, pulling out his notebook", "APT_STREET", None, None),
    ("walking past the station ticket gates at night, stopping suddenly", None, "the next evening at the station gates",
     L(N, "The next evening, I walked through the same station gates I use every night.", "quiet")),
    ("a staff badge lying in an empty teller drawer", "MEMORY", "flashback: his drawer the morning after", None),
    ("standing up, {KAITO_HOME} still on the bench staring at his hands", None, "back on the bench", None),
    ("at Kaito's apartment door holding a bag of mandarin oranges", None, "the next day his doorbell rings",
     L(N, "The next day, my doorbell rang.", "warm")),
    ("staff clapping as {GODA} holds up a letter", None, "Meanwhile box: at his old branch", None),
    ("pulling {RENA} aside by the back office door", None, "he pulls her aside into the back office", None),
    ("outside a glass jewelry store at night, staring in", "GINZA", "that evening in Ginza", None),
    ("touching her own bracelet, her eyes wet and angry", "GINZA", None, None),
    ("opening his apartment door, {RENA_COAT} on the right on the doorstep", None, "that night she knocks on his door",
     L(N, "That night, at eleven, Rena knocked on my door. For the first time in two weeks.", "quiet")),
    ("on the street below in the rain, {RENA_COAT}", "APT_STREET", "she walks out: the street below his window", None),
    ("wide shot of a quiet audit office in the morning, {OKUMA}", None, "the next morning Okuma calls Shion upstairs",
     L(N, "The next morning, Director Okuma called Shion upstairs.", "tense")),
    ("on the station bench, {KAITO_HOME} sitting beside her with a gap", None, "that night she comes to his bench",
     L(N, "That night, she came to my bench. I'd never seen her look tired before.", "quiet")),
    ("wide shot of a night audit office, {SHION} on the left and {KAITO_HOME}", None,
     "they go straight to her office", None),
    ("wide shot of a car showroom", None, "the next morning they go to the dealer in Setagaya",
     L(N, "At ten the next morning, we were at the car dealer in Setagaya.", "tense")),
    ("walking out of the showroom at noon", "DEALER_OUT", "they walk out of the showroom", None),
    ("wide shot of a bank head office hall for an awards ceremony", None, "time card: Friday, the ceremony", None),
    ("in an empty corridor after the ceremony", None, "after the ceremony, the corridor outside the hall", None),
    ("standing by the station bench at night holding a cloth-wrapped lunch box", None,
     "that night he goes back to his bench", L(N, "That night I went back to my bench, out of habit. Someone was "
                                                  "already waiting.", "warm")),
    ("in a gray prison uniform", "PRISON", "time card: three months later (epilogue)",
     L(N, "Three months later.", "neutral")),
    ("alone at a bus stop in the cold morning", "BUSSTOP", "epilogue montage", None),
    ("at her teller window with a big smile, a new plaque", None, "epilogue montage", None),
    ("wide shot of the audit office in the afternoon", None, "Shion asks him to come to head office",
     L(N, "And me? Shion asked me to come to head office. With a box of my things.", "warm")),
    ("wide shot of a small cheap ramen shop at night", "RAMEN", "time card: their first dinner, a ramen shop", None),
    ("close-up of a small paper ramen shop receipt", "RAMEN", None, None),
    ("at the door of the small ramen shop holding a thin folder", "RAMEN", None, None),
    ("at the ramen counter pulling out his notebook", "RAMEN", None, None),
    ("{HOST} waving at the viewer", "HOST", "the host outro", None),
    ("{HOST} pointing at the viewer", "HOST", None, None),
]
USED_TRANSITIONS = []

SR = "shion:l,rena:r"
scenes = [
    # ---- Cold open: the interview room ----
    S("wide shot of a small plain meeting room, {SHION} sitting very straight on the left side of a gray table with a "
      "thick file, {KAITO_HOME} sitting across from her on the right, tired, {INTERVIEW}, {SPACE}",
      L("shion", "Thirty million yen left the vault under your login at nine forty-two p.m.", "cold, precise"),
      L("shion", "I'm not here to help you, Mr. Mizushima. I'm here to find out if you did it.", "cold"),
      pos="shion:l"),
    S("only one person: close-up of {KAITO_HOME} calmly reaching into his hoodie pocket, {INTERVIEW}",
      L("kaito", "Then you'll want my notebook.", "quiet, steady")),
    S("close-up of a small worn black notebook being set down on a gray table, a pencil beside it, no faces, "
      "{INTERVIEW}",
      L(N, "My name is Kaito Mizushima. Three weeks ago, I had a job, a fiancée, and a wedding date.", "quiet"),
      L(N, "Then I learned that being honest makes you the easiest man in the world to frame.", "quiet, bitter")),

    # ---- Three weeks earlier: the 500-yen coin ----
    S("wide shot of a small bank branch at closing time, {KAITO} at his teller window counting coins into a tray, "
      "{TACHI} at the next window, {BRANCH}, {SPACE}",
      L(N, "Three weeks earlier. I'd worked the counter at Sakura Trust's Kichijoji branch for six years.", "warm"),
      L("tachi", "Kaito-kun, your drawer is over by five hundred yen. Just put it in the lost-and-found jar.", "kind"),
      L("kaito", "No. It's Mr. Sato's. He paid his water bill with a big coin and a small one. He's always in a hurry.",
        "gentle")),
    S("only two people: {KAITO} on the steps outside the bank handing a 500-yen coin to a bent old man in a flat cap, "
      "a brown knitted cardigan and gray trousers, with a cane, the old man surprised, a sunset street behind them, {SPACE}",
      L("oldman", "You ran after me for five hundred yen? Young man, nobody does that anymore.", "surprised, touched"),
      L("kaito", "Then somebody should. Have a good evening, Mr. Sato.", "smiling")),
    S("only one person: close-up of a small black notebook open on a teller counter under a desk lamp, a hand "
      "writing in pencil, {W}, no faces, {BRANCH_NIGHT}",
      L(N, "Every night, I counted the vault by hand and wrote it in pencil. The system says one thing.",
        "matter-of-fact"),
      L(N, "But systems can be wrong. Pencil doesn't lie, if you never erase.", "quiet")),

    # ---- Rena ----
    S("only two people: {RENA} on the right leaning over the counter toward {KAITO}, smiling sweetly, the empty "
      "branch after closing, {BRANCH_NIGHT}, {SPACE}",
      L("rena", "Are you counting the coins twice again? You're so cute when you're boring.", "teasing, sweet"),
      L("kaito", "Someone has to be boring. Otherwise the bank gives away money.", "dry, smiling"), pos="rena:r"),
    S("only one person: close-up of {RENA} holding up her hand to show her engagement ring, her eyes sparkling, "
      "{BRANCH_NIGHT}",
      L(N, "Rena Hoshino. Loan officer. The brightest smile in the branch. We were getting married in April.", "warm"),
      L("rena", "Fourteen weeks until the wedding! Did you call the hall about the flowers?", "excited")),
    S("only two people: a memory in soft warm light, a younger {RENA} on the right laughing and pointing at a small "
      "black notebook in the hands of a younger {KAITO} at a teller counter, {BRANCH}, {SPACE}",
      L(N, "Two years ago, on her first day, she found my notebook and laughed for a full minute.", "warm"),
      L("rena", "You write the numbers down AGAIN? By hand? That's the most boring thing I've ever seen!", "laughing"),
      L("rena", "...Teach me how. I want to be someone who's never wrong too.", "soft, smiling"), pos="rena:r"),
    S("only one person: close-up of {KAITO} at his window looking at Rena across the branch with a soft smile, "
      "{BRANCH}",
      L(N, "Nobody had ever asked to learn my boring thing. I think I fell in love right there.", "soft")),
    S("only two people: {KAITO_SUN} and {RENA_SUN} standing in a bright wedding hall showroom, Rena on the right looking at "
      "expensive white flower arrangements, Kaito holding a brochure and sweating, {WEDDING}, {SPACE}",
      L("rena", "The white orchid package is only eight hundred thousand more. Mr. Goda says you only marry once.",
        "dreamy"),
      L("kaito", "Mr. Goda says a lot of things. We agreed on the simple plan.", "careful"),
      L("rena", "...You agreed. I just nodded.", "flat, sulking"), pos="rena:r"),

    # ---- Goda's favor ----
    S("wide shot of the back office, {GODA} sitting on the edge of a desk with a charming smile, {KAITO} standing "
      "in front of him, a wall clock behind, {BACKOFFICE}, {SPACE}",
      L(N, "On Monday, Branch Manager Goda called me into the back office. Generous, handsome, loved by everyone.",
        "neutral"),
      L("goda", "Kaito, my favorite employee! I need a tiny favor. This loan form. Just change the date to last month.",
        "charming")),
    S("close-up of a loan application form on a desk, {W}, a gold cufflink on the sleeve of the hand pushing it "
      "forward, no faces, {BACKOFFICE}",
      L("goda", "The client is an old friend. Small company. If it's dated last month, he skips the review. Easy.",
        "smooth")),
    S("only two people: {KAITO} politely pushing the form back across the desk, {GODA} smiling with cold eyes, "
      "{BACKOFFICE}, {SPACE}",
      L("kaito", "I'm sorry, sir. A backdated form is a false document. I can't sign it.", "polite, firm"),
      L("goda", "...Of course. Of course. That's why we love you, Kaito. Our little saint.", "smiling, cold"),
      react="tachi:sweat:l"),
    S("only one person: close-up of {GODA} alone in the back office, his smile gone, looking at the closed door, "
      "{BACKOFFICE}",
      L("goda", "(to himself) An honest man. How useful.", "quiet, cold")),

    # ---- Small things ----
    S("wide shot of the branch at lunch, {RENA} on the right showing a shiny new gold bracelet to {TACHI}, {KAITO} "
      "at his desk in the background, {BRANCH}, {SPACE}",
      L("tachi", "Oh my, Rena-chan! That bracelet must have cost a fortune!", "impressed"),
      L("rena", "A gift from my mother. For the wedding.", "quick, sweet"), pos="rena:r"),
    S("only one person: close-up of {TACHI} frowning at the bracelet and then at Goda's gold cufflinks across the "
      "room, {BRANCH}",
      L("tachi", "Same little star engraved on both. Funny. Her mother must shop where Mr. Goda shops.",
        "suspicious, thinking")),
    S("only two people: {KAITO_HOME} on the left at the door of his small apartment holding two bowls of curry, "
      "{RENA_COAT} on the right putting on her shoes to leave, {APARTMENT}, {SPACE}",
      L("kaito", "You're leaving? I made the curry you like.", "disappointed"),
      L("rena", "Mr. Goda needs me for the loan review again. Don't wait up!", "hurried"), pos="rena:r"),
    S("only one person: close-up of {KAITO_HOME} alone at the low table with two bowls of curry, one untouched, "
      "{APARTMENT}",
      L(N, "Third late night that week. I told myself she was ambitious. I was very good at telling myself things.",
        "quiet, sad")),

    # ---- The night of the 14th ----
    S("wide shot of the branch after closing, {KAITO} at the vault corridor door with his notebook and a glossy white wedding brochure under his arm, {RENA} walking "
      "toward him from the right, {BRANCH_NIGHT}, {SPACE}",
      L(N, "Then came the night of the fourteenth.", "heavy"),
      L("rena", "Kaito, my badge won't open the printer room again. Can I borrow yours? I'll put it in your drawer.",
        "sweet"), pos="rena:r"),
    S("close-up of a white staff ID badge on a lanyard being handed from one hand to another, a diamond engagement "
      "ring on the hand taking it, no faces, {BRANCH_NIGHT}",
      L("kaito", "Sure. Vault count is done. Nine ten, all correct. I'm taking the orchid brochure home to think about it.",
        "gentle"),
      L("rena", "Go home. I'll lock up.", "soft")),
    S("only one person: close-up of {RENA} watching him leave, her sweet smile slowly fading into a cold blank face, "
      "{BRANCH_NIGHT}",
      L("rena", "...Sorry, Kaito.", "whisper")),

    # ---- The morning: thirty million short ----
    S("wide shot of the back office in the morning, staff gathered in shock around an open vault door, {GODA} in "
      "the middle holding a printout, {KAITO} arriving at the door on the left, {BACKOFFICE}, {SPACE}",
      L("goda", "Thirty million yen. Gone. The vault log shows one entry after closing. Nine forty-two p.m.", "grave"),
      L("goda", "Staff ID... Kaito Mizushima.", "grave, slow")),
    S("only one person: close-up of {KAITO} frozen in the doorway, eyes wide, {BACKOFFICE}",
      L("kaito", "That's impossible. I counted at nine ten and left. I was home by ten.", "stunned")),
    S("only two people: {RENA} on the right crying into her hands, {GODA} with a hand on her shoulder, the staff "
      "behind them staring, {BACKOFFICE}, {SPACE}",
      L("rena", "I'm so sorry! He said we needed money for the wedding! I told him not to do anything stupid!",
        "sobbing"),
      L("goda", "Shh. You did the right thing, Rena.", "comforting"), react="kaito:shock:l"),
    S("only one person: close-up of {KAITO} alone, staring straight ahead in disbelief, the plain back office wall "
      "behind him, {BACKOFFICE}",
      L("kaito", "Rena... what are you saying?", "broken, quiet")),
    S("wide shot of the back office, two detectives in trench coats leading {KAITO} toward the door, the staff "
      "watching, {TACHI} at the front with her hands over her mouth, {BACKOFFICE}",
      L("guest", "Mr. Mizushima. Come with us, please. Bring nothing.", "formal"),
      L("tachi", "Kaito-kun ran three blocks for five hundred yen. He'd never take thirty million.",
        "worried, thinking")),

    # ---- Fired ----
    S("only one person: {KAITO_HOME} walking alone out of a police station at night carrying a cardboard box of his "
      "things, a cold empty street",
      L(N, "Eleven hours of questions. No charges yet. But the bank suspended me without pay, pending a head office "
           "audit.", "flat"),
      L(N, "At home, an envelope from Rena was waiting under my door.", "quiet")),
    S("close-up of a diamond engagement ring lying in a torn white envelope on a low table, no faces, {APARTMENT}",
      L("kaito", "...Not even a letter.", "soft, hurt")),

    # ---- Mother ----
    S("only one person: close-up of {KAITO_HOME} sitting on the floor of his dark apartment, dialing his phone, "
      "{APARTMENT}",
      L(N, "I called my mother. I needed one person to hear it from me first.", "quiet")),
    S("only one person: {MOTHER} in her small kitchen holding the wall phone, her face hard and tired, "
      "{MOTHER_HOME}",
      L("mother", "The neighbors saw it on the news. 'Bank clerk under investigation.' Your father's name, Kaito.",
        "hurt, cold"),
      L("mother", "Don't come home until you can show your face.", "breaking")),
    S("only one person: close-up of {KAITO_HOME} holding his phone to his ear in a dark room, the call ended, "
      "{APARTMENT}",
      L("kaito", "Mom, I didn't... Mom?", "pleading, small")),
    S("only one person: {KAITO_HOME} sitting alone on a wooden bench at night under a street lamp, the station "
      "glowing behind him, {STATION}, {SPACE}",
      L(N, "Six years of honest work. One night, and everyone believed the worst.", "quiet"),
      L(N, "I sat at the station until the last train left, counting the people who believed me. It didn't take long.",
        "bitter")),

    # ---- Meanwhile: the restaurant ----
    S("wide shot of an expensive French restaurant at night, {GODA} and {RENA_DATE} at a candlelit table by the "
      "window, Rena on the right, raising wine glasses, {RESTAURANT}, {SPACE}",
      L(N, "Meanwhile, at a restaurant I could never afford.", "dry"),
      L("goda", "To our saint. May he enjoy the quiet life.", "smug"), pos="rena:r"),
    S("only two people: {RENA_DATE} on the right twisting her gold bracelet, a little uneasy, {GODA} on the left "
      "smiling over his glass, {RESTAURANT}, {SPACE}",
      L("rena", "He once ran three blocks to give back five hundred yen. He won't stop until he finds something.",
        "uneasy"),
      L("goda", "Honest people are the easiest to frame, Rena. They never think to hide anything.", "smug"),
      L("goda", "And on Friday, head office makes me regional director. Then nobody looks at this branch again.",
        "pleased"), pos="rena:r"),

    # ---- The Guillotine ----
    S("only two people: in a glass meeting room, {SHION} on the left placing a single sheet in front of a sweating "
      "middle-aged branch manager in a gray suit, {HQ}, {SPACE}",
      L("guest", "It was a rounding error! Eight hundred thousand yen of rounding! Anyone could make it!", "desperate"),
      L("shion", "Every month for four years. Always rounding down. Always into your wife's account.", "flat"),
      L("shion", "That's not an error, Mr. Ikeda. That's a hobby.", "cold"), pos="shion:l"),
    S("wide shot of a bank head office lobby, office workers whispering as {SHION} walks through on the left with a "
      "file under her arm, {HQ}, {SPACE}",
      L(N, "The audit went to head office's internal investigator. Shion Kurosawa.", "neutral"),
      L("guest", "The Guillotine is on the Kichijoji case. She's ended twelve careers this year.", "whisper, scared"),
      pos="shion:l"),
    S("only two people: {SHION} on the left across a gray table from {KAITO_HOME}, the thick file open between them, "
      "{INTERVIEW}, {SPACE}",
      L("shion", "Most people start with excuses. You have five minutes. I'd skip them.", "cold"),
      L("kaito", "No excuses. Just the count.", "steady"), pos="shion:l"),

    # ---- The notebook ----
    S("only one person: close-up of {SHION} turning the pages of the small black notebook, one eyebrow slightly "
      "raised, {INTERVIEW}",
      L("shion", "Three years of vault counts. By hand. In pencil. Not one erasure.", "quiet, surprised"),
      L("shion", "Every single night, the count ends between nine and nine fifteen. Never later.", "slow")),
    S("close-up of the open notebook pages beside a system printout, both covered in neat rows of short gray dashes "
      "and lines, a silver pen pointing at one line, no faces, {INTERVIEW}",
      L("kaito", "On the fourteenth I counted at nine ten. Thirty million was in the vault. It's in pencil.", "firm"),
      L("shion", "Pencil proves the money was there at nine ten. It doesn't prove where you were at nine forty-two.",
        "precise")),
    S("only two people: {SHION} on the left leaning back with her arms crossed, {KAITO_HOME} across the table, "
      "{INTERVIEW}, {SPACE}",
      L("shion", "Why count by hand? Nobody's done that since the nineties.", "curious, cold"),
      L("kaito", "Because the system can be wrong. And people can be wrong. I wanted one thing in the bank that wasn't.",
        "simple"), pos="shion:l"),

    # ---- The deal ----
    S("only one person: close-up of {SHION} sliding a single sheet of paper across the table, her face unreadable, "
      "{INTERVIEW}",
      L("shion", "Here's an offer. Sign a confession, return what you can, and the bank won't press charges.", "flat"),
      L("shion", "Everyone takes it. It's the smart choice.", "cold")),
    S("only one person: close-up of {KAITO_HOME} pushing the paper back, his eyes steady behind his glasses, "
      "{INTERVIEW}",
      L("kaito", "Then I'll make the stupid one. I didn't take it. I won't sign that I did.", "firm"),
      L("shion", "You'll lose your job, your name, maybe your freedom.", "testing")),
    S("only two people: {KAITO_HOME} standing up to leave, {SHION} on the left watching him from her chair, "
      "{INTERVIEW}, {SPACE}",
      L("kaito", "Then I'll lose honestly. Good evening, Ms. Kurosawa.", "quiet"), pos="shion:l"),
    S("only one person: close-up of {SHION} alone in the room, looking at the confession sheet, a very small frown, "
      "{INTERVIEW}",
      L("shion", "(to herself) Nobody refuses that deal. Not even the innocent ones.", "quiet, shaken")),

    # ---- Goda's offer ----
    S("only two people: outside Kaito's apartment building at night, {GODA} leaning on a white sports car with a "
      "charming smile, {KAITO_HOME} stopping on the stairs, {SPACE}",
      L("goda", "Kaito! No hard feelings, eh? I came as a friend. Your mother must be worried sick.", "warm, fake"),
      L("kaito", "You came to my home, sir.", "wary")),
    S("close-up of a thick brown envelope of cash held out in a hand with a gold cufflink, no faces, night street",
      L("goda", "Three million. Cash. Go home to your mother's town. Start over. The audit closes and everyone forgets.",
        "smooth"),
      L("goda", "That's ten times what you'd save in a year. Be smart for once.", "smooth"), pos="goda:br"),
    S("only one person: close-up of {KAITO_HOME} standing alone on the outdoor stairs, looking at the envelope, then up at Goda, "
      "his eyes going cold behind his glasses, a brown envelope held out toward him from the edge of the picture, "
      "outside a small apartment building at night, a quiet empty street",
      L("kaito", "If I'd taken thirty million, why would I need your three?", "quiet"),
      L("kaito", "And how does a branch manager have three million in cash on a Tuesday night?", "quiet, sharp")),
    S("only one person: close-up of {GODA} pulling the envelope back, smile gone, outside a "
      "small apartment building at night, a quiet empty street",
      L("goda", "Boring to the end. Fine. Count your coins in prison.", "cold")),
    S("only one person: close-up of {KAITO_HOME} alone on the stairs, pulling out his notebook and writing in it, "
      "night",
      L(N, "I wrote it down. Date, time, three million, white sports car. Pencil. No erasures.", "steady")),

    # ---- Kaito acts: the ticket machine ----
    S("only one person: {KAITO_HOME} walking past the station ticket gates at night, stopping suddenly, {STATION}",
      L("kaito", "Where was I at nine forty-two? On the train. And every time I tap my card, the station remembers.",
        "realizing")),
    S("only one person: {KAITO_HOME} at a station ticket machine, a long paper receipt printing out, {STATION}",
      L(N, "Any ticket machine in Tokyo will print your last twenty trips. Nobody ever thinks to ask.", "dry")),
    S("close-up of a long paper ticket receipt in a hand, {W}, a pencil circle around one line, no faces, {STATION}",
      L("kaito", "Kichijoji in, nine thirty-one. Mitaka out, nine thirty-five. When the vault opened, I was buying "
                 "milk in another town.", "excited, careful"), pos="kaito:tl"),

    # ---- The bench ----
    S("wide shot of the bench outside the station at night, {SHION_COAT} on the left sitting at one end, {KAITO_HOME} "
      "at the other end, a gap between them, {STATION}, {SPACE}",
      L("shion", "You asked me to meet at a train station. At night. That's either very clever or very suspicious.",
        "dry"),
      L("kaito", "It's where I was at nine forty-two.", "simple"), pos="shion:l"),
    S("only two people: {SHION_COAT} on the left reading the long ticket receipt under the street lamp, "
      "{KAITO_HOME} watching her, {STATION}, {SPACE}",
      L("shion", "Eleven minutes before the vault opened, you went through the gates at Kichijoji. Stations have cameras. I'll check.",
        "quiet, focused"),
      L("shion", "So someone else used your ID.", "slow"), pos="shion:l"),
    S("only one person: close-up of {SHION_COAT} looking at the dark street, her guard down for the first time, "
      "{STATION}",
      L("shion", "My father was a teller. His manager stole from the vault and he took the blame. He never worked "
                 "again.", "quiet"),
      L("shion", "I became an auditor to find the ones who hide. I don't believe people, Mr. Mizushima. I believe "
                 "paper.", "soft, hard")),
    S("only two people: {KAITO_HOME} holding out the notebook and the receipt to {SHION_COAT} on the left, under the "
      "street lamp, {STATION}, {SPACE}",
      L("kaito", "Then believe mine.", "gentle"),
      L("shion", "...Who else had your badge that night?", "softer"), pos="shion:l", react="shion:frown:l"),

    # ---- The badge ----
    S("only one person: close-up of {KAITO_HOME} going pale, remembering, {STATION}",
      L("kaito", "Rena. She borrowed it at nine. For the printer room. She said she'd put it in my drawer.",
        "slow, hurt")),
    S("only one person: close-up of a staff badge lying in an empty teller drawer, a dark memory tint, no faces, "
      "{BRANCH_NIGHT}",
      L(N, "In the morning, it was in my drawer. Right where she said. I never thought about it again.", "quiet")),
    S("only two people: {SHION_COAT} on the left standing up, {KAITO_HOME} still on the bench staring at his hands, "
      "{STATION}, {SPACE}",
      L("kaito", "She wouldn't. She cried in front of everyone. She was scared.", "pleading"),
      L("shion", "People who are scared don't cry that well, Mr. Mizushima. Find me a second witness.", "firm, kind"),
      pos="shion:l"),

    # ---- Mrs. Tachibana's mandarins ----
    S("only two people: {TACHI} at Kaito's apartment door holding a bag of mandarin oranges, {KAITO_HOME} opening "
      "the door in surprise, {APARTMENT}, {SPACE}",
      L("tachi", "I brought mandarins. You look like a man who stopped eating.", "warm, scolding"),
      L("kaito", "Mrs. Tachibana... you'll get in trouble for visiting me.", "surprised, touched")),
    S("only two people: {TACHI} and {KAITO_HOME} sitting at the low table peeling mandarins, Tachibana leaning in "
      "seriously, {APARTMENT}, {SPACE}",
      L("tachi", "I'm sixty-two. What will they do, fire me? Listen. On the fourteenth I came back for my umbrella.",
        "serious"),
      L("tachi", "Nine forty-five. Rena-chan came out of the vault corridor carrying her shoes. So they wouldn't click.",
        "quiet, serious")),
    S("only one person: close-up of {KAITO_HOME} closing his eyes, a mandarin in his hand, {APARTMENT}",
      L("kaito", "...Carrying her shoes.", "hurt, quiet"),
      L("tachi", "And that bracelet. Same little star as Mr. Goda's cufflinks. Mothers don't shop like that, Kaito-kun.",
        "gentle")),

    # ---- Meanwhile: the nomination ----
    S("wide shot of the branch, staff clapping as {GODA} holds up a letter, {RENA} on the right clapping with a "
      "stiff smile, {BRANCH}, {SPACE}",
      L(N, "Meanwhile, at my old branch.", "dry"),
      L("goda", "Head office confirms it! Friday's ceremony, I'm your new regional director!", "triumphant"),
      pos="rena:r"),
    S("only two people: {GODA} pulling {RENA} aside by the back office door, Rena on the right, Goda whispering, "
      "{BACKOFFICE}, {SPACE}",
      L("goda", "The Guillotine has been meeting him. Go and see him. Cry a little. Get that notebook.", "low, cold"),
      L("rena", "...And if he doesn't give it to me?", "nervous"),
      L("goda", "He loved you. He will.", "certain"), pos="rena:r"),

    # ---- Meanwhile: Rena's doubt ----
    S("only two people: {RENA_COAT} on the right outside a glass jewelry store at night, staring in, {GODA} "
      "inside on the left buying something with a young woman in a fur coat, {SPACE}",
      L(N, "That evening in Ginza, Rena learned what a man like Goda does with little stars.", "dry"),
      L("rena", "Another bracelet. Little stars. ...So I'm not the only one.", "hurt, thinking"),
      pos="rena:r"),
    S("only one person: close-up of {RENA_COAT} touching her own bracelet, her eyes wet and angry, night street",
      L("rena", "He said after the promotion, we'd marry. He said Kaito would just get suspended.",
        "shaking, thinking")),

    # ---- Rena comes back ----
    S("only two people: {KAITO_HOME} opening his apartment door, {RENA_COAT} on the right on the doorstep in tears, "
      "rain on her coat, {APARTMENT}, {SPACE}",
      L("rena", "Kaito... I'm so sorry. Mr. Goda forced me to say those things. I've been so scared.", "crying"),
      L("kaito", "...Come in. You're wet.", "quiet"), pos="rena:r"),
    S("only two people: {KAITO_HOME} setting a cup of tea in front of {RENA_COAT} at the low table, Rena on the "
      "right wiping her eyes, the gold bracelet on her wrist, {APARTMENT}, {SPACE}",
      L("rena", "I want to tell the truth. But my lawyer needs proof. Your notebook. Let me take it to him tonight.",
        "pleading"),
      L("kaito", "Drink your tea first.", "calm"), pos="rena:r"),
    S("close-up of a gold bracelet on a woman's wrist beside a teacup, a tiny engraved star on it, no faces, "
      "{APARTMENT}",
      L(N, "She wore the bracelet. To come and beg me. That's when I finally stopped telling myself things.",
        "quiet, sad")),
    S("only two people: {KAITO_HOME} calm, {RENA_COAT} on the right across the table, her face slowly turning cold, "
      "{APARTMENT}, {SPACE}",
      L("kaito", "If you want to tell the truth, Ms. Kurosawa's office opens at nine. I'll come with you.", "gentle"),
      L("rena", "...You never change, do you. You're so boring, Kaito.", "cold"), pos="rena:r"),
    S("only one person: close-up of {RENA_COAT} standing at the door, looking back with cold eyes, {APARTMENT}",
      L("rena", "You'll count your coins all the way to prison.", "cold, hurt")),
    S("only two people: wide shot of a quiet residential street at night in the rain outside a small apartment "
      "building, on the street below in the rain, {RENA_COAT} on the right walking toward a white sports car parked at "
      "the curb, holding her bag over her head, the whole car fully visible beside her, and across the street "
      "{SHION_COAT} on the left standing still under a black umbrella by a street lamp, watching, wet pavement "
      "reflecting the lamps, {SPACE}",
      L("shion", "(to herself) A brand-new car. On a branch manager's salary.", "cold, thinking"), pos="shion:l"),

    # ---- Shion taken off the case ----
    S("wide shot of a quiet audit office in the morning, {OKUMA} standing at a desk, {SHION} on the left facing him, "
      "{OFFICE}, {SPACE}",
      L("okuma", "Goda filed a complaint. You've met the suspect privately. At night. At a train station.", "stern"),
      L("okuma", "You're off the case, Kurosawa. Friday, Goda gets his promotion and this file closes.", "stern"),
      pos="shion:l"),
    S("only one person: close-up of {SHION} with her jaw tight, {OFFICE}",
      L("shion", "Sir, the badge was borrowed, the timeline doesn't fit, and Goda's girlfriend drives a new car.",
        "controlled"),
      L("okuma", "Then bring me proof the money is in his hands. Not a story. Proof. By Friday.", "hard")),
    S("only one person: close-up of {SHION} alone in the dark office, looking at an old photo of a smiling bank teller "
      "in a frame on her desk, {OFFICE}",
      L("shion", "(to herself) If I'm wrong about him, I'm finished. If I'm right and I stop now... I'm my father's "
                 "boss.", "quiet, thinking")),
    S("only two people: {SHION_COAT} on the left on the station bench, {KAITO_HOME} sitting beside her with a gap "
      "between them, night, {STATION}, {SPACE}",
      L("shion", "I'm suspended from the case. Three days. Thirty million yen in cash, and no way to follow it.",
        "tired"),
      L("kaito", "There is one way. Banks number their money.", "realizing"), pos="shion:l"),

    # ---- Serial numbers ----
    S("only one person: close-up of {KAITO_HOME} flipping the notebook to the back pages, full of neat rows, "
      "{STATION}",
      L("kaito", "On the twelfth, the vault got thirty new bundles of ten-thousand-yen notes. Fresh from the central "
                 "bank.", "focused"),
      L("kaito", "I write down the first and last serial number of every fresh bundle. Every one. For six years.",
        "quiet")),
    S("only one person: close-up of {SHION_COAT} alone on the bench, eyes wide, completely stunned, {STATION}",
      L("shion", "...Why would anyone do that?", "stunned"),
      L("kaito", "In case one day someone asked where the money went.", "simple")),
    S("only two people: {SHION_COAT} on the left laughing for the first time, a small surprised laugh behind her "
      "hand, {KAITO_HOME} blushing, {STATION}, {SPACE}",
      L("shion", "You are the most boring man I've ever met, Mr. Mizushima.", "laughing softly"),
      L("kaito", "...I get that a lot.", "embarrassed"), pos="shion:l"),
    S("only one person: close-up of {SHION_COAT} with a sharp determined look, {STATION}",
      L("shion", "Fresh notes that get spent come back to banks. Every bank scans serial numbers. If they surfaced, "
                 "we'll find where.", "determined")),

    # ---- The car dealer ----
    S("wide shot of a night audit office, {SHION} on the left and {KAITO_HOME} at a desk with two monitors glowing, "
      "piles of files, coffee cups, {OFFICE}, {SPACE}",
      L(N, "We went straight to her office and searched all night. She wasn't allowed on the case. So officially, she "
           "was helping a friend with homework.", "dry, warm"), pos="shion:l"),
    S("only two people: at 3 a.m. in the audit office, {SHION} on the left setting a can of hot coffee next to "
      "{KAITO_HOME}, who is asleep on his notebook, {OFFICE}, {SPACE}",
      L("shion", "(to herself) Three years of handwriting. And it's still neater than mine.", "soft, thinking"),
      L("kaito", "...Nine ten... all correct...", "mumbling, asleep"), pos="shion:l"),
    S("only one person: close-up of {SHION} hiding a small smile behind her hand, {OFFICE}",
      L("shion", "He counts in his sleep. Unbelievable.", "whisper, amused")),
    S("close-up of a computer monitor glowing in a dark office, {W}, a pencil-marked notebook page held up beside it, "
      "no faces, {OFFICE}",
      L("kaito", "There. Eight million yen in our serial range. Deposited Monday by a car dealer in Setagaya.", "excited"),
      L("shion", "And two million from a jewelry store in Ginza. Same day.", "sharp")),
    S("wide shot of a car showroom, {SHION_COAT} on the left showing a document to a nervous dealer in a blazer, "
      "{KAITO_HOME} beside her, {DEALER}, {SPACE}",
      L("guest", "The white sports car? Paid in cash, brand-new notes. The buyer said it was a gift for his... niece.",
        "nervous"),
      L("shion", "Name on the contract?", "cold")),
    S("close-up of a car sales contract on a glass desk, {W}, a signature line at the bottom, and a gold cufflink on "
      "the sleeve in an old photo clipped to it, no faces, {DEALER}",
      L("guest", "Shigeru Goda.", "quiet")),
    S("only two people: {SHION_COAT} on the left and {KAITO_HOME} walking out of the showroom at noon, both "
      "exhausted, Shion holding a folder to her chest, a quiet street, {SPACE}",
      L("shion", "The jewelry store says a man bought a matching set. Cufflinks and a bracelet. Little stars.", "tired"),
      L("kaito", "So her mother does shop where Mr. Goda shops.", "sad, dry"), pos="shion:l"),

    # ---- Friday: the ceremony ----
    S("wide shot of a bank head office hall for an awards ceremony, {GODA} on the stage at the podium smiling, "
      "{OKUMA} beside him with a certificate, rows of staff in suits, {HALL}",
      L(N, "Friday. The regional director ceremony. Three hundred employees. One man smiling.", "tense"),
      L("goda", "Integrity, hard work, honesty. These are the values that brought me here today.", "grand")),
    S("only one person: close-up of {RENA} in the second row in a navy uniform, clapping, the gold bracelet on her "
      "wrist, {HALL}",
      L(N, "Rena sat in the second row. Still wearing the bracelet.", "quiet")),
    S("wide shot of the hall doors opening at the back, {SHION} on the left walking in with a folder, {KAITO_SUIT} "
      "beside her, heads turning, {HALL}, {SPACE}",
      L("shion", "Director Okuma. Before you sign that, you asked me for proof. Here it is.", "cold, clear"),
      pos="shion:l", react="goda:shock:r"),
    S("only one person: close-up of {GODA} at the podium, his smile frozen, {HALL}",
      L("goda", "Kurosawa, you've been removed from this case. And you brought the thief to my ceremony?", "angry"),
      L("goda", "Security!", "loud")),
    S("only two people: {OKUMA} raising a hand to stop security, {SHION} on the left below the stage, {HALL}, "
      "{SPACE}",
      L("okuma", "Wait. I told her Friday. It's Friday. Five minutes, Kurosawa.", "stern"), pos="shion:l"),

    # ---- The proof ----
    S("wide shot of the hall, the big screen behind the stage showing a notebook page and a system log side by "
      "side, {W}, the audience murmuring, {SHION} on the left pointing at it, {HALL}",
      L("shion", "One. Mr. Mizushima's hand count on the fourteenth. Nine ten p.m. Thirty million yen in the vault.",
        "precise"),
      L("shion", "Three years of counts. In pencil. Not one erasure.", "precise"), pos="shion:l"),
    S("wide shot of the hall, the big screen now showing a long train ticket receipt, {W}, {SHION} on the left pointing at "
      "it and {KAITO_SUIT} standing beside her, {HALL}",
      L("shion", "Two. His train card. In at Kichijoji at nine thirty-one, out at Mitaka at nine thirty-five. Station cameras confirm it.",
        "precise"),
      L("shion", "The vault opened at nine forty-two. He was already in another town.", "firm")),
    S("only one person: close-up of {GODA} at the podium recovering with a smug smile, {HALL}",
      L("goda", "A train card proves a CARD went through a gate. He could have handed it to a friend!", "smug")),
    S("wide shot of the hall, the big screen showing a grainy black and white station camera still "
      "of one young man in glasses and a gray vest walking alone through a ticket gate holding a white brochure, "
      "{SHION} and {KAITO_SUIT} below the stage, {HALL}",
      L("kaito", "Then my friend wears my glasses, my coat, and carries a wedding brochure for white orchids I couldn't "
                 "afford.", "calm, dry"),
      L("okuma", "...The face is clear enough for me. Go on, Kurosawa.", "dry")),
    S("only one person: close-up of {TACHI} standing up in the audience, small but brave, {HALL}",
      L("tachi", "Three! I saw who came out of that vault. Nine forty-five. Rena Hoshino. Carrying her shoes so they wouldn't "
                 "click!", "brave, loud")),
    S("only one person: close-up of {RENA} in the audience going white, hiding the bracelet with her other hand, "
      "{HALL}",
      L("rena", "That's... she's old, she's confused...", "panicking")),
    S("wide shot of the hall, the big screen showing a car contract and a jewelry receipt, {W}, the audience in "
      "shock, {SHION} on the left, {HALL}",
      L("shion", "Four. Mr. Mizushima wrote down the serial numbers of every fresh bundle in that vault.", "cold"),
      L("shion", "Eight million came back from a car dealer. Two million from a jewelry store. Both bought by Shigeru "
                 "Goda.", "cold, final"), pos="shion:l"),
    S("only one person: close-up of {GODA} at the podium sweating, gripping it, {HALL}",
      L("goda", "Lies! That notebook is fake! He wrote it after the fact! Anyone can scribble numbers!", "desperate")),
    S("only two people: {KAITO_SUIT} stepping forward and holding up the small black notebook, {GODA} on the stage "
      "above him, {HALL}, {SPACE}",
      L("kaito", "Six years of numbers, sir. In pencil. Head office can test the paper and the graphite.", "calm"),
      L("kaito", "You called me a saint. I'm not. I'm just someone who counts twice.", "calm, firm")),

    # ---- Rena breaks ----
    S("only one person: close-up of {RENA} standing up in tears, pointing at the stage, {HALL}",
      L("rena", "He said Kaito would only be suspended! He said nobody would go to prison! He promised me!",
        "breaking, crying")),
    S("only two people: {GODA} on the stage shouting down at {RENA} on the right in the audience, {HALL}, {SPACE}",
      L("goda", "Shut up, you stupid girl!", "furious"),
      L("rena", "You told me he was boring! You told me nobody listens to boring people!", "screaming"), pos="rena:r"),
    S("wide shot of the hall, two detectives in trench coats walking up onto the stage to {GODA}, {OKUMA} stepping "
      "back, the audience on its feet, {HALL}",
      L("guest", "Shigeru Goda. You're under arrest for embezzlement and fabricating records.", "formal"),
      L("okuma", "Kurosawa. Your suspension is lifted. Effective five minutes ago.", "dry")),

    # ---- Rena's regret ----
    S("only two people: in an empty corridor after the ceremony, {RENA} on the right reaching for {KAITO_SUIT}'s "
      "sleeve, crying, {HQ}, {SPACE}",
      L("rena", "Kaito, please. I was stupid. I'll do anything. The wedding hall is still booked.", "begging"),
      L("kaito", "You already did everything, Rena.", "quiet"), pos="rena:r"),
    S("close-up of a diamond engagement ring being placed gently into a woman's open hand, no faces, {HQ}",
      L("kaito", "Keep the ring. I paid for it honestly. It's the one thing between us that was real.", "soft"),
      L("rena", "...Kaito.", "whisper, crying")),
    S("only one person: close-up of {KAITO_SUIT} walking away down the corridor, not looking back, {HQ}",
      L("kaito", "And cancel the hall. Goda paid for the white orchids, didn't he? I never had eight hundred thousand "
                 "yen. Somebody did.", "quiet")),

    # ---- Salmon onigiri ----
    S("only two people: {MOTHER} standing by the station bench at night holding a cloth-wrapped lunch box, "
      "{KAITO_SUIT} stopping in surprise, {STATION}, {SPACE}",
      L("mother", "Your favorite. Salmon onigiri. I made too many.", "awkward, soft"),
      L("kaito", "Mom...", "surprised")),
    S("only one person: close-up of {MOTHER} crying quietly, {STATION}",
      L("mother", "Your father would have counted twice too. I should have remembered that. I'm sorry, Kaito.",
        "crying")),

    # ---- Epilogue ----
    S("only one person: {GODA_PRISON} in a gray prison uniform sitting on a bench in a small bare cell with bars, "
      "head down",
      L(N, "Goda got six years. The thirty million was traced, every note. He'd also backdated eleven loans to his "
           "own shell company.", "neutral")),
    S("only one person: {RENA_PLAIN} alone at a bus stop in the cold morning, looking down at a folded paper, "
      "a gray winter street",
      L(N, "Rena was dismissed and ordered to repay her share. She's working at a call center in Saitama. Paying it "
           "back. In coins.", "quiet")),
    S("only one person: {TACHI} at her teller window with a big smile, a new plaque on the counter, {BRANCH}",
      L(N, "Mrs. Tachibana was made branch manager. Her first rule: everyone counts twice.", "warm")),

    # ---- Ending: the coin ----
    S("wide shot of the audit office in the afternoon, {SHION} on the left standing at a desk, {KAITO_SUIT} in front "
      "of her holding a box of his things, {OFFICE}, {SPACE}",
      L("shion", "Head office audit has a desk open. It's boring. Lots of counting. Terrible hours.", "dry"),
      L("kaito", "Will I have to count twice?", "smiling"), pos="shion:l"),
    S("only one person: close-up of {SHION} almost smiling, {OFFICE}",
      L("shion", "That's exactly why I want you.", "soft")),
    S("close-up of a single 500-yen coin standing on its edge on a wooden desk next to a silver pen, no faces, "
      "{OFFICE}",
      L("shion", "Mr. Sato came to head office on Monday. Eighty-one years old. He wanted to speak for the teller who "
                 "ran three blocks. He left this.", "warm"),
      L("shion", "I kept it. It's the first thing in this case I believed.", "soft")),
    S("only two people: {KAITO_SUIT} and {SHION} on the left standing by the office window at sunset, both a little "
      "shy, a gap between them, {OFFICE}, {SPACE}",
      L("kaito", "Ms. Kurosawa. Would you have dinner with me? Somewhere cheap. I'll count the change.", "nervous, brave"),
      L("shion", "...Shion. And yes.", "quiet, blushing"), pos="shion:l"),
    S("only one person: close-up of {SHION} blushing and looking away, a tiny smile, {OFFICE}",
      L("shion", "But I'm checking the bill twice.", "flustered, smiling")),
    S("wide shot of a small cheap ramen shop at night, {KAITO_HOME} and {SHION_COAT} on the left side by side at the "
      "counter with bowls of ramen, steam rising, warm light, {SPACE}",
      L(N, "Our first dinner was a ramen shop by the station. Eight hundred yen each.", "warm"),
      L("shion", "This is the most fun I've had in five years. Don't tell anyone at head office.", "quiet, shy"),
      pos="shion:l"),
    S("close-up of a small paper ramen shop receipt on a counter, {W}, two hands both reaching for it at the same "
      "time, no faces, warm light",
      L("kaito", "We counted the change twice. It was correct both times.", "smiling"),
      L("shion", "Of course it was. I was there.", "soft, smug")),

    # ---- Episode 2 door ----
    S("only two people: {OKUMA} at the door of the small ramen shop holding a thin folder, {SHION_COAT} on the left "
      "turning on her stool toward him, warm light, {SPACE}",
      L("okuma", "Kurosawa. One more thing. The branch camera backups from the fourteenth were deleted.", "grave"),
      L("okuma", "Not from the branch. From head office. Goda had help.", "grave"), pos="shion:l",
      react="kaito:shock:r"),
    S("only one person: close-up of {KAITO_HOME} alone at the ramen counter pulling out his notebook and opening "
      "it, serious, warm light",
      L("kaito", "Then I'll need a new notebook.", "quiet, determined")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "A pencil, a train ticket, and six years of serial numbers! Honest people really do win! Did you cheer?",
        "excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Who deleted those camera files? Comment KAGAMI for episode two!", "energetic, playful")),
]

assert sorted(USED_TRANSITIONS) == sorted(x[0] for x in TRANSITIONS), \
    set(x[0] for x in TRANSITIONS) - set(USED_TRANSITIONS)

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Fiancée Framed Me for Stealing 30 Million Yen to Cover Her Affair... the Ice-Cold Auditor Was the "
              "Only One Who Believed Me | Manga Dub"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "kaito", "shion", "rena", "goda", "tachi", "mother", "okuma", "guest",
                             "oldman"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character.
    "characters": {REFS[k]: PORTRAIT.format(who=C[k]) for k in C if "_" not in k},
    "music": {"sound": "music_strategy", "volume": 0.03},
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
