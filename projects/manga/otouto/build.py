"""Builds script.json for OTOUTO ("little brother"), a ~17-minute "manga dub" family betrayal rom-com (16:9), ep. 1.

Run: python3 projects/manga/otouto/build.py
Original story and characters (trend, December 2026: "my brother steals everything I own, so he called to brag he
got my fiancee pregnant"). Shin Mizuhara (30), a carpenter who runs his late grandfather's workshop on an old Tokyo
shopping street, has let his little brother Ryo (26) take everything since they were boys, because "you're the big
one". Ryo calls to brag that Shin's ex-fiancee Kanade is carrying his baby. At the family dinner Kanade shows the
"first ultrasound": the waving baby that has hung for six years in the maternity ward where Shin repairs toys for
free every first Monday, in a frame he made himself. Shin doesn't accuse; he makes sure. Kanade and her "cousin"
Tsuji, a land broker buying up the whole street for a tower, need Ryo to inherit the workshop corner at the wedding.
Shin restores Grandpa's cradle for the baby anyway. The truth comes out at the wedding, from the frame, the head
nurse who remembers, his apprentice Sae who has watched Tsuji buy every shop but her father's, and Grandma Kiyo's
blank paper.
Theme: what you take against what you make ("what you make with your hands, people can only borrow").
Adult cast (26-82; the boys at 10 and 6 appear only in a sepia memory). No kisses; Shin stays loyal.
Fixed sides: Sae always on the left of the frame, Kanade always on the right. Every change of place is bridged
(tools/transitions.py); papers, pictures and signs never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

SHIN_FACE = ("a 30-year-old Japanese man with short slightly messy black hair, warm tired dark eyes, a gentle face "
             "and light stubble")
RYO_FACE = ("a 26-year-old Japanese man with styled bleached light-brown hair, a silver stud earring, narrow eyes "
            "and a smug grin")
KANADE_FACE = ("a glamorous 28-year-old Japanese woman with long wavy chestnut hair, red lipstick, long lashes and a "
               "small beauty mark under her left eye")
SAE_FACE = "a 27-year-old Japanese woman with a short black bob, sharp dark eyes and a small stubborn frown"
ODA_FACE = "a sturdy 55-year-old Japanese woman with short gray hair and kind crinkled eyes"
C = {
    "SHIN": (f"Shin ({SHIN_FACE}, wearing a navy canvas work apron over a white henley shirt with rolled-up sleeves, "
             "nothing behind his ears)"),
    "SHIN_SUIT": f"Shin ({SHIN_FACE}, wearing a charcoal gray suit, a white shirt and a dark navy tie)",
    "RYO": f"Ryo ({RYO_FACE}, wearing a white designer jacket over a black shirt and a gold wristwatch)",
    "RYO_TUX": f"Ryo ({RYO_FACE}, wearing a white tuxedo with a white bow tie)",
    "RYO_WORK": f"Ryo ({RYO_FACE}, wearing a navy canvas work apron over a plain black t-shirt, no jacket)",
    "KANADE": f"Kanade ({KANADE_FACE}, wearing a beige trench coat over a fitted black knee-length dress)",
    "KANADE_BRIDE": (f"Kanade ({KANADE_FACE}, wearing a modest white wedding dress with long lace sleeves and a high "
                     "lace neckline, a short veil)"),
    "SAE": f"Sae ({SAE_FACE}, wearing denim overalls over a mustard yellow t-shirt, a white towel around her neck)",
    "SAE_DRESS": (f"Sae ({SAE_FACE}, wearing a simple dark green "
                  "knee-length dress with long sleeves)"),
    "MICHIKO": ("Michiko (a sharp-faced 56-year-old Japanese woman with short permed dark hair, wearing a purple "
                "cardigan and a pearl necklace)"),
    "KIYO": ("Grandma Kiyo (a tiny 82-year-old Japanese woman with white hair in a neat bun, round glasses on a thin "
             "chain and a sly little smile, wearing a dark indigo haori jacket over a gray kimono)"),
    "TSUJI": ("Tsuji (a 40-year-old Japanese man with slicked-back black hair, thin silver glasses and a fixed polite "
              "smile, wearing a gray three-piece suit)"),
    "ODA": f"Head Nurse Oda ({ODA_FACE}, wearing a pale pink nurse uniform)",
    "ODA_GUEST": f"Head Nurse Oda ({ODA_FACE}, wearing a navy blue dress and a beige cardigan)",
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "WORKSHOP_NIGHT": ("in an old wooden carpentry workshop at night, workbenches, hand planes and chisels hanging on "
                       "the wall, curls of wood shavings on the floor, one warm hanging lamp"),
    "WORKSHOP": ("in an old wooden carpentry workshop on a sunny morning, workbenches, hand planes and chisels "
                 "hanging on the wall, curls of wood shavings, big sliding doors open onto an old shopping street"),
    "WORKSHOP_OUT": ("outside an old wooden carpentry workshop at night in the rain, warm light from its window, a "
                     "dark narrow shopping street"),
    "MEMORY": ("in warm sepia flashback light, in front of an old wooden carpentry workshop on a summer day twenty "
               "years ago"),
    "WARD": ("in a bright hospital maternity ward corridor, pale pink walls, a row of small framed pictures, a window "
             "with morning light"),
    "WARD_NIGHT": ("in a quiet hospital maternity ward corridor at night, pale pink walls in dim light, a row of small "
                   "framed pictures"),
    "DINING": ("in a traditional Japanese family dining room in the evening, a long low wooden table with dishes, "
               "sliding paper doors, warm light"),
    "MOTHER_NIGHT": "in a dim traditional family dining room at night, one lamp on, sliding paper doors, the table empty",
    "RYO_APT": ("in a flashy modern apartment at night, a black leather sofa, a huge dark TV, city lights through a "
                "glass wall"),
    "LOUNGE": ("in a dim luxury hotel lounge at night, velvet armchairs, a low marble table with wine glasses, a "
               "grand piano in the background"),
    "SOBA": ("in a tiny old soba noodle shop, a wooden counter, steam from the kitchen, a plain dark blue cloth "
             "curtain at the door with no writing, a window onto an old shopping street"),
    "CHAPEL": ("in a bright elegant wedding hall, white roses everywhere, rows of white chairs with guests, a white "
               "aisle, tall windows"),
    "HALL_EMPTY": ("in the same elegant wedding hall, now empty, scattered white chairs, fallen rose petals, late "
                   "afternoon light through tall windows"),
    "SHOWROOM": "in a bright modern furniture showroom, pale wood floor, elegant chairs on low white platforms",
    "VERANDA": "on the wooden veranda of an old Japanese house at night, a small dark garden with a stone lantern",
    "STREET_NIGHT": ("on an old narrow shopping street at night, paper lanterns glowing, shop shutters down, nobody "
                     "else around"),
    "STREET": ("on an old narrow shopping street in Tokyo on a sunny day, small wooden shops with plain cloth "
               "curtains with no writing, bicycles, potted plants"),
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
# The waving baby: the same picture on the ward wall, in Kanade's hand and on the wedding easel (the payoff).
US = ("a small black-and-white ultrasound picture of a tiny baby raising one little hand as if waving, a soft "
      "heart-shaped shadow beside it, no text, no numbers")

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Shin telling the story
    "shin": "cjVigY5qzO86Huf0OWal",       # Eric: calm, gentle, steady
    "ryo": "N2lVS1w4EtoT3dr4eOWO",        # Callum: smug little brother, breaks at the end
    "kanade": "pFZP5JQG7iQjIQuC4Bku",     # Lily: sweet, cool, cruel underneath
    "sae": "FGY2WhTYpPnrIDTdsKH5",        # Laura: blunt, sassy, soft inside
    "michiko": "XrExE9yKIg1WjnnlVkGX",    # Matilda: the mother
    "kiyo": "vFLqXa8bgbofGarf6fZh",       # Grandma (voice library): Grandma Kiyo
    "tsuji": "CwhRBWXzGAHq8TQ4Fs17",      # Roger: smooth broker
    "oda": "Xb7hH8MSUJpSbSDYk0k2",        # Alice: the head nurse
    "grandpa": "pqHfZKP75CvOlQylNhV4",    # Bill: Grandpa in the memory
    "soba": "JBFqnCBsd6RMkjVDRZzb",       # George: Sae's father, the soba chef
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: a wedding guest
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["shin", "ryo", "tsuji", "grandpa", "soba", "guest"]
FEMALE = ["kanade", "sae", "michiko", "kiyo", "oda", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "shin": "am_michael", "ryo": "am_puck", "kanade": "bf_emma", "sae": "af_sky",
          "michiko": "af_nicole", "kiyo": "af_nicole", "tsuji": "am_eric", "oda": "bf_isabella", "grandpa": "bm_george",
          "soba": "bm_lewis", "guest": "am_adam", "host": "af_sky"}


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
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, US=US) + room + ", " + STYLE,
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
    # ---- Cold open: the call ----
    S("only two people: {SAE} on the left sweeping wood shavings and looking up, {SHIN} on the right at a workbench "
      "holding a phone to his ear, a wooden hand plane frozen in his other hand, {WORKSHOP_NIGHT}, {SPACE}",
      L("ryo", "Big bro! Guess what? Kanade's pregnant. Three months.", "on the phone, gleeful"),
      L("ryo", "And it's mine. Funny, right? Three months ago she was still wearing your ring.", "on the phone, smug"),
      pos="sae:l"),
    S("only one person: close-up of {SHIN} with the phone at his ear, eyes lowered, the hand plane still in his hand, "
      "{WORKSHOP_NIGHT}",
      L(N, "My little brother has taken everything I ever owned.", "quiet"),
      L(N, "My bike. My college fund. My first chair design. And now, my fiancée.", "flat")),
    S("only one person: close-up of {RYO} lounging on a black leather sofa, laughing into his phone, {RYO_APT}",
      L("ryo", "Mom's thrilled! First grandchild! She's picking baby names with me right now.", "laughing"),
      bridge="on the other end of the line, Ryo's apartment"),
    S("only one person: close-up of {SHIN} closing his eyes and taking a slow breath, the phone at his ear, "
      "{WORKSHOP_NIGHT}",
      L("shin", "...Congratulations, Ryo. Tell Kanade to eat properly. She always skips breakfast.", "calm, quiet"),
      L(N, "And every time, I let him. Because I'm the big brother.", "quiet"),
      bridge="back in the workshop"),
    S("only two people: {SAE} on the left throwing her towel down on the workbench, {SHIN} on the right putting the "
      "phone away, {WORKSHOP_NIGHT}, {SPACE}",
      L("sae", "That's IT? He steals your fiancée and you give him nutrition tips?!", "furious"),
      L("shin", "The baby didn't do anything wrong, Sae.", "gentle"), pos="sae:l"),
    S("only one person: close-up of {SAE} with her lips pressed tight, angry, her eyes a little wet, nothing in her mouth, both hands down at her sides, {WORKSHOP_NIGHT}",
      L("sae", "...You're an idiot. A big, stupid, kind idiot.", "muttering"),
      L(N, "Sae Kurokawa. My apprentice for five years. She measures everything twice. Including people.", "warm")),

    # ---- Twenty years earlier ----
    S("a 10-year-old Japanese boy with messy black hair holding a shiny red bicycle, a crying 6-year-old boy with "
      "light brown hair grabbing the handlebar, a sharp-faced young mother in a purple cardigan pointing at the older "
      "boy, {MEMORY}, {SPACE}",
      L("michiko", "Shin! Give the bike to your brother. You're the big one.", "sharp"),
      L(N, "It started with a red bicycle. I'd saved two years of New Year money for it.", "soft"),
      bridge="memory: twenty years earlier"),
    S("a 10-year-old Japanese boy with messy black hair sitting alone on a wooden workshop step crying, an old "
      "carpenter with a white headband and a short gray beard kneeling and handing him a small wooden spinning top, "
      "{MEMORY}, {SPACE}",
      L("grandpa", "Shin. What you buy, people can take. What you make with your hands, they can only borrow.",
        "gruff, warm"),
      L("grandpa", "Sooner or later, it comes home.", "warm")),
    S("an 18-year-old Japanese boy with messy black hair standing frozen in a doorway holding an empty envelope, {W}, "
      "a 14-year-old boy with light brown hair in the background holding a new game console, {MEMORY}, {SPACE}",
      L(N, "At eighteen, my college fund. Ryo needed it more, Mother said. For a business.", "flat"),
      L(N, "The business lasted three months. I went to work in Grandpa's shop instead.", "flat")),
    S("only one person: close-up of {RYO} in a bright furniture showroom proudly presenting an elegant curved wooden "
      "chair to an unseen audience, {SHOWROOM}",
      L(N, "At twenty-eight, my first chair design. Ryo showed it to his company as his own.", "dry"),
      L("ryo", "I call it the Mizuhara Curve. Took me months!", "proud, fake modest"),
      bridge="memory: two years ago, Ryo's furniture company showroom"),
    S("close-up of a small worn wooden spinning top, a classic Japanese koma toy shaped like a wide flat round disc with a short pointed stem on top, standing on an old workbench among wood shavings, warm lamp "
      "light, no people, {WORKSHOP_NIGHT}",
      L(N, "Grandpa died four years ago. He left me his workshop, his tools, and that one saying.", "warm"),
      L(N, "The land under the workshop still belongs to his wife. Grandma Kiyo.", "neutral"),
      bridge="back to today, the top on the workbench"),
    S("only two people: {SAE} on the left planing a long board and frowning at it, {SHIN} on the right holding out a "
      "mug of black coffee to her, {WORKSHOP}, {SPACE}",
      L(N, "Mornings in the workshop were always the same. Sae arrived first. She'd never admit it.", "warm"),
      L("sae", "You're late. The cedar's been waiting. And so has my coffee.", "grumpy"),
      L("shin", "Black. No sugar. Like your personality.", "deadpan"), pos="sae:l",
      bridge="the next morning, the workshop doors open to the street"),
    S("only one person: close-up of {SAE} sipping the coffee, trying not to smile, {WORKSHOP}",
      L("sae", "...It's fine. Don't get a big head.", "grudging"),
      L(N, "Five years, and she'd never once said thank you. She'd also never once been late.", "warm")),

    # ---- First Monday: the ward ----
    S("wide shot of {SHIN} walking down the corridor carrying a wooden toolbox and a paper bag of old wooden toys, "
      "{WARD}, {SPACE}",
      L(N, "It was the first Monday of the month. Grandpa's rule: fix the toys at the maternity ward. For free.",
        "warm"),
      bridge="later that morning, the maternity ward of the neighborhood hospital"),
    S("only two people: {ODA} on the left handing a broken wooden baby rattle to {SHIN}, both smiling, {WARD}, {SPACE}",
      L("oda", "Mizuhara-kun! The rattle you made in spring already lost a bead. Babies are monsters.", "cheerful"),
      L("shin", "Strong grip. That's a good sign.", "smiling"), pos="oda:l"),
    S("close-up of a small wooden picture frame hanging on a pale pink wall, a tiny crane carved into its corner, "
      "holding {US}, no people, {WARD}",
      L("oda", "And our waving baby still looks lovely in your frame. Mei-chan. She's six now, you know.", "fond"),
      L(N, "I made that frame six years ago. I carved a small crane in the corner. Grandpa's mark.", "soft")),
    S("only one person: close-up of {ODA} chatting with a hand on her cheek, {WARD}",
      L("oda", "Your fiancée loved it too, last spring. She took a photo of it on her phone. Said it was so cute.",
        "chatty"),
      L("oda", "...Oh. I heard. I'm sorry. Ex-fiancée.", "awkward"), react="shin:sweat:r"),
    S("only one person: close-up of {SHIN} with a sad small smile, turning the rattle in his hands, {WARD}",
      L("shin", "It's fine. She always liked cute things.", "soft")),

    # ---- The family dinner ----
    S("only three people: {RYO} and {KANADE} sitting side by side at a low dining table, {MICHIKO} beaming and "
      "filling Kanade's bowl, {DINING}, {SPACE}",
      L(N, "That Saturday, Mother called a family dinner. I was invited. I should have known why.", "dry"),
      L("michiko", "Eat, Kanade, eat! You're eating for two now!", "doting"),
      bridge="that Saturday evening, dinner at Mother's house"),
    S("only two people: {RYO} on the left with his arm around {KANADE} on the right, her hand on her stomach, both "
      "looking up toward the door, {DINING}, {SPACE}",
      L("ryo", "Look who came! Big bro! No hard feelings, right? You always said share with your brother.", "smug"),
      L("kanade", "Hello, Shin. You look... tired.", "sweet, cool"), pos="ryo:l"),
    S("only one person: close-up of a single man standing alone, {SHIN} at the sliding door holding a small wrapped gift box, nobody else in the picture, {DINING}",
      L("shin", "I brought a gift. A wooden rattle. For the baby.", "calm"), react="ryo:smirk:l"),
    S("only one person: close-up of {KANADE} holding up {US} between red-nailed fingers with a proud smile, {DINING}",
      L("kanade", "Want to see? Our first picture. Look, it's waving!", "proud, sweet")),
    S("extreme close-up of {US} held between two fingers with red nail polish, warm dinner light, no faces, {DINING}",
      L(N, "A tiny baby. Raising one little hand. Like it was waving.", "slow"),
      L(N, "I had seen that exact hand before. Every first Monday for six years.", "cold, quiet")),
    S("only one person: close-up of {SHIN} staring, eyes wide, a drop of sweat on his temple, {DINING}",
      L("shin", "...It's a beautiful picture.", "careful"), react="kanade:smirk:r"),
    S("only two people: {MICHIKO} on the left sliding a document and a pen across the table toward {KIYO}, {W}, "
      "{DINING}, {SPACE}",
      L("michiko", "Mother, Ryo is starting a family. The workshop corner should be his. Shin can rent somewhere.",
        "firm"),
      L("kiyo", "Hmm? My ears, dear. Say that slower.", "innocent"), pos="michiko:l"),
    S("only one person: close-up of {KIYO} sipping tea with a sly little smile, {DINING}",
      L("kiyo", "Fine, fine. I'll sign it at the wedding. As my gift to the baby.", "sly"), react="michiko:smile:l"),
    S("only one person: head-and-shoulders close-up of a single woman alone, {MICHIKO} turning her head coldly to the side, her face filling the frame, nobody else in the picture, {DINING}",
      L("michiko", "And Shin, clear out the workshop by the wedding. And don't come. It would upset Kanade.", "cold"),
      L(N, "Not invited to my own brother's wedding. On my own grandfather's land.", "dry")),
    S("only one person: close-up of {RYO} raising a glass of beer with a mocking grin, nobody else in the picture, {DINING}",
      L("ryo", "Don't look like that, bro. You'll find another girl. Maybe one who likes sawdust.", "mocking"),
      react="shin:frown:r"),
    S("only two people: {KIYO} on the left sitting on a wooden veranda at night, {SHIN} on the right sitting beside "
      "her, {VERANDA}, {SPACE}",
      L("kiyo", "Your brother talks a lot. Your mother listens to all of it. You talk too little.", "dry"),
      L("shin", "Somebody in this family has to.", "tired smile"), pos="kiyo:l",
      bridge="after dinner, the veranda of Mother's house"),
    S("only one person: close-up of {KIYO} looking at the dark garden, {VERANDA}",
      L("kiyo", "Your grandfather's cradle is in the back of the shed. Under a cloth. Thirty years.", "soft"),
      L("kiyo", "I've been waiting to see who would think of it.", "meaningful")),

    # ---- The cradle ----
    S("only two people: {SAE} on the left staring in disbelief, {SHIN} on the right pulling a dusty cloth off an old "
      "wooden baby cradle, {WORKSHOP_NIGHT}, {SPACE}",
      L("sae", "You're restoring THAT? For HER baby?", "disbelieving"),
      L("shin", "Grandpa made this cradle. Ryo and I both slept in it. The baby should have it.", "quiet"),
      pos="sae:l", bridge="the next night, back at the workshop"),
    S("only one person: close-up of {SAE} with her arms crossed and cheeks puffed, {WORKSHOP_NIGHT}",
      L("sae", "And if there is no baby?", "sharp")),
    S("only one person: close-up of {SHIN} sanding the curved rail of the old cradle, calm, {WORKSHOP_NIGHT}",
      L("shin", "Then I'm the jealous ex who called his brother's child a lie. At the family table.", "steady"),
      L("shin", "I have to be sure first, Sae. Measure twice.", "small smile")),
    S("only one person: close-up of {SAE} blushing and looking away, {WORKSHOP_NIGHT}",
      L("sae", "...Don't use my line on me. And... do you still love her?", "flustered")),
    S("only two people: {SAE} on the left glancing at {SHIN} on the right, who looks at her gently over the cradle, "
      "{WORKSHOP_NIGHT}, {SPACE}",
      L("shin", "I loved the person I thought she was. That person never existed.", "honest"),
      L("sae", "Good. I mean... good for the cradle. Fewer distractions.", "tsundere"), pos="sae:l"),

    # ---- Kanade at the workshop ----
    S("only one person: {KANADE} standing alone in the open doorway of the workshop at night, rain falling behind "
      "her, {WORKSHOP_NIGHT}, {SPACE}",
      L(N, "Three nights later, she came to the workshop. Alone.", "tense"),
      bridge="three nights later, the workshop doors"),
    S("only two people: {SHIN} on the left at the workbench, {KANADE} on the right running a finger along an old wooden baby cradle with curved wooden rockers, {WORKSHOP_NIGHT}, {SPACE}",
      L("kanade", "You're making a cradle. For me. You always made things for me.", "soft, sweet"),
      L("shin", "For the baby. What do you want, Kanade?", "flat"), pos="kanade:r"),
    S("only one person: close-up of {KANADE} leaning forward with half-closed eyes and a sultry smile, "
      "{WORKSHOP_NIGHT}",
      L("kanade", "Ryo's a child. He can't even boil an egg.", "whisper, sultry"),
      L("kanade", "Maybe the baby's yours, Shin. We could start over.", "whisper, sultry")),
    S("only one person: close-up of {SHIN} stepping back with one hand raised, firm, {WORKSHOP_NIGHT}",
      L("shin", "You're my brother's fiancée. Go home, Kanade.", "firm")),
    S("only one person: close-up of {KANADE} glancing coolly around the workshop walls, calculating, {WORKSHOP_NIGHT}",
      L("kanade", "Fine. But tell me one thing. This corner lot... what's it worth, these days?", "light, too casual"),
      L(N, "Not 'how are you.' Not 'I'm sorry.' What's the land worth.", "cold")),
    S("only one person: {SAE} standing outside in the rain holding two paper cups of takeout coffee, staring at the "
      "glowing window in shock, {WORKSHOP_OUT}, {SPACE}",
      L(N, "I didn't see Sae at the window. With two coffees. One of them was for me.", "quiet"),
      bridge="outside, in the rain, at the workshop window"),

    # ---- Meanwhile: the hotel lounge ----
    S("only two people: {KANADE} on the right leaning on the shoulder of {TSUJI} in velvet armchairs, wine glasses "
      "on the table, {LOUNGE}, {SPACE}",
      L(N, "Meanwhile, at a hotel lounge across town.", "neutral"),
      L("tsuji", "Well? Did the carpenter bite?", "smooth"), pos="tsuji:l",
      bridge="meanwhile, a hotel lounge across town"),
    S("only two people: {TSUJI} on the left smiling and swirling wine, {KANADE} on the right checking her nails, "
      "{LOUNGE}, {SPACE}",
      L("kanade", "No. He's boring. Ryo's easier. He inherits the corner at the wedding and sells it to you the next "
                  "day.", "bored"),
      L("tsuji", "Two hundred million for him. The tower people pay us four times that.", "smiling"), pos="tsuji:l"),
    S("only one person: close-up of {TSUJI} raising a wine glass with a polite smile, {LOUNGE}",
      L("tsuji", "Every shop on that street is ours. Except a stubborn soba shop and the Mizuhara corner.", "pleased")),
    S("only one person: close-up of {KANADE} with a cold little smile, {LOUNGE}",
      L("kanade", "And after the sale? The baby's a false alarm. So sad. A quick divorce, and I keep half.", "cold"),
      L("tsuji", "You're terrifying, cousin.", "amused"),
      L("kanade", "Don't call me that when we're alone.", "smirking")),
    S("only two people: {RYO} on the left signing a document at a glass table, {KANADE} on the right leaning over his "
      "shoulder holding a pen, {W}, {RYO_APT}, {SPACE}",
      L("kanade", "Just a little promise to my cousin, darling. So he can buy the lot the day after the wedding.",
        "sweet"),
      L("ryo", "Two hundred million... Mom's going to cry. Big bro's going to cry harder.", "gleeful"), pos="ryo:l",
      bridge="the same night, Ryo's apartment"),
    S("only one person: close-up of {KANADE} smiling over Ryo's head with cold eyes, {RYO_APT}",
      L("kanade", "You're so smart, Ryo. Nobody can take anything from you.", "sweet, cold"),
      react="ryo:smirk:l"),

    # ---- The soba shop ----
    S("only one person: {SAE} sitting alone at the wooden counter in front of a bowl of noodles, chin on her hand, "
      "{SOBA}, {SPACE}",
      L(N, "Sae didn't come to work the next day. Or the day after.", "quiet"),
      L("soba", "Sulking in my shop again? Your noodles are getting soggy.", "gruff, offscreen"),
      bridge="two days later, Sae's father's soba shop"),
    S("only one person: {TSUJI} walking past outside the shop window holding a gift box, smiling politely, {SOBA}",
      L("soba", "That man in the gray suit. Third time this month. He's bought every shop on this street.",
        "grumbling"),
      L("soba", "Except mine. And the Mizuhara corner.", "grumbling")),
    S("only one person: close-up of {SAE} narrowing her eyes at the window, {SOBA}",
      L("sae", "...Measure twice.", "narrow-eyed")),
    S("only two people: {SAE} on the left at the counter, {SHIN} on the right in the doorway holding a repaired "
      "wooden curtain pole, {SOBA}, {SPACE}",
      L("shin", "Your dad's curtain pole was cracked. And... I'm sorry about the other night.", "awkward"),
      L("sae", "Why are YOU sorry? You can hug your ex if you want. It's a free country.", "sharp, hurt"),
      pos="sae:l"),
    S("only one person: close-up of {SHIN} shaking his head calmly, {SOBA}",
      L("shin", "I didn't hug her. I told her to go home. Then she asked me what the land was worth.", "calm")),
    S("only one person: close-up of {SAE} with her eyes going wide as she realizes, {SOBA}",
      L("sae", "What the land is worth... Shin. The gray suit. He's buying up our whole street.", "realizing"),
      react="shin:shock:r"),
    S("only two people: {SAE} on the left leaning toward {SHIN} on the right at the counter, both looking at each "
      "other, {SOBA}, {SPACE}",
      L("sae", "And for the record, I wasn't jealous. I just measured the gap between you two. Twice.", "flustered"),
      L("shin", "And?", "small smile"),
      L("sae", "Too small. Way too small.", "pouting"), pos="sae:l"),
    S("only two people: {SAE} on the left and {SHIN} on the right walking side by side down the old shopping street at "
      "night, {STREET_NIGHT}, {SPACE}",
      L("sae", "Five years I've been in that workshop. Do you know why I stayed?", "quiet"),
      L("shin", "Because I pay on time?", "innocent"), pos="sae:l",
      bridge="that night, walking home down the shopping street"),
    S("only one person: close-up of {SAE} stopping under a paper lantern, blushing and furious, {STREET_NIGHT}",
      L("sae", "You pay LATE. Every single month. Idiot.", "flustered"),
      L("sae", "...Forget it. Go warn your stupid brother. You're going to anyway.", "soft")),

    # ---- The warning ----
    S("only two people: {SHIN} on the left standing just inside the door, {RYO} on the right sprawled on the black "
      "sofa with a glass of wine, {RYO_APT}, {SPACE}",
      L(N, "I'm the big brother. So I went to warn him.", "quiet"),
      L("ryo", "The loser came to visit! Here to take something back? Oh wait. You never do.", "mocking"),
      pos="ryo:r", bridge="later that night, Ryo's apartment"),
    S("only one person: close-up of {SHIN} serious, {RYO_APT}",
      L("shin", "Ryo. Don't sell Grandpa's corner. Not to Tsuji. Not to anyone.", "serious")),
    S("only one person: close-up of {RYO} with a smug grin, tapping his gold watch, {RYO_APT}",
      L("ryo", "Too late. Tsuji's paying two hundred million. He's Kanade's cousin. He's family.", "smug"),
      L("ryo", "Your fiancée, your workshop, Mom. I won. Again. You just can't stand it.", "vicious")),
    S("only one person: close-up of {SHIN} quiet and steady, {RYO_APT}",
      L("shin", "Then answer one thing. When is the baby due?", "calm")),
    S("only one person: close-up of {RYO} hesitating, a drop of sweat on his temple, {RYO_APT}",
      L("ryo", "It's... uh. Spring. Or... Kanade knows that stuff! Get out!", "flustered, angry")),
    S("only one person: close-up of {SHIN} at the door, looking back over his shoulder, {RYO_APT}",
      L("shin", "Grandpa's cradle will be ready by Saturday. Whatever happens, it's for the baby.", "gentle")),

    # ---- The night before ----
    S("only two people: {KIYO} on the left sitting on a stool with a cup of tea, {SHIN} on the right packing hand "
      "planes into cardboard boxes, {WORKSHOP_NIGHT}, {SPACE}",
      L(N, "The night before the wedding, I packed Grandpa's tools into boxes.", "quiet"),
      L("kiyo", "Fifty years of shavings in this floor, and you box it up in one night.", "dry"),
      pos="kiyo:l", bridge="the night before the wedding, the workshop half packed"),
    S("only one person: close-up of {KIYO} looking up over her round glasses, sharp, {WORKSHOP_NIGHT}",
      L("kiyo", "Shin. Do you believe there's a baby?", "sharp")),
    S("only one person: close-up of {SHIN} holding the restored cradle's rail, thoughtful, {WORKSHOP_NIGHT}",
      L("shin", "I think the picture is a lie. But if I'm wrong, a child loses its family.", "steady"),
      L("shin", "So I won't guess. I'll make sure.", "steady")),
    S("only two people: {KIYO} on the left patting the hand of {SHIN} on the right, smiling slyly, "
      "{WORKSHOP_NIGHT}, {SPACE}",
      L("kiyo", "Your grandfather always said the hands remember. Come tomorrow. Bring your gift.", "warm, sly"),
      L("shin", "I'm not invited.", "dry"),
      L("kiyo", "You are now. By the landowner. And bring the girl with the sawdust.", "smug"), pos="kiyo:l"),
    S("only two people: {ODA} on the left and {SHIN} on the right talking quietly in front of the small framed "
      "picture on the wall, {WARD_NIGHT}, {SPACE}",
      L("shin", "Head Nurse Oda. Was the waving baby ever printed anywhere else? Anywhere at all?", "urgent"),
      L("oda", "Never. Mei's mother gave us the only print. You framed it yourself.", "certain"),
      pos="oda:l", bridge="later that night, the maternity ward"),
    S("only one person: close-up of {ODA} with a determined little smile, {WARD_NIGHT}",
      L("shin", "Would you come to a wedding tomorrow? And bring the frame?", "quiet"),
      L("oda", "I've been to a hundred weddings. Never with a picture off my own wall. Let's go.",
        "wry, determined")),

    # ---- The wedding ----
    S("wide shot of the wedding hall, a gold easel by the aisle holding a large printed copy of {US} framed with "
      "white roses, guests taking their seats, {CHAPEL}",
      L(N, "Saturday. The wedding hall was white roses and champagne.", "quiet"),
      L(N, "By the aisle, on a gold easel, they'd printed it big. Their little miracle.", "bitter"),
      bridge="Saturday, the wedding hall"),
    S("only two people: {RYO_TUX} on the left and {KANADE_BRIDE} on the right greeting guests arm in arm, {CHAPEL}, "
      "{SPACE}",
      L("ryo", "Everyone's staring at you, Kanade. You look incredible.", "proud"),
      L("kanade", "They're staring at the corner lot, darling. Smile.", "whisper, sweet"), pos="ryo:l"),
    S("only two people: {MICHIKO} on the left in the front row turning to {TSUJI} on the right, both smiling, "
      "{CHAPEL}, {SPACE}",
      L("michiko", "Mr. Tsuji, we're so glad Kanade's family could come.", "gracious"),
      L("tsuji", "Family is everything, Mrs. Mizuhara.", "smooth"), pos="michiko:l"),
    S("only one person: close-up of {RYO_TUX} glancing sideways at an empty white chair, a doubtful uneasy frown, not smiling, {CHAPEL}",
      L(N, "Ryo told me later that he looked for me once. At the empty seat they'd taken my name off.", "quiet")),
    S("only two people: {SAE_DRESS} on the left and {SHIN_SUIT} on the right standing in the open doors of the hall, "
      "Shin carrying a traditional wooden baby cradle, a small open wooden bed with low slatted sides on two curved rocking runners in both arms, {CHAPEL}, {SPACE}",
      L(N, "Then the doors opened.", "tense"), pos="sae:l"),
    S("only one person: close-up of {MICHIKO} standing up from her chair in the front row, furious, pointing, {CHAPEL}",
      L("michiko", "Shin! You were told not to come! Somebody call security!", "furious")),
    S("only one person: close-up of {KIYO} in the front row raising one small hand, a blank document on her lap, {W}, "
      "{CHAPEL}",
      L("kiyo", "He was invited. By me. Sit down, Michiko. It's my land and my gift.", "calm, iron")),
    S("only two people: {SHIN_SUIT} on the left setting a traditional wooden baby cradle, a small open wooden bed with low slatted sides on two curved rocking runners down on the floor beside the gold easel, "
      "{RYO_TUX} on the right staring at it, {CHAPEL}, {SPACE}",
      L("shin", "Congratulations, Ryo. Kanade. Grandpa made this cradle. Ryo and I both slept in it.", "warm"),
      L("shin", "I restored it for the baby.", "gentle"), pos="shin:l"),
    S("only one person: close-up of {RYO_TUX} caught off guard, eyes wide, mouth slightly open, stunned, not smiling, {CHAPEL}",
      L("ryo", "...You fixed it? You did that... for my kid?", "thrown")),
    S("only one person: close-up of {KANADE_BRIDE} with a tight smile, one hand on her stomach, {CHAPEL}",
      L("kanade", "How sweet. Can we start? Grandma has a paper to sign.", "tight smile")),
    S("only one person: close-up of {KIYO} uncapping a fountain pen with a sly smile, {CHAPEL}",
      L("kiyo", "In a moment, dear. My grandson brought a second gift.", "sly")),
    S("only one person: {ODA_GUEST} walking down the white aisle carrying a small wooden picture frame against her "
      "chest, guests turning to look, {CHAPEL}, {SPACE}",
      L(N, "Head Nurse Oda walked down the aisle, carrying a picture from a hospital wall.", "tense")),
    S("close-up of a gold easel holding a large print of {US}, and right beside it on a small stand a little wooden "
      "frame with a tiny crane carved in its corner holding the very same ultrasound picture, white roses, no "
      "people, {CHAPEL}",
      L(N, "She set it beside the easel. The same baby. The same tiny waving hand.", "slow"),
      L("guest", "Wait... those are the same picture.", "whisper")),
    S("only one person: close-up of {ODA_GUEST} speaking firmly and kindly, {CHAPEL}",
      L("oda", "This picture has hung in our maternity ward for six years. That's our Mei. She just started first "
               "grade.", "firm"),
      L("oda", "And I remember you, miss. Last spring you photographed it. With your phone.", "steady"),
      react="kanade:shock:r"),
    S("only one person: close-up of {KANADE_BRIDE} stammering, eyes darting, {CHAPEL}",
      L("kanade", "So? I used a cute picture for the board! The real one is at home!", "flustered, sharp")),
    S("only one person: close-up of {RYO_TUX} turning his head to the side, pale, frowning in fear, sweat drop, not smiling, {CHAPEL}",
      L("ryo", "...Then show them, Kanade. Your doctor. Your clinic. Anything.", "shaking")),
    S("only one person: close-up of {KANADE_BRIDE} silent, her eyes sliding toward the front row, {CHAPEL}",
      L(N, "She didn't look at Ryo. She looked at her cousin.", "cold")),
    S("only two people: {SAE_DRESS} on the left standing up and pointing across the aisle at {TSUJI} on the right, "
      "{CHAPEL}, {SPACE}",
      L("sae", "And this 'cousin' has tried to buy my father's soba shop three times this month.", "loud"),
      L("sae", "Him, and every shop on our street. The Mizuhara corner is the last piece.", "sharp"), pos="sae:l"),
    S("only one person: close-up of {TSUJI} with his polite smile cracking, rising from his seat, {CHAPEL}",
      L("tsuji", "What a vivid imagination. I believe I have another appointment.", "smooth, cracking")),
    S("only one person: close-up of {RYO_TUX} in horror, eyes wide, teeth clenched, trembling, tears welling, not smiling, {CHAPEL}",
      L("ryo", "Two hundred million... You said he was family. You said... the baby...", "breaking")),
    S("only one person: close-up of {KANADE_BRIDE} dropping the act with a cold sneer, {CHAPEL}",
      L("kanade", "Oh, grow up, Ryo. You really thought I'd marry you? You can't even boil an egg.", "cold, cruel"),
      react="ryo:sad:l"),
    S("only one person: close-up of {MICHIKO} slumped in her chair, pale, eyes wide in shock, mouth open, not smiling, {CHAPEL}",
      L("michiko", "There's... no baby? But I already bought the stroller...", "faint")),
    S("only one person: close-up of {KIYO} holding up the document for everyone to see, {W}, {CHAPEL}",
      L("kiyo", "Oh, and this? It's blank. I never meant to sign anything today.", "sweet"),
      L("kiyo", "I only wanted to see who would cry for the baby. And who would cry for the land.", "sharp")),
    S("wide shot of {KANADE_BRIDE} and {TSUJI} hurrying up the aisle toward the doors, every guest turned to stare at "
      "them, {CHAPEL}",
      L(N, "Kanade and her cousin left before the cake. Nobody stopped them. Nobody followed them either.", "dry")),

    # ---- The brothers ----
    S("only two people: {RYO_TUX} on the left sitting on the floor beside a traditional wooden baby cradle, a small open wooden bed with low slatted sides on two curved rocking runners, his bow tie undone, "
      "{SHIN_SUIT} on the right sitting down next to him, {HALL_EMPTY}, {SPACE}",
      L(N, "An hour later, the hall was empty. Except for my brother. And Grandpa's cradle.", "quiet"),
      pos="ryo:l", bridge="an hour later, the empty wedding hall"),
    S("only one person: close-up of {RYO_TUX} crying, hair messed up, {HALL_EMPTY}",
      L("ryo", "Why did you even come? I took everything from you. The bike. The money. Her.", "crying")),
    S("only one person: close-up of {SHIN_SUIT} looking at the cradle with a gentle face, {HALL_EMPTY}",
      L("shin", "You borrowed them. Grandpa said what we make with our hands can't be taken. Only borrowed.",
        "gentle")),
    S("only one person: close-up of {RYO_TUX} looking down sadly at his own open empty palms, eyes wet, not smiling, {HALL_EMPTY}",
      L("ryo", "I never made anything in my life. I only took.", "small")),
    S("only one person: close-up of {RYO_TUX} wiping his eyes with the back of his hand, a small bitter laugh, "
      "{HALL_EMPTY}",
      L("ryo", "You know why I always took your stuff? Because Mom only ever looked at things after you made them.",
        "bitter, honest"),
      L("ryo", "I thought if I held them, she'd look at me like that.", "small")),
    S("only two people: {RYO_TUX} on the left taking a folded handkerchief from {SHIN_SUIT} on the right, "
      "{HALL_EMPTY}, {SPACE}",
      L("shin", "Then start. Monday, seven a.m., the workshop. Bring coffee. Two cups. Sae drinks it black.", "simple"),
      L("ryo", "...You're an idiot, bro.", "laughing through tears"), pos="ryo:l"),
    S("only one person: {SAE_DRESS} leaning in the doorway of the empty hall with her arms crossed, smiling softly, "
      "{HALL_EMPTY}, {SPACE}",
      L("sae", "A big, stupid, kind idiot. I've been saying it for five years.", "soft")),

    # ---- Three months later ----
    S("only two people: {SAE} on the left pointing and scolding, {RYO_WORK} on the right awkwardly "
      "sanding a board, wood shavings on the floor, {WORKSHOP}, {SPACE}",
      L(N, "Three months later.", "warm"),
      L("sae", "Against the grain AGAIN? Ryo! The wood has feelings!", "barking"),
      L("ryo", "The wood has feelings?! Since when?!", "whining"), pos="sae:l",
      bridge="time card: three months later, the workshop"),
    S("only one person: close-up of {RYO_WORK} grinning sheepishly, proudly holding up a lopsided little wooden box, "
      "{WORKSHOP}",
      L("ryo", "Look, bro. My first box. It's... a parallelogram.", "proud, sheepish"),
      L("shin", "It's yours. Nobody can take it.", "warm")),
    S("only two people: {MICHIKO} on the left at the workshop doors awkwardly holding out a plate of rice balls, "
      "{KIYO} on the right beside her with a cane and a satisfied smile, {WORKSHOP}, {SPACE}",
      L(N, "Grandma Kiyo put the corner in a trust. For whoever keeps the workshop working.", "warm"),
      L("michiko", "I... made rice balls. For the workers. All three of you.", "awkward, sincere"), pos="michiko:l"),
    S("high wide view over the low tiled rooftops of an old shopping street on a sunny day, small wooden houses, "
      "potted plants on balconies, a thin trail of steam rising from one chimney, blue sky, tiny distant people, "
      "no signboards, no banners, no writing anywhere, {STREET}",
      L(N, "The tower plan fell apart when the last two lots stayed put. Tsuji's company let him go.", "dry"),
      L(N, "Kanade, I heard, moved to Osaka. With a new cousin.", "dry"),
      bridge="out on the street, the shops all still open"),
    S("only two people: {SAE} on the left and {SHIN} on the right at the workbench in the evening, Shin holding out "
      "a small hand-carved wooden hairpin shaped like a crane, {WORKSHOP_NIGHT}, {SPACE}",
      L("shin", "Sae. I made this. So nobody can ever take it from you.", "shy"), pos="sae:l",
      bridge="that evening, back in the workshop"),
    S("only one person: close-up of {SAE} blushing hard, holding the little crane hairpin, {WORKSHOP_NIGHT}",
      L("sae", "A crane? Grandpa's mark? Do you even know what you're saying, idiot?", "flustered"),
      L("shin", "I measured twice.", "smiling")),
    S("only one person: close-up of {SAE} smiling softly as she slides the crane hairpin into her short black hair, "
      "{WORKSHOP_NIGHT}",
      L("sae", "...Then cut once. And don't you dare make another one for anybody else.", "soft, happy")),

    # ---- Episode 2 door ----
    S("only one person: {MICHIKO} sitting alone at the empty table at night holding an old faded envelope with "
      "nothing written on it, tears in her eyes, {MOTHER_NIGHT}, {SPACE}",
      L(N, "That night, Mother called me. She said there was something she should have told me twenty years ago.",
        "mysterious"),
      bridge="that night, Mother's house"),
    S("only one person: close-up of {MICHIKO} trembling, looking up, {MOTHER_NIGHT}",
      L("michiko", "Shin... I gave Ryo everything because I owed it to him.", "trembling"),
      L("michiko", "Your father isn't who you think he is.", "whisper")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "The waving baby was the real hero!", "teary, excited"),
      L("host", "And Sae's crane hairpin? I'm not crying, you're crying!", "teary, excited"), pos="host:br",
      place="HOST", bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "What is Mom hiding? Comment OTOUTO for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "shin": f"Shin ({SHIN_FACE}, wearing a white henley shirt)",
    "ryo": f"Ryo ({RYO_FACE}, wearing a white jacket over a black shirt)",
    "kanade": f"Kanade ({KANADE_FACE}, wearing a beige trench coat)",
    "sae": f"Sae ({SAE_FACE}, wearing a mustard yellow t-shirt)",
    "michiko": "Michiko (a sharp-faced 56-year-old Japanese woman with short permed dark hair, wearing a purple "
               "cardigan and a pearl necklace)",
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("My Little Brother Took Everything I Owned... Then He Called to Brag My Ex-Fiancée Is Carrying His "
              "Baby | Manga Dub"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "shin", "ryo", "kanade", "sae", "michiko", "kiyo", "tsuji", "oda", "grandpa",
                             "soba", "guest"]},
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
