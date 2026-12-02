"""Builds script.json for TONARI ("next door"), a ~11-minute "manga dub" rom-com with a betrayal twist (16:9),
episode 1.

Run: python3 projects/manga/tonari/build.py
Original story and characters (the channel owner's pick, PITCHES.md #18). Male lead, told by Sosuke. Three years ago
Sosuke Arima (29) waited at the altar and his bride, Karen Shiraishi, never came: only a text, "I'm sorry." Now he's
six months married to fiery, cute Nao (27), and the new neighbor on the 30th floor, sharing their balcony wall, is
Karen, glamorous and back from Paris. The two women hate each other on sight, and it only gets worse: a doorway
stare-down, the elevator, a balcony yoga war, the last box of strawberries, a bento war at his office, a rooftop pool
brawl, a festival face-off in yukata.
Twists: (1) three years ago Karen got a text from Sosuke's phone at 9:02 on the wedding morning: "Don't come. I never
loved you." He never sent it; at 9:02 his best friend Junpei was holding his phone; (2) Junpei is now sending Nao
photos of Sosuke and Karen, cut so they look like an affair, taken from Junpei's spare key to the apartment; (3) he
did it all because he wanted Karen for himself, and she turned him down in Paris. Nao and Karen work it out at the same
moment, team up for one night and trap him on the roof; he confesses on Nao's phone. Sosuke takes back the key.
Ending: Sosuke chooses Nao, but Karen isn't giving up: she declares she'll make him hers, and the two women end nose
to nose, chest to chest, Sosuke sighing between them.
Episode 2 door: Karen bought Sosuke's design company. "Your new president starts Monday."
Adult cast only (27-75). Glamorous and spicy but YouTube-safe: stylish outfits, a little skin at most (shoulders,
collarbone, modest necklines), nothing explicit, no kisses. Sosuke stays loyal to his wife.
Format: one illustrated panel per beat, the story told almost entirely in oval speech bubbles (Sosuke's thoughts too;
narration only for three short time cards), blue words for male speakers, pink for female ones, every line acted
with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

SOSUKE_FACE = ("a tall 29-year-old Japanese man with neat short dark brown hair, black-rimmed glasses, gentle tired "
               "dark eyes and a kind handsome face")
NAO_FACE = ("a cute 27-year-old Japanese woman with fluffy shoulder-length light brown hair with a small braid on one "
            "side, big round brown eyes, a fiery expression and a curvy hourglass figure")
KAREN_FACE = ("a glamorous 29-year-old Japanese woman with long sleek jet-black hair and straight bangs, sharp "
              "cat-like dark eyes with long lashes, red lipstick, a small beauty mark beside her lips and a curvy "
              "figure")
C = {
    "SOSUKE": f"Sosuke ({SOSUKE_FACE}, wearing a navy suit, a white shirt and a light gray tie)",
    "SOSUKE_HOME": f"Sosuke ({SOSUKE_FACE}, wearing a soft gray sweater and dark trousers)",
    "SOSUKE_TUX": f"Sosuke ({SOSUKE_FACE}, wearing a white wedding tuxedo with a white rose on the lapel)",
    "SOSUKE_YUKATA": f"Sosuke ({SOSUKE_FACE}, wearing a dark navy yukata)",
    "NAO": f"Nao ({NAO_FACE}, wearing a fitted yellow knit sweater and fitted blue jeans)",
    "NAO_YOGA": f"Nao ({NAO_FACE}, wearing a fitted pink long-sleeved yoga top and black yoga leggings)",
    "NAO_CUTE": (f"Nao ({NAO_FACE}, wearing an oversized cream knit sweater slipping off one shoulder and short "
                 "denim shorts)"),
    "NAO_PARTY": (f"Nao ({NAO_FACE}, wearing a fitted red off-the-shoulder knee-length cocktail dress showing her "
                  "shoulders and collarbone, a modest neckline)"),
    "NAO_YUKATA": f"Nao ({NAO_FACE}, her hair up, wearing a red yukata with a goldfish pattern and a yellow obi)",
    "KAREN": (f"Karen ({KAREN_FACE}, wearing a fitted white knee-length knit dress with a wide neckline showing her "
              "collarbone, a modest neckline, and a long camel coat over her shoulders)"),
    "KAREN_ROBE": (f"Karen ({KAREN_FACE}, her hair loose, wearing a long black silk robe tied at the waist that reaches "
                   "her ankles)"),
    "KAREN_YOGA": f"Karen ({KAREN_FACE}, wearing a fitted black sleeveless sports top and black yoga leggings)",
    "KAREN_PARTY": (f"Karen ({KAREN_FACE}, wearing a long black off-the-shoulder evening dress with a high slit up "
                    "one side showing her leg, a modest neckline showing her shoulders and collarbone)"),
    "KAREN_YUKATA": (f"Karen ({KAREN_FACE}, her hair up with a silver hairpin, wearing a black yukata with a purple "
                     "iris pattern and a purple obi)"),
    "KAREN_BRIDE": (f"Karen ({KAREN_FACE}, her hair up, wearing a white wedding dress with long lace sleeves and a high "
                    "neckline lined with solid white fabric, a veil)"),
    "JUNPEI": ("Junpei (a 29-year-old Japanese man with messy light brown hair, a small silver earring, a big easy "
               "grin and friendly narrow eyes, wearing a beige jacket over a black T-shirt)"),
    "JUNPEI_SUIT": ("Junpei (a 29-year-old Japanese man with messy light brown hair, a small silver earring, a big "
                    "easy grin and friendly narrow eyes, wearing a gray suit with a white flower on the lapel)"),
    "KINU": ("Mrs. Kinu (a tiny 75-year-old Japanese woman with a curly lilac-dyed perm, round glasses and a nosy "
             "delighted grin, wearing a purple cardigan and holding small opera glasses)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {BALCONY} etc. in the prompts
P = {
    "TOWER": "a tall modern glass apartment tower in Tokyo against a blue sky",
    "HALLWAY": "in the bright carpeted 30th-floor hallway of a luxury apartment tower, two front doors side by side",
    "APT": ("in a cozy modern apartment living room with a gray sofa, plants, framed wedding photo on a shelf and "
            "big windows over Tokyo"),
    "KITCHEN": "in a small bright apartment kitchen in the morning, sunlight, a frying pan on the stove",
    "BALCONY": ("on two side-by-side apartment balconies on the 30th floor, separated only by a thin white partition "
                "panel, the Tokyo skyline behind, morning sunlight"),
    "ELEVATOR": "inside a mirrored luxury apartment elevator with gold buttons",
    "LOBBY": "in a marble apartment tower lobby with a concierge desk and tall plants",
    "SUPERMARKET": "in a bright supermarket fruit section, shelves of fruit, price tags",
    "OFFICE": "in a bright modern design office with drafting tables, models of houses and big windows",
    "POOL": ("at a rooftop pool party at night on top of an apartment tower, glowing blue pool water, string lights, "
             "guests in party clothes, the Tokyo skyline"),
    "FESTIVAL": ("at a busy summer night festival, rows of food stalls with red paper lanterns, crowds in yukata, "
                 "fireworks in the distance"),
    "CHAPEL": "in a white wedding chapel with tall windows and white flowers, empty guest pews",
    "GROOM_ROOM": "in a small groom's waiting room at a wedding chapel, a mirror, a chair and white flowers",
    "PARIS": "on a rainy evening street in Paris, warm cafe lights, the Eiffel Tower in the distance",
    "BAR": "in a dim stylish bar at night, a long wooden counter, warm lights, bottles on shelves",
    "STAIRS": "in a quiet concrete emergency stairwell in an apartment tower at night, a green exit sign",
}
GUESTS = "guests in stylish party clothes"
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Sosuke telling the story (3 time cards)
    "sosuke": "cjVigY5qzO86Huf0OWal",     # Eric: calm, kind, tired
    "nao": "cgSgspJ2msm6clMCkdW9",        # Jessica: bright, fiery, jealous
    "karen": "pFZP5JQG7iQjIQuC4Bku",      # Lily: cool, low, elegant
    "junpei": "iP95p4xoKVk53GoZ742B",     # Chris: easy charm (the best friend)
    "kinu": "vFLqXa8bgbofGarf6fZh",       # Grandma: the nosy neighbor
    "officiant": "onwK4e9ZLuTAKqWW03F9",  # Daniel
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: a party guest
    "guest2": "FGY2WhTYpPnrIDTdsKH5",     # Laura: a party guest / office worker
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["sosuke", "junpei", "officiant", "guest"]
FEMALE = ["nao", "karen", "kinu", "guest2", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "sosuke": "am_michael", "nao": "af_nicole", "karen": "af_bella",
          "junpei": "am_puck", "kinu": "bf_isabella", "officiant": "am_eric", "guest": "am_eric",
          "guest2": "bf_isabella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="nao:l,karen:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P, GUESTS=GUESTS) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the festival ----
    S("{NAO_YUKATA} and {KAREN_YUKATA} standing nose to nose in the middle of a crowded festival street, glaring, "
      "sparks between their eyes, the crowd stepping back, {FESTIVAL}",
      L("nao", "Back off. He's my husband.", "low, fierce"),
      L("karen", "He was my fiancé first, sweetie.", "cool, mocking"),
      pos="nao:l,karen:r"),
    S("only one person: close-up of {KAREN_YUKATA} with a slow dangerous smile, red lanterns behind her, {FESTIVAL}",
      L("karen", "And I always finish what I start.", "purring, dangerous")),
    S("only one person: close-up of {NAO_YUKATA} with blazing eyes and clenched teeth, {FESTIVAL}",
      L("nao", "Try it. I dare you.", "growling")),
    S("only one person: {SOSUKE_YUKATA} standing frozen in the crowd holding two candy apples, sweating, "
      "{FESTIVAL}",
      L("sosuke", "My wife. My ex-fiancée. And me, holding candy apples.", "thinking, under his breath, dazed")),
    S("only one person: {SOSUKE_YUKATA} looking up at the fireworks with a tired sigh, {FESTIVAL}",
      L("sosuke", "To understand how it got this bad... you need to know about the wedding that never happened.",
        "thinking, under his breath, wry")),

    # ---- The wedding that never happened ----
    S("a wide view of {CHAPEL} with only a few guests whispering in the pews, morning light",
      L(N, "Three years earlier.", "calm, low")),
    S("only one person: {SOSUKE_TUX} sitting in a chair checking the time on his watch with a nervous smile, "
      "{GROOM_ROOM}",
      L("sosuke", "Junpei, hold my phone. If I check it one more time, I'll throw up.", "nervous, laughing")),
    S("only one person: {JUNPEI_SUIT} catching a smartphone in one hand with a big grin, {GROOM_ROOM}",
      L("junpei", "Relax, groom. I've got it. I've got everything.", "cheerful, easy")),
    S("only one person: {SOSUKE_TUX} standing alone at the altar looking toward the closed chapel doors, {CHAPEL}",
      L("sosuke", "Ten o'clock. Ten thirty. Eleven.", "thinking, under his breath, hollow")),
    S("close-up of a smartphone screen in a man's hand showing an empty message thread, in a chapel",
      L("sosuke", "Not one message. Not one call. Her phone was switched off.", "thinking, under his breath, broken")),
    S("only one person: {SOSUKE_TUX} sitting alone on the altar steps with his head down, white petals on the "
      "floor, {CHAPEL}",
      L("sosuke", "No call. No reason. She just... vanished.", "thinking, under his breath, numb")),
    S("{JUNPEI_SUIT} sitting beside {SOSUKE_TUX} on the altar steps with an arm around his shoulders, {CHAPEL}",
      L("junpei", "I heard she got on a plane to Paris this morning. Forget her, man. I'm here.", "soft, sympathetic")),

    # ---- Nao ----
    S("a wide view of {TOWER}, a sunny morning",
      L(N, "Three years later.", "calm, warm")),
    S("only one person: {NAO} flipping a pancake high in the air with a big proud grin, {KITCHEN}",
      L("nao", "Good morning, husband! Today's pancake is shaped like your face!", "bright, bubbly")),
    S("only one person: {SOSUKE_HOME} holding a plate with a lumpy pancake and smiling helplessly, {KITCHEN}",
      L("sosuke", "It has... three eyes.", "gentle, amused")),
    S("only one person: {NAO} pointing her spatula at him with puffed cheeks, {KITCHEN}",
      L("nao", "That's your glasses! Eat it with love!", "pouting, playful")),
    S("{NAO} sitting beside {SOSUKE_HOME} on the sofa, leaning her head on his shoulder, {APT}",
      L("sosuke", "Nao. Six months married. She glued my heart back together and never asked what broke it.",
        "thinking, under his breath, warm")),
    S("{JUNPEI} sitting at a small dinner table raising a glass of beer with a big grin, {NAO} laughing beside "
      "him, {APT}",
      L("junpei", "To the happiest couple in Tokyo! I introduced them, you know. You're welcome.", "loud, cheerful")),
    S("only one person: {JUNPEI} winking and dangling a small key on his finger, {APT}",
      L("junpei", "And I still have the spare key. For emergencies. Like when you run out of beer.", "teasing")),
    S("only one person: {SOSUKE_HOME} smiling and shaking his head, {APT}",
      L("sosuke", "Junpei. My best friend since we were nine. When my life fell apart, he picked up every piece.",
        "thinking, under his breath, fond")),
    S("close-up of a front door with a smart doorbell screen glowing, in a bright apartment hallway",
      L("nao", "Ooh, the new neighbor! Let's be nice, okay?", "excited, off-screen")),
    S("only one person: {KAREN} standing at an apartment door holding an elegant gift box, a cool smile, "
      "{HALLWAY}",
      L("karen", "Hello. I just moved in next door. I'm Karen Shiraishi.", "smooth, polite")),
    S("only one person: {SOSUKE_HOME} frozen in the doorway behind his wife, his face going pale, {HALLWAY}",
      L("sosuke", "Karen.", "barely a whisper")),
    S("only one person: {KAREN} with wide eyes, the gift box slipping in her hands, {HALLWAY}",
      L("karen", "...Sosuke?", "shocked, quiet")),
    S("only one person: {NAO} looking between two people with a big smile that slowly freezes, {HALLWAY}",
      L("nao", "You two... know each other?", "sweet, suspicious")),
    S("only one person: {KAREN} recovering with a slow smile, tucking her hair behind her ear, {HALLWAY}",
      L("karen", "Oh, we know each other very well. I almost married him.", "silky, cruel")),
    S("{KAREN} stepping close to {SOSUKE_HOME} in the doorway and straightening his collar with one finger, "
      "smiling up at him through her lashes, {HALLWAY}",
      L("karen", "You still look so cute when you're nervous.", "low, purring")),
    S("only one person: close-up of {SOSUKE_HOME} with a bright red face, his glasses fogging up, steam puffing "
      "from his head, comic anime style, {HALLWAY}",
      L("sosuke", "I-I'm not nervous. It's warm. The hallway is warm.", "flustered, stammering")),
    S("{NAO} stepping between {KAREN} and the door, the two women standing chest to chest and nose to nose, "
      "glaring, sparks flying between their eyes, comic anime style, {HALLWAY}",
      L("nao", "Almost. What a sad little word.", "sweet, deadly"),
      L("karen", "Mm. Cute. Your wife bites.", "amused, cold"),
      pos="nao:l,karen:r"),
    S("only one person: close-up of {NAO} pressing forward with a sweet smile and murderous eyes, {HALLWAY}",
      L("nao", "Thanks for the gift. Touch my husband's collar again and I'll gift-wrap you.", "sugary, vicious")),

    # ---- The war begins ----
    S("{NAO} and {KAREN} standing shoulder to shoulder in an elevator, both staring straight ahead with icy faces, "
      "their reflections glaring in the mirrors, {ELEVATOR}",
      L("sosuke", "Day one. The elevator. Thirty floors of silence.", "thinking, under his breath, dread")),
    S("only one person: {KAREN} pressing the elevator button with one red fingernail, {ELEVATOR}",
      L("karen", "Your husband still hums when he's nervous. Does he do that with you?", "casual, sharp")),
    S("only one person: {NAO} smiling with a twitching eyebrow, {ELEVATOR}",
      L("nao", "He hums when he's happy. You wouldn't know.", "sugary, vicious")),
    S("{KAREN} leaning close to the ear of {SOSUKE} in the elevator and whispering, his face turning red, "
      "{ELEVATOR}",
      L("karen", "You still wear the cologne I picked for you.", "whispering, sultry")),
    S("{NAO} squeezing in between {SOSUKE} and {KAREN} and hugging her husband's arm tightly against herself, "
      "glaring, {ELEVATOR}",
      L("nao", "It's MY cologne now. I bought him a new bottle. Two bottles.", "fierce, possessive")),
    S("only one person: {KINU} in the corner of an elevator watching through tiny opera glasses with delight, "
      "{ELEVATOR}",
      L("kinu", "Oh my. Oh my my my. This building just got interesting.", "delighted, whispering")),
    S("{NAO_YOGA} on one balcony doing a yoga pose, {KAREN_YOGA} on the next balcony doing a higher pose, a thin "
      "partition between them, {BALCONY}",
      L("sosuke", "Day three. The balcony yoga war.", "thinking, under his breath, weary")),
    S("only one person: {NAO_YOGA} balancing on one leg in tree pose with a fierce look, {BALCONY}",
      L("nao", "Tree pose. Thirty minutes. Easy.", "strained, proud")),
    S("only one person: {KAREN_YOGA} doing a perfect deep backbend with a smug face, {BALCONY}",
      L("karen", "Cute tree. Mine bends.", "smug, breezy")),
    S("{NAO_YOGA} and {KAREN_YOGA} leaning over the balcony partition, faces inches apart, glaring, {BALCONY}",
      L("nao", "Show-off.", "hissing"),
      L("karen", "Thank you.", "smug"),
      pos="nao:l,karen:r"),
    S("only one person: {SOSUKE_HOME} peeking out from the balcony door with a coffee mug, {BALCONY}",
      L("sosuke", "Good morning, ladies?", "nervous, polite")),
    S("only one person: {KAREN_YOGA} stretching her arms over her head on her balcony with a sweet smile, "
      "{BALCONY}",
      L("karen", "Sosuke, my back is so stiff. Could you help me stretch? Like old times?", "sweet, sultry")),
    S("only one person: {SOSUKE_HOME} choking on his coffee, his face bright red, comic anime style, {BALCONY}",
      L("sosuke", "Old times were... a long time ago!", "coughing, flustered")),
    S("{NAO_YOGA} hugging {SOSUKE_HOME} tightly from behind and dragging him backward toward the door, glaring "
      "over his shoulder, {BALCONY}",
      L("nao", "He only stretches with his WIFE.", "growling, possessive")),
    S("{NAO_YOGA} and {KAREN_YOGA} both turning at the same time and pointing at the balcony door, {BALCONY}",
      L("nao", "STAY INSIDE!", "shouting"),
      L("karen", "Stay inside, darling.", "cool, at the same time"),
      pos="nao:l,karen:r"),
    S("{NAO} and {KAREN} both grabbing the same last box of strawberries from opposite sides, {SUPERMARKET}",
      L("sosuke", "Day five. The last box of strawberries.", "thinking, under his breath, flat")),
    S("{NAO} and {KAREN} pulling a box of strawberries back and forth, shoppers staring, {SUPERMARKET}",
      L("nao", "I touched it first!", "fierce"),
      L("karen", "You touched it. I'm buying it.", "cold, calm"),
      pos="nao:l,karen:r"),
    S("only one person: {KINU} with a shopping basket cheering behind a fruit stand, {SUPERMARKET}",
      L("kinu", "Pull, young lady! Pull with your hips!", "cheering, excited")),
    S("strawberries flying up in the air above a supermarket aisle as a box bursts open, comic anime style, "
      "{SUPERMARKET}",
      L("guest2", "My strawberries!", "wailing, off-screen")),
    S("only one person: {SOSUKE} at his desk staring at two bento boxes placed side by side, {OFFICE}",
      L("sosuke", "Day eight. Two bentos on my desk. No names. I knew anyway.", "thinking, under his breath, dazed")),
    S("close-up of two open bento boxes, one with cute hand-made rice shaped like a heart, one an elegant "
      "restaurant-style box with sushi and a red flower",
      L("guest2", "Arima-san, which one are you going to eat?", "curious, teasing")),
    S("only one person: {SOSUKE} eating from both bento boxes at once with a desperate face, comic anime style, "
      "{OFFICE}",
      L("sosuke", "Both. I'm eating both. I want to live.", "panicked, mumbling")),
    S("only one person: {KAREN_ROBE} leaning against an apartment doorframe late at night holding an empty cup, "
      "with a slow smile, {HALLWAY}",
      L("karen", "Sorry to bother you so late. Can I borrow some sugar?", "low, sweet, sultry")),
    S("only one person: {SOSUKE_HOME} holding a sugar jar in the doorway, staring at the ceiling with a red face, "
      "comic anime style, {HALLWAY}",
      L("sosuke", "Look at the ceiling. Look at the ceiling. The ceiling is very interesting.",
        "thinking, panicking")),
    S("only one person: {KAREN_ROBE} stepping closer and tracing a finger along the sugar jar, {HALLWAY}",
      L("karen", "You used to make me tea with three sugars at midnight. Remember?", "soft, teasing")),
    S("{NAO_CUTE} appearing behind {SOSUKE_HOME}, snatching the sugar jar out of his hands with a dark smile, "
      "{HALLWAY}",
      L("nao", "We're out of sugar. Forever. Good night!", "sweet, deadly")),
    S("an apartment front door slamming shut in the face of {KAREN_ROBE}, comic anime style, {HALLWAY}",
      L("kinu", "Ooh. Round six to the wife.", "whispering, off-screen, delighted")),
    S("only one person: {NAO_CUTE} standing in front of the sofa with her hands on her hips and a determined "
      "pout, {APT}",
      L("nao", "So that's how it is. Fine. Two can play.", "determined, fired up")),
    S("{NAO_CUTE} sitting sideways on the lap of {SOSUKE_HOME} on the sofa, her arms around his neck, looking "
      "into his eyes, {APT}",
      L("nao", "Husband. Look at me. Only me.", "soft, sultry, a little shy")),
    S("only one person: close-up of {SOSUKE_HOME} with a bright red face and spinning eyes, comic anime style, "
      "{APT}",
      L("sosuke", "I-I always look at you! You're my wife!", "flustered, squeaking")),
    S("only one person: close-up of {NAO_CUTE} with a pout and pink cheeks, {APT}",
      L("nao", "Then look MORE. She doesn't get one single glance.", "pouting, fierce")),
    S("a meeting room in an apartment tower with rows of chairs full of residents, a small podium at the front, "
      "{NAO} and {KAREN} standing on either side of it",
      L("kinu", "Day ten! The election for building association president! Two candidates!", "announcer, thrilled")),
    S("only one person: {NAO} at a podium waving her fist, {LOBBY}",
      L("nao", "I promise a cleaner lobby, a quieter gym, and NO yoga on shared balconies!", "fiery, campaigning")),
    S("only one person: {KAREN} at a podium with a calm smile, flipping her hair, {LOBBY}",
      L("karen", "I promise to pay for a new rooftop pool. Out of my own pocket.", "smooth, confident")),
    S("residents in rows of chairs cheering and clapping, comic anime style, {LOBBY}",
      L("guest", "A new pool?! Karen! Karen! Karen!", "chanting")),
    S("only one person: {NAO} gripping the podium so hard it creaks, a vein on her forehead, comic anime style, "
      "{LOBBY}",
      L("nao", "You can't BUY a building!", "outraged")),
    S("only one person: {KAREN} examining her red fingernails with a tiny smirk, {LOBBY}",
      L("karen", "Watch me.", "bored, wicked")),
    S("{NAO} and {KAREN} meeting in front of the podium, nose to nose, both gripping the same microphone, {LOBBY}",
      L("nao", "Let go of the mic.", "through her teeth"),
      L("karen", "You let go of the mic.", "through her teeth"),
      pos="nao:l,karen:r"),
    S("only one person: {SOSUKE_HOME} sinking low in a chair in the back row, covering his face with a pamphlet, "
      "{LOBBY}",
      L("sosuke", "Karen won by four votes. Nao didn't speak to the doorman for a week.",
        "thinking, under his breath, weary")),

    # ---- The anniversary dinner ----
    S("{NAO_PARTY} and {SOSUKE} sitting at a candlelit table in an elegant restaurant, Nao beaming",
      L("nao", "Six months! Happy anniversary, husband. No neighbors. No exes. Just us.", "happy, sweet")),
    S("only one person: {KAREN_PARTY} being seated at the very next table with a gracious smile, an elegant "
      "candlelit restaurant",
      L("karen", "What a coincidence.", "sweet, innocent")),
    S("only one person: {JUNPEI} sitting at a candlelit restaurant table across from an empty chair, waving with a "
      "grin",
      L("junpei", "Small world! Karen called, I said I knew the best place in town!", "cheerful, oblivious")),
    S("only one person: {NAO_PARTY} cutting a steak with tiny furious strokes, the knife screeching on the plate, "
      "an elegant candlelit restaurant",
      L("nao", "Coincidence. Sure.", "muttering, seething")),
    S("{NAO_PARTY} and {KAREN_PARTY} at neighboring tables raising their wine glasses toward each other at the "
      "same moment, eyes locked, an elegant candlelit restaurant",
      L("karen", "To old love.", "silky"),
      L("nao", "To new love.", "sharp"),
      pos="karen:l,nao:r"),
    S("close-up of two wine glasses clinking so hard that a crack runs down one of them, red wine dripping, "
      "comic anime style",
      L("sosuke", "That was a forty-thousand-yen glass.", "thinking, under his breath, dying inside")),
    S("only one person: {JUNPEI} leaning close to whisper with a worried face, an elegant candlelit restaurant",
      L("junpei", "Nao. Be careful with Karen. She always gets what she wants. Always.", "low, concerned")),

    # ---- The rooftop pool ----
    S("a wide view of {POOL}, {GUESTS} laughing",
      L("guest", "The tower's summer pool party! Free drinks!", "cheerful")),
    S("only one person: {KAREN_PARTY} walking out onto the rooftop with every head turning, {POOL}",
      L("kinu", "Oh my. The ex wore black. That's a declaration of war.", "whispering, thrilled")),
    S("only one person: {NAO_PARTY} stepping out in red with her chin up and fire in her eyes, {POOL}",
      L("kinu", "And the wife wore red! Somebody get me a chair!", "whispering, ecstatic")),
    S("{KAREN_PARTY} resting a hand on the arm of {SOSUKE} with a sweet smile, {POOL}",
      L("karen", "Remember our first date, Sosuke? You spilled coffee on my shoes and apologized for an hour.",
        "soft, nostalgic, deliberate")),
    S("{KAREN_PARTY} leaning in close and brushing a bit of cake off the cheek of {SOSUKE} with her thumb, "
      "smiling, {POOL}",
      L("karen", "Still a messy eater. Some things never change.", "soft, sultry")),
    S("only one person: {SOSUKE} stepping back with a red face and an awkward smile, {POOL}",
      L("sosuke", "Karen. Please. Not here.", "flustered, low")),
    S("only one person: {NAO_PARTY} walking up with a glass of red juice and a terrifying smile, {POOL}",
      L("nao", "Oh, coffee on shoes? Like this?", "sweet, dangerous")),
    S("{NAO_PARTY} flicking a glass of red juice onto the black dress of {KAREN_PARTY}, guests gasping, {POOL}",
      L("guest2", "She did NOT!", "gasping")),
    S("only one person: {KAREN_PARTY} looking down at her wet dress, then up with a slow icy smile, {POOL}",
      L("karen", "That was silk.", "very quiet, deadly")),
    S("{NAO_PARTY} and {KAREN_PARTY} standing chest to chest at the edge of the pool, nose to nose, glaring, a "
      "lightning bolt effect between their eyes, comic anime style, {POOL}",
      L("karen", "You're lucky I like this building.", "hissing"),
      L("nao", "You're lucky I like this dress.", "hissing back"),
      pos="nao:l,karen:r"),
    S("{NAO_PARTY} and {KAREN_PARTY} both pushing each other's shoulders at the same moment, both tipping backward "
      "toward the pool, comic anime style, {POOL}",
      L("sosuke", "Wait, wait, the pool!", "panicking")),
    S("a huge splash of blue water at a rooftop pool at night, guests leaping back, comic anime style, {POOL}",
      L("kinu", "BOTH OF THEM! Best party in twenty years!", "cackling with joy")),
    S("{NAO_PARTY} and {KAREN_PARTY} standing waist-deep in the pool, soaked, hair dripping, still glaring at each "
      "other, {POOL}",
      L("nao", "This isn't over.", "spitting water, furious"),
      L("karen", "Sweetie, it hasn't started.", "dripping, cold"),
      pos="nao:l,karen:r"),
    S("only one person: {KAREN} alone in a dark walk-in closet at night, touching a white wedding dress in a "
      "garment bag, her face sad, elegant apartment",
      L("karen", "Three years, and I still couldn't throw it away.", "thinking, whispering, bitter")),
    S("only one person: {KAREN_BRIDE} sitting on a hotel bed on her wedding morning staring at a phone, her face "
      "crumbling, morning light",
      L("karen", "'Don't come. I never loved you.' I read it a hundred times.", "thinking, whispering, broken")),
    S("only one person: {KAREN} standing alone in the rain without an umbrella, mascara running, {PARIS}",
      L("karen", "So I ran as far as I could. Paris. And then...", "thinking, whispering, hollow")),
    S("{JUNPEI} holding an umbrella over {KAREN} on a rainy street, smiling gently, {PARIS}",
      L("junpei", "Sosuke never loved you, Karen. But I always did.", "soft, tender")),
    S("only one person: {KAREN} pushing an umbrella away and walking off into the rain, {PARIS}",
      L("karen", "I said no. I never understood why he flew all that way just to tell me that.",
        "thinking, whispering, cold")),

    # ---- The photos ----
    S("only one person: {NAO} sitting on the sofa at night staring at her phone, her face going white, {APT}",
      L("nao", "An unknown number. Photos.", "thinking, whispering, uneasy")),
    S("close-up of a smartphone screen showing an anime photo of a man in glasses and a woman with long black hair "
      "standing close together in a hallway",
      L("nao", "'Your husband and his ex. Last night. Ask him where he was.'", "reading, shaking")),
    S("only one person: {NAO} throwing a sofa cushion at the door with tears in her eyes, {APT}",
      L("nao", "You said you were working late!", "hurt, shouting")),
    S("only one person: {SOSUKE_HOME} standing in the living room holding up both hands, shocked, {APT}",
      L("sosuke", "She stopped me in the hallway for ten seconds! That's all!", "desperate, honest")),
    S("only one person: {NAO} turning her back with her arms tightly crossed, {APT}",
      L("nao", "Then why does it look like THAT?!", "crying, angry")),
    S("only one person: {JUNPEI} sitting at a bar counter with a drink, smiling warmly at his phone, {BAR}",
      L("junpei", "Nao? It's Junpei. He told me you two fought. Want to talk? I'm always here for you.",
        "soft, caring")),

    # ---- Karen's side ----
    S("only one person: {KAREN} standing in a dark stairwell with her arms crossed and wet eyes, {STAIRS}",
      L("karen", "Why did you send it, Sosuke?", "low, shaking")),
    S("only one person: {SOSUKE_HOME} on the stairs looking confused, {STAIRS}",
      L("sosuke", "Send what?", "confused")),
    S("close-up of an old smartphone screen held out in a woman's hand with red nails, a message bubble on it",
      L("karen", "'Don't come. I never loved you.' 9:02 a.m. On our wedding day. From your phone.", "cold, trembling")),
    S("only one person: close-up of {SOSUKE_HOME} staring at a phone screen, stunned, {STAIRS}",
      L("sosuke", "I never wrote that. Karen, I waited at that altar until the lights went out.", "stunned, quiet")),
    S("only one person: {KAREN} laughing bitterly, a tear on her cheek, {STAIRS}",
      L("karen", "Three years in Paris I believed it. Don't you DARE make me doubt it now.", "bitter, furious")),
    S("only one person: {KAREN} walking up the stairs away from him, not looking back, {STAIRS}",
      L("karen", "And tell your little wife: the next time she touches my dress, I touch something of hers.",
        "icy, threatening")),
    S("only one person: {SOSUKE_HOME} alone on the stairs, staring at nothing, {STAIRS}",
      L("sosuke", "9:02. Where was I at 9:02?", "thinking, under his breath, puzzled")),

    # ---- The festival ----
    S("a wide view of {FESTIVAL}, red lanterns glowing",
      L(N, "The summer festival.", "calm, low")),
    S("{NAO_YUKATA} and {KAREN_YUKATA} both reaching for the same goldfish scoop at a goldfish stall, {FESTIVAL}",
      L("nao", "Of course it's you.", "flat, irritated"),
      L("karen", "Of course it's me.", "cool, amused"),
      pos="nao:l,karen:r"),
    S("{NAO_YUKATA} and {KAREN_YUKATA} crouching at a goldfish pool racing to scoop fish, water splashing, "
      "comic anime style, {FESTIVAL}",
      L("kinu", "Three fish! Four fish! The ex is pulling ahead!", "commentating, excited")),
    S("{NAO_YUKATA} and {KAREN_YUKATA} standing nose to nose in the middle of the festival street, glaring, the "
      "crowd parting, {FESTIVAL}",
      L("nao", "Back off. He's my husband.", "low, fierce"),
      L("karen", "He was my fiancé first, sweetie.", "cool, mocking"),
      pos="nao:l,karen:r"),
    S("only one person: {NAO_YUKATA} raising her hand to slap, her eyes blazing, {FESTIVAL}",
      L("nao", "You ran away from him! You don't get to come back now!", "furious, shouting")),
    S("only one person: {KAREN_YUKATA} catching a hand by the wrist in mid-air, her eyes cold and wet, {FESTIVAL}",
      L("karen", "I didn't run. He threw me away. Ask him.", "quiet, shaking")),
    S("only one person: {NAO_YUKATA} freezing, her anger cracking into confusion, {FESTIVAL}",
      L("nao", "...What?", "thrown, quiet")),
    S("only one person: {SOSUKE_YUKATA} pushing through the crowd, {FESTIVAL}",
      L("sosuke", "Nao! Karen! Both of you, stop!", "shouting")),
    S("{NAO_YUKATA} and {KAREN_YUKATA} turning away from each other and walking off in opposite directions, "
      "{FESTIVAL}",
      L("nao", "Don't talk to me!", "crying, angry"),
      L("karen", "Don't follow me.", "cold, hurt")),
    S("only one person: {SOSUKE_YUKATA} standing alone between the stalls holding two candy apples, fireworks "
      "behind him, {FESTIVAL}",
      L("sosuke", "Two women who hate each other. And both of them hurt by someone they couldn't see.",
        "thinking, under his breath, heavy")),
    S("{JUNPEI} sitting next to {NAO} on the sofa handing her a tissue box, {APT}",
      L("junpei", "Leave him, Nao. You deserve someone who only looks at you.", "gentle, warm")),
    S("only one person: {NAO} pulling away with a tissue, her face confused and uneasy, {APT}",
      L("nao", "Junpei... he's your best friend.", "quiet, uneasy")),
    S("only one person: {JUNPEI} smiling as he stands up to leave, his eyes not smiling, {APT}",
      L("junpei", "I'm just saying what everyone's thinking.", "light, cold underneath")),

    # ---- 9:02 ----
    S("only one person: {SOSUKE_HOME} at night scrolling through old wedding photos on a laptop, {APT}",
      L("sosuke", "The wedding photos. The groom's room. 9:00. 9:05.", "thinking, under his breath, focused")),
    S("close-up of a laptop screen showing an anime photo of a groom in a white tuxedo laughing, and behind him a "
      "man with light brown hair looking down at a phone",
      L("sosuke", "9:02. I'm fixing my tie. And Junpei is holding my phone.", "thinking, under his breath, cold")),
    S("only one person: close-up of {SOSUKE_HOME} with the laptop light on his glasses, his face hardening, {APT}",
      L("sosuke", "'Relax, groom. I've got everything.'", "thinking, quiet, chilling")),
    S("only one person: {NAO} on the balcony at night looking at the photos on her phone, then frowning closer, "
      "{BALCONY}",
      L("nao", "Wait. These photos were taken from inside OUR apartment. From the shoe cabinet.",
        "thinking, whispering, sharp")),
    S("only one person: {NAO} staring wide-eyed at a small spare key on a hook by a front door, {APT}",
      L("nao", "Only one other person has our key.", "whispering, chilled")),
    S("only one person: {KAREN} sitting alone on her balcony at night with a glass, looking at an old photo on her "
      "phone, {BALCONY}",
      L("karen", "Paris. He flew all the way there. 'Sosuke never loved you. I always did.'",
        "thinking, quiet, realizing")),
    S("only one person: close-up of {KAREN} slowly lowering her glass, her eyes going sharp, {BALCONY}",
      L("karen", "Junpei.", "barely a whisper, ice cold")),
    S("{NAO} and {KAREN} each stepping out onto their own balcony at the same moment at night, the thin partition "
      "between them, turning to face each other, {BALCONY}",
      L("nao", "Junpei.", "quiet, certain"),
      L("karen", "Junpei.", "at the same time, cold"),
      pos="nao:l,karen:r"),
    S("{NAO} and {KAREN} leaning over the balcony partition, face to face, serious and calm for the first time, "
      "{BALCONY}",
      L("karen", "I still hate you.", "flat"),
      L("nao", "Good. I hate you more. Now help me catch him.", "fierce, determined"),
      pos="karen:l,nao:r"),

    # ---- The trap ----
    S("{NAO}, {KAREN} and {SOSUKE_HOME} sitting around a coffee table at night, planning, {APT}",
      L("sosuke", "So the plan is... you two pretend to hate each other.", "dry")),
    S("{NAO} and {KAREN} glaring at each other across a coffee table, {APT}",
      L("nao", "Who's pretending?", "flat"),
      L("karen", "Who's pretending?", "at the same time, flat"),
      pos="nao:l,karen:r"),
    S("only one person: {NAO} sitting alone on a bench on the roof at night, wiping her eyes, phone face up beside "
      "her, the city lights behind, {POOL}",
      L("nao", "Junpei... I think my marriage is over.", "fake crying, convincing")),
    S("only one person: {JUNPEI} walking onto the dark rooftop with a gentle smile and two cans of coffee, {POOL}",
      L("junpei", "Hey. Hey. I'm here. I told you he'd hurt you, didn't I?", "soft, comforting")),
    S("only one person: {JUNPEI} sitting on a bench with an easy grin, the city lights behind him, {POOL}",
      L("junpei", "Some men just aren't good enough. Ask Karen.", "casual")),
    S("only one person: {NAO} looking up with big innocent wet eyes, {POOL}",
      L("nao", "How do you know so much about Karen?", "soft, innocent")),
    S("only one person: {JUNPEI} leaning back on the bench with a proud smirk, {POOL}",
      L("junpei", "Because I'm the reason she left. One text at 9:02. 'Don't come.' Then I deleted it from his phone.",
        "smug, bragging")),
    S("only one person: close-up of {JUNPEI} with a cold smile, {POOL}",
      L("junpei", "And she still picked HIM. So now I'll take you instead. Fair's fair.", "cold, ugly")),
    S("close-up of a smartphone lying face up on a bench, its screen showing a red recording dot",
      L("nao", "Recording.", "quiet, off-screen, satisfied")),
    S("only one person: {KAREN_PARTY} stepping out of the shadows on the rooftop with a terrifying smile, {POOL}",
      L("karen", "Hello, Junpei. Remember me?", "silky, deadly")),
    S("only one person: {JUNPEI} jumping up from the bench, his face white, {POOL}",
      L("junpei", "K-Karen?! I did it for you! I loved you first! He didn't deserve you!", "panicking, pleading")),
    S("{KAREN_PARTY} throwing a glass of water in the face of {JUNPEI}, {POOL}",
      L("karen", "You stole three years of my life.", "cold, shaking with rage")),
    S("{NAO} slapping {JUNPEI} across the cheek, comic anime style, {POOL}",
      L("nao", "And you used MY spare key!", "furious")),
    S("only one person: {SOSUKE_HOME} walking onto the rooftop, his face calm and cold, holding out his open hand, "
      "{POOL}",
      L("sosuke", "Twenty years, Junpei. Give me the key.", "quiet, final")),
    S("only one person: {JUNPEI} dropping a small key into an open hand, his head down, {POOL}",
      L("junpei", "...Sosuke. I...", "small, ashamed")),
    S("only one person: {SOSUKE_HOME} turning away from him toward the city lights, {POOL}",
      L("sosuke", "Don't. We're done.", "flat, hurt")),
    S("only one person: {KINU} peeking out from behind a potted plant on the rooftop with her opera glasses and a "
      "phone, {POOL}",
      L("kinu", "I filmed all of it. The building group chat will LOVE this.", "gleeful")),

    # ---- Ending ----
    S("{NAO} and {KAREN} standing side by side on the rooftop, both crossing their arms and looking away from each "
      "other, {POOL}",
      L("karen", "For the record, your slap was weak.", "dry"),
      L("nao", "For the record, your water was lukewarm.", "dry"),
      pos="karen:l,nao:r"),
    S("{NAO} and {KAREN} giving each other a quick high five without looking at each other, {POOL}",
      L("sosuke", "They high-fived. I will remember it forever.", "thinking, under his breath, amazed")),
    S("{SOSUKE_HOME} holding both hands of {NAO} on the rooftop at night, {POOL}",
      L("sosuke", "Nao. I'm sorry you got hurt in a war that wasn't yours.", "gentle, sincere")),
    S("only one person: {NAO} sniffling and smiling up at him, {POOL}",
      L("nao", "You ate the three-eyed pancake. I was always going to forgive you.", "teary, laughing")),
    S("only one person: {KAREN_PARTY} standing alone at the railing, her hair blowing, a soft sad smile, {POOL}",
      L("karen", "Sosuke. Three years I hated you. Turns out you never let me go.", "soft, quiet")),
    S("only one person: {SOSUKE_HOME} shaking his head gently with a kind but firm face, {POOL}",
      L("sosuke", "I did, Karen. I'm married. I chose Nao. I'd choose her again.", "gentle, firm")),
    S("only one person: close-up of {KAREN_PARTY} smiling slowly, her eyes lighting up with a challenge, {POOL}",
      L("karen", "Mm. Then I'll just have to make you choose again.", "purring, determined")),
    S("only one person: {KAREN_PARTY} pointing at the viewer with a confident smirk, the city lights behind her, "
      "{POOL}",
      L("karen", "I'm not giving up. One day you'll be mine, Sosuke Arima.", "confident, playful, fierce")),
    S("only one person: {NAO} rolling up her sleeves with a fierce grin, {POOL}",
      L("nao", "Over my dead pancake.", "fierce, playful")),
    S("{NAO} and {KAREN_PARTY} standing chest to chest and nose to nose, glaring and smirking, sparks between "
      "their eyes, the city lights behind, comic anime style, {POOL}",
      L("nao", "He's MINE.", "growling"),
      L("karen", "For now, sweetie.", "purring"),
      pos="nao:l,karen:r"),
    S("only one person: {SOSUKE_HOME} with his face in his hand and a tired smile, {POOL}",
      L("sosuke", "I'm standing right here...", "sighing")),
    S("{NAO} and {KAREN_PARTY} both turning their heads toward the viewer at the same moment, still chest to chest, "
      "{POOL}",
      L("nao", "STAY OUT OF THIS!", "shouting"),
      L("karen", "Stay out of this, darling.", "at the same time, cool"),
      pos="nao:l,karen:r"),

    # ---- Episode 2 door ----
    S("only one person: {SOSUKE} walking into his office in the morning, coffee in hand, {OFFICE}",
      L("guest2", "Arima-san! Did you hear? Our company was bought over the weekend!", "excited, gossiping")),
    S("only one person: {KAREN} sitting in a leather chair at the head of a meeting table with her legs crossed "
      "and a sweet smile, {OFFICE}",
      L("karen", "Good morning, Sosuke. Meet your new president.", "sweet, wicked")),
    S("only one person: close-up of {SOSUKE} dropping his coffee cup in shock, comic anime style, {OFFICE}",
      L("sosuke", "...Nao is going to kill us both.", "horrified, whispering")),

    # ---- Ending ----
    S("only one person: {SOSUKE} looking at the viewer with a wry, tired smile, {OFFICE}",
      L("sosuke", "Team Nao or Team Karen? Be honest. Tell me in the comments.", "intimate, direct")),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "She BOUGHT his company?! Nao is going to explode!", "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Who wins round two? For episode two, comment TONARI!", "energetic, playful")),
]

spec = {
    "title": "My Ex-Fiancée Moved In Next Door... and My Wife Declared War | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "sosuke", "nao", "karen", "junpei", "kinu", "officiant", "guest",
                             "guest2"]},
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
