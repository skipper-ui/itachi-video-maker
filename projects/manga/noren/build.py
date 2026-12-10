"""Builds script.json for NOREN ("the shop curtain"), a ~15-minute "manga dub" family rom-com (16:9), episode 1.

Run: python3 projects/manga/noren/build.py
AoHaru format test run #2 (projects/manga/AOHARU_FORMAT.md): family favoritism, AoHaru's biggest-hit story type.
Original story and characters. Kaito Mizuno (30) has cooked every lunch at his family's small bento shop since he was
eighteen, up at four every morning. He knows every regular at the Hoshino factory by name: low-salt boxes for the old
foreman, egg-free for the young worker, hot miso soup on rainy days. At their father's 60th birthday his parents hand
the shop to his flashy little brother Ren, who comes home from Tokyo with "Mizuno Bento 2.0" (frozen food, cheap rice,
selfies) and tells Kaito he can stay as a delivery boy. Kaito leaves and cooks at an old woman's tiny diner. The
factory workers start sending the lunches back; Ren tells the client contact, Shiori from General Affairs, that he
was always the cook. Shiori follows the taste to the diner: she is the president's daughter, and she offers Kaito the
new company cafeteria. Kaito asks for a fair blind tasting with his brother first. 58 to 3. Ren's fiancee Miyu leaves
him; the contract ends; Ren ends up washing pots at four in the morning in his brother's kitchen. Shiori confesses
she fell for a lunch box before she met the man.
Theme: the quiet person whose care nobody sees until it's gone, against the loud one everybody praises.
About 95% dialogue, the narrator only on time cards, Kaito's inner voice as thought bubbles. Adult cast (25-75).
No kisses; no crime: the villain falls apart on his own. Fixed sides: Ren and Miyu always on the left of the frame,
Shiori always on the right. Every change of place is bridged (tools/transitions.py); lids, papers, curtains, screens
and stickers never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

KAITO_FACE = ("a 30-year-old Japanese man with short slightly messy black hair, kind tired dark eyes with faint shadows "
              "under them and a small old burn scar on the back of his left hand")
SHIORI_FACE = ("a beautiful 29-year-old Japanese woman with shoulder-length dark chestnut-brown hair worn half-up with a "
               "small pearl clip and soft wispy bangs, gentle warm brown eyes and a small beauty mark under her left eye, "
               "her hair loose over her shoulders, not a ponytail")
REN_FACE = ("a handsome 26-year-old Japanese man with styled bleached blond hair swept up, a silver stud earring and a "
            "cocky grin")
# The same face without the grin, for the panels where he falls apart (the grin in the description beats the mood).
REN_PLAIN = "a 26-year-old Japanese man with bleached blond hair and a silver stud earring"
C = {
    "KAITO": (f"Kaito ({KAITO_FACE}, wearing a white cook's jacket with the sleeves rolled up, a navy apron and a navy "
              "bandana tied over his hair)"),
    "KAITO_CASUAL": f"Kaito ({KAITO_FACE}, wearing a plain gray sweater and dark trousers)",
    "KAITO_CHEF": (f"Kaito ({KAITO_FACE}, wearing a crisp white chef's jacket with dark buttons and a white apron, no "
                   "bandana)"),
    "SHIORI": (f"Shiori ({SHIORI_FACE}, wearing a soft beige cardigan over a white blouse, a navy knee-length skirt and "
               "a company lanyard with a blank white card)"),
    "SHIORI_DRESS": (f"Shiori ({SHIORI_FACE}, wearing an elegant pale blue dress with a white cardigan over her "
                     "shoulders)"),
    "REN": (f"Ren ({REN_FACE}, wearing a flashy white designer jacket over a black T-shirt, slim black jeans and a big "
            "gold watch)"),
    "REN_SAD": (f"Ren ({REN_PLAIN}, wearing a white designer jacket over a black T-shirt, slim black jeans and a big "
                "gold watch)"),
    "REN_APRON": (f"Ren ({REN_PLAIN}, his blond hair messy and flat now, wearing a plain gray T-shirt and a wet black "
                  "rubber dish apron and yellow rubber gloves)"),
    "MIYU": ("Miyu (a glamorous 25-year-old Japanese woman with long pink-blonde wavy hair, false lashes and glossy "
             "lips, wearing a pastel pink off-shoulder top and a white mini skirt, holding a phone in a sparkly case)"),
    "DAD": ("Dad (a stocky 60-year-old Japanese man with short gray hair, a weathered square face and thick eyebrows, "
            "wearing a dark green work apron over a white undershirt)"),
    "MOM": ("Mom (a plump 57-year-old Japanese woman with short permed dark brown hair and a sweet smile, wearing a "
            "lavender cardigan and a long beige skirt)"),
    "MOM_ANGRY": ("Mom (a plump 57-year-old Japanese woman with short permed dark brown hair, wearing a lavender cardigan "
                  "and a long beige skirt)"),
    "GONDA": ("Foreman Gonda (a big burly 58-year-old Japanese man, completely bald with a short gray beard, wearing a "
              "blue factory work jumpsuit and a white hard hat)"),
    "KENTA": ("Kenta (a skinny 22-year-old Japanese man with fluffy brown hair and round glasses, wearing a blue factory "
              "work jumpsuit)"),
    "KIYO": ("Grandma Kiyo (a tiny 75-year-old Japanese woman with white hair in a bun, a white kerchief, a deeply lined "
             "kind face, wearing a faded indigo kimono-style work top and a white apron)"),
    "HOSHINO": ("President Hoshino (a dignified 62-year-old Japanese man with neat silver hair, a silver short beard and "
                "sharp eyes, wearing a dark charcoal three-piece suit)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "KITCHEN": ("in a small old family bento shop kitchen before dawn, steam rising from big rice cookers, a long steel "
                "counter covered with rows of open black bento boxes, hanging ladles, warm yellow light, dark windows"),
    "SHOP": ("in front of a small old wooden bento shop on a quiet shopping street in the morning, a plain dark blue "
             "cloth curtain hanging over the doorway with no writing and no symbols on it, a white delivery van"),
    "DINING": ("in a cozy Japanese family dining room at night, a low wooden table with a birthday feast, a small "
               "birthday cake, sliding paper doors, warm lamp light"),
    "DINING_SOLO": ("in a cozy Japanese family dining room at night, sliding paper doors and a warm lamp behind, the "
                    "edge of a low wooden table with a few dishes, the rest of the room empty, nobody else in the "
                    "room, no children"),
    "CANTEEN": ("in a plain factory break room at lunchtime, long tables and folding chairs, workers in blue jumpsuits, "
                "stacks of black bento boxes on a cart, big windows onto a factory yard"),
    "YARD": "in a factory loading yard in the morning, a white delivery van, a big factory building, a blue sky",
    "VAN": "inside a small white delivery van, stacks of bento boxes in the back, morning light through the windshield",
    "STREET": "on a quiet shopping street at night in the rain, closed shutters, wet pavement, warm streetlights",
    "DINER": ("in a tiny old Japanese diner with only six counter seats, a small open kitchen behind the counter, steam "
              "from a pot, old wooden walls with nothing written on them, warm light"),
    "OFFICE": ("in a bright company general affairs office, desks with computers showing only blank screens, big "
               "windows, potted plants"),
    "PARK": "in a small park by a river at dusk, a wooden bench, cherry trees with green leaves, the orange sky",
    "BAR": ("in a flashy rooftop bar at night with neon-colored lights, glossy tables and cocktails, the city skyline "
            "behind"),
    "CAFETERIA": ("in a brand-new bright company cafeteria, clean white tables, a big open kitchen with steel counters, "
                  "tall windows full of morning light"),
    "DISH": ("in the dish room at the back of a big company kitchen before dawn, steel sinks piled with pots, steam, "
             "one bright light"),
    "PRES": ("in a grand president's office at the top of a tower, dark wood, a big desk, floor-to-ceiling windows over "
             "the city at night"),
    "MEMORY": "in warm sepia flashback light, the same small family bento shop kitchen twelve years ago",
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
BOX = ("an open black two-tier bento box with rice, grilled salmon, a rolled omelet and green vegetables, a small "
       "round colored sticker on the lid with nothing written on it")
FROZEN = ("a cheap clear plastic takeout box of pale soggy frozen fried food and dry yellowish rice, no label")
MISO = "a small steaming paper cup of miso soup with a plain lid"

# ElevenLabs v3 voices (premade, plus the host and Grandma Kiyo from the voice library)
CAST = {
    "narrator": "iP95p4xoKVk53GoZ742B",   # Chris: Kaito telling the story
    "kaito": "iP95p4xoKVk53GoZ742B",      # Chris: calm, kind, dry
    "shiori": "EXAVITQu4vr4xnSDxMaL",     # Sarah: warm, gentle, firm underneath
    "ren": "bIHbv24MWmeRgasZH58o",        # Will: cocky little brother
    "miyu": "cgSgspJ2msm6clMCkdW9",       # Jessica: bubbly, flirty
    "mom": "FGY2WhTYpPnrIDTdsKH5",        # Laura: doting mother
    "dad": "pqHfZKP75CvOlQylNhV4",        # Bill: gruff father
    "gonda": "nPczCjzI2devNBz1zQrb",      # Brian: the big foreman
    "kenta": "IKne3meq5aSn9XLyUdCD",      # Charlie: the young worker
    "kiyo": "vFLqXa8bgbofGarf6fZh",       # Grandma (voice library): the diner owner
    "hoshino": "JBFqnCBsd6RMkjVDRZzb",    # George: the president
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: factory workers
    "staff": "Xb7hH8MSUJpSbSDYk0k2",      # Alice: women workers
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["kaito", "ren", "dad", "gonda", "kenta", "hoshino", "guest"]
FEMALE = ["shiori", "miyu", "mom", "kiyo", "staff", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "kaito": "am_michael", "shiori": "af_bella", "ren": "am_puck", "miyu": "af_sky",
          "mom": "af_heart", "dad": "bm_lewis", "gonda": "am_eric", "kenta": "am_adam", "kiyo": "af_nicole",
          "hoshino": "bm_george", "guest": "am_adam", "staff": "af_heart", "host": "af_sky"}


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
    "blush": "blushing shyly, looking a little away",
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
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, BOX=BOX, FROZEN=FROZEN, MISO=MISO) + room + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    keys = [k for k in re.findall(r"\{(\w+)\}", image) if k in P]
    sc["place"] = place or (keys[0].replace("_SOLO", "") if keys else LAST_PLACE[0])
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
    S("only two people: {REN} on the left sweating and holding up {FROZEN}, {GONDA} on the right pushing a cart of "
      "returned lunch boxes back at him, {CANTEEN}, {SPACE}",
      L("ren", "Why is everyone sending the lunches back?!", "panicking"), pos="ren:l"),
    S("only one person: close-up of {SHIORI} with her arms folded, calm and cold, {CANTEEN}",
      L("shiori", "Because they're not his lunches.", "cold, quiet"), react="ren:shock:l"),
    S("only one person: {KAITO_CHEF} walking in through the canteen door carrying a stack of black bento boxes, "
      "workers turning to look, {CANTEEN}, {SPACE}",
      L("guest", "No way... it's Kaito!", "amazed"), react="ren:sweat:l"),

    # ---- The Beginning ----
    S("only one person: {KAITO} alone in the steamy kitchen before dawn, filling rows of black bento boxes with "
      "chopsticks, {KITCHEN}, {SPACE}",
      L(N, "Three months earlier.", "neutral"),
      L("kaito", "Four a.m. Rice on, salmon on, omelets rolled. Twelve years, the same every morning.", "thinking, calm"),
      bridge="time card: three months earlier, the family bento shop"),
    S("only one person: extreme close-up of a hand pressing small round colored stickers onto black bento box lids, "
      "one plain solid green dot and one plain solid yellow dot, the stickers completely blank with no marks, no "
      "labels on anything, {KITCHEN}",
      L("kaito", "Green sticker, low salt, for Gonda-san's blood pressure. Yellow, no egg, for Kenta.", "thinking"),
      L("kaito", "And it's going to rain at noon. Miso soup for everyone.", "thinking, small smile")),
    S("only two people: {DAD} on the left yawning in the doorway, {KAITO} on the right tying boxes with cloth, "
      "{KITCHEN}, {SPACE}",
      L("dad", "You're up before the rice again.", "gruff, sleepy"),
      L("kaito", "The rice doesn't wait, Dad. Neither does the factory.", "light"), pos="dad:l"),
    S("only one person: {KAITO} driving a small white delivery van at dawn, boxes stacked behind him, {VAN}",
      L("kaito", "Mizuno Bento. Three tables, one van, and the Hoshino factory. Our biggest client. Sixty-one lunches a day.",
        "thinking"), bridge="six a.m., the delivery van"),
    S("only two people: {GONDA} on the left laughing and taking a stack of bento boxes from {KAITO} on the right at "
      "the back of the white van, {YARD}, {SPACE}",
      L("gonda", "Kaito! My doctor says my blood pressure's the best in ten years. I told him it's your fault.", "booming"),
      L("kaito", "Blame the green sticker, Gonda-san.", "smiling"), pos="gonda:l",
      bridge="the Hoshino factory loading yard"),
    S("only one person: close-up of {KENTA} holding a black bento box with one small plain solid yellow dot sticker on the lid, the sticker completely blank with no marks, eyes shining behind his "
      "glasses, "
      "{YARD}",
      L("kenta", "No egg again! Nobody ever remembers my allergy. Only you.", "grateful")),
    S("only two people: {KAITO} on the left holding out a small paper cup of miso soup, {SHIORI} on the right taking it "
      "with both hands under a light drizzle, {YARD}, {SPACE}",
      L("shiori", "Miso soup, and it's starting to rain. How do you always know?", "surprised, warm"),
      L("kaito", "I check the weather at four a.m. Lunch tastes better warm.", "simple"), pos="kaito:l"),
    S("only one person: close-up of {SHIORI} smiling over the steaming cup, {YARD}",
      L("shiori", "I'm Shiori. General Affairs. I order your lunches, but I've never seen the cook.", "gentle"),
      L("kaito", "Just a guy with a rice cooker. Kaito.", "thinking, shy")),
    S("only one person: close-up of {KAITO} scratching his cheek, a little embarrassed, {YARD}",
      L("kaito", "Every day she eats the salmon first. I started putting the best piece on her box.", "thinking, quiet"),
      L("kaito", "She doesn't know that. Nobody needs to.", "thinking")),
    S("only two people: {MOM} on the left at the shop counter talking happily on a phone, {KAITO} on the right "
      "washing big pots, {KITCHEN}, {SPACE}",
      L("mom", "Ren! You're coming for Dad's birthday? Oh, we'll make all your favorites!", "delighted"),
      L("mom", "Kaito, make the karaage Ren likes. And the cake. And clean the good plates.", "brisk"),
      pos="mom:l", bridge="that afternoon, back at the shop"),
    S("only one person: close-up of {KAITO} scrubbing a pot with a small tired smile, {KITCHEN}",
      L("kaito", "Ren is the baby. Ren is the charming one. Ren went to Tokyo to be somebody.", "thinking, dry"),
      L("kaito", "I'm the one who stayed. In this family, that's the same as being furniture.", "thinking")),

    # ---- The birthday ----
    S("only three people: {DAD} at the head of a low table, {MOM} beside him, {KAITO_CASUAL} bringing a big plate of "
      "food, {DINING}, {SPACE}",
      L(N, "That Saturday. Dad's sixtieth birthday.", "neutral"),
      L("mom", "Kaito, put that down, Ren will be here any minute!", "excited"),
      bridge="that Saturday night, the family dining room"),
    S("only two different people: {REN} on the left posing in the doorway with a big grin, both of his hands "
      "in his trouser pockets, {MIYU} on the right standing close beside him, not touching him, holding her phone up "
      "high in one hand for a selfie, her other arm down at her side, just one woman, {DINING}, {SPACE}",
      L("ren", "Surprise! Your favorite son is home from Tokyo!", "loud, cocky"),
      L("miyu", "Hi, Mizuno family! I'm Miyu, Ren's fiancée! Say cheese!", "bubbly"), pos="ren:l,miyu:r"),
    S("only one person: close-up of {MOM} standing alone, clasping her hands with joy, nobody else, no children, {DINING_SOLO}",
      L("mom", "Ren! You look like a TV star! And a fiancée! Oh, I could cry!", "gushing"),
      react="kaito:sweat:r"),
    S("only one person: close-up of {KAITO_CASUAL} standing alone at the empty table, quietly setting down a plate, "
      "nobody else, no children, {DINING_SOLO}",
      L("kaito", "Ren left at eighteen. He came home twice in eight years. Both times he needed money.", "thinking, dry")),
    S("only two people: {REN} on the left handing {DAD} a shiny gift box with a gold ribbon, {DAD} opening it to show "
      "a big flashy gold wristwatch, {DINING}, {SPACE}",
      L("ren", "Happy sixtieth, Dad! Swiss! Well... Swiss-style.", "proud"),
      L("mom", "Oh, Ren! So generous!", "offscreen, gushing"), pos="ren:l", react="mom:smile:r"),
    S("only one person: close-up of a small plain wooden box on the table holding a new kitchen knife with a "
      "pale wooden handle, a hand pushing it a little aside to make room, no faces, {DINING}",
      L("kaito", "Mine was a new knife. Dad's old one has a crack in the handle. He's been taping it for a year.",
        "thinking, quiet"),
      L("kaito", "He put it aside without opening it.", "thinking")),
    S("only two people: {REN} on the left standing and holding up a tablet with a blank glowing screen, {DAD} "
      "seated, listening with crossed arms, {DINING}, {SPACE}",
      L("ren", "Dad, Mom, I have a plan. Mizuno Bento 2.0! Frozen central kitchen, cheap rice, a cute logo.", "salesy"),
      L("ren", "We double the clients, half the cost. And we post it all online!", "excited"), pos="ren:l"),
    S("only one person: close-up of {KAITO_CASUAL} standing alone, frowning slightly, nobody else in the room, {DINING_SOLO}",
      L("kaito", "Frozen? The Hoshino workers eat our food every day. Gonda-san needs low salt. Kenta can't have egg.",
        "careful")),
    S("only one person: close-up of {REN} laughing and waving a hand dismissively, {DINING_SOLO}",
      L("ren", "Special boxes cost money, big brother. Old men can eat what everyone eats.", "mocking"),
      react="kaito:frown:r"),
    S("only two people: {DAD} on the left holding out a worn wooden shop key on a red cord, {REN} on the right "
      "reaching for it, {DINING}, {SPACE}",
      L("dad", "...I'm sixty. My back is done. Ren, the shop is yours.", "heavy"),
      L("ren", "Yes! President Ren! You won't regret it!", "triumphant"), pos="dad:l"),
    S("only one person: close-up of {KAITO_CASUAL} frozen in shock, {DINING_SOLO}",
      L("kaito", "...Dad?", "stunned, quiet")),
    S("only one person: close-up of {MOM} reaching out a hand with a sweet pitying smile, {DINING_SOLO}",
      L("mom", "Kaito, dear. You only know how to cook. Ren knows how to sell. A shop needs a face.", "sweet, cutting"),
      react="kaito:sad:r"),
    S("only one person: close-up of {REN} smirking, leaning back on his hands, {DINING_SOLO}",
      L("ren", "Don't worry, you can stay. As a delivery boy. Minimum wage. Starting Monday.", "smug"),
      react="kaito:shock:r"),
    S("only one person: close-up of {MIYU} giggling behind her phone, {DINING_SOLO}",
      L("miyu", "Delivery boy! That's so cute! I'm putting it in my story!", "giggling")),
    S("only one person: {KAITO_CASUAL} standing up from the table and laying a rolled cloth knife case on it, his back "
      "straight, {DINING_SOLO}, {SPACE}",
      L("kaito", "Twelve years I got up at four. Nobody asked me to. Nobody said thank you either.", "quiet"),
      L("kaito", "Happy birthday, Dad. I'm done.", "calm")),
    S("only one person: close-up of {DAD} staring at the knife case, saying nothing, {DINING_SOLO}",
      L("dad", "......", "silent"), react="kaito:sad:r"),

    # ---- The rain ----
    S("only one person: {KAITO_CASUAL} walking alone down a rainy shopping street at night without an umbrella, "
      "{STREET}, {SPACE}",
      L("kaito", "Thirty years old. No job. No shop. Just a burn scar and a lot of rice.", "thinking, tired"),
      bridge="later that night, the street outside"),
    S("only one person: close-up of {KAITO_CASUAL} looking at the old burn scar on the back of his left hand in the "
      "rain, {STREET}",
      L("kaito", "Got this the first week, when Dad threw his back out and I took the rice off the fire.", "thinking"),
      L("kaito", "I was eighteen. Ren was out with his friends. Nobody remembers that either.", "thinking, flat")),
    S("sepia flashback of only two people: a younger {DAD} lying on the floor holding his back, an 18-year-old boy with "
      "short black hair lifting a big steaming rice pot off a stove, {MEMORY}",
      L("dad", "Don't! It's too heavy, Kaito!", "in pain, distant"), place="MEMORY",
      bridge="a memory, twelve years ago"),
    S("only two people: {KAITO_CASUAL} on the right holding out a thick worn notebook with a brown cover, {REN} on "
      "the left with the van keys, in front of the shop in the early morning, {SHOP}, {SPACE}",
      L("kaito", "The van keys. And this. Every client, every allergy, every birthday. Twelve years of notes.", "calm"),
      L("ren", "A notebook? It's two thousand twenty-six, bro. I have an app.", "laughing"), pos="ren:l",
      bridge="the next morning, in front of the shop"),
    S("only one person: close-up of {REN} tossing the brown notebook into a garbage bag by the shop door with a grin, "
      "{SHOP}",
      L("ren", "Bye, delivery boy! Don't cry in the van!", "mocking"), react="kaito:frown:r"),
    S("only one person: {KAITO_CASUAL} walking away down the morning street with a small bag over his shoulder, "
      "not looking back, {SHOP}, {SPACE}",
      L("kaito", "I didn't look back. If I had, I'd have gone and taken the notebook out of the trash.", "thinking")),

    # ---- Ren takes over ----
    S("only two people: {REN} on the left handing out clear plastic boxes from the white van, {GONDA} on the right "
      "frowning at one, {YARD}, {SPACE}",
      L(N, "Monday.", "neutral"),
      L("ren", "New and improved! Mizuno Bento 2.0! Same price!", "cheerful"),
      L("gonda", "...Where's Kaito?", "suspicious"), pos="ren:l", bridge="Monday morning, the factory yard"),
    S("extreme close-up of {FROZEN} on a factory table beside an old cold paper cup, no faces, {CANTEEN}",
      L("gonda", "Fried. Salty. And the rice is dry. There's no green sticker.", "offscreen, disgusted"),
      react="gonda:frown:l",
      bridge="that lunchtime, the factory break room"),
    S("only two people: {REN} on the left leaning toward {SHIORI} on the right with a big charming smile, the "
      "factory yard, {YARD}, {SPACE}",
      L("ren", "You must be Shiori-san. I'm the new president. Dinner sometime? I know a great rooftop bar.", "flirty"),
      L("shiori", "Where is the cook? The man with the miso soup.", "polite, cool"), pos="ren:l",
      bridge="the next morning, the factory yard"),
    S("only one person: close-up of {REN} laughing it off, {YARD}",
      L("ren", "My brother? He just drove the van. I was the cook all along!", "lying smoothly"),
      react="shiori:frown:r"),
    S("only one person: close-up of {SHIORI} watching him with narrowed eyes, {YARD}",
      L("shiori", "He doesn't even know which worker gets the yellow sticker.", "thinking, cold")),
    S("only two people: {REN} on the left on the phone in the shop kitchen with his feet up on the steel counter, {DAD} "
      "on the left behind him looking at sacks of rice, {KITCHEN}, {SPACE}",
      L("ren", "Ueda-san? Yeah, we're done with your rice. Too expensive. Bye, old man!", "careless"),
      L("dad", "Half price? ...Ren, you're a genius. Your brother never once thought of that.", "proud"),
      pos="ren:l,dad:l",
      bridge="that week, the shop kitchen"),
    S("only one person: close-up of {REN} waving his phone at his father, grinning, {KITCHEN}",
      L("ren", "And now we pay half. That's called business, Dad. Kaito never understood business.", "smug")),
    S("only one person: close-up of {SHIORI} alone at her desk in the office, poking at {FROZEN} with chopsticks, "
      "{OFFICE}",
      L("staff", "Shiori-san, you haven't touched your lunch all week.", "offscreen, teasing"),
      L("shiori", "...It doesn't taste like anyone made it.", "quiet"), bridge="lunchtime, the general affairs office"),

    # ---- Kiyo's diner ----
    S("only one person: {KAITO_CASUAL} sitting on a park bench at dusk holding a stack of blank papers, sighing, "
      "{PARK}, {SPACE}",
      L(N, "Two weeks later.", "neutral"),
      L("kaito", "Nine interviews. Too old for a trainee, no papers for a chef. Just a bento guy.", "thinking, tired"),
      bridge="two weeks later, a riverside park"),
    S("only two people: {KIYO} on the left walking slowly with a heavy shopping bag that is tearing, {KAITO_CASUAL} on "
      "the right catching the falling vegetables, {PARK}, {SPACE}",
      L("kiyo", "Oh! My daikon! Thank you, young man.", "flustered"), pos="kiyo:l"),
    S("only one person: close-up of {KIYO} looking up at him with a kind smile, both eyes open, gentle and clear, {PARK}",
      L("kiyo", "Your hands smell of dashi. You're a cook. My diner needs one. My knees don't.", "warm, sly")),
    S("only two people: {KAITO} on the right cooking at a small stove in the tiny diner kitchen, {KIYO} on the left "
      "sitting on a stool watching, {DINER}, {SPACE}",
      L("kiyo", "Make me what you'd make for a tired person.", "testing"),
      L("kaito", "Miso soup. Rolled omelet. Rice from the bottom of the pot, a little crisp.", "quiet"), pos="kiyo:l",
      bridge="the next day, Grandma Kiyo's tiny diner"),
    S("only one person: close-up of {KIYO} tasting the soup, her eyes going wet, {DINER}",
      L("kiyo", "...My husband made it like this. Forty years ago.", "moved"),
      L("kiyo", "You start tomorrow. Four a.m. if you want. I won't stop you.", "sniffling, smiling")),
    S("only two people: {KAITO} behind the counter serving a bowl to an old customer, both smiling, {DINER}, {SPACE}",
      L("guest", "Granny, your food got even better!", "happy"),
      L("kiyo", "Not me. Him.", "offscreen, proud"), react="kiyo:smile:l"),
    S("only one person: close-up of a plump kind 55-year-old Japanese woman with short gray-streaked hair and a "
      "flowered blouse, sitting at the diner counter, holding a bowl of miso soup with both hands, tears in her eyes, "
      "{DINER}",
      L("staff", "This miso... My husband brings home lunches from a man who makes it exactly like this.", "teary"),
      L("staff", "Or he used to. He says the new lunches are terrible.", "sad")),
    S("only one person: close-up of {KAITO} pausing with the ladle, recognizing something, {DINER}",
      L("kaito", "...Gonda-san's wife. She's eaten my food for years through a lunch box, and we've never met.",
        "thinking, quiet")),

    # ---- Falling apart ----
    S("only two people: {GONDA} on the left slamming a stack of clear plastic boxes on a table, {KENTA} on the right "
      "holding his stomach, {CANTEEN}, {SPACE}",
      L(N, "Meanwhile, at the factory.", "neutral"),
      L("gonda", "Three weeks of this! My blood pressure's back up!", "angry"),
      L("kenta", "There was egg in the sauce. I didn't know. I had to go home.", "weak"), pos="gonda:l",
      bridge="meanwhile, the factory break room"),
    S("only one person: close-up of {SHIORI} at her desk looking at a big stack of blank complaint forms, {W}, {OFFICE}",
      L("staff", "Shiori-san, twenty-two complaints this week. The night shift says the boxes are half empty.",
        "offscreen, worried"),
      L("shiori", "...It all started the week he disappeared.", "thinking"),
      bridge="the general affairs office"),
    S("only two people: {REN} on the left lounging with a cocktail, {MIYU} beside him on the left filming them both, "
      "{BAR}, {SPACE}",
      L("miyu", "Babe, a CEO at twenty-six! Hashtag boss life!", "giggly"),
      L("ren", "Frozen food, half the cost, same price. I'm a genius.", "drunk, smug"), pos="ren:l,miyu:l",
      bridge="that night, a rooftop bar"),
    S("only two people: {DAD} on the left in the shop kitchen tasting from {FROZEN}, {MOM} on the left behind him "
      "nodding, {KITCHEN}, {SPACE}",
      L("dad", "Hm. It's... modern. Young people like this kind of thing.", "unsure, then firm"),
      L("mom", "Ren says the customers are just picky these days. He's working so hard!", "proud"), pos="dad:l,mom:l",
      bridge="the same night, the shop kitchen"),
    S("only one person: close-up of {DAD} pulling the worn brown notebook out of a box of old trash in the corner, "
      "{KITCHEN}",
      L("dad", "...Kaito's scribbles.", "flat")),
    S("extreme close-up of rough old hands flipping the pages of a worn notebook, the pages full of tiny neat drawings "
      "of bento boxes and little colored dots, no words, no letters, no numbers, {KITCHEN}",
      L("dad", "Stickers. Soups. Special boxes for every old man with a cough.", "dismissive"),
      L("dad", "This is why we never made money. Ren's right.", "decided")),
    S("only one person: close-up of {DAD} dropping the notebook back into the trash box without looking, {KITCHEN}",
      L("dad", "Ren will learn the business his own way. He's the one with a future.", "firm"),
      react="mom:smile:l"),
    S("only two people: {REN} on the left shouting at workers, {GONDA} on the right standing up from the table, "
      "{CANTEEN}, {SPACE}",
      L("ren", "Eat it or don't! You're factory workers, not food critics!", "irritated"),
      L("gonda", "Say that again, boy.", "dangerous, low"), pos="ren:l",
      bridge="the next lunchtime, the factory break room"),
    S("only one person: close-up of {SHIORI} stepping in between them, firm, {CANTEEN}",
      L("shiori", "Mizuno-san. One more month like this and the contract ends.", "firm"),
      react="ren:sweat:l"),
    S("only one person: {REN} pacing in the empty shop kitchen at night, shouting into his phone, {KITCHEN}, {SPACE}",
      L("ren", "Kaito! What do the stickers mean? What's in the old man's low-salt thing?", "panicked"),
      bridge="that night, the shop kitchen"),
    S("only one person: close-up of {KAITO} on the phone in the dark diner kitchen, calm, {DINER}",
      L("kaito", "It's all in the notebook, Ren. The one you threw in the trash.", "calm"),
      L("kaito", "Good night.", "quiet"), place="DINER", bridge="at the same moment, Kiyo's diner"),

    # ---- Shiori finds him ----
    S("only two people: {GONDA} on the left leaning toward {SHIORI} on the right and whispering, {OFFICE}, {SPACE}",
      L("gonda", "My wife eats at a tiny diner by the river. She came home crying. Said the miso tastes like Kaito's.",
        "secretive"),
      L("shiori", "Where?", "instant"), pos="gonda:l", bridge="that afternoon, the general affairs office"),
    S("only one person: {SHIORI} standing just inside the open door of the tiny diner, holding a closed folded wet "
      "umbrella pointing down at her side, rain falling outside the open door behind her, no open umbrella, {DINER}, "
      "{SPACE}",
      L("kiyo", "Welcome! Sit anywhere, there's only six seats.", "offscreen, cheerful"),
      react="kiyo:smile:r", bridge="that evening, Grandma Kiyo's diner in the rain"),
    S("only two people: {KAITO} on the left behind the counter freezing with a ladle in his hand, {SHIORI} on the right "
      "sitting at the counter, {DINER}, {SPACE}",
      L("kaito", "...Shiori-san?", "stunned"),
      L("shiori", "Miso soup, please. And it's raining.", "soft"), pos="kaito:l"),
    S("only one person: close-up of {SHIORI} sipping {MISO}, closing her eyes, a tear running down her cheek, "
      "{DINER}",
      L("shiori", "...This is it. This is the taste I ate every day for three years.", "trembling")),
    S("only one person: close-up of {KAITO} looking down, embarrassed, {DINER}",
      L("kaito", "You found me with miso soup?", "awkward"),
      L("shiori", "The salmon. I always got the best piece. I noticed.", "offscreen, smiling"), react="shiori:blush:r"),
    S("only one person: close-up of {SHIORI} setting down a blank business card on the counter, serious now, {DINER}",
      L("shiori", "I should have told you before. My name is Shiori Hoshino. My father is the company president.", "serious"),
      react="kaito:shock:l"),
    S("only one person: close-up of {SHIORI} leaning forward, determined, {DINER}",
      L("shiori", "We're opening our own cafeteria. Three hundred lunches a day. I want you to run the kitchen.", "firm"),
      L("shiori", "With green stickers.", "small smile")),
    S("only one person: close-up of {KAITO} gripping the ladle, torn, {DINER}",
      L("kaito", "If I say yes, my family loses their biggest client. Dad loses the shop.", "thinking, heavy")),
    S("only one person: close-up of {KAITO} looking up, steady, {DINER}",
      L("kaito", "Give my brother one fair chance first. A blind tasting. His lunch and mine. Let the workers choose.",
        "steady")),
    S("only one person: close-up of {SHIORI} blinking, then smiling softly, {DINER}",
      L("shiori", "...He threw you out, and you still want to be fair to him.", "touched"),
      L("shiori", "All right. Friday.", "decided")),
    S("only one person: close-up of {KIYO} grinning from the kitchen doorway with a tea towel, {DINER}",
      L("kiyo", "Young lady, come back any time. He smiles when you're here. He never smiles.", "teasing"),
      react="kaito:sweat:l"),

    # ---- The tasting ----
    S("only two people: {KAITO} on the right rolling an omelet at a small stove before dawn, {KIYO} on the left "
      "beside him cutting vegetables, steam everywhere, {DINER}, {SPACE}",
      L("kiyo", "Nervous?", "gentle"),
      L("kaito", "No. It's just lunch. I've made it four thousand times.", "calm"), pos="kiyo:l",
      bridge="Friday, four a.m., Kiyo's diner kitchen"),
    S("only one person: close-up of {KAITO} pressing a green sticker onto a black lid, a small fond smile, {DINER}",
      L("kaito", "Sixty-one lunches. Sixty-one people. That's all it ever was.", "thinking, warm")),
    S("only one person: {REN} at a supermarket checkout with a cart full of plain glossy solid gold and black boxes, "
      "no pictures, no labels, no writing on the boxes, grinning, a bright supermarket with plain shelves, no signs, no posters, no writing on any package, "
      "{SPACE}",
      L("ren", "Premium frozen! The expensive kind! Nobody can tell the difference.", "confident"),
      place="SUPERMARKET", bridge="the same morning, a supermarket"),
    S("wide shot of the factory break room full of workers in blue jumpsuits, two tables at the front each holding "
      "rows of covered black boxes, one table marked with a red cloth, one with a blue cloth, nothing written "
      "anywhere, {CANTEEN}",
      L(N, "Friday. The tasting.", "neutral"),
      L("gonda", "Red box or blue box. Nobody knows who made which. One token each. Eat!", "booming, offscreen"),
      bridge="Friday, the factory break room"),
    S("only two people and no other women: {REN} on the left arriving in his white jacket, {MIYU} close beside "
      "him also on the left filming him with her phone, only men in blue jumpsuits in the background, "
      "{CANTEEN}, {SPACE}",
      L("ren", "A tasting? Fine. I'll crush him in front of everyone.", "cocky"),
      L("miyu", "Live from the factory! My man versus his loser brother!", "excited"), pos="ren:l,miyu:l"),
    S("only two people: {MOM} on the left and {DAD} on the left standing at the back by the wall, watching nervously, "
      "{CANTEEN}, {SPACE}",
      L("mom", "Ren will win. He always wins.", "whisper, hopeful"),
      L("dad", "Of course he will. Kaito only knows rice.", "gruff, sure"), pos="mom:l,dad:l"),
    S("only one person: close-up of {GONDA} opening a black bento box with one small plain solid green dot sticker on the lid, the sticker completely blank with no marks, his eyes widening, "
      "{CANTEEN}",
      L("gonda", "Low salt... and it still tastes like something. I know this hand.", "moved")),
    S("only one person: close-up of {KENTA} holding a black bento box with one small plain solid yellow dot sticker on the lid, the sticker completely blank with no marks, near tears behind his "
      "glasses, "
      "{CANTEEN}",
      L("kenta", "No egg. Somebody remembered.", "choked up")),
    S("only one person: close-up of a woman factory worker with short hair in a blue jumpsuit holding {MISO}, "
      "smiling, {CANTEEN}",
      L("staff", "The red box even came with hot miso soup. It's raining today.", "happy")),
    S("only one person: close-up of a young factory worker with spiky black hair in a blue jumpsuit poking a "
      "shiny frozen meal in a plastic tray, unimpressed, {CANTEEN}",
      L("guest", "The blue one's still cold in the middle. Is this... frozen?", "suspicious"),
      L("guest", "My mom's microwave dinners taste better.", "deadpan")),
    S("only one person: close-up of {REN_SAD} panicking, eyes wide in horror, sweating heavily, teeth "
      "clenched, no smile, looking at the workers, {CANTEEN}",
      L("ren", "Miso soup? Stickers? Nobody told me about stickers!", "thinking, panicking")),
    S("wide shot of a big clear glass jar full of red tokens next to a small glass jar with only three blue tokens, "
      "on a table, workers clapping behind, {CANTEEN}",
      L("shiori", "The count. Blue box, three. Red box, fifty-eight.", "offscreen, clear"), react="shiori:smile:r"),
    S("only one person: {KAITO_CHEF} stepping forward from the kitchen door behind the red table, calm, workers "
      "cheering, {CANTEEN}, {SPACE}",
      L("shiori", "The red box was made by Kaito Mizuno.", "offscreen, warm"),
      L("guest", "I knew it! Kaito's back!", "cheering"), react="shiori:smile:r"),
    S("only one person: close-up of {MOM} standing alone and pointing angrily off to the right side of the frame, "
      "red-faced and shrill, {CANTEEN}",
      L("mom", "Fifty-eight?! It's rigged! That woman wants Kaito, so she cheated for him!", "shrill"),
      react="shiori:frown:r"),
    S("only one person: close-up of {REN} pointing and shouting, red-faced, {CANTEEN}",
      L("ren", "It's rigged! He's her boyfriend! She picked him!", "furious"), react="shiori:frown:r"),
    S("only one person: close-up of {SHIORI} with a cool little smile, {CANTEEN}",
      L("shiori", "Not yet.", "calm, cheeky"), react="kaito:shock:l"),
    S("only one person: close-up of {GONDA} folding his huge arms, glaring, {CANTEEN}",
      L("gonda", "Rigged? Boy, you put egg in Kenta's food. We don't need a tasting to know who cares.", "low")),
    S("only two people: {MIYU} on the left sliding up close to {KAITO_CHEF} with a sweet smile, {CANTEEN}, {SPACE}",
      L("miyu", "Kaito-san~ You were always the cool brother, weren't you? Want to follow me?", "flirty"),
      pos="miyu:l", react="shiori:pout:r"),
    S("only three people: {SHIORI} on the right stepping between {MIYU} on the left and {KAITO_CHEF} in the middle, "
      "smiling dangerously, {CANTEEN}, {SPACE}",
      L("shiori", "He's busy. He has three hundred lunches to plan.", "sweet, icy"),
      L("kaito", "...I do?", "confused"), pos="miyu:l,shiori:r"),
    S("only two people: {MIYU} on the left turning her back on {REN_SAD}, who reaches after her "
      "desperately, shocked, mouth open, no smile, {CANTEEN}, {SPACE}",
      L("miyu", "Ren, you said you were the genius. You're just the loud one. Bye!", "cold"),
      L("ren", "Miyu, wait! Miyu!", "desperate"), pos="miyu:l,ren:l"),
    S("only one person: close-up of {REN_SAD} alone, devastated, pale and empty-eyed, no smile, his "
      "white jacket crumpled, staring at the floor, {CANTEEN}",
      L("ren", "I had the plan. I had the logo. I had the jacket.", "thinking, hollow"),
      L("ren", "I just didn't have the notebook.", "thinking, small")),
    S("only one person: close-up of {SHIORI} speaking formally, holding a blank document, {W}, {CANTEEN}",
      L("shiori", "Mizuno Bento's contract ends this month. Hoshino will have its own kitchen.", "formal"),
      L("shiori", "Chef Kaito Mizuno. If he says yes.", "soft"), react="ren:shock:l"),
    S("only one person: close-up of {KAITO_CHEF} glancing at his parents at the back, then nodding, {CANTEEN}",
      L("kaito", "...Yes.", "quiet, firm")),

    # ---- What happened next ----
    S("only two people: {DAD} on the left and {MOM} on the left storming toward {KAITO_CHEF} on the right in the "
      "bright new cafeteria kitchen, {CAFETERIA}, {SPACE}",
      L(N, "What happened next.", "neutral"),
      L("mom", "How could you steal your own brother's client?! After everything we did for you!", "furious"),
      L("dad", "Give the contract back to Ren. You're the big brother. You owe him.", "stern"),
      pos="dad:l,mom:l", bridge="the next week, the new Hoshino cafeteria"),
    S("only one person: close-up of {KAITO_CHEF} wiping his hands on a towel, calm and tired, {CAFETERIA}",
      L("kaito", "I don't owe anyone anything, Dad. I gave you twelve years. You gave Ren the key.", "quiet, steady")),
    S("only one person: close-up of {DAD} glaring, jaw tight, {CAFETERIA}",
      L("dad", "You were always cold. Ren has a heart. Ren tries.", "bitter"),
      react="kaito:sad:r"),
    S("only one person: close-up of {KAITO_CHEF} giving a small polite bow, {CAFETERIA}",
      L("kaito", "Then let Ren's heart make sixty-one lunches. Goodbye, Mom. Goodbye, Dad.", "calm, final"),
      react="mom:pout:l"),
    S("only two people: {REN_APRON} on the left exhausted and miserable, frowning, dark circles under "
      "his eyes, no smile, scrubbing a huge pot in a steel sink before dawn, {KAITO_CHEF} on the "
      "right behind him checking a clipboard of blank paper, {W}, {DISH}, {SPACE}",
      L(N, "One month later.", "neutral"),
      L("ren", "Four a.m.? Every day? How did you do this for twelve years?", "exhausted"),
      L("kaito", "You don't do it for twelve years. You do it for one morning. Then you do the next one.", "dry"),
      pos="ren:l", bridge="one month later, the new Hoshino cafeteria kitchen before dawn"),
    S("only one person: close-up of {REN_APRON} looking at his wrinkled wet hands, quiet for once, {DISH}",
      L("ren", "...Miyu blocked me. Every client cancelled. The shop's closing.", "small"),
      L("ren", "Big brother... thanks for the job.", "mumbling")),
    S("only one person: close-up of {MOM_ANGRY} furious, red-faced, eyebrows furrowed, angry tears, "
      "mouth wide open yelling into a phone, no smile, in the empty shop, {KITCHEN}",
      L("mom", "My Ren, washing dishes?! For you?! How cruel can you be, Kaito?!", "shrieking"),
      react="kaito:sweat:r", bridge="that night, the closed shop"),
    S("only two people: {DAD} on the left standing beside the shop doorway at dusk holding the folded plain dark blue "
      "curtain in his arms, his face fully visible, bitter and grim, frowning, no smile, {MOM_ANGRY} on the left "
      "beside him sulking, metal shutter half down, {SHOP}, {SPACE}",
      L(N, "At the end of the month, Mizuno Bento closed.", "neutral"),
      L("mom", "It's all Kaito's fault. He took our client. He took everything from his brother.", "bitter"),
      pos="dad:l,mom:l", react="mom:pout:r", bridge="the end of the month, the shop doorway"),
    S("only one person: close-up of {DAD} folding the dark blue curtain, stubborn, {SHOP}",
      L("dad", "Ren did his best. Ren always does his best.", "stubborn"),
      L("dad", "...Who's going to make the rice at four now?", "under his breath")),
    S("only two people: {GONDA} on the left and {KENTA} beside him eating from black bento boxes at a bright white "
      "table, both grinning, {CAFETERIA}, {SPACE}",
      L("gonda", "Three hundred lunches a day, and he still remembers my sticker.", "happy"),
      L("kenta", "There's a yellow sticker line now! Twelve of us!", "excited"), pos="gonda:l",
      bridge="lunchtime, the new cafeteria"),
    S("only two people: {KIYO} on the left sitting at a cafeteria table with a tea, {KAITO_CHEF} on the right serving "
      "her, {CAFETERIA}, {SPACE}",
      L("kiyo", "I sold the diner to a nice young couple. Now I just come here and boss you around.", "pleased"),
      L("kaito", "Best manager I ever had.", "warm"), pos="kiyo:l"),

    # ---- The river ----
    S("only two people: {KAITO_CASUAL} and {SHIORI} sitting side by side on a wooden bench by the river at dusk, "
      "{PARK}, {SPACE}",
      L("shiori", "Can I tell you something embarrassing?", "nervous"),
      L("kaito", "You said 'not yet' in front of sixty-one factory workers. I think we're past embarrassing.", "dry"),
      bridge="that evening, the riverside park"),
    S("only one person: close-up of {SHIORI} blushing and laughing, covering her face with her hands, {PARK}",
      L("shiori", "Three years of your lunches. The best salmon. The soup on rainy days.", "shy"),
      L("shiori", "I fell for a lunch box before I ever met the man.", "very shy")),
    S("only one person: close-up of {KAITO_CASUAL} looking at her, blushing for the first time, {PARK}",
      L("kaito", "Then let me make you dinner. Not in a box. On a plate. Hot.", "soft")),
    S("only one person: close-up of {SHIORI} smiling brightly, a little teary, the orange sky behind her, {PARK}",
      L("shiori", "...With miso soup?", "happy"),
      L("kaito", "Even if it isn't raining.", "offscreen, warm")),
    S("only one person: close-up of {SHIORI} looking at him sideways with a teasing smile, {PARK}",
      L("shiori", "And the best piece of salmon?", "teasing"),
      L("kaito", "You knew about that the whole time?", "offscreen, embarrassed"), react="kaito:sweat:l"),
    S("only two people: {KAITO_CASUAL} and {SHIORI} walking side by side along the river path at dusk, her hand "
      "holding his sleeve, {PARK}, {SPACE}",
      L("kaito", "Twelve years I cooked for people who never saw me. Turns out one person was looking all along.",
        "thinking, warm")),

    # ---- Episode 2 door ----
    S("only one person: {HOSHINO} sitting behind a big desk at night, looking at an open black bento box with a green "
      "sticker, {PRES}, {SPACE}",
      L(N, "That night.", "neutral"),
      bridge="that night, the president's office"),
    S("only one person: close-up of {HOSHINO} with sharp eyes and a faint smile, {PRES}",
      L("hoshino", "Kaito Mizuno. The cook who made my daughter cancel her arranged marriage.", "quiet, cold"),
      L("hoshino", "Let's see if your food is as good as she says.", "menacing")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "Fifty-eight to three! And the green sticker line! I'm crying!", "teary, excited"),
      L("host", "And 'not yet'? Shiori, you legend!", "excited"), pos="host:br", place="HOST",
      bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "Will Kaito win over the president? Comment NOREN for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "kaito": f"Kaito ({KAITO_FACE}, wearing a white cook's jacket)",
    "shiori": f"Shiori ({SHIORI_FACE}, wearing a soft beige cardigan over a white blouse)",
    "ren": f"Ren ({REN_FACE}, wearing a white designer jacket over a black T-shirt)",
    "kiyo": "Grandma Kiyo (a tiny 75-year-old Japanese woman with white hair in a bun, a white kerchief and a deeply "
            "lined kind face)",
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Parents Gave the Family Shop to My Spoiled Little Bro & Told Me to Leave! But His Biggest Client "
              "Only Trusted Me…[RomCom Manga Dub]"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "kaito", "shiori", "ren", "miyu", "mom", "dad", "gonda", "kenta", "kiyo",
                             "hoshino", "guest", "staff"]},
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
