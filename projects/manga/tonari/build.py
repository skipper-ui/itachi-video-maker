"""Builds script.json for TONARI ("next door"), a ~11-minute "manga dub" rom-com with a betrayal twist (16:9),
episode 1.

Run: python3 projects/manga/tonari/build.py
Original story and characters (the channel owner's pick, PITCHES.md #18). Male lead, Sosuke. Three years ago Sosuke
Arima (29) waited at the altar and his bride, Karen Shiraishi, never came: no call, her phone switched off. Now he's
six months married to fiery, cute Nao (27), and the new neighbor on the 30th floor, sharing their balcony wall, is
Karen, glamorous and back from Paris. The two women hate each other on sight, and it grows the way real jealousy
does: a cake that is "his favorite", a whisper in the elevator, chatting over the balcony wall, a stiff back that
needs stretching, sugar at midnight; Nao's "Prettier than me?" in bed; then the war: strawberries, two bentos, a
toast that cracks a glass, a pool brawl, a festival face-off in yukata.
Twists: (1) three years ago Karen got a text from Sosuke's phone at 9:02 on the wedding morning: "Don't come. I never
loved you." He never sent it; at 9:02 his best friend Junpei was holding his phone, and deleted it; (2) Junpei is now
sending Nao photos of Sosuke and Karen, cut so they look like an affair, taken with his spare key to the apartment;
(3) he did it all because he wanted Karen for himself, and she turned him down in Paris. Mrs. Kinu, the nosy
neighbor, gets Karen talking on the balcony and sends Sosuke looking. Nao, Sosuke and Karen work it out the same
night, team up and trap Junpei on the roof; he confesses on Nao's phone. Sosuke takes back the key.
Ending: Sosuke chooses Nao, but Karen isn't giving up: she declares she'll make him hers, and the two women end nose
to nose, chest to chest, Sosuke sighing between them.
Episode 2 door: Karen bought Sosuke's design company. "Meet your new president."
Adult cast only (27-75). Glamorous and spicy but YouTube-safe: stylish outfits, a little skin at most (shoulders,
collarbone, legs, a dress slit, modest necklines), nothing explicit, no kisses. Sosuke stays loyal to his wife.
Format: one illustrated panel per beat; the story is told in what the characters say to each other, in oval speech
bubbles (no inner monologue; narration only for three short time cards), blue words for male speakers, pink for
female ones, every line acted with ElevenLabs v3. Each scene stays in one place and one time, its panels following
each other shot by shot.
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
    "SOSUKE_YUKATA": f"Sosuke ({SOSUKE_FACE}, wearing a dark navy cotton yukata robe with a black obi sash, no suit, no tie)",
    "NAO": f"Nao ({NAO_FACE}, wearing a fitted yellow knit sweater and fitted blue jeans)",
    "NAO_YOGA": f"Nao ({NAO_FACE}, wearing a fitted pink long-sleeved yoga top and black yoga leggings)",
    "NAO_CUTE": (f"Nao ({NAO_FACE}, wearing an oversized cream knit sweater slipping off one shoulder and short "
                 "denim shorts)"),
    "NAO_PARTY": (f"Nao ({NAO_FACE}, wearing a fitted red off-the-shoulder knee-length cocktail dress showing her "
                  "shoulders and collarbone, a modest neckline)"),
    "NAO_YUKATA": f"Nao ({NAO_FACE}, her hair up, wearing a red yukata with a goldfish pattern and a yellow obi)",
    "KAREN": (f"Karen ({KAREN_FACE}, wearing a white knee-length turtleneck sweater dress that covers her neck "
              "and a long camel coat over her shoulders)"),
    "KAREN_ROBE": (f"Karen ({KAREN_FACE}, her hair loose, wearing a long black silk robe tied at the waist that reaches "
                   "her ankles)"),
    "KAREN_YOGA": f"Karen ({KAREN_FACE}, wearing a fitted black sleeveless sports top and black yoga leggings)",
    "KAREN_PARTY": (f"Karen ({KAREN_FACE}, wearing a long black off-the-shoulder evening dress with a high slit up "
                    "one side showing her leg, a modest neckline showing her shoulders and collarbone)"),
    "KAREN_YUKATA": (f"Karen ({KAREN_FACE}, her hair up with a silver hairpin, wearing a black yukata with a purple "
                     "iris pattern and a purple obi)"),
    "KAREN_BRIDE": (f"Karen ({KAREN_FACE}, her hair up, wearing a white satin wedding dress with long opaque satin "
                    "sleeves and a high closed collar, no lace, a veil)"),
    "JUNPEI": ("Junpei (a 29-year-old Japanese man with messy light brown hair, a small silver earring, a big easy "
               "grin and friendly narrow eyes, wearing a beige jacket over a black T-shirt)"),
    "JUNPEI_SUIT": ("Junpei (a 29-year-old Japanese man with messy light brown hair, a small silver earring, a big "
                    "easy grin and friendly narrow eyes, wearing a gray suit with a white flower on the lapel)"),
    "JUNPEI_SCARED": ("Junpei (a 29-year-old Japanese man with messy light brown hair, a small silver earring and narrow "
                      "eyes, wearing a beige jacket over a black T-shirt, NOT smiling, his face pale and panicked, "
                      "sweating)"),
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
    "BALCONY_EVENING": ("on two side-by-side apartment balconies on the 30th floor, separated only by a thin white "
                        "partition panel, potted plants, the Tokyo skyline behind, orange sunset light"),
    "BALCONY_NIGHT": ("on two side-by-side apartment balconies on the 30th floor at night, separated only by a thin "
                      "white partition panel, the glittering Tokyo skyline behind"),
    "HALLWAY_NIGHT": ("in the dim carpeted 30th-floor hallway of a luxury apartment tower late at night, two front "
                      "doors side by side, warm wall lamps"),
    "APT_NIGHT": ("in a cozy modern apartment living room at night with a gray sofa, plants, warm lamplight and big "
                  "windows over the Tokyo night skyline"),
    "BEDROOM": "in a cozy dim bedroom at night, a double bed with white sheets, moonlight through the curtains",
    "RESTAURANT": "in an elegant candlelit restaurant at night, white tablecloths, city lights in the windows",
    "ROOF": ("on the quiet empty rooftop terrace of an apartment tower late at night, a closed pool glowing blue, "
             "a bench, potted plants, the Tokyo skyline lights"),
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
    """One panel. pos="nao:l,karen:r" keeps those speakers' bubbles on that side (default: the emptiest corner)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    places = P
    if image.startswith("only one person"):  # one balcony only, or FLUX mirrors the person across the partition
        places = {k: re.sub(r"on two side-by-side apartment balconies on the 30th floor( at night)?, separated only "
                            r"by a thin white partition panel", r"on an apartment balcony on the 30th floor\1 with a "
                            r"glass railing", v) for k, v in P.items()}
    sc = {"image": image.format(**C, **places, GUESTS=GUESTS) + ", " + STYLE,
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
    S("only one person: {KINU} in the festival crowd eating takoyaki and watching through tiny opera glasses with "
      "delight, {FESTIVAL}",
      L("kinu", "Oh, this is better than television!", "delighted, whispering")),
    S("only one person: {SOSUKE_YUKATA} standing frozen in the crowd holding two candy apples, sweating, "
      "{FESTIVAL}",
      L("sosuke", "...How did my life turn into this?", "dazed, under his breath")),

    # ---- The wedding that never happened ----
    S("a wide view of {CHAPEL} with guests waiting in the pews, morning light",
      L(N, "Three years earlier.", "calm, low")),
    S("only one person: {SOSUKE_TUX} sitting in a chair checking the time on his watch with a nervous smile, "
      "{GROOM_ROOM}",
      L("sosuke", "Junpei, hold my phone. If I check it one more time, I'll throw up.", "nervous, laughing")),
    S("only one person: {JUNPEI_SUIT} catching a smartphone in one hand with a big grin, {GROOM_ROOM}",
      L("junpei", "Relax, groom. I've got it. I've got everything.", "cheerful, easy")),
    S("only one person: {SOSUKE_TUX} walking down the aisle toward the altar past guests in the pews, taking a deep "
      "breath, {CHAPEL}",
      L("sosuke", "Ten o'clock. She's never on time. She'll come.", "nervous, hopeful")),
    S("only one person: {SOSUKE_TUX} standing at the altar looking toward the closed chapel doors, {CHAPEL}",
      L("officiant", "Mr. Arima... it's already eleven.", "gentle, uneasy, off-screen")),
    S("guests in the chapel pews whispering behind their hands and glancing at the empty aisle, {CHAPEL}",
      L("guest2", "The bride isn't coming?", "whispering"),
      L("guest", "Shh! He can hear you.", "whispering")),
    S("only one person: {SOSUKE_TUX} at the altar holding a phone to his ear, eyes shut tight, {CHAPEL}",
      L("sosuke", "Karen, pick up. Please. Just tell me what's wrong.", "pleading, quiet")),
    S("{JUNPEI_SUIT} sitting beside {SOSUKE_TUX} on the altar steps with an arm around his shoulders, white petals "
      "on the floor, {CHAPEL}",
      L("junpei", "Man... I heard she got on a plane to Paris this morning.", "soft, sympathetic")),
    S("only one person: {SOSUKE_TUX} sitting on the altar steps with his head down, {CHAPEL}",
      L("sosuke", "She didn't even say goodbye.", "broken, barely audible")),
    S("{JUNPEI_SUIT} squeezing the shoulder of {SOSUKE_TUX} with a warm smile, {CHAPEL}",
      L("junpei", "Forget her. I'm here. I'll always be here.", "warm")),

    # ---- Nao ----
    S("a wide view of {TOWER}, a sunny morning",
      L(N, "Three years later.", "calm, warm")),
    S("only one person: {NAO} flipping a pancake high in the air with a big proud grin, {KITCHEN}",
      L("nao", "Good morning, husband! Today's pancake is shaped like your face!", "bright, bubbly")),
    S("only one person: {SOSUKE_HOME} holding a plate with a lumpy pancake and smiling helplessly, {KITCHEN}",
      L("sosuke", "It has... three eyes.", "gentle, amused")),
    S("only one person: {NAO} standing alone at the stove, pointing her spatula straight at the viewer with puffed "
      "cheeks, {KITCHEN}",
      L("nao", "Those are your glasses! Eat it with love!", "pouting, playful")),
    S("{NAO} feeding {SOSUKE_HOME} a bite of pancake with a fork at the small kitchen table, both smiling, "
      "{KITCHEN}",
      L("sosuke", "Mm. Delicious. A three-eyed masterpiece.", "warm, teasing"),
      L("nao", "Six months married and you still lie so sweetly.", "giggling")),
    S("{NAO} opening the apartment front door in the evening to {JUNPEI} holding up a six-pack of beer and a bunch of "
      "flowers with a big grin, {APT}",
      L("junpei", "Six months married! I brought beer, and I'm not leaving until it's gone!", "loud, cheerful")),
    S("{JUNPEI} sitting at a small dinner table raising a glass of beer with a big grin, {NAO} laughing beside "
      "him, {APT}",
      L("junpei", "To the happiest couple in Tokyo! I introduced you two, remember? You're welcome.", "loud, cheerful")),
    S("only one person: {JUNPEI} winking and dangling a small key on his finger, {APT}",
      L("junpei", "And I'm keeping the spare key. For emergencies. Like when you run out of beer.", "teasing")),
    S("{SOSUKE_HOME} smiling and shaking his head at the dinner table, {NAO} leaning on his shoulder, {APT}",
      L("nao", "You trust him with everything, huh?", "fond"),
      L("sosuke", "He carried me home the day my life fell apart. He can keep the key.", "warm, sincere")),
    S("close-up of a front door with a smart doorbell screen glowing, in a bright apartment hallway",
      L("nao", "Ooh, the new neighbor! Be nice, okay? First impressions!", "excited, off-screen")),

    # ---- The doorway ----
    S("only one person: {KAREN} standing at an apartment door holding an elegant cake box, a cool polite smile, "
      "{HALLWAY}",
      L("karen", "Hello. I just moved in next door. Karen Shiraishi.", "smooth, polite")),
    S("only one person: {SOSUKE_HOME} frozen in the doorway, his face going pale, {HALLWAY}",
      L("sosuke", "...Karen.", "barely a whisper")),
    S("only one person: {KAREN} with wide eyes, the cake box slipping in her hands, {HALLWAY}",
      L("karen", "Sosuke?", "shocked, quiet")),
    S("only one person: waist-up shot of {NAO} standing in the hallway, her eyes darting to the left and to the "
      "right, her big smile slowly freezing, a sweat drop, {HALLWAY}",
      L("nao", "You two... know each other?", "sweet, suspicious")),
    S("only one person: {KAREN} recovering with a slow smile, tucking her hair behind her ear, {HALLWAY}",
      L("karen", "Oh, very well. I almost married him.", "silky, cruel")),
    S("only one person: {NAO} smiling with a twitching eyebrow, {HALLWAY}",
      L("nao", "Almost. What a sad little word.", "sweet, deadly")),
    S("{KAREN} holding out the cake box to {SOSUKE_HOME} and ignoring the woman beside him, {HALLWAY}",
      L("karen", "Strawberry shortcake. Your favorite. I remembered.", "soft, pointed")),
    S("{NAO} snatching the cake box with a bright smile before {SOSUKE_HOME} can touch it, {HALLWAY}",
      L("nao", "How thoughtful! He has a new favorite now. My pancakes.", "bright, sharp")),
    S("{KAREN} stepping close to {SOSUKE_HOME} in the doorway and straightening his collar with one finger, "
      "smiling up at him through her lashes, {HALLWAY}",
      L("karen", "You still look so cute when you're nervous.", "low, purring")),
    S("only one person: close-up of {SOSUKE_HOME} flustered, pink blush across his cheeks, his glasses fogged "
      "white, small comic steam puffs above his hair, sweat drops, comic anime style, {HALLWAY}",
      L("sosuke", "I-I'm not nervous. It's warm. The hallway is warm.", "flustered, stammering")),
    S("{NAO} stepping between {KAREN} and the door, the two women standing chest to chest and nose to nose, "
      "glaring, sparks flying between their eyes, comic anime style, {HALLWAY}",
      L("nao", "Touch my husband's collar again and I'll gift-wrap you.", "sugary, vicious"),
      L("karen", "Mm. Your wife bites. Cute.", "amused, cold"),
      pos="nao:l,karen:r"),
    S("only one person: {KAREN} walking away down the hallway, glancing back over her shoulder with a smirk, "
      "{HALLWAY}",
      L("karen", "See you around, neighbors.", "breezy, wicked")),
    S("only one person: {NAO} leaning back against the closed front door hugging the cake box, cheeks puffed, "
      "{APT}",
      L("nao", "'I almost married him.' Who SAYS that?!", "fuming")),

    # ---- That night ----
    S("{SOSUKE_HOME} sitting on the edge of the bed switching off the bedside lamp, {NAO_CUTE} already lying in bed "
      "with her back to him, {BEDROOM}",
      L("sosuke", "Long day. Good night, Nao.", "tired, gentle")),
    S("{NAO_CUTE} lying in bed with her back to {SOSUKE_HOME}, her eyes wide open, {BEDROOM}",
      L("nao", "...She's really pretty.", "small, quiet")),
    S("only one person: {SOSUKE_HOME} lying in bed propped on one elbow, looking down with a gentle worried face, "
      "{BEDROOM}",
      L("sosuke", "Nao...", "soft")),
    S("only one person: {NAO_CUTE} peeking at him over her shoulder from under the blanket, {BEDROOM}",
      L("nao", "Prettier than me?", "tiny, testing")),
    S("{SOSUKE_HOME} and {NAO_CUTE} in bed, Nao sitting up and pointing at him with an outraged face, Sosuke "
      "panicking, comic anime style, {BEDROOM}",
      L("sosuke", "Nobody's prettier than you.", "quick, sincere"),
      L("nao", "You hesitated!", "outraged"),
      L("sosuke", "I did NOT!", "panicking")),
    S("only one person: {NAO_CUTE} with the blanket pulled up to her nose, only her narrowed eyes showing, {BEDROOM}",
      L("nao", "Hmph. I'm still eating her cake.", "muffled, pouting")),

    # ---- The elevator ----
    S("{SOSUKE} and {NAO} walking down the hallway toward the elevator in the morning, Nao hugging his arm and "
      "smiling, {HALLWAY}",
      L("nao", "New day. No neighbors. Just us.", "cheerful, determined")),
    S("{SOSUKE} and {NAO} stopping in front of opening elevator doors in the morning, {KAREN} already standing "
      "inside, {ELEVATOR}",
      L("karen", "Good morning.", "cool, pleasant"),
      L("nao", "...Good morning.", "icy")),
    S("{NAO} and {KAREN} standing shoulder to shoulder in an elevator, both staring straight ahead with icy faces, "
      "{KINU} squeezed into the corner, {ELEVATOR}",
      L("kinu", "Oh my. Thirty floors of this. Lucky me.", "delighted, whispering")),
    S("only one person: {KAREN} pressing the elevator button with one red fingernail, {ELEVATOR}",
      L("karen", "Your husband still hums when he's nervous. Does he do that with you?", "casual, sharp")),
    S("only one person: {NAO} smiling with a twitching eyebrow, {ELEVATOR}",
      L("nao", "He hums when he's happy. You wouldn't know.", "sugary, vicious")),
    S("{KAREN} standing beside {SOSUKE} in the elevator and leaning toward his shoulder to whisper, a hand's width "
      "between them, not touching, her hand cupped beside her mouth, he stares straight ahead stiffly with pink "
      "cheeks, {ELEVATOR}",
      L("karen", "You still wear the cologne I picked for you.", "whispering, sultry")),
    S("exactly three people in the elevator, one of each: {SOSUKE} on the left, {NAO} in the middle hugging his arm "
      "tightly and glaring to the right, and {KAREN} on the right with her arms crossed and a smirk, {ELEVATOR}",
      L("nao", "It's MY cologne now. I bought him a new bottle. Two bottles.", "fierce, possessive")),
    S("only one person: {SOSUKE} hurrying out of elevator doors into a marble lobby with a stiff smile, {LOBBY}",
      L("sosuke", "Have a nice day, everyone!", "too loud, escaping")),

    # ---- The balcony ----
    S("only one person: {SOSUKE_HOME} sliding open the balcony door in the evening holding a small watering can, "
      "smiling, {BALCONY_EVENING}",
      L("sosuke", "Home at last. Hello, plants. Did you miss me?", "tired, cheerful")),
    S("{SOSUKE_HOME} watering potted plants on his balcony in the evening, {KAREN} leaning on the railing of the "
      "next balcony with a glass of wine, smiling at him, {BALCONY_EVENING}",
      L("karen", "You still talk to your plants?", "amused, soft"),
      L("sosuke", "They're good listeners.", "awkward, polite"),
      pos="sosuke:l,karen:r"),
    S("only one person: {NAO} standing in the balcony doorway behind the curtain, arms crossed, watching with "
      "narrowed eyes, {BALCONY_EVENING}",
      L("nao", "...They're chatting over the wall.", "quiet, jealous")),
    S("only one person: full-body view of {KAREN_YOGA} standing upright on a yoga mat on her balcony at dawn, "
      "both arms stretched straight up over her head in a simple standing stretch, straight back, calm face, eyes "
      "closed, natural graceful pose, the sunrise city behind her, {BALCONY}",
      L("nao", "Six a.m. and she's out there. Doing YOGA.", "whispering, outraged, off-screen")),
    S("only one person: {NAO_YOGA} stepping out onto her balcony at dawn with a yoga mat under her arm and a "
      "determined face, {BALCONY}",
      L("nao", "If she's out here, I'm out here.", "determined, muttering")),
    S("only one person: {KAREN_YOGA} unrolling a yoga mat on the next balcony with a smirk, {BALCONY}",
      L("karen", "Good morning, little tree.", "smug, breezy")),
    S("only one person: {NAO_YOGA} balancing on one leg in tree pose with a fierce look, {BALCONY}",
      L("nao", "Tree pose. Thirty minutes. Easy.", "strained, proud")),
    S("only one person: side view of {KAREN_YOGA} doing a perfect backbend bridge on her yoga mat with a smug face, "
      "both arms straight with both hands flat on the mat behind her head, both feet flat on the mat, two arms and "
      "two legs clearly visible, {BALCONY}",
      L("karen", "Cute. Mine bends.", "smug")),
    S("{NAO_YOGA} and {KAREN_YOGA} leaning over the balcony partition, faces inches apart, glaring, {BALCONY}",
      L("nao", "Show-off.", "hissing"),
      L("karen", "Thank you.", "smug"),
      pos="nao:l,karen:r"),
    S("only one person: {SOSUKE_HOME} peeking out from the balcony door with a coffee mug, {BALCONY}",
      L("sosuke", "Good morning, ladies...?", "nervous, polite")),
    S("only one person: {KAREN_YOGA} stretching her arms over her head on her balcony with a sweet smile, "
      "{BALCONY}",
      L("karen", "Sosuke, my back is so stiff. Help me stretch? Like old times?", "sweet, sultry")),
    S("only one person: {SOSUKE_HOME} coughing on his coffee mug, pink blush on his cheeks, sweat drops, comic "
      "anime style, {BALCONY}",
      L("sosuke", "Old times were a long time ago!", "coughing, flustered")),
    S("{NAO_YOGA} hugging {SOSUKE_HOME} tightly from behind and dragging him backward toward the door, glaring "
      "over his shoulder, {BALCONY}",
      L("nao", "He only stretches with his WIFE.", "growling, possessive")),
    S("{NAO_YOGA} and {KAREN_YOGA} both turning at the same time and pointing at the balcony door, {BALCONY}",
      L("nao", "STAY INSIDE!", "shouting"),
      L("karen", "Stay inside, darling.", "cool, at the same time"),
      pos="nao:l,karen:r"),

    # ---- The strawberries ----
    S("only one person: {NAO} at her apartment front door pulling on her shoes, a shopping bag over her arm, a "
      "determined face, {APT}",
      L("nao", "She stole my morning. Fine. I'm going shopping.", "fired up")),
    S("{NAO} pushing a shopping cart into a supermarket, {KINU} beside her with a small shopping basket and a nosy "
      "grin, {SUPERMARKET}",
      L("kinu", "Shopping too, dear? Mind if I tag along? Something tells me this will be fun.", "nosy, delighted")),
    S("{NAO} and {KAREN} both grabbing the same last box of strawberries from opposite sides, {SUPERMARKET}",
      L("nao", "Shortcake tonight. His favorite.", "sweet, warning"),
      L("karen", "I know his favorite. I'm the one who made him try it.", "cool"),
      pos="nao:l,karen:r"),
    S("{NAO} and {KAREN} pulling a box of strawberries back and forth, shoppers staring, {SUPERMARKET}",
      L("nao", "I touched it first!", "fierce"),
      L("karen", "You touched it. I'm buying it.", "cold, calm"),
      pos="nao:l,karen:r"),
    S("only one person: {KINU} with a shopping basket cheering behind a fruit stand, {SUPERMARKET}",
      L("kinu", "Pull, young lady! Pull with your hips!", "cheering, excited")),
    S("strawberries flying up in the air above a supermarket aisle as a box bursts open, comic anime style, "
      "{SUPERMARKET}",
      L("guest2", "My floor!", "wailing, off-screen")),
    S("{NAO} and {KAREN} crouching on the supermarket floor picking up strawberries, still glaring at each other, "
      "{SUPERMARKET}",
      L("karen", "Half each?", "flat"),
      L("nao", "Fine. The squished ones are yours.", "flat"),
      pos="karen:l,nao:r"),

    # ---- Two bentos ----
    S("only one person: {NAO} in the kitchen in the morning packing a bento box and sticking a note with a big heart "
      "on the lid, {KITCHEN}",
      L("nao", "Strawberries, a heart, and a note. Let's see her top THAT.", "smug")),
    S("{SOSUKE} at his desk staring at two bento boxes, a female coworker leaning over his shoulder with a grin, "
      "{OFFICE}",
      L("guest2", "Arima-san, two lunches? Somebody's popular!", "teasing")),
    S("close-up of two open bento boxes on a desk, one with cute hand-made heart-shaped rice, one an elegant "
      "restaurant-style box with sushi and a red flower",
      L("sosuke", "One has a note. 'From your WIFE.' In capital letters.", "reading, weak")),
    S("only one person: {SOSUKE} eating from both bento boxes at once with a desperate face, comic anime style, "
      "{OFFICE}",
      L("sosuke", "Both. I'm eating both. I want to live.", "panicked, mumbling")),

    # ---- Sugar at midnight ----
    S("{SOSUKE_HOME} and {NAO_CUTE} on the sofa late at night watching TV, both turning toward the front door in "
      "surprise, {APT_NIGHT}",
      L("nao", "Who rings a doorbell at midnight?", "suspicious")),
    S("only one person: {KAREN_ROBE} leaning against an apartment doorframe late at night holding an empty cup, "
      "with a slow smile, {HALLWAY_NIGHT}",
      L("karen", "Sorry to bother you so late. Can I borrow some sugar?", "low, sweet, sultry")),
    S("only one person: {SOSUKE_HOME} holding a sugar jar in the doorway, staring at the ceiling with a red face, "
      "comic anime style, {HALLWAY_NIGHT}",
      L("sosuke", "Look at the ceiling. The ceiling is very interesting.", "muttering to himself, panicking")),
    S("only one person: {KAREN_ROBE} stepping closer and tracing a finger along the sugar jar, {HALLWAY_NIGHT}",
      L("karen", "You used to make me tea with three sugars at midnight. Remember?", "soft, teasing")),
    S("{NAO_CUTE} appearing behind {SOSUKE_HOME}, snatching the sugar jar out of his hands with a dark smile, "
      "{HALLWAY_NIGHT}",
      L("nao", "We're out of sugar. Forever. Good night!", "sweet, deadly")),
    S("an apartment front door slamming shut in the face of {KAREN_ROBE}, comic anime style, {HALLWAY_NIGHT}",
      L("karen", "...Rude.", "amused, unbothered")),
    S("only one person: {KINU} in a nightcap peeking out of her own door down the hallway with opera glasses, "
      "{HALLWAY_NIGHT}",
      L("kinu", "Ooh. That round goes to the wife.", "whispering, delighted")),

    # ---- Nao's counter-attack ----
    S("only one person: {NAO_CUTE} standing in front of the sofa with her hands on her hips and a determined "
      "pout, {APT_NIGHT}",
      L("nao", "So that's how she plays. Fine. Two can play.", "determined, fired up")),
    S("{NAO_CUTE} sitting sideways on the lap of {SOSUKE_HOME} on the sofa, her arms around his neck, looking "
      "into his eyes, {APT_NIGHT}",
      L("nao", "Husband. Look at me. Only me.", "soft, sultry, a little shy")),
    S("only one person: close-up of {SOSUKE_HOME} flustered, a light pink blush on his cheeks only, comic swirl "
      "eyes behind his glasses, sweat drops, normal skin color, comic anime style, {APT_NIGHT}",
      L("sosuke", "I-I always look at you! You're my wife!", "flustered, squeaking")),
    S("only one person: close-up of {NAO_CUTE} with a pout and pink cheeks, {APT_NIGHT}",
      L("nao", "Then look MORE. She doesn't get one single glance.", "pouting, fierce")),

    # ---- The anniversary dinner ----
    S("{SOSUKE} and {NAO_PARTY} walking arm in arm into an elegant restaurant at night, Nao beaming, {RESTAURANT}",
      L("sosuke", "Table for two, under Arima. It's our anniversary.", "proud, warm")),
    S("{NAO_PARTY} and {SOSUKE} sitting at a candlelit table, Nao beaming, {RESTAURANT}",
      L("nao", "Six months! Happy anniversary, husband. No neighbors. No exes. Just us.", "happy, sweet")),
    S("only one person: {KAREN_PARTY} being seated at the very next table with a gracious smile, {RESTAURANT}",
      L("karen", "Oh! What a coincidence.", "sweet, innocent")),
    S("only one person: {JUNPEI} sitting at the next candlelit table, waving with a grin, {RESTAURANT}",
      L("junpei", "Small world! Karen called, I said I knew the best place in town!", "cheerful")),
    S("only one person: {NAO_PARTY} cutting a steak with tiny furious strokes, the knife screeching on the plate, "
      "{RESTAURANT}",
      L("nao", "Coincidence. Sure.", "muttering, seething")),
    S("{NAO_PARTY} and {KAREN_PARTY} at neighboring tables raising their wine glasses toward each other at the "
      "same moment, eyes locked, {RESTAURANT}",
      L("karen", "To old love.", "silky"),
      L("nao", "To new love.", "sharp"),
      pos="karen:l,nao:r"),
    S("close-up of two wine glasses clinking so hard that a crack runs down one of them, red wine dripping, "
      "comic anime style",
      L("sosuke", "That glass costs more than my suit...", "whispering, dying inside")),
    S("only one person: {JUNPEI} leaning close to whisper with a worried face, {RESTAURANT}",
      L("junpei", "Nao. Be careful with Karen. She always gets what she wants. Always.", "low, concerned")),

    # ---- The rooftop pool ----
    S("only one person: {NAO} in the tower lobby pointing at a poster for a rooftop pool party on the notice board, "
      "with a fierce grin, {LOBBY}",
      L("nao", "A pool party on the roof this Saturday? Then I'm wearing red.", "fierce, scheming")),
    S("a wide view of {POOL}, {GUESTS} laughing",
      L("guest", "The tower's summer pool party! Free drinks!", "cheerful")),
    S("only one person: {KAREN_PARTY} walking out onto the rooftop with every head turning, {POOL}",
      L("kinu", "Oh my. The ex wore black. That's a declaration of war.", "whispering, thrilled")),
    S("only one person: {NAO_PARTY} stepping out in red with her chin up and fire in her eyes, {POOL}",
      L("kinu", "And the wife wore red! Somebody get me a chair!", "whispering, ecstatic")),
    S("{KAREN_PARTY} resting a hand on the arm of {SOSUKE} with a sweet smile, {POOL}",
      L("karen", "Remember our first date? You spilled coffee on my shoes and apologized for an hour.",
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
    S("{NAO_PARTY} and {KAREN_PARTY} grabbing each other's shoulders while standing on the dry stone pool deck, "
      "both feet still on the deck, the pool water just behind them, both tipping backward toward the water and "
      "losing their balance together, arms flailing, "
      "shocked faces with wide eyes, comic anime style, {POOL}",
      L("sosuke", "Wait, wait, the pool!", "panicking")),
    S("{NAO_PARTY} and {KAREN_PARTY} falling backward into the pool together with a huge splash of blue water, "
      "the two women are the only people in the water, party guests standing on the edge staring with shocked "
      "faces and hands over their mouths, comic anime style, {POOL}",
      L("kinu", "BOTH OF THEM! Best party in twenty years!", "cackling with joy")),
    S("{NAO_PARTY} and {KAREN_PARTY} standing waist-deep in the pool, soaked, hair dripping, still glaring at each "
      "other, {POOL}",
      L("nao", "This isn't over.", "spitting water, furious"),
      L("karen", "Sweetie, it hasn't started.", "dripping, cold"),
      pos="nao:l,karen:r"),

    # ---- Karen's side ----
    S("only one person: {KAREN_PARTY} walking away from the pool party alone, soaked, carrying her high heels in one "
      "hand, {POOL}",
      L("karen", "...I need a hot bath and a very big glass of wine.", "tired, dry")),
    S("only one person: {KAREN_ROBE} sitting alone on her balcony late at night with wet hair and a glass of "
      "wine, looking at an old photo on her phone, {BALCONY_NIGHT}",
      L("kinu", "Couldn't sleep either, dear?", "gentle, off-screen")),
    S("{KINU} leaning over the balcony partition with a cup of tea, {KAREN_ROBE} on the other side rolling her "
      "eyes, {BALCONY_NIGHT}",
      L("karen", "Do you ever stop watching?", "tired, dry"),
      L("kinu", "At my age, dear, it's this or crosswords.", "cheerful"),
      pos="kinu:l,karen:r"),
    S("only one person: {KINU} sipping tea and looking at her with kind knowing eyes, {BALCONY_NIGHT}",
      L("kinu", "You still love him.", "soft")),
    S("only one person: {KAREN_ROBE} looking down at her glass, her cool mask slipping, {BALCONY_NIGHT}",
      L("karen", "I hate him. He sent me one text on our wedding morning. That's all I got.", "bitter, quiet")),
    S("only one person: {KAREN_BRIDE} sitting on a hotel bed on her wedding morning staring at a phone, her face "
      "crumbling, morning light",
      L("karen", "'Don't come. I never loved you.' At 9:02.", "breaking, quiet")),
    S("only one person: {KAREN} standing alone in the rain without an umbrella, mascara running, {PARIS}",
      L("karen", "So I ran. As far as Paris.", "hollow")),
    S("{JUNPEI} holding an umbrella over {KAREN} on a rainy street, smiling gently, {PARIS}",
      L("junpei", "Sosuke never loved you, Karen. But I always did.", "soft, tender")),
    S("{KINU} and {KAREN_ROBE} at the balcony partition at night, Kinu raising her eyebrows over her glasses, "
      "{BALCONY_NIGHT}",
      L("karen", "His best friend flew all the way to Paris to tell me that. I said no.", "flat"),
      L("kinu", "All the way to Paris? My. What a helpful friend.", "slow, thoughtful"),
      pos="karen:r,kinu:l"),

    # ---- The photos ----
    S("only one person: {SOSUKE} stepping in through the front door late at night, loosening his tie, {APT_NIGHT}",
      L("sosuke", "I'm home! Sorry, work ran so late.", "tired, cheerful")),
    S("only one person: {NAO} sitting on the sofa at night staring at her phone, her face going white, {APT_NIGHT}",
      L("nao", "Who is this...?", "uneasy, whispering")),
    S("close-up of a smartphone screen showing an anime photo of a man in glasses and a woman with long black hair "
      "standing close together in a hallway",
      L("nao", "'Your husband and his ex. Last night. Ask him where he was.'", "reading, shaking")),
    S("{SOSUKE} coming in the front door with his briefcase as {NAO} throws a sofa cushion at him, tears in her "
      "eyes, {APT_NIGHT}",
      L("nao", "You said you were working late!", "hurt, shouting")),
    S("only one person: {SOSUKE} in the living room holding up both hands, shocked, {APT_NIGHT}",
      L("sosuke", "She stopped me in the hallway for ten seconds! That's all!", "desperate, honest")),
    S("only one person: {NAO} turning her back with her arms tightly crossed, crying, {APT_NIGHT}",
      L("nao", "Then why does it look like THAT?!", "crying, angry")),
    S("only one person: {SOSUKE} standing at a closed bedroom door with his forehead against it, {APT_NIGHT}",
      L("sosuke", "Nao... please open the door.", "soft, hurting"),
      L("nao", "Sleep on the sofa!", "muffled, crying, off-screen")),
    S("only one person: {NAO} sitting on the bed in the dark hugging a pillow, her phone lighting up in her hand, "
      "{BEDROOM}",
      L("nao", "Junpei's calling... at this hour?", "sniffling, surprised")),
    S("only one person: {JUNPEI} sitting at a bar counter with a drink, smiling warmly at his phone, {BAR}",
      L("junpei", "Nao? It's Junpei. He told me you two fought. Want to talk? I'm always here for you.",
        "soft, caring")),

    # ---- The stairwell ----
    S("only one person: {SOSUKE} walking out of the apartment into the dim hallway at night with a pillow under his "
      "arm, {HALLWAY_NIGHT}",
      L("sosuke", "Banished to the sofa... I need some air. I'll take the stairs.", "sighing")),
    S("only one person: {KAREN} standing in a dark stairwell with her arms crossed and wet eyes, {STAIRS}",
      L("karen", "Why did you send it, Sosuke?", "low, shaking")),
    S("only one person: {SOSUKE} on the stairs looking confused, {STAIRS}",
      L("sosuke", "Send what?", "confused")),
    S("close-up of an old smartphone screen held out in a woman's hand with red nails, "
      "one chat message bubble on it, the message blurred and unreadable, seen at a slight angle",
      L("karen", "'Don't come. I never loved you.' 9:02. On our wedding day. From your phone.", "cold, trembling")),
    S("only one person: close-up of {SOSUKE} staring at a phone screen, stunned, {STAIRS}",
      L("sosuke", "I never wrote that. Karen, I waited at that altar until they turned off the lights.",
        "stunned, quiet")),
    S("only one person: {KAREN} laughing bitterly, a tear on her cheek, {STAIRS}",
      L("karen", "Three years I believed it. Don't you DARE make me doubt it now.", "bitter, furious")),
    S("only one person: {KAREN} walking up the stairs away from him, not looking back, {STAIRS}",
      L("karen", "And tell your little wife: next time she touches my dress, I touch something of hers.",
        "icy, threatening")),
    S("only one person: {SOSUKE} alone on the stairs, staring at nothing, {STAIRS}",
      L("sosuke", "9:02...?", "whispering, puzzled")),

    # ---- The festival ----
    S("a wide view of {FESTIVAL}, red lanterns glowing",
      L(N, "The summer festival.", "calm, low")),
    S("{NAO_YUKATA} and {KAREN_YUKATA} both reaching for the same goldfish scoop at a goldfish stall, {FESTIVAL}",
      L("nao", "Of course it's you.", "flat, irritated"),
      L("karen", "Of course it's me.", "cool, amused"),
      pos="nao:l,karen:r"),
    S("{NAO_YUKATA} and {KAREN_YUKATA} kneeling side by side at a goldfish-scooping stall, a long shallow blue "
      "plastic tub of water full of little orange goldfish in front of them, each holding a small round paper scoop "
      "and a small plastic bowl, scooping fast with fierce competitive faces, water droplets flying, comic anime "
      "style, {FESTIVAL}",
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
    S("only one person: {SOSUKE_YUKATA} pushing through the crowd holding two candy apples, {FESTIVAL}",
      L("sosuke", "Nao! Karen! Both of you, stop!", "shouting")),
    S("{NAO_YUKATA} and {KAREN_YUKATA} seen from behind, walking away from each other in opposite directions "
      "through the festival crowd, Nao on the left side of the picture walking to the left and wiping a tear, Karen "
      "on the right side walking to the right with her chin up, both glancing back over their shoulders, a wide gap "
      "of crowd between them, {FESTIVAL}",
      L("nao", "Don't talk to me!", "crying, angry"),
      L("karen", "Don't follow me.", "cold, hurt"),
      pos="nao:l,karen:r"),
    S("{KINU} standing beside {SOSUKE_YUKATA} between the stalls, Sosuke holding two candy apples, fireworks "
      "above, {FESTIVAL}",
      L("kinu", "Those two aren't really fighting over you, you know.", "gentle"),
      L("sosuke", "Then over what?", "lost")),
    S("only one person: {KINU} tapping his chest with her opera glasses, her eyes sharp behind her round glasses, "
      "{FESTIVAL}",
      L("kinu", "Over whoever hurt them. Find out who that is, young man.", "wise, firm")),
    S("{NAO} opening the front door at night to {JUNPEI} holding a convenience store bag of snacks, {APT_NIGHT}",
      L("junpei", "I heard what happened at the festival. I brought snacks. Talk to me.", "warm, concerned")),
    S("{JUNPEI} sitting next to {NAO} on the sofa handing her a tissue box, {APT_NIGHT}",
      L("junpei", "Leave him, Nao. You deserve someone who only looks at you.", "gentle, warm")),
    S("only one person: {NAO} pulling away with a tissue, her face confused and uneasy, {APT_NIGHT}",
      L("nao", "Junpei... he's your best friend.", "quiet, uneasy")),
    S("only one person: {JUNPEI} smiling as he stands up to leave, his eyes not smiling, {APT_NIGHT}",
      L("junpei", "I'm just saying what everyone's thinking.", "light, cold underneath")),

    # ---- 9:02 ----
    S("only one person: {SOSUKE} sitting on the sofa at night opening a laptop with a serious face, {APT_NIGHT}",
      L("sosuke", "'Find out who hurt them.' Okay. Start with the wedding day.", "determined, quiet")),
    S("only one person: {SOSUKE} sitting on the sofa at night with a laptop, holding a phone to his ear, "
      "{APT_NIGHT}",
      L("sosuke", "Yes, every photo from the groom's room. With the times. Thank you.", "focused, low")),
    S("close-up of a laptop screen showing a photo of {SOSUKE_TUX} laughing while fixing his bow tie at a mirror, "
      "and behind him {JUNPEI_SUIT} secretly looking down at a phone in his hand, in a groom's waiting room",
      L("sosuke", "9:02. I'm fixing my tie... and Junpei is holding my phone.", "slow, cold")),
    S("only one person: close-up of {SOSUKE} with the laptop light on his glasses, his face hardening, {APT_NIGHT}",
      L("sosuke", "'I've got everything.'", "quiet, chilling")),
    S("only one person: {NAO_CUTE} sitting on the bed at night zooming in on the photos on her phone, frowning, "
      "{BEDROOM}",
      L("nao", "Wait. This was taken from inside our apartment. From behind the shoe cabinet.", "whispering, sharp")),
    S("only one person: {NAO_CUTE} standing by the front door staring wide-eyed at the empty spare key hook, "
      "{APT_NIGHT}",
      L("nao", "Only one other person has our key.", "whispering, chilled")),
    S("{NAO_CUTE} at the bedroom door and {SOSUKE} on the sofa with the laptop, both looking up at each other at "
      "the same moment, {APT_NIGHT}",
      L("nao", "Junpei.", "certain"),
      L("sosuke", "Junpei.", "at the same time, certain"),
      pos="nao:l,sosuke:r"),
    S("{NAO_CUTE} hugging {SOSUKE} tightly, her face buried in his chest, his arms around her, {APT_NIGHT}",
      L("nao", "I'm sorry I doubted you.", "crying, soft"),
      L("sosuke", "I'm sorry I never saw it.", "soft, holding her")),
    S("only one person: close-up of {KAREN_ROBE} on her balcony at night slowly lowering her wine glass, her eyes "
      "going sharp, {BALCONY_NIGHT}",
      L("karen", "'What a helpful friend...' Junpei.", "barely a whisper, ice cold")),
    S("{NAO_CUTE} stepping out onto her balcony at night as {KAREN_ROBE} turns on the next balcony, the thin "
      "partition between them, {BALCONY_NIGHT}",
      L("nao", "You figured it out too.", "quiet"),
      L("karen", "Junpei.", "cold"),
      pos="nao:l,karen:r"),
    S("{NAO_CUTE} and {KAREN_ROBE} leaning over the balcony partition, face to face, serious for the first time, "
      "{BALCONY_NIGHT}",
      L("karen", "I still hate you.", "flat"),
      L("nao", "Good. I hate you more. Now help me catch him.", "fierce, determined"),
      pos="karen:r,nao:l"),

    # ---- The trap ----
    S("only one person: {KAREN} stepping into a cozy apartment living room at night and looking around with raised "
      "eyebrows, {APT_NIGHT}",
      L("karen", "So this is the love nest. ...Smaller than I imagined.", "dry, curious")),
    S("{NAO}, {KAREN} and {SOSUKE_HOME} sitting around a coffee table at night, planning, {APT_NIGHT}",
      L("sosuke", "So the plan is... you two pretend to hate each other.", "dry")),
    S("{NAO} and {KAREN} glaring at each other across a coffee table, {APT_NIGHT}",
      L("nao", "Who's pretending?", "flat"),
      L("karen", "Who's pretending?", "at the same time, flat"),
      pos="nao:l,karen:r"),
    S("only one person: {NAO} sitting on the sofa at night typing on her phone with a sly determined look, {APT_NIGHT}",
      L("nao", "'Junpei, can you meet me on the roof? I need someone to talk to.' ...Sent.", "sweet, then flat")),
    S("only one person: {NAO} sitting alone on a bench on the dark rooftop, wiping her eyes, phone face up beside "
      "her, the city lights behind, {ROOF}",
      L("nao", "Junpei... I think my marriage is over.", "fake crying, convincing")),
    S("only one person: {JUNPEI} walking onto the dark rooftop with a gentle smile and two cans of coffee, {ROOF}",
      L("junpei", "Hey. Hey. I'm here. I told you he'd hurt you, didn't I?", "soft, comforting")),
    S("{JUNPEI} sitting on the bench beside {NAO} with an easy grin, {ROOF}",
      L("junpei", "Some men just aren't good enough. Ask Karen.", "casual")),
    S("only one person: {NAO} looking up with big innocent wet eyes, {ROOF}",
      L("nao", "How do you know so much about Karen?", "soft, innocent")),
    S("only one person: {JUNPEI} leaning back on the bench with a proud smirk, {ROOF}",
      L("junpei", "Because I'm the reason she left. One text at 9:02. 'Don't come.' Then I deleted it.",
        "smug, bragging")),
    S("only one person: close-up of {JUNPEI} with a cold smile, {ROOF}",
      L("junpei", "And she still picked HIM. So now I'll take you instead. Fair's fair.", "cold, ugly")),
    S("close-up of a smartphone lying face up on a bench, its screen showing a red recording dot",
      L("nao", "Got it.", "quiet, off-screen, satisfied")),
    S("only one person: {KAREN} stepping out of the shadows on the rooftop with a terrifying smile, {ROOF}",
      L("karen", "Hello, Junpei. Remember me?", "silky, deadly")),
    S("only one person: {JUNPEI_SCARED} stumbling backward off the bench onto his feet, eyes wide in terror, mouth "
      "open, both hands raised in front of him, {ROOF}",
      L("junpei", "K-Karen?! I did it for you! He didn't deserve you!", "panicking, pleading")),
    S("{KAREN} with a furious face throwing a glass of water into the face of {JUNPEI_SCARED}, the water splashing "
      "over his face and hair, Junpei flinching back with his eyes squeezed shut and mouth open in shock, comic "
      "anime style, {ROOF}",
      L("karen", "You stole three years of my life.", "cold, shaking with rage")),
    S("{NAO} with an angry face slapping {JUNPEI_SCARED} across the cheek with a big comic impact flash, his head "
      "snapping to the side, eyes squeezed shut in pain, mouth open, a small light pink comic handprint outline on "
      "his cheek, normal skin color, no red on his face, no blood, water dripping "
      "from his hair, comic anime style, {ROOF}",
      L("nao", "And you used MY spare key!", "furious")),
    S("only one person: {SOSUKE_HOME} walking onto the rooftop, his face calm and cold, holding out his open hand, "
      "{ROOF}",
      L("sosuke", "Twenty years, Junpei. Give me the key.", "quiet, final")),
    S("only one person: {JUNPEI} dropping a small key into an open hand, his head down, {ROOF}",
      L("junpei", "...Sosuke. I...", "small, ashamed")),
    S("only one person: {SOSUKE_HOME} turning away from him toward the city lights, {ROOF}",
      L("sosuke", "Don't. We're done.", "flat, hurt")),
    S("only one person: {KINU} peeking out from behind a potted plant on the rooftop with her opera glasses and a "
      "phone, {ROOF}",
      L("kinu", "I filmed all of it. The building group chat will LOVE this.", "gleeful")),

    # ---- Ending ----
    S("{NAO} and {KAREN} standing side by side on the rooftop, both crossing their arms and looking away from each "
      "other, {ROOF}",
      L("karen", "For the record, your slap was weak.", "dry"),
      L("nao", "For the record, your water was lukewarm.", "dry"),
      pos="karen:l,nao:r"),
    S("{NAO} and {KAREN} giving each other a quick high five without looking at each other, {ROOF}",
      L("kinu", "A high five! Somebody frame that!", "delighted, off-screen")),
    S("{SOSUKE_HOME} holding both hands of {NAO} on the rooftop at night, {ROOF}",
      L("sosuke", "Nao. I'm sorry you got dragged into a war that wasn't yours.", "gentle, sincere")),
    S("only one person: {NAO} sniffling and smiling up at him, {ROOF}",
      L("nao", "You ate the three-eyed pancake. I was always going to forgive you.", "teary, laughing")),
    S("only one person: {KAREN} standing alone at the railing, her hair blowing, a soft sad smile, {ROOF}",
      L("karen", "Three years I hated you, Sosuke. Turns out I never let you go.", "soft, quiet")),
    S("only one person: {SOSUKE_HOME} shaking his head gently with a kind but firm face, {ROOF}",
      L("sosuke", "I'm married, Karen. I chose Nao. I'd choose her again.", "gentle, firm")),
    S("only one person: close-up of {KAREN} smiling slowly, her eyes lighting up with a challenge, {ROOF}",
      L("karen", "Mm. Then I'll just have to make you choose again.", "purring, determined")),
    S("only one person: {KAREN} pointing at the viewer with a confident smirk, the city lights behind her, {ROOF}",
      L("karen", "I'm not giving up. One day you'll be mine, Sosuke Arima.", "confident, playful, fierce")),
    S("only one person: {NAO} rolling up her sleeves with a fierce grin, {ROOF}",
      L("nao", "Over my dead pancake.", "fierce, playful")),
    S("{NAO} and {KAREN} standing chest to chest and nose to nose, glaring and smirking, sparks between their eyes, "
      "the city lights behind, comic anime style, {ROOF}",
      L("nao", "He's MINE.", "growling"),
      L("karen", "For now, sweetie.", "purring"),
      pos="nao:l,karen:r"),
    S("only one person: {SOSUKE_HOME} with his face in his hand and a tired smile, {ROOF}",
      L("sosuke", "I'm standing right here...", "sighing")),
    S("chest-up close shot of {NAO} on the left and {KAREN} on the right standing upright facing each other, both "
      "with straight backs and heads held high, chins up, heads not tilted, their faces a few inches apart and not "
      "touching, both puffing out their chests so their chests press against each other with no gap between "
      "their bodies, glaring and shouting at the same time, comic anime rivalry standoff, {ROOF}",
      L("nao", "STAY OUT OF THIS!", "shouting"),
      L("karen", "Stay out of this, darling.", "at the same time, cool"),
      pos="nao:l,karen:r"),

    # ---- Episode 2 door ----
    S("only one person: {SOSUKE} walking up to the glass doors of a modern office building on a sunny morning, "
      "coffee in hand, a relieved smile",
      L("sosuke", "Monday. A normal, quiet Monday. Finally.", "relieved, content")),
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
