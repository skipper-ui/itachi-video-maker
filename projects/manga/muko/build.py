"""Builds script.json for MUKO ("son-in-law"), a ~20-minute "manga dub" family rom-com (16:9), episode 1.

Run: python3 projects/manga/muko/build.py
AoHaru format (projects/manga/AOHARU_FORMAT.md), outline approved by the channel owner (projects/manga/muko/OUTLINE.md).
Original story and characters. Ryota Kirigaya (31) has lived with his wife Misaki's family for three years, cooking,
cleaning and caring for her grandmother. They think he is jobless; he is the faceless founder of Aozora Capital, a
small firm that rescues struggling factories and keeps their workers. At Erika's engagement dinner he warns his
father-in-law that her fiance Daigo's contract hands him the factory land in thirty days; he is laughed at. He keeps
enduring (leftovers at the sink, the "houseboy" at the mall, the restored hand plane thrown in the trash, the family
photo, the New Year envelope, the fever). Erika plants her father's gold watch in his apron; he is thrown out, and
Misaki only says "Go." One week later the house falls apart and Daigo's investor "falls through". Misaki comes to his
door: she stayed on purpose, Granny's room camera filmed the watch, and the factory accounts show Daigo's fees. In the
boardroom Gozo begs Aozora Capital for a rescue, and the chair turns. Daigo is dropped by his developer and drops
Erika. Ryota's terms: all sixty workers stay, and Gozo cooks Sunday dinner. Gozo finds his father's hand plane,
restored, and cries. Episode 2 door: the developer behind Daigo is Ryota's father's company.
Theme: what a man is worth ("A man is worth his wallet." / "Show them who you are, not what you have.").
About 95% dialogue, the narrator only on short cards, Ryota's inner voice as thought lines. Adult cast (26-84).
No kisses; no crime beyond the planted watch: the villains fall on their own. Fixed sides: Erika, Daigo and Kazuko on
the left of the frame, Ryota on the right. Every change of place is bridged (tools/transitions.py); papers, screens,
envelopes and signs never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

RYOTA_FACE = ("a 31-year-old Japanese man with short neat plain black hair, gentle calm dark eyes, a slim build and a "
              "quiet patient face")
MISAKI_FACE = ("a beautiful 29-year-old Japanese woman with long loose straight dark brown hair falling past her "
               "shoulders with soft side-swept bangs, gentle dark eyes and a small beauty mark under her right eye, her "
               "hair worn down, not a ponytail")
ERIKA_FACE = ("a glamorous 26-year-old Japanese woman with long wavy light-brown hair, long lashes, glossy pink lips "
              "and a spoiled pout")
DAIGO_FACE = ("a handsome 33-year-old Japanese man with glossy black hair slicked back, narrow eyes and a thin smooth "
              "smile")
DAIGO_PLAIN = "a 33-year-old Japanese man with glossy black hair slicked back and narrow eyes"
GOZO_FACE = ("a stern 62-year-old Japanese man with thick gray hair combed back, heavy dark eyebrows and a deep frown "
             "line between them")
KAZUKO_FACE = ("a slim 58-year-old Japanese woman with a neat short black bob streaked with gray, thin arched eyebrows, "
               "small pearl earrings and a sharp face")
C = {
    "RYOTA": (f"Ryota ({RYOTA_FACE}, wearing a plain white shirt with the sleeves rolled up and a plain navy apron)"),
    "RYOTA_CASUAL": f"Ryota ({RYOTA_FACE}, wearing a plain gray sweater and dark trousers)",
    "RYOTA_SICK": (f"Ryota ({RYOTA_FACE}, pale and flushed with fever, sweat on his forehead, wearing a gray sweatshirt "
                   "and a plain navy apron)"),
    "RYOTA_WET": (f"Ryota ({RYOTA_FACE}, his hair and plain white shirt soaked by the rain, no apron, holding one small "
                  "black duffel bag)"),
    "RYOTA_SUIT": (f"Ryota ({RYOTA_FACE}, wearing a sharp charcoal suit, a white shirt and a dark navy tie)"),
    "MISAKI": (f"Misaki ({MISAKI_FACE}, wearing a cream blouse under a navy cardigan and a gray knee-length skirt)"),
    "MISAKI_HOME": f"Misaki ({MISAKI_FACE}, wearing a soft lilac sweater and dark jeans)",
    "MISAKI_COAT": f"Misaki ({MISAKI_FACE}, wearing a beige trench coat over a lilac sweater)",
    "MISAKI_DRESS": f"Misaki ({MISAKI_FACE}, wearing an elegant navy dress with a white collar)",
    "GOZO": f"Gozo ({GOZO_FACE}, wearing a navy factory work jacket over a white shirt)",
    "GOZO_HOME": f"Gozo ({GOZO_FACE}, wearing a dark brown cardigan over a white shirt)",
    "GOZO_SUIT": f"Gozo ({GOZO_FACE}, wearing an old dark gray suit and a dark tie)",
    "KAZUKO": f"Kazuko ({KAZUKO_FACE}, wearing a burgundy cardigan and a long dark skirt)",
    "ERIKA": (f"Erika ({ERIKA_FACE}, wearing a fitted red off-shoulder dress and a gold bracelet)"),
    "ERIKA_CASUAL": (f"Erika ({ERIKA_FACE}, wearing a cream off-shoulder knit top, a short pleated skirt and designer "
                     "sunglasses pushed up on her head)"),
    "ERIKA_APRON": ("Erika (a 26-year-old Japanese woman with long wavy light-brown hair tied back, no makeup, tired, "
                    "wearing a plain gray T-shirt, a white canteen apron and yellow rubber gloves)"),
    "DAIGO": (f"Daigo ({DAIGO_FACE}, wearing a fitted light gray three-piece suit with a pocket square and a big gold "
              "watch)"),
    "DAIGO_SAD": (f"Daigo ({DAIGO_PLAIN}, his hair falling messy, sweating, wearing a light gray three-piece suit)"),
    "GRANNY": ("Granny Hisae (a tiny 84-year-old Japanese woman with white hair in a small bun, round glasses and a "
               "kind deeply wrinkled face, wearing a plum knitted shawl over a gray kimono-style top)"),
    "SHINOMIYA": ("Shinomiya (a sharp 35-year-old Japanese woman with a sleek chin-length black bob and rectangular "
                  "black glasses, wearing a black blazer over a white blouse)"),
    "HAYASHI": ("Hayashi (a wiry 60-year-old Japanese craftsman with short white hair, a white towel tied around his "
                "forehead, wearing a blue factory work jumpsuit)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red "
            "ribbons, big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on "
            "the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "KITCHEN": ("in a big old-fashioned Japanese family house kitchen before dawn, a gas stove with steaming pots, a "
                "long wooden counter with six open lunch boxes, a window with the dark blue sky, warm yellow light"),
    "DINING": ("in a large Japanese family dining room at night, a long dark wooden table with many dishes, sliding "
               "paper doors, a big plain wall scroll with nothing written on it, warm lamp light, the other chairs empty, "
               "no other people"),
    "SINK": ("at the kitchen sink of a big Japanese family house at night, a dish rack, the doorway to the bright "
             "dining room behind"),
    "LAUNDRY": ("in a tiny laundry room at night, a washing machine, a folded ironing board, a small stool, the glow of "
                "an open laptop, a small window with the empty dark night behind it"),
    "MALL": "in a bright shopping mall with glass shop fronts and shiny floors, plain shop fronts with no signs",
    "CAFE": ("outside a glass-fronted cafe on a city street in the rain, the cafe warm and bright inside, the pavement "
             "wet, the empty gray street behind"),
    "SHED": ("in a cluttered old garden shed workshop at night, a wooden workbench, rusty tools on the wall, one "
             "hanging bulb"),
    "LIVING": ("in a big traditional Japanese living room decorated for a birthday, a low table with a cake and "
               "presents, sliding paper doors, warm light"),
    "GATE": ("in front of the gate of a small old precision-parts factory on a sunny morning, a gray factory building "
             "behind with a plain sign board with nothing written on it, blue sky"),
    "FACTORY": ("on the floor of a small precision-parts factory, old metal lathes and milling machines, workers in "
                "blue jumpsuits, bright work lights, high ceiling"),
    "GRANNY_ROOM": ("in a small quiet tatami room at night, a futon, a low lamp, a small white home camera on a shelf "
                    "in the corner, a sliding paper door"),
    "ENTRANCE": ("at the entrance hall of a big Japanese family house at night, a wooden step, shoes in rows, the front "
                 "sliding door open to the dark rain outside"),
    "STREET": "on an empty quiet residential street at night in heavy rain, wet pavement, one streetlight",
    "APT": ("in a small simple one-room apartment at night, a low table, a laptop, a kettle, a futon folded in the "
            "corner, a window with the empty dark street behind it"),
    "OFFICE": ("in a calm modern office on a high floor, glass walls, a long white table, a big window over the city "
               "in daylight, computer screens showing only plain blue charts with no writing"),
    "BOARDROOM": ("in a modern boardroom on a high floor, a long glossy table, tall black leather chairs, floor-to-"
                  "ceiling windows over the city in the afternoon"),
    "WORKSHOP": ("in a small factory owner's office next to the workshop floor, an old wooden desk, a window onto the "
                 "machines, evening light"),
    "NEWHOUSE": ("in front of a small new two-story house with a little garden and a young tree, a sunny spring "
                 "afternoon, blue sky"),
    "MEMORY": "in warm sepia flashback light, a sunny old Japanese house veranda three years ago",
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
PLANE = ("an old Japanese wooden hand plane, a small rectangular block of dark polished oak with a shining steel blade "
         "set in it")
PLANE_RUSTY = ("an old Japanese wooden hand plane, a small rectangular block of gray cracked wood with a rusty blade "
               "set in it")
WATCH = "a heavy old gold wristwatch with a worn brown leather strap"
CAMERA = "a small round white home camera on a shelf"
ENVELOPE = "a small plain white paper gift envelope tied with a plain red and white cord, nothing written on it"
CONTRACT = "a thick stapled contract, its pages completely blank, only faint thin gray ruled lines, nothing written anywhere"

# ElevenLabs v3 voices (premade, plus the host and Granny from the voice library)
CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Ryota's short cards
    "ryota": "cjVigY5qzO86Huf0OWal",      # Eric: calm, patient, warm
    "misaki": "EXAVITQu4vr4xnSDxMaL",     # Sarah: soft, holding it in
    "gozo": "pqHfZKP75CvOlQylNhV4",       # Bill: proud, gruff father-in-law
    "kazuko": "Xb7hH8MSUJpSbSDYk0k2",     # Alice: sharp-tongued mother-in-law
    "erika": "cgSgspJ2msm6clMCkdW9",      # Jessica: spoiled younger sister
    "daigo": "N2lVS1w4EtoT3dr4eOWO",      # Callum: smooth, smiling fiance
    "granny": "vFLqXa8bgbofGarf6fZh",     # Grandma (voice library): Granny Hisae
    "shinomiya": "XrExE9yKIg1WjnnlVkGX",  # Matilda: sharp, dry business partner
    "hayashi": "nPczCjzI2devNBz1zQrb",    # Brian: the old craftsman
    "dev": "CwhRBWXzGAHq8TQ4Fs17",        # Roger: the developer on the phone
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: workers, a photographer
    "staff": "FGY2WhTYpPnrIDTdsKH5",      # Laura: Erika's friends, Kazuko's guests
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["ryota", "gozo", "daigo", "hayashi", "dev", "guest"]
FEMALE = ["misaki", "kazuko", "erika", "granny", "shinomiya", "staff", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "ryota": "am_michael", "misaki": "af_bella", "gozo": "bm_lewis",
          "kazuko": "bf_emma", "erika": "af_sky", "daigo": "am_puck", "granny": "af_nicole", "shinomiya": "af_heart",
          "hayashi": "am_eric", "dev": "bm_george", "guest": "am_adam", "staff": "af_heart", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on the forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "frown": "frowning sternly",
    "sad": "sad, tears in the eyes",
    "laugh": "laughing mockingly with the mouth open",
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
    room = ", " + ROOM if "{SPACE}" not in image and any(k in image for k in ("{" + c + "}" for c in C)) else ""
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, PLANE=PLANE, PLANE_RUSTY=PLANE_RUSTY, WATCH=WATCH,
                                CAMERA=CAMERA, ENVELOPE=ENVELOPE, CONTRACT=CONTRACT) + room + ", " + STYLE,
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
    S("only two people: {GOZO_SUIT} on the left bowing deeply toward a tall black leather chair turned away with its "
      "back to the viewer at the head of the table, {ERIKA} standing behind him, {BOARDROOM}, {SPACE}",
      L("gozo", "Please, President of Aozora Capital! Save my factory! I'll do anything!", "desperate, begging"),
      pos="gozo:l"),
    S("only one person: {RYOTA_SUIT} sitting in a tall black leather chair that has just turned around, calm, hands "
      "folded on the glossy table, {BOARDROOM}",
      L("ryota", "Anything, Father? Then let's start with the truth.", "calm, quiet"), react="gozo:shock:l"),
    S("only one person: close-up of {ERIKA} pointing forward with one hand, a single straight index finger with the other fingers curled in, a natural well-drawn hand, eyes wide in horror, {BOARDROOM}",
      L("erika", "Wait... THE SERVANT?!", "shrieking"), react="daigo:sweat:r"),

    # ---- The Beginning ----
    S("only one person: {RYOTA} alone in the kitchen before dawn, packing six lunch boxes on the counter, a pot "
      "steaming, {KITCHEN}, {SPACE}",
      L(N, "Five a.m. The Tachibana house.", "neutral"),
      L("ryota", "Six lunches. Low salt for Father. No onions for Mother. Erika's rice in the shape of a heart.",
        "thinking, calm"),
      bridge="time card: five a.m., the Tachibana family kitchen"),
    S("only one person: close-up of {RYOTA} tasting the miso soup from a small ladle with a tiny satisfied smile, "
      "{KITCHEN}",
      L("ryota", "My name is Ryota Kirigaya. For three years, this kitchen has been my office.", "thinking"),
      L("ryota", "At least, that's what my wife's family believes.", "thinking, dry")),
    S("only three people: {GOZO_HOME} at the head of a long table with a newspaper of blank gray pages, {KAZUKO} beside "
      "him, {RYOTA} on the right setting down a cup of coffee, {DINING}, {SPACE}",
      L("gozo", "Coffee's cold.", "gruff, not looking up"),
      L("ryota", "I'll make a fresh pot, Father.", "polite"), pos="gozo:l,ryota:r",
      bridge="seven a.m., breakfast in the dining room"),
    S("only one person: close-up of {KAZUKO} sipping tea with half-closed eyes, cold and elegant, {DINING}",
      L("kazuko", "Make it quickly. Even a dog earns its food in this house.", "icy"), react="ryota:smile:r"),
    S("only two people: {ERIKA_CASUAL} on the left tossing a pile of clothes at {RYOTA} on the right, who catches them "
      "against his apron, {DINING}, {SPACE}",
      L("erika", "Houseboy! My silk blouses. By hand, not the machine. If you ruin one, it comes out of... oh wait, you "
        "don't have any money!", "mocking, laughing"),
      L("ryota", "By hand. Understood.", "calm"), pos="erika:l,ryota:r"),
    S("only two people: {MISAKI} sitting at the far end of the table eating quietly with her eyes down, {RYOTA} "
      "standing behind her holding the clothes, {DINING}, {SPACE}",
      L("misaki", "...", "silent"),
      L("ryota", "My wife, Misaki. She never says a word at this table.", "thinking, quiet"), pos="ryota:r"),
    S("only two people: {GRANNY} on the left sitting at the corner of the table holding a cup with both hands, smiling "
      "up at {RYOTA} on the right, {DINING}, {SPACE}",
      L("granny", "Ryo-chan. Thank you for breakfast. The soup is just like my mother's.", "warm, frail"),
      L("ryota", "Thank you, Granny. Eat slowly. Your pills are by the cup.", "gentle"), pos="granny:l,ryota:r"),
    S("only one person: {MISAKI_HOME} and {RYOTA_CASUAL} three years ago standing on a sunny house veranda with "
      "suitcases, Misaki smiling hopefully, {MEMORY}",
      L(N, "Three years ago, Father had a heart scare.", "neutral"),
      L("misaki", "Just a few months, Ryota. Until Dad is strong again.", "hopeful, distant"),
      L("ryota", "I work from my laptop. I can do it from anywhere.", "warm, distant"), place="MEMORY",
      bridge="flashback card: three years ago, the day they moved in"),
    S("only one person: close-up of {RYOTA} drying a cup in the morning kitchen, a faint tired smile, {KITCHEN}",
      L("ryota", "Father got strong again. The few months turned into three years.", "thinking"),
      L("ryota", "And somewhere along the way, I stopped being the son-in-law. I became the help.", "thinking, dry"),
      bridge="back in the present, the morning kitchen"),

    # ---- The factory ----
    S("only two people: {GRANNY} on the left in the passenger seat of a small car, {RYOTA_CASUAL} on the right "
      "driving, morning light through the windshield, the empty street outside",
      L(N, "Tuesdays, I drove Granny to the hospital.", "neutral"),
      L("granny", "Ryo-chan, why do you let them talk to you like that?", "worried"),
      L("ryota", "Because they're Misaki's family, Granny. Family is family.", "gentle"), pos="granny:l,ryota:r",
      place="CAR", bridge="Tuesday morning, driving Granny to the hospital"),
    S("only one person: close-up of {GRANNY} looking out the car window with a sad little smile, the empty street "
      "outside",
      L("granny", "Family doesn't make you eat standing up.", "quiet, sharp"),
      L("granny", "Gozo wasn't always like this. Running that factory alone made him hard. Like his father's tools.",
        "sad")),
    S("only two people: {HAYASHI} on the left shivering in a jacket on the factory floor, {RYOTA_CASUAL} on the right "
      "kneeling beside an old heater with a screwdriver, {FACTORY}, {SPACE}",
      L(N, "Afterwards, I always stopped at the factory.", "neutral"),
      L("hayashi", "The boss won't buy a new heater. Says we're 'tightening belts'. You're the only one who fixes it.",
        "grumbling"),
      L("ryota", "There. It'll last till spring, Mr. Hayashi.", "smiling"), pos="hayashi:l,ryota:r",
      bridge="later that morning, the factory floor"),
    S("only one person: close-up of {HAYASHI} rubbing his hands by the warm heater, glancing sideways with a sly smile, {FACTORY}",
      L("hayashi", "The orders are drying up. The young ones are scared. If this place closes, sixty families...",
        "worried"),
      L("hayashi", "Funny. You understand these machines better than the boss's whole family. What did you say you "
        "do?", "suspicious")),
    S("only one person: close-up of {RYOTA_CASUAL} smiling vaguely, wiping his hands on a rag, {FACTORY}",
      L("ryota", "Oh, a little of this and that. On the computer.", "vague, light"),
      L("ryota", "Sixty families. I wrote the number down in my head and didn't forget it.", "thinking")),

    # ---- The engagement dinner ----
    S("only four people: {GOZO_SUIT} at the head of the long table, {KAZUKO} beside him, {ERIKA} on the left holding the "
      "arm of {DAIGO}, a feast on the table, {DINING}, {SPACE}",
      L(N, "That Saturday. Erika's engagement dinner.", "neutral"),
      L("erika", "Everyone! This is Daigo Kuroki. A business consultant. My fiance!", "proud, glowing"),
      pos="erika:l", bridge="that Saturday night, the dining room set for a feast"),
    S("only two people: {DAIGO} on the left bowing smoothly, {GOZO_SUIT} on the right nodding, pleased, {DINING}, "
      "{SPACE}",
      L("daigo", "Mr. Tachibana. I've heard so much about Tachibana Seiki. Forty years of precision parts.", "smooth"),
      L("gozo", "Forty years. Built by my father's hands, and mine.", "proud"), pos="daigo:l,gozo:r"),
    S("only two people: {DAIGO} on the left looking at {RYOTA} on the right, who is carrying in a big platter of food, "
      "{DINING}, {SPACE}",
      L("daigo", "And this is... the waiter?", "amused"),
      L("erika", "That's Misaki's husband. He doesn't work. He just... lives here.", "giggling"),
      pos="daigo:l,ryota:r", react="erika:laugh:l"),
    S("only one person: {DAIGO} sitting in a chair on one long side of the single long dining table, seen from across the "
      "table, his face clearly visible with a smooth confident smile, sliding {CONTRACT} along the tabletop toward "
      "the empty chair at the head of the table, a fountain pen on top, only one table in the room, {DINING}",
      L("daigo", "Father, I know the factory is struggling. My investor can put in two hundred million yen.", "warm, "
        "persuasive"),
      L("daigo", "Sign tonight, and the money arrives next month.", "smiling")),
    S("only one person: close-up of {GOZO_SUIT} picking up the fountain pen, eyes shining with hope, {DINING}",
      L("gozo", "Two hundred million... Sixty workers... We'd be saved.", "moved, hopeful"), react="ryota:frown:r"),
    S("only one person: close-up of {RYOTA} standing on the floor at the side of the single long table, his eyes open "
      "and looking down at the contract on the table, a worried frown, {DINING}",
      L("ryota", "Page eleven. If the money is late, the factory land goes to Daigo's firm. In thirty days.",
        "thinking, sharp"),
      L("ryota", "I could end this with one sentence. If I told them who I am, they'd listen.", "thinking"),
      L("ryota", "But then they'd listen to my money. Not to me.", "thinking, quiet")),
    S("only two people: {RYOTA} on the right leaning in politely, {GOZO_SUIT} on the left frowning up at him, "
      "{DINING}, {SPACE}",
      L("ryota", "Father, excuse me. Please read page eleven before you sign. The land is the collateral.", "polite, "
        "firm"),
      L("gozo", "Page eleven? What would a house husband know about contracts?", "irritated"),
      pos="gozo:l,ryota:r"),
    S("only two people: {ERIKA} on the left throwing a glass of water at {RYOTA} on the right, the water splashing "
      "across his face and shirt, {DINING}, {SPACE}",
      L("erika", "How DARE you insult my fiance at my own engagement!", "furious"), pos="erika:l",
      react="kazuko:smirk:l"),
    S("only one person: close-up of {RYOTA} standing still with water dripping from his hair and chin, calm, {DINING}",
      L("gozo", "Know your place, Ryota. Get a towel. And clean the floor.", "cold, offscreen"),
      L("ryota", "...Yes, Father.", "quiet"), react="daigo:smirk:l"),
    S("only one person: close-up of {MISAKI_DRESS} at the table, eyes down, gripping her napkin, {DINING}",
      L("misaki", "Ryota... please. Not tonight.", "strained, whisper"), react="ryota:sad:r"),

    S("only two people: {GOZO_SUIT} on the left signing {CONTRACT} with the fountain pen, {DAIGO} on the right shaking "
      "his hand, both smiling, {DINING}, {SPACE}",
      L("gozo", "To family!", "jovial"),
      L("daigo", "To family, Father.", "smooth"), pos="gozo:l,daigo:r", react="ryota:sad:r"),
    S("only two people: {DAIGO} on the left leaning in the kitchen doorway at night, {RYOTA_CASUAL} on the right "
      "drying the floor with a towel, {SINK}, {SPACE}",
      L(N, "Later that night.", "neutral"),
      L("daigo", "Page eleven. Sharp eyes, for a houseboy.", "soft, cold"),
      L("ryota", "It's a strange clause for a rescue.", "calm"), pos="daigo:l,ryota:r",
      bridge="later that night, the kitchen"),
    S("only one person: close-up of {DAIGO} smiling with cold eyes, adjusting his gold watch, {SINK}",
      L("daigo", "Let me give you some advice. Men without money don't get opinions in this house.", "silky"),
      L("daigo", "Stay at your sink, and we'll get along fine.", "threatening, smiling"), react="ryota:frown:r"),
    S("only one person: close-up of {RYOTA_CASUAL} folding the towel slowly, eyes calm, {SINK}",
      L("ryota", "Good night, Mr. Kuroki.", "polite"),
      L("ryota", "A consultant who wants the land, not the factory. I'd seen that face before. In other files.",
        "thinking, sharp")),

    S("only two people: {MISAKI_HOME} on the left lying in a futon turned away toward the wall, {RYOTA_CASUAL} on the "
      "right sitting on his futon in a dim bedroom at night, a small lamp, a plain wall",
      L("ryota", "Misaki. Did you see page eleven?", "soft"),
      L("misaki", "...Good night, Ryota.", "flat"), pos="misaki:l,ryota:r", place="BEDROOM",
      bridge="that night, their small bedroom"),
    S("only one person: close-up of {MISAKI_HOME} lying in the dark with her eyes wide open, gripping her phone to her "
      "chest",
      L("ryota", "She turned to the wall. In three years, she had never once turned to the wall.", "thinking, hurt")),

    # ---- Leftovers at the sink ----
    S("only one person: {RYOTA_CASUAL} standing alone at the kitchen sink eating leftover rice from a small bowl, the "
      "bright dining room through the doorway behind him, {SINK}, {SPACE}",
      L(N, "Dinners went on like that.", "neutral"),
      L("ryota", "The scraps from the big platter. Cold, but still good. I made them, after all.", "thinking, dry"),
      bridge="a week later, the kitchen sink during dinner"),
    S("only two people: {KAZUKO} on the left in the kitchen doorway looking down her nose, {RYOTA_CASUAL} on the right "
      "at the sink with his bowl, {SINK}, {SPACE}",
      L("kazuko", "Servants eat after the family. Standing. That's how my mother ran this house.", "icy"),
      L("daigo", "Ha! Like a hotel, but the staff is free!", "laughing, offscreen"), pos="kazuko:l"),
    S("only two people: {GRANNY} on the left shuffling into the kitchen holding out a small plate with a piece of "
      "grilled fish, {RYOTA_CASUAL} on the right, {SINK}, {SPACE}",
      L("granny", "Ryo-chan. Take my fish. You cooked it, you should taste it.", "whispering, kind"),
      L("ryota", "Granny, you need your protein.", "soft"), pos="granny:tl,ryota:r"),
    S("only two people: {KAZUKO} on the left snatching the small plate back from {GRANNY}, {SINK}, {SPACE}",
      L("kazuko", "Mother! Don't spoil him. He'll start thinking he's family.", "sharp"),
      react="ryota:sad:r"),

    S("only three people: {KAZUKO} on the left chatting with two older women neighbors over a garden gate, {RYOTA_CASUAL} "
      "on the right in the background sweeping the front path, a sunny residential street, {SPACE}",
      L("staff", "Kazuko-san, your son-in-law is always sweeping. Such a hard worker!", "friendly"),
      L("kazuko", "Hard worker? He's unemployed. He lives off us. Poor Misaki married beneath her.", "loud, cold"),
      pos="kazuko:l", place="GARDEN", bridge="the next morning, the front garden gate"),
    S("only one person: close-up of {RYOTA_CASUAL} sweeping with one single bamboo broom held in both hands, his face calm, a few fallen leaves, a sunny residential "
      "street",
      L("ryota", "Loud enough for the whole street. Mother had a gift.", "thinking, dry"),
      L("staff", "Oh my... unemployed? At his age?", "whispering, offscreen")),

    # ---- The mall ----
    S("only two people: {ERIKA_CASUAL} on the left walking ahead with a tiny handbag, {RYOTA_CASUAL} on the right "
      "behind her carrying a huge stack of shopping bags up to his chin, {MALL}, {SPACE}",
      L(N, "Sunday. Erika needed a driver.", "neutral"),
      L("erika", "Keep up, houseboy! Fourteen bags isn't that many!", "bossy"),
      pos="erika:l", bridge="Sunday, the shopping mall"),
    S("only three people: {ERIKA_CASUAL} on the left laughing with two stylish young women friends, {RYOTA_CASUAL} on "
      "the right holding the bags, {MALL}, {SPACE}",
      L("staff", "Erika, who's that? Your bodyguard?", "giggling"),
      L("erika", "Him? That's our houseboy. My sister married him out of pity.", "laughing"),
      pos="erika:l,staff:l,ryota:r"),
    S("only one person: {RYOTA_CASUAL} standing alone outside the glass cafe in the pouring rain, holding the shopping "
      "bags under his jacket to keep them dry, {CAFE}",
      L(N, "Two hours later.", "neutral"),
      L("ryota", "The bags stayed dry. That was the job.", "thinking, dry"),
      bridge="two hours later, outside the cafe in the rain"),
    S("only one person: close-up of {DAIGO} sitting inside the bright cafe by the glass, filming with his phone, "
      "smirking, {CAFE}",
      L("daigo", "Posting this to the family chat. 'Our loyal houseboy, waiting like a puppy.'", "amused"),
      react="ryota:sad:r"),

    S("only three people: {DAIGO} on the left pointing at a screen of plain blue charts, {GOZO} in the middle frowning, "
      "{HAYASHI} on the right with his arms folded, {WORKSHOP}, {SPACE}",
      L(N, "Daigo started 'consulting' at the factory.", "neutral"),
      L("daigo", "Raise prices twenty percent. And drop the small clients. Kawada Motors, Sato Bearings. Dead weight.",
        "smooth, confident"),
      L("hayashi", "Kawada's been with us thirty years!", "angry"), pos="daigo:l,hayashi:r",
      bridge="the next week, Gozo's factory office"),
    S("only one person: close-up of {GOZO} rubbing his temples, tired, {WORKSHOP}",
      L("gozo", "Daigo is a professional, Hayashi. We do as he says.", "tired"),
      L("daigo", "Trust me, Father. And my consulting fee goes straight to the factory account. A small monthly "
        "transfer.", "offscreen, silky"), react="hayashi:frown:l"),

    # ---- Meanwhile: the penthouse ----
    S("only two people: {ERIKA} on the left lying back on a white sofa in a glamorous penthouse at night, {DAIGO} on the "
      "right holding a glass of wine by a big window over the city lights, {SPACE}",
      L(N, "Meanwhile.", "neutral"),
      L("erika", "When are we moving into this place for real? I'm sick of Daddy's old house.", "pouting"),
      L("daigo", "Thirty days after he signs. The land sells, and you get the penthouse.", "smooth"),
      pos="erika:l,daigo:r", place="PENTHOUSE", bridge="meanwhile, Daigo's rented penthouse in the city"),
    S("only one person: close-up of {ERIKA} twirling her hair, bored, sitting alone on a white sofa in a glamorous empty penthouse at night, a big window over the distant city lights behind her, nobody else in the room",
      L("erika", "And Daddy's factory? And the old men in there?", "uninterested"),
      L("daigo", "Ancient history. Sweetheart, nobody needs precision parts. Everybody needs apartments.",
        "offscreen, laughing"), react="daigo:smirk:r"),
    S("only one person: close-up of {ERIKA} narrowing her eyes, a sly smile, sitting alone on a white sofa in a glamorous empty penthouse at night, a big window over the distant city lights behind her, nobody else in the room",
      L("erika", "Just make sure the houseboy doesn't ruin it. Misaki listens to him sometimes.", "cold"),
      L("daigo", "Then we'll give your father a reason to throw him out.", "offscreen, soft")),

    # ---- The hand plane ----
    S("only one person: {RYOTA_CASUAL} at a workbench in the old shed at night, carefully sanding {PLANE_RUSTY} under "
      "the hanging bulb, {SHED}",
      L(N, "That month, I found something in the shed.", "neutral"),
      L("ryota", "Grandfather Tachibana's hand plane. The first tool of Tachibana Seiki. Father hasn't touched it since "
        "the funeral.", "thinking"),
      bridge="that month, the old garden shed at night"),
    S("only one person: extreme close-up of two hands holding {PLANE}, the old wood glowing, the steel blade shining, "
      "{SHED}",
      L("ryota", "One month of evenings. New blade, the old wood oiled by hand. Just like he left it.", "thinking, warm"),
      L("ryota", "Father turns sixty-two on Friday.", "thinking")),
    S("only four people: {GOZO_HOME} at the low table with a birthday cake, {KAZUKO} beside him, {ERIKA} and {DAIGO} on "
      "the left, {LIVING}, {SPACE}",
      L(N, "Friday. Father's birthday.", "neutral"),
      L("daigo", "For you, Father. A thirty-year single malt. Three hundred thousand yen.", "smooth, proud"),
      L("kazuko", "Oh my! Now THAT is a son-in-law!", "delighted"), pos="daigo:l",
      bridge="Friday evening, the living room decorated for Gozo's birthday"),
    S("only two people: {RYOTA_CASUAL} on the right kneeling and holding out {PLANE} with both hands, {GOZO_HOME} on "
      "the left glancing at it, {LIVING}, {SPACE}",
      L("ryota", "Happy birthday, Father. I found this in the shed. I restored it.", "hopeful, gentle"),
      L("gozo", "Junk from the shed? Throw it out. And bring more ice for the whisky.", "dismissive"),
      pos="gozo:l,ryota:r"),
    S("only one person: close-up of a plastic kitchen trash can with {PLANE} lying on top of the rubbish, {LIVING}",
      L("ryota", "...", "silent"),
      L("erika", "Junk for a junk husband. Fitting!", "laughing, offscreen"), react="ryota:sad:r"),
    S("only one person: close-up of {MISAKI_HOME} standing in the doorway, staring at the trash can, her hands "
      "clenched at her sides, {LIVING}",
      L("misaki", "...", "silent, trembling"), react="ryota:sad:r"),

    # ---- The anniversary photo ----
    S("only five people: {GOZO_SUIT} in the center in front of the factory gate, {KAZUKO}, {ERIKA}, {DAIGO} and "
      "{MISAKI} lining up beside him for a photo, {GATE}, {SPACE}",
      L(N, "The factory's fortieth anniversary.", "neutral"),
      L("gozo", "The family photo! Daigo, stand next to me.", "proud"),
      bridge="the factory's fortieth anniversary, the front gate"),
    S("only two people: {KAZUKO} on the left pushing one camera toward {RYOTA} on the right, she holds it with her two hands and he reaches with his two hands, natural well-drawn hands, {GATE}, {SPACE}",
      L("kazuko", "You. Take the picture.", "brisk"),
      L("ryota", "Mother, Misaki and I could stand at the end...", "careful"),
      L("kazuko", "You're not in the family register photo. You're the one who takes it.", "cold"),
      pos="kazuko:l,ryota:r"),
    S("only six people: {RYOTA} seen from behind in the foreground holding up a camera, in the distance five grown-up "
      "adults posing at the gate: a gray-haired older man in a dark suit, a woman in a burgundy cardigan, a young woman "
      "in a red dress, a man in a light gray suit and a woman with long dark brown hair, no children, {GATE}",
      L("ryota", "Say cheese.", "flat"),
      L("hayashi", "Hmph. The only one in that family who fixes our break room heater, and he's not in the photo.",
        "grumbling, offscreen")),
    S("only one person: close-up of {HAYASHI} by the factory door, arms folded, frowning at the family, {GATE}",
      L("hayashi", "Forty years I've worked here. I know a real man when I see one.", "gruff"),
      react="ryota:smile:r"),

    # ---- New Year ----
    S("only five people: {GOZO_HOME} at the head of the long table handing out {ENVELOPE}s, {KAZUKO} and "
      "{ERIKA} on the left side of the table, {DAIGO} and {MISAKI_HOME} on the right side, exactly five people and "
      "nobody else, {DINING}, {SPACE}",
      L(N, "New Year's Day.", "neutral"),
      L("gozo", "Otoshidama for everyone. Daigo, here. A little extra for my future son.", "jovial"),
      bridge="New Year's Day, the family dining room"),
    S("only two people: {ERIKA} on the left snatching an envelope from {RYOTA} on the right and pulling out a small "
      "folded slip of paper, {W}, {DINING}, {SPACE}",
      L("erika", "Ooh, let me see the houseboy's! ...'Rent and electricity for the year.' Hahaha!", "cackling"),
      pos="erika:l,ryota:r", react="daigo:laugh:l"),
    S("only one person: close-up of {RYOTA} standing alone, looking at the empty envelope in his hands, a small tired smile, nobody else in the frame, {DINING}",
      L("ryota", "Thank you, Father. It's... very clear.", "quiet"),
      L("gozo", "A man is worth his wallet, Ryota. Remember that.", "offscreen, flat"), react="misaki:sad:l"),

    # ---- The fever ----
    S("only one person: {RYOTA_SICK} at the stove, swaying, holding a tray of teacups, {KITCHEN}",
      L(N, "February. Thirty-nine degrees.", "neutral"),
      L("ryota", "Mother's friends are coming for lunch. Six courses. Head... spinning...", "thinking, weak"),
      bridge="February, the kitchen at noon"),
    S("only three people: {KAZUKO} on the left at a table with two elegant older women guests, {RYOTA_SICK} on the "
      "right dropping a tray, teacups shattering on the floor, {DINING}, {SPACE}",
      L("kazuko", "Look at this! Unemployed AND clumsy! I'm so sorry, ladies.", "shrill"),
      L("staff", "Kazuko, how do you put up with him?", "whispering, amused"),
      pos="kazuko:l", bridge="lunch with Kazuko's friends in the dining room"),
    S("only two people: {GRANNY} on the left sitting by a futon at night, spooning rice porridge to {RYOTA_SICK} lying "
      "under a blanket on the right, {GRANNY_ROOM}, {SPACE}",
      L("granny", "Ryo-chan, eat. My mother's porridge. With a pickled plum.", "gentle"),
      L("ryota", "Granny, you'll catch my cold...", "weak"), pos="granny:l,ryota:r",
      bridge="that night, Granny's tatami room"),
    S("only one person: close-up of {GRANNY} alone, reaching out to pat a hand just outside the frame, smiling, nobody else in the room, {GRANNY_ROOM}",
      L("granny", "You're a better man than all of them put together. My late husband used to say...", "warm"),
      L("granny", "Show them who you are, not what you have.", "soft, wise")),
    S("only one person: {MISAKI_HOME} standing alone in the dark hallway outside the sliding paper door, her hand "
      "raised to open it, then stopping, {GRANNY_ROOM}",
      L("misaki", "...", "silent"),
      L("ryota", "I heard her footsteps stop at the door. She never came in.", "thinking, hurt")),

    # ---- The laundry room ----
    S("only one person: {RYOTA_CASUAL} sitting on a small stool in the laundry room at midnight, a laptop open on the "
      "washing machine, {LAUNDRY}",
      L(N, "Midnight. My real office.", "neutral"),
      L("shinomiya", "Boss. You look terrible.", "dry, from the laptop"),
      bridge="midnight, the tiny laundry room"),
    S("only one person: close-up of {SHINOMIYA} alone at her desk on a video call with a small earpiece, brisk, "
      "in a calm modern office on a high floor at night, glass walls, a big window over the city lights, a laptop on the desk, nobody else in the room",
      L("shinomiya", "Aozora Capital, emergency meeting. Tachibana Seiki has asked us for a rescue. Again.", "brisk"),
      L("shinomiya", "Their foreman wrote the letter himself. A Mr. Hayashi. Shall I say no a third time?", "dry")),
    S("only one person: close-up of {RYOTA_CASUAL} in the laptop glow, calm and sharp, {LAUNDRY}",
      L("ryota", "Not yet. The family has a new friend. Daigo Kuroki. Look into him for me.", "low, focused"),
      L("ryota", "Yes. I'm the founder of Aozora Capital. The quiet one. The face nobody's ever seen.",
        "thinking, quiet")),
    S("only one person: close-up of {SHINOMIYA} alone at her desk on a video call, raising an eyebrow, in a calm modern office on a high floor at night, glass walls, a big window over the city lights, a laptop on the desk, nobody else in the room",
      L("shinomiya", "You own a company worth eight billion yen, and they make you eat standing up.", "deadpan"),
      L("ryota", "When I asked for Misaki's hand, Father said a man is worth his wallet.", "quiet"),
      L("ryota", "I wanted them to see me first. Not the wallet.", "soft")),
    S("only one person: close-up of {SHINOMIYA} alone at her desk on a video call, sighing and pushing up her glasses, in a calm modern office on a high floor at night, glass walls, a big window over the city lights, a laptop on the desk, nobody else in the room",
      L("shinomiya", "Three years, boss. They still haven't looked.", "flat"),
      L("ryota", "Granny has.", "small smile")),

    # ---- Daigo's past ----
    S("only one person: {SHINOMIYA} standing in a bright modern office pointing at a big screen of plain blue charts, "
      "{OFFICE}, {SPACE}",
      L(N, "Three days later.", "neutral"),
      L("shinomiya", "Daigo Kuroki. Last year his firm 'rescued' three small factories. Osaka, Nagoya, Kawasaki.", "crisp"),
      bridge="three days later, the Aozora Capital office on a video call"),
    S("only one person: close-up of {SHINOMIYA} with a cold look behind her glasses, {OFFICE}",
      L("shinomiya", "Every investor 'fell through'. Every factory missed the thirty-day deadline.", "cold"),
      L("shinomiya", "Every piece of land went to the same apartment developer. Three hundred workers on the street.",
        "grim")),
    S("only one person: close-up of {RYOTA_CASUAL} in the laundry room, his jaw tight, {LAUNDRY}",
      L("ryota", "Then there is no investor. There never was.", "low, angry"),
      L("ryota", "He's not marrying into the family. He's buying the land under it.", "thinking"),
      bridge="back in the laundry room"),

    S("only one person: {MISAKI} alone in a dark factory accounts office at night, lit only by a desk lamp, quickly "
      "photographing pages of a thick ledger with her phone, {W}",
      L(N, "Meanwhile, at the factory office. Ten p.m.", "neutral"),
      L("misaki", "...", "silent, quick breathing"), place="ACCOUNTS",
      bridge="meanwhile, the factory accounts office late at night"),
    S("only one person: close-up of {MISAKI} looking over her shoulder in the lamp light, nervous, then back at the "
      "ledger",
      L("misaki", "Three hundred thousand. Again. Every month. 'Consulting.'", "whisper"),
      L("misaki", "Not yet. Not until I have all of it.", "whisper, determined")),

    # ---- The watch ----
    S("only two people: {ERIKA_CASUAL} on the left and {DAIGO} whispering together in a dark hallway, {ERIKA_CASUAL} "
      "holding {WATCH}, {ENTRANCE}, {SPACE}",
      L(N, "Meanwhile.", "neutral"),
      L("daigo", "Your brother-in-law reads contracts. That's a problem. Get him out of the house.", "low, cold"),
      L("erika", "Leave it to me. Daddy loves this watch more than he loves me.", "giggling, whisper"),
      pos="daigo:l,erika:l", bridge="meanwhile, the dark entrance hall"),
    S("only four people: {GOZO_HOME} in the middle shouting, {KAZUKO} and {ERIKA_CASUAL} on the left, {RYOTA} on the "
      "right, {DINING}, {SPACE}",
      L(N, "The next morning.", "neutral"),
      L("gozo", "My father's gold watch! It was on my desk last night! Who took it?!", "roaring"),
      bridge="the next morning, the dining room"),
    S("only two people: {ERIKA_CASUAL} on the left pulling {WATCH} out of the pocket of a navy apron hanging on a hook, "
      "{RYOTA} on the right staring, {DINING}, {SPACE}",
      L("erika", "Daddy! It's here! In HIS apron!", "gasping, theatrical"),
      L("ryota", "That's not... I've never touched it.", "stunned"), pos="erika:l,ryota:r"),
    S("only one person: close-up of {KAZUKO} with a hand over her mouth, eyes narrowed, {DINING}",
      L("kazuko", "A thief. Three years under our roof, and he was a thief all along.", "cold, triumphant"),
      react="ryota:shock:r"),
    S("only one person: close-up of {GOZO_HOME} trembling with rage, pointing at the door, {DINING}",
      L("gozo", "Get out. Get out of my house tonight!", "roaring")),
    S("only two people: {RYOTA} on the right turning to {MISAKI_HOME} on the left, who stands with her eyes lowered, "
      "{DINING}, {SPACE}",
      L("ryota", "Misaki. You know I didn't do this.", "pleading, quiet"),
      L("misaki", "...Go, Ryota.", "flat, cold"), pos="misaki:tc,ryota:r", react="erika:smirk:l"),
    S("only one person: close-up of {RYOTA} frozen, eyes wide, a single tear, {DINING}",
      L("ryota", "...I see.", "broken whisper")),

    # ---- The rain ----
    S("only one person: {RYOTA_WET} stepping out of the entrance into the pouring rain with his one bag, the hall empty behind him, {ENTRANCE}",
      L(N, "That night.", "neutral"),
      L("granny", "Ryo-chan! Ryo-chan, wait!", "crying, from inside"),
      bridge="that night, the front entrance in the rain"),
    S("only one person: {RYOTA_WET} walking alone down the empty street in heavy rain under one streetlight, {STREET}",
      L("ryota", "Three years. Six lunches a day. And the only one who called my name was Granny.", "thinking, hollow"),
      L("ryota", "Not even my wife.", "thinking, breaking"), bridge="the empty street in the rain"),
    S("only one person: close-up of {RYOTA_WET} looking up at the rain, his face wet, {STREET}",
      L("ryota", "Shinomiya. Get me a room. And bring the file on Tachibana Seiki.", "on the phone, steady"),
      L("ryota", "Tell Mr. Hayashi we're listening.", "on the phone, quiet")),

    S("only one person: {MISAKI_HOME} sitting alone on the floor of a dim bedroom at night, hugging a plain navy apron "
      "to her chest, shoulders shaking, a plain wall",
      L("misaki", "I'm sorry... I'm so sorry, Ryota...", "crying, whisper"), place="BEDROOM",
      bridge="that same night, the empty bedroom"),

    # ---- One week later: the house ----
    S("only one person: {KAZUKO} in the morning kitchen staring at a pot of burnt black rice, smoke rising, {KITCHEN}",
      L(N, "One week later.", "neutral"),
      L("kazuko", "Why is the rice black?! How much water does it take?!", "panicking"),
      bridge="one week later, the Tachibana kitchen in the morning"),
    S("only two people: {GOZO_HOME} on the left holding up a wrinkled shirt, {KAZUKO} on the right, {KITCHEN}, {SPACE}",
      L("gozo", "My shirts are wrinkled. My coffee is cold. And nobody woke me for my heart pills.", "grumbling"),
      L("gozo", "...Who used to wake me at six for my pills?", "slowly realizing"), pos="gozo:l,kazuko:r"),
    S("only two people: {ERIKA_CASUAL} on the left throwing laundry at {MISAKI_HOME} on the right, {DINING}, {SPACE}",
      L("erika", "Sister! Since your husband's gone, you can do the laundry. By hand!", "bossy"),
      L("misaki", "...", "silent"), pos="erika:l,misaki:r", bridge="the dining room"),
    S("only one person: close-up of {GRANNY} sitting alone at the table holding two different pill bottles, confused, "
      "{DINING}",
      L("granny", "The white ones in the morning... or the pink? Ryo-chan always knew.", "confused, sad")),
    S("only one person: close-up of {MISAKI_HOME} standing alone holding two small pill bottles, her eyes hard and "
      "determined, nobody else in the frame, {DINING}",
      L("misaki", "The white one, Granny. I'm here.", "soft"),
      L("misaki", "Just a little longer.", "whisper, to herself")),

    # ---- Meanwhile: Aozora Capital ----
    S("only two people: {SHINOMIYA} on the left and {RYOTA_SUIT} on the right standing at a long white table covered "
      "with thin folders of blank paper, {W}, {OFFICE}, {SPACE}",
      L(N, "Meanwhile, at Aozora Capital.", "neutral"),
      L("shinomiya", "First time I've seen you in a suit in three years. You look like a president.", "dry"),
      L("ryota", "Tachibana Seiki. Every order, every machine, every worker. I want the whole picture.", "focused"),
      pos="shinomiya:l,ryota:r", bridge="meanwhile, the Aozora Capital office"),
    S("only one person: close-up of {RYOTA_SUIT} reading a folder of blank pages, {W}, {OFFICE}",
      L("ryota", "Their bearings are the best in the prefecture. Mr. Hayashi's hands. The orders didn't dry up.",
        "focused"),
      L("ryota", "Daigo's 'consulting' told Father to raise prices and drop his oldest clients.", "low, angry")),
    S("only one person: close-up of {SHINOMIYA} adjusting her glasses with a rare smile, {OFFICE}",
      L("shinomiya", "So the factory isn't dying. Someone's been bleeding it on purpose.", "sharp"),
      L("shinomiya", "Boss. You're going to enjoy this one, aren't you?", "dry")),
    S("only one person: close-up of {RYOTA_SUIT} on the phone at the office window, warm and polite, {OFFICE}",
      L("ryota", "Mr. Kawada? Ryota Kirigaya, Aozora Capital. Tachibana Seiki's bearings. Would you take them back at "
        "the old price?", "polite"),
      L("guest", "Tachibana's bearings? Thirty years and never one bad part. Tell old Hayashi we're coming back!",
        "warm, on the phone")),
    S("only two people: {HAYASHI} on the left kneeling by the broken old heater on the cold factory floor, two "
      "shivering young workers behind him, {FACTORY}, {SPACE}",
      L(N, "Meanwhile, at the factory.", "neutral"),
      L("guest", "Mr. Hayashi, the heater's dead again. Where's that young man who always fixed it?", "shivering"),
      L("hayashi", "Thrown out. For a watch, they say. Hmph. That boy never stole a thing in his life.", "bitter"),
      pos="hayashi:l", bridge="meanwhile, the cold factory floor"),

    # ---- Daigo's investor falls through ----
    S("only two people: {DAIGO} on the left shaking his head with fake sadness, {GOZO_SUIT} on the right gripping a "
      "desk, {WORKSHOP}, {SPACE}",
      L(N, "Day twenty-five.", "neutral"),
      L("daigo", "Father... I'm devastated. My investor pulled out this morning.", "fake sorrow"),
      L("gozo", "Pulled out?! The payroll is in five days! You said next month!", "panicking"),
      pos="daigo:l,gozo:r", bridge="day twenty-five, Gozo's factory office"),
    S("only one person: close-up of {DAIGO} smiling softly, tapping {CONTRACT} on the desk, {WORKSHOP}",
      L("daigo", "Don't worry. If the money doesn't come in thirty days, my firm takes care of the land. As you signed.",
        "silky"),
      L("daigo", "Page eleven, remember?", "smiling"), react="gozo:shock:r"),
    S("only two people: {HAYASHI} on the left bursting into the office, {GOZO_SUIT} on the right slumped at his desk, "
      "{WORKSHOP}, {SPACE}",
      L("hayashi", "Boss! The men haven't been paid. Half of them are asking if they still have a job!", "urgent"),
      L("gozo", "Hayashi... What do I do? Forty years...", "lost"), pos="hayashi:l,gozo:r"),
    S("only one person: close-up of {HAYASHI} sitting alone at the desk, slapping a business card with a plain blue logo and no writing onto the "
      "desk, {WORKSHOP}",
      L("hayashi", "Aozora Capital. They rescue factories, and they never fire the workers. I wrote to them myself.",
        "firm"),
      L("hayashi", "They answered. Tomorrow at three. But the president wants to meet the whole family.", "gruff")),

    # ---- The twist ----
    S("only one person: {RYOTA_CASUAL} at a low table in a small apartment at night, a laptop open, a knock at the door, "
      "{APT}",
      L(N, "That night.", "neutral"),
      L("ryota", "A knock. At eleven at night.", "thinking"), bridge="that night, Ryota's small rented room"),
    S("only two people: {MISAKI_COAT} on the left standing at the open apartment door holding the arm of {GRANNY}, both "
      "wet from the rain, {APT}, {SPACE}",
      L("misaki", "Ryota.", "trembling"),
      L("granny", "Ryo-chan! I told her to bring me. I'm too old to wait!", "happy, teary"),
      pos="misaki:l,granny:l"),
    S("only one person: close-up of {RYOTA_CASUAL} standing in the doorway, cold and hurt, {APT}",
      L("ryota", "You told me to go.", "quiet, hurt")),
    S("only one person: close-up of {MISAKI_COAT} with tears running down her face, {APT}",
      L("misaki", "I had to make them believe I let you go.", "crying"),
      L("misaki", "If I had followed you out the door, they would have burned every piece of proof.", "crying, firm"),
      react="ryota:shock:r"),
    S("only one person: close-up of a phone screen in a hand, showing a dim video of a tatami room with a navy apron "
      "on a hook and a woman with light-brown hair slipping {WATCH} into its pocket, {APT}",
      L("misaki", "The camera you put in Granny's room. For her safety. It saw everything.", "steady"),
      L("ryota", "Erika...", "stunned, whisper")),
    S("only one person: close-up of {MISAKI_COAT} holding a thick folder of blank papers to her chest, {W}, {APT}",
      L("misaki", "And I work in Dad's accounts. Daigo's 'consulting fees'. Paid by the factory, every month.", "firm"),
      L("misaki", "Three million yen. While he was planning to take the land.", "angry")),
    S("only two people: {MISAKI_COAT} on the left looking up at {RYOTA_CASUAL} on the right, {APT}, {SPACE}",
      L("ryota", "Why didn't you say anything? All those dinners...", "soft"),
      L("misaki", "Every time I defended you, Mom punished you twice as hard. So I kept my mouth shut and watched.",
        "shaking"), pos="misaki:l,ryota:r"),
    S("only one person: close-up of {MISAKI_COAT} smiling through her tears, {APT}",
      L("misaki", "And I've known about Aozora since the first year. You talk in your sleep, President.", "teasing, "
        "crying"),
      L("misaki", "I never told them. I wanted them to see YOU. Not the money.", "soft"), react="ryota:cry:r"),
    S("only one person: close-up of {GRANNY} beaming between them, {APT}",
      L("granny", "I knew too. I'm old, not blind.", "proud"),
      L("ryota", "Tomorrow at three, then. Let's show them.", "offscreen, steady")),

    S("only two people: {MISAKI_COAT} and {RYOTA_CASUAL} sitting side by side on the floor of the small apartment, "
      "backs against the wall, Granny asleep under a blanket behind them, {APT}, {SPACE}",
      L("ryota", "Three years of watching me eat at the sink. Why did you stay with me?", "quiet"),
      L("misaki", "Do you remember the day we met? The rain at the bus stop?", "soft")),
    S("only one person: close-up of {MISAKI_COAT} smiling softly, a little teary, {APT}",
      L("misaki", "You gave your umbrella to an old man and walked home soaked. You didn't even know I saw.", "warm"),
      L("misaki", "That's why. Not the money. I didn't know about the money yet.", "teasing, soft"),
      react="ryota:smile:r"),

    # ---- The boardroom ----
    S("only five people: {GOZO_SUIT}, {KAZUKO}, {ERIKA} and {DAIGO} sitting stiffly on one side of a long table, "
      "{HAYASHI} standing by the window, {BOARDROOM}, {SPACE}",
      L(N, "The next day. Aozora Capital.", "neutral"),
      L("daigo", "Father, this is a waste of time. These people will eat you alive.", "smooth, nervous"),
      pos="daigo:l", bridge="the next day at three, the Aozora Capital boardroom"),
    S("only two people: {SHINOMIYA} on the right standing beside a tall black leather chair turned away at the head "
      "of the table, {GOZO_SUIT} on the left, {BOARDROOM}, {SPACE}",
      L("shinomiya", "Mr. Tachibana. Our president has read your file. He has one question.", "crisp"),
      L("gozo", "Anything! Please, President of Aozora Capital! Save my factory! I'll do anything!", "desperate"),
      pos="gozo:l,shinomiya:r"),
    S("only one person: {RYOTA_SUIT} sitting in the tall black leather chair turned around, calm, hands folded on the "
      "glossy table, {BOARDROOM}",
      L("ryota", "Anything, Father? Then let's start with the truth.", "calm"), react="gozo:shock:l"),
    S("only four people: {GOZO_SUIT}, {KAZUKO}, {ERIKA} and {DAIGO} all frozen in their chairs on the left, shocked, "
      "{BOARDROOM}, {SPACE}",
      L("erika", "Wait... THE SERVANT?!", "shrieking"),
      L("kazuko", "Ryota?! In a suit?!", "gasping"), pos="erika:l,kazuko:l"),
    S("only one person: close-up of {DAIGO_SAD} standing on the floor beside his chair, the table edge at his waist in front of him, never on top of the table, sweating and pointing angrily, {BOARDROOM}",
      L("daigo", "This is a trick! He's a thief! He stole his father-in-law's watch!", "panicking, loud"),
      react="ryota:frown:r"),
    S("only two people: {MISAKI_DRESS} on the right walking into the boardroom holding up a tablet with a plain blue "
      "screen, {ERIKA} on the left going pale, {BOARDROOM}, {SPACE}",
      L("misaki", "Then let's watch it together. Granny's room. The night before the watch 'went missing'.", "cold"),
      pos="erika:l,misaki:r"),
    S("only one person: close-up of {ERIKA} with her face drained white, hands over her mouth, {BOARDROOM}",
      L("erika", "N-no! Misaki, you were on MY side!", "panicking"),
      L("misaki", "I was never on your side. I was on my husband's.", "offscreen, cold"), react="gozo:shock:r"),
    S("only one person: close-up of {SHINOMIYA} placing three thin folders of blank paper on the table, {W}, "
      "{BOARDROOM}",
      L("shinomiya", "Three factories. Osaka, Nagoya, Kawasaki. Every investor fell through. Every piece of land went to "
        "the same developer.", "crisp"),
      L("shinomiya", "And Tachibana Seiki was number four.", "cold")),
    S("only one person: {RYOTA_SUIT} sitting in the tall black leather chair at the far head of the long glossy table, "
      "the whole length of the table stretching toward the viewer in front of him, holding a phone on speaker up in "
      "one hand, a cool calm gaze, {BOARDROOM}",
      L("ryota", "Mr. Developer. This is Aozora Capital. We're financing Tachibana Seiki as of today.", "calm"),
      L("dev", "Aozora? Then the land deal is dead. Kuroki, you told me this was a sure thing! We're done.",
        "angry, on the phone")),
    S("only one person: close-up of {DAIGO_SAD} sweating heavily, gripping his hair, {BOARDROOM}",
      L("daigo", "W-wait! I can fix this!", "desperate"), react="erika:sad:l"),
    S("only two people: {ERIKA} on the left grabbing the sleeve of {DAIGO_SAD}, who pulls his arm away coldly, "
      "{BOARDROOM}, {SPACE}",
      L("erika", "Daigo, darling... we're still getting married, right?", "pleading"),
      L("daigo", "Married? Without the land, you're useless to me.", "cold, sneering"), pos="erika:l,daigo:l"),
    S("only one person: {DAIGO_SAD} walking out of the boardroom door, two security guards in dark suits behind him, "
      "{BOARDROOM}",
      L("shinomiya", "Mr. Kuroki. Our lawyers will be in touch about the consulting fees. All three million.", "cold, "
        "offscreen"),
      L("erika", "Daigo! DAIGO!", "sobbing, offscreen")),

    S("only two people: {GOZO_SUIT} on the left turning slowly toward {ERIKA}, who is crying on the right, "
      "{BOARDROOM}, {SPACE}",
      L("gozo", "Erika. You put my father's watch in his apron. You let me call him a thief.", "low, shaking"),
      L("erika", "Daddy, I just... Daigo said...", "sobbing"), pos="gozo:l,erika:r"),
    S("only one person: close-up of {GOZO_SUIT} with tears of anger in his eyes, {BOARDROOM}",
      L("gozo", "And I believed you. Because he had no money, I believed he had no honor.", "breaking"),
      react="erika:cry:l"),
    S("only one person: close-up of {KAZUKO} standing alone with her hands clasped at her chest, her face pale and shaken, in an open corner of a modern office floor high above the city, standing on the bare floor in front of floor-to-ceiling windows over the city in the afternoon, no table and no furniture anywhere near her, a plain gray carpet, her whole body from head to knees visible",
      L("kazuko", "He made six lunches every morning. He drove Mother to the hospital. He fixed the factory heater.",
        "slowly realizing"),
      L("kazuko", "And I made him eat standing up.", "ashamed, whisper"), react="ryota:sad:r"),
    S("only one person: close-up of {HAYASHI} by the window, arms folded, a satisfied grin, {BOARDROOM}",
      L("hayashi", "I said it at the anniversary, boss. I know a real man when I see one.", "gruff, proud"),
      react="gozo:sad:l"),

    # ---- The terms ----
    S("only two people: {GOZO_SUIT} on the left standing up slowly and facing {RYOTA_SUIT} on the right, {BOARDROOM}, "
      "{SPACE}",
      L("gozo", "Ryota... Why? Why did you hide this for three years?", "shaken"),
      L("ryota", "When I asked for Misaki's hand, you said a man is worth his wallet.", "quiet"),
      L("ryota", "I wanted to know if I was worth anything without it.", "quiet, steady"), pos="gozo:l,ryota:r"),
    S("only one person: close-up of {RYOTA_SUIT} sliding {CONTRACT} across the table, {BOARDROOM}",
      L("ryota", "Aozora Capital will invest. On three conditions.", "firm"),
      L("ryota", "One. All sixty workers stay. Two. Mr. Hayashi trains the next generation.", "firm"),
      react="hayashi:smile:l"),
    S("only one person: close-up of {RYOTA_SUIT} with a small smile, {BOARDROOM}",
      L("ryota", "Three. Every Sunday, Father, you cook dinner for your family. Yourself.", "warm"),
      react="gozo:shock:l"),
    S("only one person: close-up of {GOZO_SUIT} standing on the floor beside the table, bowing deeply from the waist, his eyes shut and tears on his cheeks, humbled, {BOARDROOM}",
      L("gozo", "I treated you like a servant for three years. And you saved my father's factory.", "breaking"),
      L("gozo", "...Thank you. Son.", "crying")),
    S("only one person: close-up of {KAZUKO} standing alone, bowing from the waist with her hands folded in front of her, her face red with shame, in an open corner of a modern office floor high above the city, standing on the bare floor in front of floor-to-ceiling windows over the city in the afternoon, no table and no furniture anywhere near her, a plain gray carpet, her whole body from head to knees visible",
      L("kazuko", "Ryota-san. I... I was wrong. About everything.", "stiff, ashamed"),
      react="ryota:smile:r"),
    S("only two people: {MISAKI_DRESS} on the right slipping her hand into the hand of {RYOTA_SUIT} beside her, "
      "{BOARDROOM}, {SPACE}",
      L("misaki", "Welcome back, President.", "teasing, soft"),
      L("ryota", "I'm not the president at home. I'm the one who makes the soup.", "warm"), pos="misaki:r,ryota:r"),

    # ---- What happened next ----
    S("only one person: {GOZO} alone at his desk in the factory office at dusk, staring at {PLANE} with a small folded "
      "note beside it, {WORKSHOP}",
      L(N, "What happened next.", "neutral"),
      L("gozo", "My father's plane... Who...?", "stunned"), bridge="that evening, Gozo's factory office"),
    S("only one person: extreme close-up of a small folded note in a woman's neat hand beside {PLANE}, {W}, {WORKSHOP}",
      L("misaki", "Dad. Ryota restored this for your birthday. One month of evenings. I took it out of the trash.",
        "soft, reading")),
    S("only one person: close-up of {GOZO} holding {PLANE} against his chest, crying openly, {WORKSHOP}",
      L("gozo", "Father... I threw away your plane. And the man who brought it back to life.", "sobbing"),
      L("gozo", "A man is worth his wallet... What a fool I was.", "sobbing, quiet")),
    S("only one person: {GOZO_HOME} in the family kitchen in a frilly apron, holding a pot of burnt curry, smoke "
      "rising, {KITCHEN}",
      L(N, "The first Sunday.", "neutral"),
      L("gozo", "Curry! It's... a little black. It's flavor!", "proud, nervous"),
      bridge="the first Sunday, the family kitchen"),
    S("only three people at the dining table laughing, plates of very dark curry in front of them: {GRANNY} sitting on "
      "the left, {RYOTA_CASUAL} sitting in the middle, and {MISAKI_HOME} sitting alone on the right, exactly one "
      "young woman in the picture, {DINING}, {SPACE}",
      L("granny", "It's terrible! I love it!", "laughing"),
      L("ryota", "Seconds, please, Father.", "smiling"), pos="granny:l,ryota:r", bridge="the dining room"),
    S("only one person: {ERIKA_APRON} washing a mountain of dishes in a factory canteen, {FACTORY}",
      L(N, "Erika works in the factory canteen now. Mr. Hayashi is her boss.", "neutral"),
      L("hayashi", "Faster, princess! Sixty lunches don't wash themselves!", "gruff, offscreen"),
      bridge="the factory canteen"),
    S("only two people: {ERIKA_APRON} on the left bowing low with her gloves still on, {RYOTA_CASUAL} on the right "
      "holding a tray, {FACTORY}, {SPACE}",
      L("erika", "Ryota-san... I'm sorry. For the watch. For 'houseboy'. For all of it.", "small, ashamed"),
      L("ryota", "Then make the miso soup tomorrow. Low salt for Mr. Hayashi.", "gentle"), pos="erika:l,ryota:r"),
    S("only one person: close-up of {DAIGO_SAD} sitting alone on a bench in a gray office hallway, holding a thick "
      "folder of blank papers, {W}, {OFFICE}",
      L(N, "Daigo's firm closed. The three factories took him to court.", "neutral"),
      L("daigo", "All I wanted was the land...", "muttering"), bridge="meanwhile, a gray hallway outside a law office"),

    S("only two people: {GOZO} on the left and {RYOTA_CASUAL} on the right standing side by side at a wooden "
      "workbench on the factory floor, Gozo planing a board with {PLANE}, curls of wood flying, {FACTORY}, {SPACE}",
      L(N, "One month later.", "neutral"),
      L("gozo", "Like this. Long and slow. My father said the wood tells you when you're rushing.", "gruff, warm"),
      L("ryota", "Like soup.", "smiling"), pos="gozo:l,ryota:r", bridge="one month later, the factory floor"),
    S("only one person: close-up of {GOZO} with a small proud smile, wood curls in his hands, {FACTORY}",
      L("gozo", "Ryota. I said a man is worth his wallet.", "quiet"),
      L("gozo", "You were worth more than this whole factory. I just couldn't see it.", "gruff, emotional"),
      react="ryota:smile:r"),
    S("only two people: {HAYASHI} on the left showing two young apprentices in blue jumpsuits how to measure a metal "
      "part at a lathe, {FACTORY}, {SPACE}",
      L("hayashi", "Measure twice, cut once! And the heater works, so no excuses!", "barking, happy"),
      L(N, "All sixty workers stayed. The orders came back.", "neutral"), pos="hayashi:l"),

    # ---- The new house ----
    S("only two people: {RYOTA_CASUAL} and {MISAKI_HOME} standing hand in hand in front of a small new house with a "
      "young tree, {NEWHOUSE}, {SPACE}",
      L(N, "Spring.", "neutral"),
      L("misaki", "It's small.", "smiling"),
      L("ryota", "Two people, one kitchen. Big enough.", "warm"), bridge="spring, in front of a small new house"),
    S("only three people: {GRANNY} on the left sitting on a small garden bench with tea, {RYOTA_CASUAL} and "
      "{MISAKI_HOME} on the right, {NEWHOUSE}, {SPACE}",
      L("granny", "And a room for me, I hope. That house is full of terrible cooks now.", "teasing"),
      L("misaki", "Granny! Dad's curry is getting better!", "laughing"),
      L("granny", "It's getting browner.", "deadpan"), pos="granny:l,misaki:r"),
    S("only one person: close-up of {MISAKI_HOME} alone, looking up toward someone off-frame, blushing and smiling, {NEWHOUSE}",
      L("misaki", "Then let me cook the first dinner. You've cooked for my family for three years.", "shy"),
      L("misaki", "Welcome home, Ryota.", "soft, happy"), react="ryota:smile:r"),
    S("only one person: close-up of {RYOTA_CASUAL} smiling, a little teary, cherry blossoms in the air, {NEWHOUSE}",
      L("ryota", "I'm home.", "soft"),
      L("ryota", "Show them who you are, not what you have. Granny was right.", "thinking, warm")),

    # ---- Episode 2 door ----
    S("only one person: {SHINOMIYA} standing in the bright office holding a thin folder, pale, {OFFICE}",
      L(N, "That night.", "neutral"),
      L("shinomiya", "Boss. I traced the developer behind Daigo. The one who bought all that land.", "tense"),
      bridge="that night, the Aozora Capital office"),
    S("only one person: close-up of {RYOTA_SUIT} on a phone at a dark window, his face going still, {OFFICE}",
      L("shinomiya", "It's Kirigaya Holdings. Your father's company.", "on the phone, quiet"),
      L("ryota", "...Father.", "cold, quiet")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "THE SERVANT is the PRESIDENT! And Misaki was on his side the whole time! I'm crying!", "excited, teary"),
      L("host", "And Gozo's black curry... Granny is the real queen!", "laughing"), pos="host:br", place="HOST",
      bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "Ryota's own father?! Comment MUKO for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "ryota": f"Ryota ({RYOTA_FACE}, wearing a plain white shirt)",
    "misaki": f"Misaki ({MISAKI_FACE}, wearing a cream blouse)",
    "erika": f"Erika ({ERIKA_FACE}, wearing a red off-shoulder dress)",
    "daigo": f"Daigo ({DAIGO_FACE}, wearing a light gray suit)",
    "gozo": f"Gozo ({GOZO_FACE}, wearing a dark gray suit)",
    "kazuko": f"Kazuko ({KAZUKO_FACE}, wearing a burgundy cardigan)",
    "hayashi": ("Hayashi (a wiry 60-year-old Japanese craftsman with short white hair and a white towel tied around his "
                "forehead)"),
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Wife's Family Treated Me Like Their Servant for 3 Years! But When Their Factory Was Sinking…"
              "[RomCom Manga Dub]"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "ryota", "misaki", "gozo", "kazuko", "erika", "daigo", "granny", "shinomiya",
                             "hayashi", "dev", "guest", "staff"]},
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
