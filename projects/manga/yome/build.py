"""Builds script.json for YOME ("bride"), a ~13-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/yome/build.py
Original story and characters (the channel owner's pick, PITCHES.md #19). Male lead, Yusei Takamine (26), heir to the
Takamine Hotels who eats dinner every night at a tiny back-street restaurant run by Aoi (26), a bold chef. He proposes
in her kitchen over beef stew, and then she meets his mother: Setsuko Takamine (45, looks 35), the glamorous widowed
CEO everyone calls the Ice Queen of Ginza. The two women hate each other on sight, and it grows the way real rivalry
does: two dishes slid toward him at once, a 7 a.m. call every single morning, an envelope of money to disappear, a
matchmaking photo; then the war: a wine splash at the engagement party, a hat war that ends in the villa pool, a slap
at the dress fitting.
Twist: his charming cousin Shuji fed both women lies. He bought Aoi's building with Setsuko's seal, told Aoi that
Setsuko worked her husband to death, and gave Setsuko an old photo of Aoi hugging "another man" (her brother). He
has been taking money from the hotel and needs to be named heir before the audit. Old butler Hattori tells Yusei the
truth about his father; assistant chef Tamaki tells Setsuko who the man in the photo is. The two women team up, fake
a disinheritance at the anniversary gala, and Aoi gets Shuji to confess in the wine cellar on a hidden microphone.
Ending: they cook the wedding dinner side by side, still fighting about salt. Episode 2 door: Aoi's mother Sumire
arrives, Setsuko's old high-school rival.
Adult cast only (24-70). Glamorous and spicy but YouTube-safe: stylish outfits, a little skin at most (shoulders,
collarbone, a one-piece swimsuit with a wrap), nothing explicit, no kisses. The rivalry is between the two women;
Setsuko's side is a mother's possessiveness, never romance. Yusei stays loyal to Aoi.
Format: one illustrated panel per beat; the story is told in what the characters say to each other, in oval speech
bubbles (no inner monologue; narration only for three short time cards), blue words for male speakers, pink for
female ones, every line acted with ElevenLabs v3. Each scene stays in one place and one time, its panels following
each other shot by shot, and every change of place gets a bridge panel (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

YUSEI_FACE = ("a tall 26-year-old Japanese man with neat short black hair swept back a little, warm dark eyes, a "
              "gentle smile and a lean build, no glasses")
AOI_FACE = ("a bold 26-year-old Japanese woman with a glossy dark brown chin-length bob with a few red streaks, "
            "sharp confident brown eyes, a cocky grin and a toned curvy figure")
SETSUKO_FACE = ("a glamorous Japanese woman who looks about 35, with glossy black hair in one thick long single braid "
                "draped over her shoulder and hanging down her front, sharp almond-shaped eyes with winged eyeliner, deep red lipstick, "
                "pearl earrings and an elegant curvy figure")
SHUJI_FACE = ("a 30-year-old Japanese man with wavy chestnut hair parted in the middle, a charming dimpled smile "
              "and sly narrow eyes")
C = {
    "YUSEI": f"Yusei ({YUSEI_FACE}, wearing a charcoal gray suit, a white shirt and a dark green tie)",
    "YUSEI_HOME": f"Yusei ({YUSEI_FACE}, wearing a white shirt with rolled-up sleeves and dark jeans)",
    "YUSEI_TUX": f"Yusei ({YUSEI_FACE}, wearing a black tuxedo with a black bow tie)",
    "YUSEI_POOL": f"Yusei ({YUSEI_FACE}, wearing a light blue short-sleeved linen shirt and beige shorts)",
    "AOI": (f"Aoi ({AOI_FACE}, wearing a cropped black leather jacket over a fitted white T-shirt and high-waisted "
            "black jeans)"),
    "AOI_CHEF": (f"Aoi ({AOI_FACE}, wearing a white chef's jacket with rolled-up sleeves and a red bandana tied over "
                 "her hair)"),
    "AOI_HOME": f"Aoi ({AOI_FACE}, her hair clipped up, wearing a loose white T-shirt and gray sweatpants)",
    "AOI_DRESS": (f"Aoi ({AOI_FACE}, wearing a fitted emerald green satin knee-length dress with thin straps and a "
                  "modest neckline showing her shoulders and collarbone)"),
    "AOI_POOL": (f"Aoi ({AOI_FACE}, wearing a black one-piece swimsuit with a sheer black wrap skirt tied at her hip "
                 "and a gigantic straw sun hat)"),
    "AOI_GOWN": (f"Aoi ({AOI_FACE}, wearing a huge frilly white wedding ballgown with puffy sleeves, layers of ruffles "
                 "and a high collar)"),
    "SETSUKO": (f"Setsuko ({SETSUKO_FACE}, wearing a fitted black knee-length dress with long sleeves and a pearl "
                "necklace)"),
    "SETSUKO_GALA": (f"Setsuko ({SETSUKO_FACE}, wearing a long fitted deep red satin off-the-shoulder evening gown "
                     "with a modest neckline showing her shoulders and collarbone, a pearl necklace)"),
    "SETSUKO_POOL": (f"Setsuko ({SETSUKO_FACE}, wearing a red one-piece swimsuit with a sheer red wrap skirt tied at "
                     "her hip, a wide black sun hat and dark sunglasses)"),
    "SETSUKO_APRON": (f"Setsuko ({SETSUKO_FACE}, wearing a plain black apron over her fitted black long-sleeved "
                      "dress, her sleeves pushed up)"),
    "SHUJI": f"Shuji ({SHUJI_FACE}, wearing a light gray three-piece suit with a pink pocket square)",
    "SHUJI_POOL": f"Shuji ({SHUJI_FACE}, wearing a white linen shirt open at the collar and beige trousers)",
    "SHUJI_SCARED": (f"Shuji ({SHUJI_FACE}, wearing a light gray three-piece suit, NOT smiling, his face pale and "
                     "panicked, sweating, his hair messed up)"),
    "HATTORI": ("Hattori (a tall thin 70-year-old Japanese butler with neat white hair, a neat white mustache and a "
                "calm deadpan face, wearing a black tailcoat and white gloves)"),
    "TAMAKI": ("Tamaki (a cheerful 24-year-old Japanese woman with a short messy orange-dyed ponytail and freckles, "
               "wearing a black kitchen apron over a blue striped shirt)"),
    "SUMIRE": ("Sumire (a glamorous 50-year-old Japanese woman with a sleek black bob with silver streaks, sharp "
               "confident eyes, purple lipstick, wearing a lavender silk coat and big dark sunglasses pushed up on "
               "her head)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
for _k in list(C):
    if _k.startswith("AOI"):
        C[_k + "_SAD"] = C[_k].replace("a cocky grin and ", "a hurt unsmiling face with wet eyes, and ")
    elif _k.startswith("YUSEI"):
        C[_k + "_SAD"] = C[_k].replace("a gentle smile and ", "a worried unsmiling face and ")
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {KITCHEN} etc. in the prompts
P = {
    "STREET": ("on a narrow old Tokyo back street at night, a tiny wooden restaurant with a red noren curtain over "
               "the door and glowing paper lanterns"),
    "COUNTER": ("at the wooden counter of a tiny cozy back-street restaurant at night, a few stools, warm paper "
                "lanterns, an open kitchen with steaming pots behind the counter"),
    "COUNTER_DAY": ("at the wooden counter of a tiny cozy back-street restaurant at lunchtime, a few stools, daylight "
                    "through the door curtain, an open kitchen with steaming pots behind the counter"),
    "KITCHEN": ("in the small busy kitchen of a tiny restaurant, hanging pans, steaming pots, sacks of rice, a "
                "wooden cutting board"),
    "CAR": "in the back seat of a black luxury car at night, city lights in the windows",
    "HOTEL": ("in front of the grand entrance of a luxury hotel in Ginza at night, glass doors, golden light, a "
              "black car at the curb"),
    "PENTHOUSE": ("in a grand penthouse hall at the top of a luxury hotel, a sweeping marble staircase, a crystal "
                  "chandelier, black and gold decor"),
    "DINING": ("in a formal penthouse dining room at night, a long table with a white tablecloth, candles, silver "
               "cutlery, a chandelier"),
    "APT": ("in a small bright apartment kitchen in the morning, a counter with two stools, plants on the "
            "windowsill, sunlight"),
    "APT_NIGHT": ("in a small cozy apartment living room at night, a gray sofa, a low table, warm lamplight, "
                  "plants, city lights outside the window"),
    "OFFICE": ("in a sleek CEO office on the top floor of a luxury hotel, a black desk, floor-to-ceiling windows "
               "over the Ginza skyline"),
    "OFFICE_DAWN": ("in a sleek CEO office on the top floor of a luxury hotel at dawn, a black desk, "
                    "floor-to-ceiling windows over the Ginza skyline in pink morning light"),
    "BALLROOM": ("in a luxury hotel ballroom at night with crystal chandeliers, round tables with white cloths, "
                 "guests in evening wear"),
    "ROOF": ("in a quiet hotel rooftop garden at night, paper lanterns, a wooden bench, potted maples, the Ginza "
             "lights all around"),
    "VILLA": ("at the pool of a white seaside villa in Hayama on a sunny summer day, a bright blue pool, sun "
              "loungers, palm trees, the ocean behind"),
    "BOUTIQUE": ("in an elegant bridal boutique, white gowns on mannequins, a big round mirror, a small round "
                 "fitting platform, velvet chairs"),
    "BOUTIQUE_DOOR": "in front of the glass door of an elegant bridal boutique on a sunny shopping street",
    "CELLAR": ("in a dim hotel wine cellar, rows of wine bottles on wooden racks, a small wooden tasting table, "
               "warm lamplight"),
}
GUESTS = "guests in elegant evening wear"
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Yusei telling the story (3 time cards)
    "yusei": "TX3LPaxmHKxFdv7VOQHJ",      # Liam: warm, easygoing, stuck in the middle
    "aoi": "EXAVITQu4vr4xnSDxMaL",        # Sarah: bold, cocky, quick
    "setsuko": "Xb7hH8MSUJpSbSDYk0k2",    # Alice: crisp, regal, icy
    "shuji": "bIHbv24MWmeRgasZH58o",      # Will: easy charm (the cousin)
    "hattori": "pqHfZKP75CvOlQylNhV4",    # Bill: the deadpan old butler
    "tamaki": "FGY2WhTYpPnrIDTdsKH5",     # Laura: the gossiping assistant chef
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: a party guest
    "guest2": "XrExE9yKIg1WjnnlVkGX",     # Matilda: a party guest / the seamstress
    "sumire": "pFZP5JQG7iQjIQuC4Bku",     # Lily: Aoi's mother (episode 2 door)
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["yusei", "shuji", "hattori", "guest"]
FEMALE = ["aoi", "setsuko", "tamaki", "guest2", "sumire", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "yusei": "am_michael", "aoi": "af_nicole", "setsuko": "bf_emma",
          "shuji": "am_puck", "hattori": "bm_george", "tamaki": "af_sky", "guest": "am_eric",
          "guest2": "bf_isabella", "sumire": "af_bella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="aoi:l,setsuko:r" keeps those speakers' bubbles on that side (default: the emptiest corner)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P, GUESTS=GUESTS) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the engagement party ----
    S("{SETSUKO_GALA} and {AOI_DRESS} standing nose to nose in the middle of a ballroom, both holding glasses of red "
      "wine, glaring, sparks between their eyes, {GUESTS} stepping back, {BALLROOM}",
      L("setsuko", "You are not good enough for my son.", "icy, quiet"),
      L("aoi", "Funny. I was about to say the same about his mother.", "cocky, low"),
      pos="setsuko:l,aoi:r"),
    S("only one person: close-up of {SETSUKO_GALA} raising her wine glass with a slow icy smile, {BALLROOM}",
      L("setsuko", "Careful, little cook. This gown costs more than your restaurant.", "purring, dangerous")),
    S("only one person: close-up of {AOI_DRESS} gripping her wine glass with blazing eyes, {BALLROOM}",
      L("aoi", "Chef. And this wine is about to cost you that gown.", "growling")),
    S("only one person: {HATTORI} standing behind a marble pillar holding a neat stack of white towels, deadpan, "
      "{BALLROOM}",
      L("hattori", "I brought towels. I had a feeling.", "dry, deadpan")),
    S("only one person: {YUSEI_TUX} frozen between the tables holding two plates of cake, sweating, {BALLROOM}",
      L("yusei", "...How did the two women I love most end up like this?", "dazed, under his breath")),

    # ---- The proposal ----
    S("a wide view {STREET}, a warm glow from the doorway",
      L(N, "Three months earlier.", "calm, low")),
    S("{YUSEI} pushing aside the red door curtain and stepping in, {AOI_CHEF} behind the counter pointing a ladle at "
      "him with a grin, {COUNTER}",
      L("aoi", "You again? A whole year, every single night, Mr. Salaryman.", "teasing"),
      L("yusei", "Best food in Tokyo. Worst manners. I can't stay away.", "warm, smiling")),
    S("only one person: {AOI_CHEF} sliding a steaming bowl of beef stew across the counter with a cocky grin, "
      "{COUNTER}",
      L("aoi", "My grandmother's beef stew. Say it's good or get out.", "cocky")),
    S("only one person: {YUSEI} at the counter eating a spoonful of stew with his eyes closed in bliss, {COUNTER}",
      L("yusei", "It's good. It's so good I want to cry.", "blissful")),
    S("only one person: {TAMAKI} peeking out of the kitchen doorway holding a tray, whispering with a sly grin, "
      "{COUNTER}",
      L("tamaki", "Chef, he's been here every night for a year. Marry him already!", "whispering loudly")),
    S("only one person: {AOI_CHEF} throwing a dish towel toward the kitchen doorway, blushing, {COUNTER}",
      L("aoi", "Tamaki! Go wash the pans!", "flustered, shouting")),
    S("{YUSEI} standing at the counter holding out an open ring box toward {AOI_CHEF}, who freezes with a ladle in "
      "her hand, {COUNTER}",
      L("yusei", "Aoi. I don't want to eat dinner anywhere else. Ever. Will you marry me?", "nervous, sincere")),
    S("only one person: close-up of {AOI_CHEF} with teary eyes and a huge trembling grin, still holding the ladle, "
      "{COUNTER}",
      L("aoi", "You proposed... in my kitchen... over beef stew?", "teary, laughing")),
    S("{AOI_CHEF} hugging {YUSEI} tightly across the end of the counter, {TAMAKI} cheering with both arms up in the "
      "background, {COUNTER}",
      L("aoi", "YES! Obviously yes, you idiot!", "laughing, crying"),
      L("tamaki", "FINALLY!", "cheering, off to the side")),
    S("only one person: {YUSEI} scratching the back of his head with an awkward smile, {COUNTER}",
      L("yusei", "Before you say yes for real... there's something about my family.", "awkward")),
    S("only one person: {AOI_CHEF} raising one eyebrow with her arms crossed, {COUNTER}",
      L("aoi", "You're married? You're in debt? You're a spy?", "suspicious, quick")),
    S("only one person: {YUSEI} holding up his phone screen toward the viewer, showing a magazine cover with an "
      "elegant woman in black on it, {COUNTER}",
      L("yusei", "My mother is Setsuko Takamine.", "quiet, bracing himself")),
    S("only one person: {AOI_CHEF} dropping her ladle in shock, her jaw hanging open, comic anime style, {COUNTER}",
      L("aoi", "THE Setsuko Takamine? The Ice Queen of Ginza? Takamine HOTELS?!", "shocked, shrieking")),
    S("only one person: {TAMAKI} fainting backward onto a sack of rice, comic anime style, {KITCHEN}",
      L("tamaki", "We're marrying into a HOTEL?!", "squeaking")),
    S("only one person: {YUSEI} at the restaurant counter holding up his car key with a nervous smile, {COUNTER}",
      L("yusei", "She wants to meet you. Tonight. Dinner at the hotel. The car's outside.", "nervous, brave")),

    # ---- Meeting the Ice Queen ----
    S("{YUSEI} and {AOI} sitting in the back seat of a car, Aoi nervously checking her reflection in a small hand "
      "mirror, {CAR}",
      L("aoi", "Does she bite?", "nervous"),
      L("yusei", "Only on Tuesdays.", "deadpan"),
      L("aoi", "Today IS Tuesday!", "panicking")),
    S("{YUSEI} and {AOI} stepping out of the black car, {HATTORI} bowing at the glass doors, {HOTEL}",
      L("hattori", "Welcome home, young master. Madam is waiting upstairs. She is... in a mood.", "dry, polite")),
    S("only one person: {HATTORI} glancing sideways with a deadpan face, holding the glass door open, {HOTEL}",
      L("hattori", "A leather jacket. Bold choice, miss. I'll pray for you.", "deadpan")),
    S("only one person: {SETSUKO} slowly walking down a sweeping marble staircase, one gloved hand on the rail, "
      "looking down coldly, {PENTHOUSE}",
      L("setsuko", "So. You're the one who's been stealing my son's dinners.", "cool, slow")),
    S("only one person: {AOI} at the bottom of the stairs staring up with her mouth open, {PENTHOUSE}",
      L("aoi", "Wait. Yusei, your SISTER is gorgeous!", "stunned, whispering")),
    S("only one person: close-up of {SETSUKO} pausing on the stairs with a tiny pleased smile, {PENTHOUSE}",
      L("setsuko", "...I like her already.", "pleased, quiet")),
    S("{SETSUKO} and {AOI} face to face at the bottom of the staircase, Setsuko looking her up and down coldly, "
      "{PENTHOUSE}",
      L("setsuko", "I'm his mother. And now I like her a little less.", "icy"),
      L("aoi", "His MOTHER? You had him at what, twelve?", "blurting"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {SETSUKO} turning away toward the dining room with a cold smile, {PENTHOUSE}",
      L("setsuko", "Nineteen. Flattery won't save you. Dinner.", "crisp")),

    # ---- The first dinner ----
    S("{SETSUKO} at the head of a long table, {YUSEI} and {AOI} seated on either side, a waiter bringing silver "
      "domes, {DINING}",
      L("setsuko", "My head chef prepared tonight's dinner. Three Michelin stars.", "proud, cool")),
    S("only one person: {AOI} setting a plain clay pot on the elegant table with a defiant grin, {DINING}",
      L("aoi", "I brought my own. Beef stew. Three generations of grandmothers.", "defiant")),
    S("only two women, seen from Yusei's seat across the table: {SETSUKO} on the left and {AOI} on the right, each "
      "pushing a plate of food toward the viewer at the same moment with a competitive smile, Aoi's hair a short "
      "chin-length dark brown bob with red streaks and no braid, {DINING}",
      L("setsuko", "Eat mine first.", "sweet, firm"),
      L("aoi", "Eat mine first.", "at the same time"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {YUSEI} eating with a spoon in each hand from two plates at once, sweating, comic anime "
      "style, {DINING}",
      L("yusei", "Both. I'm eating both. They're both perfect.", "desperate, muffled")),
    S("only one person: {SETSUKO} dabbing her lips with a napkin after tasting the stew, {DINING}",
      L("setsuko", "Too much salt.", "flat")),
    S("only one person: {AOI} chewing a bite of an elegant tiny dish slowly, unimpressed, {DINING}",
      L("aoi", "Not enough soul.", "flat")),
    S("{SETSUKO} and {AOI} glaring at each other across the table, sparks between their eyes, {DINING}",
      L("setsuko", "Soul doesn't pay the rent, darling.", "sweet poison"),
      L("aoi", "Neither does a frozen heart, ma'am.", "sweet poison"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {SHUJI} walking into the dining room holding a bouquet of red roses with a charming smile, "
      "{DINING}",
      L("shuji", "Sorry I'm late! You must be Aoi. Welcome to the family!", "warm, charming")),
    S("only two people: {SHUJI} handing a bouquet of red roses across the table to {AOI}, who takes it with a "
      "surprised look, Shuji winking, {DINING}",
      L("shuji", "Shuji. The cousin. I run the hotel restaurants. Don't let Auntie scare you. Her bark is worse "
        "than her bite.", "friendly, conspiratorial")),
    S("only one person: {SETSUKO} sipping red wine, her eyes narrowed, {DINING}",
      L("setsuko", "My bite is excellent, Shuji.", "dry")),
    S("only one person: {SETSUKO} setting down her glass and looking straight ahead coldly, {DINING}",
      L("setsuko", "Three months to the wedding, Miss Aoi. If you're still here by then, I'll be surprised.",
        "cold, measured")),
    S("only one person: {AOI} leaning forward on her elbows with a fierce grin, {DINING}",
      L("aoi", "Then get ready to be surprised... Mother.", "fierce, playful")),
    S("only one person, a single butler and nobody else: {HATTORI} standing alone beside the empty dinner table "
      "pouring water from a silver pitcher into a glass, deadpan, no one seated at the table, {DINING}",
      L("hattori", "Round one: a draw. I'll fetch dessert. And a fire extinguisher.", "deadpan, quiet")),

    # ---- Seven a.m. ----
    S("{AOI_HOME} flipping an omelette at the stove, {YUSEI_HOME} at the counter, his phone ringing and buzzing on "
      "the counter, {APT}",
      L("aoi", "Seven a.m. on the dot. Who calls at seven?", "suspicious")),
    S("only one person: {YUSEI_HOME} on the phone with an apologetic smile, {APT}",
      L("yusei", "Morning, Mom. ...Yes, I'm eating breakfast. ...Yes, a real one.", "patient, sheepish")),
    S("only one person: {SETSUKO} standing at her office window holding a phone to her ear and a coffee cup, "
      "{OFFICE_DAWN}",
      L("setsuko", "Is she feeding you properly? You looked thin last night.", "concerned, cool")),
    S("only one person: {AOI_HOME} pointing her spatula at the phone, outraged, {APT}",
      L("aoi", "Thin?! He ate TWO dinners!", "outraged")),
    S("only one person: {YUSEI_HOME} covering the phone with his hand, {APT}",
      L("yusei", "She's called me at seven every morning since I was born. It's... a thing.", "whispering, sheepish")),
    S("only one person: {AOI_HOME} sliding the omelette onto a plate with a stiff forced smile, {APT}",
      L("aoi", "Cute. Every morning. Forever. Great.", "forced cheer")),
    S("only one person: {AOI_HOME} grabbing her bag and her red bandana at the apartment front door, {APT}",
      L("aoi", "Right. I have a restaurant to open. The lunch rush waits for no mother.", "brisk, wry")),

    # ---- The Ice Queen comes to lunch ----
    S("only one person: {TAMAKI} rushing in from the door curtain at lunchtime, pointing behind her, {COUNTER_DAY}",
      L("tamaki", "Chef! A black car just parked outside! A lady in pearls is getting out!", "panicking")),
    S("only one person: {SETSUKO} sitting on a stool at the counter like a queen, taking off her gloves, "
      "{COUNTER_DAY}",
      L("setsuko", "One of everything, please. Today I'm a customer.", "regal")),
    S("only one person: {AOI_CHEF} chopping onions very hard with a forced smile, {COUNTER_DAY}",
      L("aoi", "Welcome to my restaurant. Enjoy your meal. Choke a little.", "sweet, through her teeth")),
    S("only one person: {SETSUKO} tasting miso soup from a small spoon, {COUNTER_DAY}",
      L("setsuko", "This miso is from a supermarket.", "flat")),
    S("only one person: {AOI_CHEF} slamming her knife into the cutting board, {COUNTER_DAY}",
      L("aoi", "It's from my grandmother's barrel. Forty years old.", "seething")),
    S("only one person: {SETSUKO} tasting a bite of rice, a flicker of surprise in her eyes that she hides at once, "
      "{COUNTER_DAY}",
      L("setsuko", "...Hm. The rice is acceptable.", "grudging, quiet")),
    S("only one person: {TAMAKI} whispering behind her tray with sparkling eyes, {KITCHEN}",
      L("tamaki", "Chef! 'Acceptable' from the Ice Queen is basically a Michelin star!", "excited whisper")),
    S("only one person: {SETSUKO} standing up and laying a thick white envelope on the counter, {COUNTER_DAY}",
      L("setsuko", "For the meal. And a little extra. For you to disappear quietly.", "cold, polite")),
    S("only one person: {AOI_CHEF} tearing the envelope in half, banknotes fluttering in the air, {COUNTER_DAY}",
      L("aoi", "I don't do quiet.", "fierce")),

    # ---- The cousin's whisper ----
    S("only one person: {SHUJI} standing in the restaurant doorway at closing time, holding up a bottle of wine with "
      "a sympathetic smile, {COUNTER}",
      L("shuji", "I heard Auntie came by. Thought you could use a drink.", "warm, sympathetic")),
    S("{SHUJI} and {AOI_CHEF} sitting at the counter late at night, Shuji pouring her a glass of wine, {COUNTER}",
      L("shuji", "She did this to my mother too. Drove her out of the family. Nobody even says her name now.",
        "sad, confiding")),
    S("only one person: {AOI_CHEF} frowning into her glass, uneasy, {COUNTER}",
      L("aoi", "Why would she do that?", "uneasy")),
    S("only one person: {SHUJI} leaning in with a sad, careful face, {COUNTER}",
      L("shuji", "Control. She worked Yusei's father until his heart gave out. She'll do the same to you.",
        "low, grave")),
    S("only one person: {AOI_CHEF_SAD} staring down at the counter, hurt and shaken, eyes downcast, not smiling, "
      "{COUNTER}",
      L("aoi", "...Yusei never told me that.", "hurt, quiet")),
    S("only one person: {SHUJI} smiling into his wine glass while looking away, a cold glint in his eye, {COUNTER}",
      L("shuji", "Of course he didn't. He's her son.", "soft, sly")),

    # ---- The photo ----
    S("only one person: {SHUJI} knocking on a glass office door with a worried face, a folder under his arm, "
      "{OFFICE}",
      L("shuji", "Auntie? Do you have a minute? It's about Yusei's fiancée.", "worried")),
    S("only one person: {SETSUKO} at her desk pulling a photograph out of a folder, her face hardening, {OFFICE}",
      L("setsuko", "Who is this man with his arms around her?", "cold")),
    S("only one person: {SHUJI} standing by the desk with a sad, careful face, {OFFICE}",
      L("shuji", "A friend says she still sees him. Auntie... I think she's after the Takamine money.",
        "reluctant, grave")),
    S("only one person: close-up of {SETSUKO} gripping the edge of the photo with a cold hard stare, her dark brown "
      "eyes narrowed, {OFFICE}",
      L("setsuko", "Thank you, Shuji. You've always looked after this family.", "quiet, cold")),
    S("only one person: {SHUJI} bowing his head, a smirk hidden behind his bow, {OFFICE}",
      L("shuji", "Always, Auntie.", "humble, sly")),

    # ---- The matchmaking photo ----
    S("{YUSEI_HOME} coming in the front door in the evening, {AOI_HOME} waiting on the sofa holding up a glossy "
      "folder, {APT_NIGHT}",
      L("aoi", "Your mother's butler dropped this off. 'Miss Kujo. Hotel heiress. Lunch on Saturday.'",
        "sweet, dangerous")),
    S("only one person: {YUSEI_HOME} holding up both hands, {APT_NIGHT}",
      L("yusei", "I'm not going! She sends one every month. I throw them away.", "panicked")),
    S("only one person: {AOI_HOME} looking at the photo in the folder with a jealous pout, {APT_NIGHT}",
      L("aoi", "She's pretty. Is she prettier than me?", "small, jealous")),
    S("only one person: {YUSEI_HOME} dropping the folder into a trash can with a smile, {APT_NIGHT}",
      L("yusei", "Nobody's prettier than a woman who threatens customers with a ladle.", "warm, teasing")),
    S("{AOI_HOME} laughing despite herself and poking {YUSEI_HOME} in the chest on the sofa, {APT_NIGHT}",
      L("aoi", "...Smooth. Too smooth. I'm still angry.", "laughing, pouting")),
    S("only one person: a wide view of a tiny wooden restaurant with a red door curtain on a narrow old Tokyo back "
      "street the next morning, {TAMAKI} running up the street toward the door waving an envelope",
      L("tamaki", "Chef! CHEF! Open up! You need to see this!", "panicked, shouting")),

    # ---- The building ----
    S("only one person: {TAMAKI} running into the kitchen in the morning waving a letter, {KITCHEN}",
      L("tamaki", "Chef! A letter from the landlord! The building's been SOLD!", "panicked")),
    S("only one person: {AOI_CHEF} reading a letter, her hands shaking, {KITCHEN}",
      L("aoi", "'New owner: Takamine Group. Your lease ends in thirty days.'", "reading, hollow")),
    S("only one person: {AOI_CHEF} crumpling the letter in her fist, furious, {KITCHEN}",
      L("aoi", "She bought my building. She actually bought my building.", "shaking with fury")),
    S("only one person: {AOI_CHEF} pulling off her bandana with a fierce face, {KITCHEN}",
      L("aoi", "The engagement party's tonight, right? Good. I'll be there.", "dangerous, calm")),

    # ---- The engagement party ----
    S("a wide view {BALLROOM}, a string quartet playing",
      L("guest", "The Takamine engagement party! Half of Ginza is here!", "excited, gossiping")),
    S("{YUSEI_TUX} and {AOI_DRESS} walking into the ballroom arm in arm, guests turning to look, {BALLROOM}",
      L("yusei", "Smile. Just survive tonight. Please.", "whispering"),
      L("aoi", "I'm smiling. This is my smile.", "through her teeth")),
    S("only one person: {SETSUKO_GALA} turning away from a group of guests holding a glass of red wine, {BALLROOM}",
      L("setsuko", "Miss Aoi. You came. How brave.", "cool")),
    S("{SETSUKO_GALA} and {AOI_DRESS} face to face, Aoi holding up a crumpled letter, {BALLROOM}",
      L("aoi", "You bought my building.", "low, furious"),
      L("setsuko", "I have no idea what you're talking about.", "cool"),
      pos="aoi:r,setsuko:l"),
    S("only one person: {SETSUKO_GALA} holding up a photograph between two fingers, {BALLROOM}",
      L("setsuko", "But I do know about him. Who is he, darling?", "icy")),
    S("only one person: close-up of {AOI_DRESS} staring at the photo, confused, then furious, {BALLROOM}",
      L("aoi", "Where did you get that?!", "shocked, angry")),
    S("{SETSUKO_GALA} and {AOI_DRESS} standing nose to nose holding glasses of red wine, glaring, sparks between "
      "their eyes, {BALLROOM}",
      L("setsuko", "You are not good enough for my son.", "icy, quiet"),
      L("aoi", "Funny. I was about to say the same about his mother.", "cocky, low"),
      pos="setsuko:l,aoi:r"),
    S("{SETSUKO_GALA} flicking her glass of red wine onto the front of the dress of {AOI_DRESS}, guests gasping, "
      "{BALLROOM}",
      L("guest2", "She did NOT!", "gasping")),
    S("{AOI_DRESS} on the left flinging a tall champagne flute toward {SETSUKO_GALA} on the right, a splash of clear "
      "sparkling champagne flying through the air and hitting Setsuko's hair, Setsuko flinching with her eyes shut, "
      "Aoi's face clean and dry, her other hand on her hip, each woman has exactly two arms and two hands, comic "
      "anime style, {BALLROOM}",
      L("aoi", "Oops. My hand slipped.", "sweet, deadly")),
    S("only one person: {SETSUKO_GALA} standing perfectly still, her black hair wet and flattened with a few wet "
      "strands across her forehead, a single drop falling from the tip of her braid, calmly dabbing her cheek with a "
      "white cloth napkin, her face, neck and chest dry and clean, no drips on her skin, her lips closed, deadly "
      "calm, {BALLROOM}",
      L("setsuko", "This gown was custom-made. In Milan.", "deadly calm")),
    S("only one person: {HATTORI} stepping forward holding out two white towels, deadpan, {BALLROOM}",
      L("hattori", "Towels, ladies. As predicted.", "deadpan")),
    S("only one person: {YUSEI_TUX_SAD} holding his head in both hands in panic and despair, not smiling, comic "
      "anime style, {BALLROOM}",
      L("yusei", "Mom! Aoi! This is our ENGAGEMENT party!", "despairing")),
    S("only one person: {SHUJI} at the edge of the crowd hiding a smile behind his champagne glass, {BALLROOM}",
      L("shuji", "What a shame. They were getting along so well.", "soft, amused")),
    S("{YUSEI_TUX} leading {AOI_DRESS} by the hand out of the ballroom through tall glass doors toward the stairs to "
      "the roof, {GUESTS} staring behind them, {BALLROOM}",
      L("yusei", "Aoi. Up to the roof. Now. Before Hattori runs out of towels.", "firm, gentle")),
    S("{YUSEI_TUX} and {AOI_DRESS} sitting on a bench in a rooftop garden at night, Aoi wrapped in his jacket, a wine "
      "stain on her dress, {ROOF}",
      L("aoi", "Your mother has a photo of me. From culinary school. Someone gave it to her.", "quiet, shaken")),
    S("only one person: {YUSEI_TUX} looking at the city lights with a troubled face, {ROOF}",
      L("yusei", "And you think she bought your building. Something's wrong, Aoi. My mother is cold. She isn't a "
        "liar.", "thoughtful")),
    S("only one person: {AOI_DRESS} hugging his jacket around herself and looking away, stubborn, {ROOF}",
      L("aoi", "Then who is?", "stubborn, quiet")),

    # ---- The villa pool ----
    S("a wide view of the villa pool, {VILLA}",
      L(N, "One month later.", "calm, low")),
    S("only one person: {SETSUKO_POOL} lounging on a sun lounger under her wide black hat, lowering her sunglasses, "
      "{VILLA}",
      L("setsuko", "The family summer party. Attendance is mandatory, darling.", "languid")),
    S("only one person: {AOI_POOL} stepping onto the pool deck under her gigantic straw hat, smirking, {VILLA}",
      L("aoi", "Wouldn't miss it, Mother.", "smirking")),
    S("only one person: {SETSUKO_POOL} sitting up, her sunglasses sliding down her nose, staring, {VILLA}",
      L("setsuko", "Is that hat... bigger than mine?", "disbelieving")),
    S("only one person: {AOI_POOL} adjusting her gigantic hat with a smug face, {VILLA}",
      L("aoi", "Twice as big. I measured.", "smug")),
    S("only one person: {HATTORI} standing by the pool holding a tray of drinks, deadpan, {VILLA}",
      L("hattori", "The hat war has begun. I'll stand well back.", "deadpan")),
    S("only one person: {SHUJI_POOL} at the poolside bar raising a cocktail with a grin, {VILLA}",
      L("shuji", "Ladies, it's a party! Can't we all be friends?", "cheerful, insincere")),
    S("{SETSUKO_POOL} and {AOI_POOL} face to face at the edge of the pool, the brims of their hats touching, "
      "glaring, {VILLA}",
      L("setsuko", "You ruined my gown.", "low"),
      L("aoi", "You tried to buy my life.", "low"),
      pos="setsuko:l,aoi:r"),
    S("only two people: {SETSUKO_POOL} and {AOI_POOL} still gripping each other's hat brims, losing their balance "
      "at the very edge of the pool and toppling sideways into the water, their feet slipping off the edge, one "
      "foot already splashing into the pool, water spraying up around them, comic anime style, {VILLA}",
      L("yusei", "Wait, wait, the pool!", "shouting")),
    S("{SETSUKO_POOL} and {AOI_POOL} falling into the pool together with a huge splash, their hats flying into the "
      "air, nobody else in the water, {VILLA}",
      L("guest2", "Aunt Setsuko is in the POOL!", "shrieking, off-screen")),
    S("{SETSUKO_POOL} and {AOI_POOL} standing waist-deep in the pool, soaked, hair dripping, still glaring at each "
      "other, {VILLA}",
      L("setsuko", "This isn't over.", "dripping, furious"),
      L("aoi", "Ma'am, it hasn't even started.", "dripping, fierce"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {YUSEI_POOL} at the edge of the pool holding out two towels with a tired sigh, {VILLA}",
      L("yusei", "Towels. Hattori taught me.", "sighing")),

    # ---- The dress fitting ----
    S("only one person: {AOI} standing outside a bridal boutique reading a text on her phone, annoyed, "
      "{BOUTIQUE_DOOR}",
      L("aoi", "'Dress fitting. Two o'clock. My designer. Don't be late.' She picks my DRESS too?", "reading, annoyed")),
    S("only one person: {SETSUKO} sitting on a velvet chair with her legs crossed, sipping tea, {BOUTIQUE}",
      L("setsuko", "You're late.", "cool")),
    S("only one person: {AOI_GOWN} standing on the fitting platform in front of a big round mirror, frowning at her "
      "reflection, {BOUTIQUE}",
      L("aoi", "I look like a wedding cake.", "flat")),
    S("only one person: {SETSUKO} tilting her head with a cool smile, {BOUTIQUE}",
      L("setsuko", "A very expensive wedding cake. You'll wear it.", "cool")),
    S("only one person: a nervous elegant Japanese seamstress with a measuring tape around her neck and pins in "
      "her mouth, kneeling by the hem of a frilly white gown, {BOUTIQUE}",
      L("guest2", "M-maybe a little less frill...?", "nervous, squeaky")),
    S("{SETSUKO} standing at the fitting platform facing {AOI_GOWN}, both furious, Aoi's hair a short chin-length "
      "dark brown bob with red streaks and no braid, {BOUTIQUE}",
      L("aoi", "Why do you hate me? Because I cook? Because I'm not rich?", "hurt, loud"),
      L("setsuko", "Because I know about the man in the photo.", "icy"),
      pos="aoi:r,setsuko:l"),
    S("only one person: {AOI_GOWN} shaking with anger, tears in her eyes, {BOUTIQUE}",
      L("aoi", "And I know what you did to Shuji's mother. And to Yusei's father. You worked him to death!",
        "shouting, crying")),
    S("{SETSUKO} slapping {AOI_GOWN_SAD} hard across the cheek with her open palm, a big comic SLAP impact burst at "
      "the cheek, Aoi's head snapped to the side by the blow, her short chin-length bob flying, no braid, her eyes "
      "wide with shock and pain, mouth open in a gasp, not smiling, strong action lines, {BOUTIQUE}",
      L("setsuko", "Don't you DARE speak of my husband.", "trembling, fierce")),
    S("only one person: {AOI_GOWN} holding her cheek, a small light pink comic handprint outline on it, stunned, "
      "{BOUTIQUE}",
      L("aoi", "...", "stunned silence")),
    S("only one person: {AOI_GOWN_SAD} pulling the engagement ring off her finger and setting it on a small glass "
      "table, tears in her eyes, trembling lips, heartbroken, not smiling, {BOUTIQUE}",
      L("aoi", "Maybe I'm not good enough for this family.", "quiet, breaking")),
    S("only one person: {YUSEI_SAD} rushing in through the boutique door, out of breath, alarmed and worried, not "
      "smiling, {BOUTIQUE}",
      L("yusei", "Aoi? Mom? What happened?!", "alarmed")),
    S("only one person: {AOI_GOWN_SAD} gathering her huge skirt and running past the viewer toward the door, crying "
      "with tears on her cheeks, not smiling, "
      "{BOUTIQUE}",
      L("aoi", "Ask your mother.", "crying")),
    S("only one person: {SETSUKO} standing alone, looking down at her own open palm, shaken, {BOUTIQUE}",
      L("setsuko", "...Hattori. Bring the car.", "hollow, quiet")),
    S("close-up of a diamond engagement ring left alone on a small glass table in an empty bridal boutique, the "
      "shop door swinging shut in the background, no people, {BOUTIQUE}",
      L("guest2", "She... left her ring.", "whispering, off-screen")),
    S("only one person: {YUSEI_SAD} standing in a rooftop garden at night holding his phone to his ear, the call "
      "going to voicemail, not smiling, {ROOF}",
      L("yusei", "Aoi, please pick up... It's me again.", "pleading, quiet")),

    # ---- What Hattori knows ----
    S("only one person: {YUSEI_SAD} alone on the bench in a rooftop garden at night, turning the engagement ring in "
      "his fingers, sad and lonely, not smiling, {ROOF}",
      L("yusei", "She left the ring. She won't answer my calls.", "hollow")),
    S("{HATTORI} walking up to {YUSEI} on the bench holding a cup of tea on a saucer, {ROOF}",
      L("hattori", "Young master. May an old man tell you something Madam would never tell you herself?", "gentle")),
    S("only one person: {HATTORI} looking out at the city lights, his face soft for once, {ROOF}",
      L("hattori", "Your father wasn't worked to death. He was ill for two years. Madam slept in a hospital chair "
        "every single night.", "quiet, steady")),
    S("only one person: {HATTORI} closing his eyes, remembering, {ROOF}",
      L("hattori", "The hotel was failing. She took it over the day after the funeral, still in black, so you would "
        "still have a home.", "quiet")),
    S("only one person: {YUSEI} staring up at him, stunned, {ROOF}",
      L("yusei", "Then who told Aoi she worked him to death?", "stunned")),
    S("only one person: {HATTORI} holding out a document with an official red seal stamp on it, {ROOF}",
      L("hattori", "And this. The purchase of Miss Aoi's building. Madam never saw it. It was stamped with her "
        "seal... by Mr. Shuji.", "grave")),
    S("only one person: extreme close-up of {YUSEI} with his eyes going sharp, {ROOF}",
      L("yusei", "Shuji.", "cold, quiet")),
    S("only one person: {SETSUKO} in a dark CEO office at night holding her phone to her ear, rising from her chair "
      "in shock, the city lights behind her, {OFFICE}",
      L("setsuko", "Shuji used my seal? ...Hattori. The car. Not home. The little restaurant.", "shaken, then firm")),

    # ---- What Tamaki knows ----
    S("only one person: {SETSUKO} standing alone in front of the red door curtain of a tiny restaurant at night, "
      "hesitating, {STREET}",
      L("setsuko", "...What am I even doing here?", "quiet, uncertain")),
    S("only one person: {TAMAKI} wiping the counter at closing time, freezing in shock, {COUNTER}",
      L("tamaki", "M-Madam Takamine?! Chef isn't here. She's... crying in the park.", "nervous")),
    S("only one person: {SETSUKO} sitting down on a stool and laying a photograph on the counter, {COUNTER}",
      L("setsuko", "Then you'll do. Who is this man?", "cool, tired")),
    S("only one person: {TAMAKI} picking up the photo and bursting out laughing, {COUNTER}",
      L("tamaki", "That's Kenji! Her big brother! At his graduation! He lives in Osaka with three kids!", "laughing")),
    S("only one person: close-up of {SETSUKO} with her eyes widening, {COUNTER}",
      L("setsuko", "Her... brother.", "stunned, quiet")),
    S("only one person: {TAMAKI} tilting her head, puzzled, {COUNTER}",
      L("tamaki", "Where did you even get this? It's from Chef's old social media.", "puzzled")),
    S("only one person: {SETSUKO} staring down at the photo, her face going cold, {COUNTER}",
      L("setsuko", "From my nephew.", "cold, slow")),

    # ---- The two of them ----
    S("only one person: {AOI} stepping in through the door curtain with red eyes, freezing in the doorway, {COUNTER}",
      L("aoi", "What are YOU doing in my restaurant?", "hoarse, hostile")),
    S("{SETSUKO} rising from a stool at the counter, {AOI} standing in the doorway, a long tense silence, {COUNTER}",
      L("setsuko", "Your brother has a kind smile.", "quiet"),
      L("aoi", "...What?", "thrown")),
    S("only one person: {SETSUKO} standing at the counter with a straight back, {COUNTER}",
      L("setsuko", "I didn't buy your building, Miss Aoi. I found out an hour ago. My son called me.", "steady")),
    S("only one person: {AOI} gripping the doorframe, {COUNTER}",
      L("aoi", "And I don't have a man on the side. ...So who gave you that photo?", "slow")),
    S("{SETSUKO} and {AOI} looking at each other across the restaurant, saying the same word at the same time, "
      "{COUNTER}",
      L("setsuko", "Shuji.", "cold"),
      L("aoi", "Shuji.", "at the same time, cold"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {AOI} sinking onto a stool, {COUNTER}",
      L("aoi", "He told me you drove his mother away. And worked your husband to death.", "quiet")),
    S("only one person: {SETSUKO} with a small bitter smile, {COUNTER}",
      L("setsuko", "His mother ran off with the hotel's money. And my husband... I held his hand until the end.",
        "bitter, soft")),
    S("only one person: {AOI} looking down, ashamed, {COUNTER}",
      L("aoi", "...I said terrible things to you.", "ashamed")),
    S("only one person: {SETSUKO} looking away, chin up, {COUNTER}",
      L("setsuko", "And I slapped you. We're even.", "dry")),
    S("{SETSUKO} and {AOI} sitting side by side at the counter, both serious, {COUNTER}",
      L("aoi", "I still don't like you.", "flat"),
      L("setsuko", "I like you even less. Now. How do we catch a rat?", "flat, then sharp"),
      pos="aoi:r,setsuko:l"),
    S("only one person: {TAMAKI} peeking out of the kitchen with sparkling eyes, {COUNTER}",
      L("tamaki", "Are you two... teaming up? Somebody get me popcorn.", "thrilled whisper")),

    # ---- The plan ----
    S("only one person: {YUSEI} bursting in through the door curtain out of breath, then stopping dead, {COUNTER}",
      L("yusei", "Aoi! Mom! Don't fight, it was Shu... wait. Why are you sitting together?", "panting, confused")),
    S("{SETSUKO} and {AOI} sitting side by side at the counter, both raising one finger at him at the same time, "
      "{COUNTER}",
      L("setsuko", "We know.", "flat"),
      L("aoi", "We know.", "at the same time"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {SETSUKO} folding her hands on the counter, all business, {COUNTER}",
      L("setsuko", "Hattori found the holes. Shuji has been taking money from the hotel. The audit is next month.",
        "crisp")),
    S("only one person: {YUSEI} realizing, {COUNTER}",
      L("yusei", "So he needed me out. If I fought you and left, you'd name him heir before the audit.", "slow")),
    S("only one person: {AOI} with a wicked grin, {COUNTER}",
      L("aoi", "Then let's give him exactly what he wants.", "wicked")),

    # ---- The gala ----
    S("a wide view {BALLROOM}, a stage with a microphone",
      L(N, "The hotel's fiftieth anniversary gala.", "calm, low")),
    S("only one person: {SETSUKO_GALA} on a stage at a microphone, cold and regal, {BALLROOM}",
      L("setsuko", "My son has chosen a cook over this family. So tonight, I name my new heir. My nephew, Shuji.",
        "cold, carrying")),
    S("only one person: {SHUJI} walking up to the stage with a hand on his heart and fake humble surprise, "
      "{BALLROOM}",
      L("shuji", "Me, Auntie? I... I'm honored.", "fake humble")),
    S("only one person: {YUSEI_TUX} in the crowd with a pained face, {BALLROOM}",
      L("yusei", "Mom... you can't be serious.", "hurt, acting")),
    S("{AOI_DRESS} catching the sleeve of {SHUJI} by a side door of the ballroom, {BALLROOM}",
      L("aoi", "Shuji. Can we talk? Somewhere quiet. The wine cellar?", "low, urgent")),
    S("{SHUJI} and {AOI_DRESS} standing at a small tasting table, {CELLAR}",
      L("aoi", "You were right about her. I'm leaving Yusei. But I want her to pay.", "bitter")),
    S("only one person: {SHUJI} swirling a glass of red wine with a pleased smile, {CELLAR}",
      L("shuji", "Smart girl. Don't worry. In a month, she'll have nothing.", "smooth")),
    S("only one person: {AOI_DRESS} leaning against a wine rack, arms crossed, {CELLAR}",
      L("aoi", "How? She bought my building. She's untouchable.", "doubtful")),
    S("only one person: {SHUJI} laughing softly, {CELLAR}",
      L("shuji", "SHE didn't buy it. I did. With her seal. And I gave her your brother's photo. You two did the rest. "
        "Beautifully.", "laughing, smug")),
    S("only one person: {SHUJI} raising his glass in a toast to himself, {CELLAR}",
      L("shuji", "By the time the auditors find the missing money, I'll be president. Signing their reports myself.",
        "smug, cold")),
    S("only one person: {AOI_DRESS} slowly smiling and tapping a tiny microphone pinned to the strap of her dress, "
      "{CELLAR}",
      L("aoi", "Did you get all that, Hattori?", "sweet, triumphant")),
    S("only one person: {HATTORI} at a sound desk at the side of the ballroom wearing headphones, pressing a button, "
      "{BALLROOM}",
      L("hattori", "Every word, miss. On all forty speakers.", "deadpan, satisfied")),
    S("{GUESTS} in the ballroom looking up at the speakers in shock, {BALLROOM}",
      L("shuji", "SHE didn't buy it. I did. With her seal.", "on a speaker, echoing"),
      L("guest2", "Is that Shuji?!", "shocked")),
    S("only one person: {SHUJI_SCARED} running into the ballroom, {BALLROOM}",
      L("shuji", "That's fake! She's lying! Auntie, you know me!", "panicking")),
    S("only one person: {SETSUKO_GALA} stepping down from the stage, cold and regal, {BALLROOM}",
      L("setsuko", "I do know you, Shuji. That's why the police are already here.", "icy")),
    S("{SHUJI_SCARED} being led away by two Japanese police officers in uniform, {BALLROOM}",
      L("shuji", "Yusei! We're family!", "desperate")),
    S("only one person: {YUSEI_TUX} standing firm with a hard face, {BALLROOM}",
      L("yusei", "Family doesn't steal, Shuji. And family doesn't lie to my mother and my bride.", "cold, steady")),

    # ---- Ending ----
    S("{SETSUKO_GALA} and {AOI_DRESS} standing side by side with their arms crossed, not looking at each other, "
      "{BALLROOM}",
      L("setsuko", "For the record, your wine throw was sloppy.", "dry"),
      L("aoi", "For the record, your slap was weak.", "dry"),
      pos="setsuko:l,aoi:r"),
    S("{SETSUKO_GALA} plucking the engagement ring out of the breast pocket of {YUSEI_TUX} and holding it out, "
      "{BALLROOM}",
      L("setsuko", "You left this. My son has been carrying it around like a lost puppy.", "dry, soft")),
    S("only one person: {AOI_DRESS} taking the ring with teary eyes, {BALLROOM}",
      L("aoi", "...Does this mean I'm good enough now?", "teary, quiet")),
    S("only one person: {SETSUKO_GALA} with a small, real smile, {BALLROOM}",
      L("setsuko", "It means I'll be calling YOU at seven a.m. too.", "warm, wicked")),
    S("only one person: {AOI_DRESS} horrified, comic anime style, {BALLROOM}",
      L("aoi", "No. Absolutely not.", "horrified")),
    S("{YUSEI_TUX} laughing with one arm around {AOI_DRESS}, {SETSUKO_GALA} beside them hiding a smile, {BALLROOM}",
      L("yusei", "Welcome to the family.", "laughing, warm")),
    S("only one person: a wide view of a tiny wooden restaurant on a narrow old Tokyo back street on a sunny morning, "
      "the door decorated with white flowers and white ribbons, {TAMAKI} taping a white paper sign with a big drawn "
      "red heart on it to the door, no writing on the sign",
      L("tamaki", "Closed today! The chef is getting married!", "bursting with joy")),

    # ---- The wedding dinner ----
    S("only one person: {AOI_CHEF} tying her red bandana in the kitchen at dawn, a white wedding dress hanging on "
      "the wall behind her, {KITCHEN}",
      L("aoi", "My wedding day. And I'm cooking my own wedding dinner. Of course I am.", "wry, happy")),
    S("only one person: {SETSUKO_APRON} walking into the small kitchen pushing up her sleeves, {KITCHEN}",
      L("setsuko", "Move over. I'm making the soup.", "brisk")),
    S("{SETSUKO_APRON} and {AOI_CHEF} side by side at the stove, both stirring the same big pot, glaring, {KITCHEN}",
      L("setsuko", "Too much salt.", "flat"),
      L("aoi", "Not enough.", "flat"),
      pos="setsuko:l,aoi:r"),
    S("only one person: {TAMAKI} peeking around the kitchen door with sparkling eyes, {KITCHEN}",
      L("tamaki", "They've been fighting about salt for three hours. Best day ever.", "delighted whisper")),
    S("{YUSEI} tasting from two spoons held out to him at the same time by {SETSUKO_APRON} and {AOI_CHEF}, {KITCHEN}",
      L("yusei", "...It's perfect.", "careful")),
    S("{SETSUKO_APRON} and {AOI_CHEF} turning on him at the same time with their ladles raised, comic anime style, "
      "{KITCHEN}",
      L("setsuko", "STAY OUT OF THIS!", "shouting"),
      L("aoi", "Stay out of this, honey.", "at the same time, sweet"),
      pos="setsuko:l,aoi:r"),

    # ---- Episode 2 door ----
    S("only one person: {HATTORI} at the kitchen doorway holding the curtain aside, deadpan, {KITCHEN}",
      L("hattori", "Madam. Miss Aoi. A guest has arrived. She says she is the bride's mother.", "deadpan")),
    S("only one person: {SUMIRE} standing in the restaurant doorway with a sly smile, {COUNTER_DAY}",
      L("sumire", "Setsuko Takamine. Thirty years, and you still wear too much red.", "purring")),
    S("only one person: {SETSUKO_APRON} dropping her ladle in shock, {KITCHEN}",
      L("setsuko", "...Sumire?!", "shocked")),
    S("only one person: {AOI_CHEF} staring back and forth with her mouth open, comic anime style, {KITCHEN}",
      L("aoi", "Wait. MOM? You two KNOW each other?!", "shrieking")),

    # ---- Ending ----
    S("only one person: {YUSEI} looking at the viewer with a wry, tired smile, {COUNTER_DAY}",
      L("yusei", "Team Aoi or Team Mom? Be honest. Tell me in the comments.", "intimate, direct")),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "Her mom KNOWS his mom?! Round two is going to be wild!", "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Who wins the next war? For episode two, comment YOME!", "energetic, playful")),
]

spec = {
    "title": "My Mother and My Fiancée Declared War... and Neither of Them Plays Fair | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "yusei", "aoi", "setsuko", "shuji", "hattori", "tamaki", "guest",
                             "guest2", "sumire"]},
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
