"""Builds script.json for OSHI ("my favorite"), a ~19-minute "manga dub" idol rom-com with a betrayal (16:9), episode 1.

Run: python3 projects/manga/oshi/build.py
Original story and characters (trend: "my bratty idol wouldn't let me quit"). Takumi Nonaka (27), a former backup
dancer whose knee gave out, manages Ruri Amane (23), the bratty center of the idol group STELLAR. Every Sunday she
vanishes; he follows her once, finds her holding her grandmother's hand in a hospital, and takes the blame for her.
He tries to quit to fight the agency from outside when President Kuga plans to sell her contract to an overseas
agency that works idols into the ground. A fake scandal photo (Takumi carrying Ruri at midnight, after she fainted
outside the hospital) is leaked by the group's sweet leader Seira, on Kuga's promise of the center spot. Ruri's
oldest fan, Grandpa Shige, has the uncropped photos. The truth comes out on the Budokan stage.
Theme: the face you show, against the people who see the real one. Adult cast (23-80). No kisses; Takumi stays loyal.
Fixed sides: Ruri always on the left, Seira always on the right. Every change of place is bridged
(tools/transitions.py); writing, posters and screens never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

TAKUMI_FACE = ("a 27-year-old Japanese man with short tousled dark brown hair, a calm kind face, sharp dark eyes and a "
               "small scar through his left eyebrow")
RURI_FACE = ("a beautiful 23-year-old Japanese woman with long glossy black hair with straight bangs and two small side "
             "buns, big sharp amber eyes and a small pouty mouth")
SEIRA_FACE = ("a beautiful 25-year-old Japanese woman with soft wavy light-brown shoulder-length hair tied with a pale "
              "blue ribbon, gentle drooping eyes and a sweet smile")
C = {
    "TAKUMI": (f"Takumi ({TAKUMI_FACE}, wearing a black bomber jacket over a gray hoodie and a staff lanyard with a "
               "blank white card)"),
    "TAKUMI_SUIT": f"Takumi ({TAKUMI_FACE}, wearing a plain black suit and a white shirt with no tie)",
    "TAKUMI_DANCER": ("21-year-old Takumi (a young Japanese man with short tousled dark brown hair and sharp dark eyes, "
                      "wearing a black dance costume with a silver jacket)"),
    "RURI": f"Ruri ({RURI_FACE}, wearing an oversized white hoodie and a short plaid pleated skirt with black tights)",
    "RURI_STAGE": (f"Ruri ({RURI_FACE}, wearing a white and gold idol stage dress with a high collar, puffed short "
                   "sleeves, a knee-length frilled skirt and white boots)"),
    "RURI_HIDE": (f"Ruri ({RURI_FACE}, wearing a black baseball cap, a long black coat and a black face mask pulled "
                  "down under her chin)"),
    "SEIRA": f"Seira ({SEIRA_FACE}, wearing a pale blue cardigan over a white knee-length dress)",
    "SEIRA_STAGE": (f"Seira ({SEIRA_FACE}, wearing a pale blue and silver idol stage dress with a high collar, puffed "
                    "short sleeves and a knee-length frilled skirt)"),
    "KUGA": ("President Kuga (a stocky 52-year-old Japanese man with slicked-back gray hair, a neatly trimmed gray beard "
             "and small smiling eyes, wearing a navy double-breasted suit with a gold tie pin)"),
    "KYOSUKE": ("Kyosuke (a handsome 28-year-old Japanese actor with styled ash-blond hair and a confident grin, "
                "wearing a long camel coat over a black turtleneck)"),
    "SHIGE": ("Grandpa Shige (a small 74-year-old Japanese man, bald, with thick white eyebrows and round glasses, "
              "wearing a faded white festival coat over a brown cardigan, an old film camera hanging from his neck, "
              "holding a round paper fan decorated with small gold stars)"),
    "FUMI": ("Grandma Fumi (a frail 80-year-old Japanese woman with thin white hair in a low bun and a gentle smile, "
             "wearing a pale pink hospital gown)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "DRESSING": ("in a small backstage dressing room at a TV studio at night, a mirror framed with round light bulbs, a "
                 "rack of stage costumes, a plain wall"),
    "STUDIO": ("in a bright dance rehearsal studio, a full mirror wall, a wooden floor, a water cooler, big windows with "
               "afternoon light"),
    "AGENCY": ("in a luxurious talent agency president's office, a glass desk, a white leather sofa, a city skyline "
               "through tall windows, framed idol photos with plain frames on the wall"),
    "VAN": "inside a black passenger van at night, leather seats, city lights blurring past the dark windows",
    "HOSP_ROOM": ("in a quiet hospital room, a white bed by a window, a small vase of flowers, soft afternoon light, "
                  "nobody else in the room"),
    "HOSP_OUT": ("outside a small hospital entrance at night, glass doors glowing, a lamp shaped like a plain red cross "
                 "above the door, a dark empty street, a streetlight"),
    "HALL": ("in a fan handshake event hall, a long table with a white cloth, a soft pink backdrop, a quiet line of fans "
             "behind a rope"),
    "SET": ("on a TV drama set, a fake cozy living room under bright studio lights, cameras and cables at the edges, "
            "the dark studio beyond"),
    "RURI_APT": ("in a stylish small apartment at night, a white sofa covered in plush toys, a big window with city "
                 "lights, the room dim"),
    "PARK": "in a small empty park at night, a wooden bench under a single streetlight, bare trees, a quiet path",
    "PRESS": ("in a press conference room, a long table with microphones, a plain dark blue wall behind, rows of "
              "reporters with cameras and flashes"),
    "WINGS": ("in the backstage wings of a huge concert arena, black curtains, cables, stage lights glowing through the "
              "gap, crew in black"),
    "ARENA": ("on the stage of a huge octagonal concert arena, a sea of thousands of glowing light sticks in the dark, "
              "colored spotlights, a giant screen above the stage"),
    "FRONT_ROW": ("in the front row of a huge concert arena in the dark, glowing light sticks, the bright stage just "
                  "above"),
    "OFFICE": ("in a tiny new office on a sunny morning, one desk, two chairs, a potted plant, cardboard boxes, a window "
               "over a quiet street"),
    "MEMORY": ("on a big concert stage years ago, in warm sepia flashback light, spotlights, dancers in the background"),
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
SCREEN = "the screen showing only a photo, no writing anywhere"

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "bIHbv24MWmeRgasZH58o",   # Will: Takumi telling the story
    "takumi": "bIHbv24MWmeRgasZH58o",     # Will: calm, dry, warm underneath
    "ruri": "cgSgspJ2msm6clMCkdW9",       # Jessica: bratty, bright, breaks soft
    "seira": "EXAVITQu4vr4xnSDxMaL",      # Sarah: sweet and gentle (the betrayer)
    "kuga": "nPczCjzI2devNBz1zQrb",       # Brian: deep, smiling, cold
    "kyosuke": "IKne3meq5aSn9XLyUdCD",    # Charlie: cocky actor
    "shige": "pqHfZKP75CvOlQylNhV4",      # Bill: old fan
    "fumi": "vFLqXa8bgbofGarf6fZh",       # Grandma: Ruri's grandmother
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: director / reporter / stage tech
    "staff": "FGY2WhTYpPnrIDTdsKH5",      # Laura: staff / fan / reporter
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["takumi", "kuga", "kyosuke", "shige", "guest"]
FEMALE = ["ruri", "seira", "fumi", "staff", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_adam", "takumi": "am_adam", "ruri": "af_sky", "seira": "af_bella", "kuga": "am_eric",
          "kyosuke": "am_puck", "shige": "bm_george", "fumi": "af_nicole", "guest": "am_michael", "staff": "af_heart",
          "host": "af_sky"}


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
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, SCREEN=SCREEN) + room + ", " + STYLE,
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


RS = "ruri:l,seira:r"
scenes = [
    # ---- Cold open: the torn letter ----
    S("only two people: {RURI} on the left tearing a white envelope into pieces, {TAKUMI} standing by the mirror, "
      "{DRESSING}, {SPACE}",
      L("ruri", "You don't get to quit. I didn't say you could quit.", "furious, shaky"),
      L("takumi", "Ruri. That was my resignation letter.", "tired"), pos="ruri:l"),
    S("close-up of small torn pieces of white paper falling like snow in front of a mirror framed with light bulbs, "
      "{W}, no faces, {DRESSING}",
      L("ruri", "Now it's confetti. Congratulations. You still work here.", "bratty, voice cracking")),
    S("only one person: close-up of {TAKUMI} looking down at the torn paper, a tired small smile, {DRESSING}",
      L(N, "Six days before the biggest show of her life, the center of Japan's top idol group tore up my resignation.",
        "dry"),
      L(N, "My name is Takumi Nonaka. I'm her manager. And she had no idea why I was leaving.", "quiet")),
    S("only one person: close-up of {RURI} turning away to the mirror, arms crossed, eyes wet, {DRESSING}",
      L("ruri", "Fine. Leave. Everyone leaves. Just... tie my shoes first. Nobody else does it right.", "small, proud")),

    # ---- One month earlier: who they are ----
    S("only three people, all three young women, no men: wide shot of three idol girls in matching pink practice "
      "t-shirts and black track pants dancing in a line in front of the mirror, one with long black hair in two side "
      "buns, one with wavy light brown hair and a blue ribbon, one with a short black bob, {STUDIO}, {SPACE}",
      L(N, "One month earlier. STELLAR. Three girls, five years, and in thirty days, the Budokan.", "warm"),
      L(N, "Every manager before me lasted three weeks with Ruri. I'd lasted two years.", "dry"),
      bridge="time card: one month earlier, the rehearsal studio"),
    S("only two people: {RURI} on the left sitting on the floor with her back to the mirror, {TAKUMI} crouching and "
      "handing her a cup of tea from the thermos, {STUDIO}, {SPACE}",
      L("ruri", "Too hot. Too sweet. Too ginger. Why is it always ginger?", "bratty"),
      L("takumi", "Because you sing better with ginger. And you drink all of it every time.", "calm"), pos="ruri:l"),
    S("only one person: close-up of {RURI} sipping the tea and looking away, cheeks puffed, {STUDIO}",
      L("ruri", "...I drink it because throwing it away is wasteful. That's all.", "pouting")),
    S("only one person: close-up of {SEIRA} by the mirror with a soft sweet smile, holding a towel, {STUDIO}",
      L("seira", "Takumi, you spoil her. If I were your idol, I'd say thank you every day.", "sweet"),
      L(N, "Seira Mikage. Our leader. The kindest girl in the business, said every magazine.", "neutral")),
    S("only two people: {KUGA} in the studio doorway clapping slowly, {TAKUMI} bowing, {STUDIO}, {SPACE}",
      L("kuga", "Budokan sold out in four minutes! Nonaka, keep her in one piece for thirty days. That's all I ask.",
        "jovial"),
      L(N, "President Kuga. He smiled a lot. He also counted everything.", "dry")),
    S("only one person: close-up of {KUGA} smiling with small cold eyes, {STUDIO}",
      L("kuga", "Oh, and Ruri? If you skip one more Sunday rehearsal, I'll give your center spot to Seira. "
                "Nobody is irreplaceable.", "smiling, cold"), react="ruri:frown:l"),

    # ---- The moral choice: Sunday ----
    S("only one person: close-up of {TAKUMI} holding a phone to his ear in the empty studio, frowning, {STUDIO}",
      L("takumi", "Ruri, it's Sunday rehearsal. Kuga is on his way. Call me back. Please.", "voicemail, tense"),
      L(N, "So I did what a manager isn't supposed to do. I followed her company phone.", "quiet"),
      bridge="that Sunday, the empty studio; he goes looking for her"),
    S("wide shot of {RURI_HIDE} hurrying alone through the glass doors of a small hospital in the afternoon, holding a "
      "small bunch of flowers, {SPACE}",
      L(N, "It led me to a small hospital across the river.", "quiet"),
      place="HOSP_OUT", bridge="he follows her phone to a hospital across the river"),
    S("only two people: {RURI} sitting on the edge of the hospital bed holding the hand of {FUMI}, both smiling, "
      "{HOSP_ROOM}, {SPACE}",
      L("fumi", "Ruri-chan, you came again. Don't you have work?", "frail, happy"),
      L("ruri", "It's Sunday, Grandma. Sunday is yours. I told the whole world.", "gentle"),
      bridge="inside, her grandmother's room"),
    S("only one person: close-up of {TAKUMI} standing frozen in the hospital corridor by the half-open door, "
      "{HOSP_ROOM}",
      L(N, "I had never heard her voice like that. Not on stage. Not once.", "soft")),
    S("only one person: close-up of {FUMI} looking toward the door and smiling, {HOSP_ROOM}",
      L("fumi", "Oh! Is that the manager? The one who makes the terrible ginger tea?", "delighted"),
      L("fumi", "She talks about you every week, young man. Every single week.", "teasing")),
    S("only two people: {RURI} on the left jumping up red-faced and pointing at {TAKUMI} in the doorway, {HOSP_ROOM}, "
      "{SPACE}",
      L("ruri", "I do NOT! Grandma, you're confused, it's the medicine!", "mortified"),
      L("takumi", "...Good afternoon. I'm the terrible tea.", "deadpan"), pos="ruri:l", react="ruri:pout:l"),
    S("only two people: {RURI_HIDE} on the left and {TAKUMI} on a bench outside the hospital at dusk, not looking at "
      "each other, {HOSP_OUT}, {SPACE}",
      L("ruri", "She raised me. Mom left, Dad left. She sold her house to pay for my dance lessons.", "quiet"),
      L("ruri", "If Kuga finds out I have a weakness, he'll use it. That man uses everything.", "bitter"),
      pos="ruri:l", bridge="outside the hospital at dusk"),
    S("only one person: close-up of a single woman standing alone, {RURI_HIDE} glancing sideways to the right, guarded, {HOSP_OUT}",
      L("ruri", "So? Are you going to tell him? You'd get a bonus.", "testing")),
    S("only one person: close-up of {TAKUMI} standing up and putting his hands in his pockets, {HOSP_OUT}",
      L("takumi", "Tell him what? I scheduled your Sundays wrong. For two years. My mistake.", "calm")),
    S("only two people: {KUGA} behind his glass desk throwing a schedule onto the desk, {TAKUMI} bowing deeply, "
      "{AGENCY}, {SPACE}",
      L(N, "That evening, I took the scolding.", "dry"),
      L("kuga", "Two years of wrong Sundays? Half your pay this month, Nonaka. Incompetence has a price.", "smiling"),
      bridge="that evening, the president's office"),
    S("only one person: close-up of {RURI} peeking through the gap of the office door, biting her lip, {AGENCY}",
      L(N, "I didn't know she was outside the door.", "quiet")),
    S("only two people: {RURI} on the left in the back seat holding out a wrapped convenience-store rice ball to "
      "{TAKUMI} beside her, not looking at him, {VAN}, {SPACE}",
      L("ruri", "Here. Tuna mayo. It's not a thank-you. I bought two by mistake.", "bratty"),
      L("takumi", "You hate tuna mayo.", "suspicious"),
      L("ruri", "Shut up and eat it! Half your pay. You idiot. Why would you do that?", "angry, soft"), pos="ruri:l",
      bridge="the next day, in the van"),
    S("only one person: close-up of {TAKUMI} holding the rice ball, a small smile, {VAN}",
      L("takumi", "Because Sunday is hers. You told the whole world.", "simple")),
    S("only one person: close-up of a single woman sitting alone in the back seat, {RURI} looking away to the side, cheeks flushed pink, {VAN}",
      L("ruri", "...Don't be cool. It's annoying. Do it less.", "flustered"),
      L("takumi", "Noted.", "deadpan")),

    # ---- Small things ----
    S("only two people: {RURI} on the left asleep against the van window, {TAKUMI} beside her quietly putting his "
      "jacket over her, {VAN}, {SPACE}",
      L(N, "After that, nothing changed. And everything did.", "warm"),
      L(N, "She still complained about the tea. She just started saying it with a smile.", "warm"), pos="ruri:l",
      bridge="the weeks after, in the van between jobs"),
    S("only one person: close-up of {TAKUMI} kneeling and tying the laces of a pair of white stage boots, his hands "
      "careful, no face, {DRESSING}",
      L(N, "And before every show, I tied her boots. Double knot. Her rule since debut.", "soft"),
      L("ruri", "Tighter. If I fall at Budokan, it's your fault forever.", "bratty, fond"),
      bridge="before a show, the dressing room"),

    # ---- The handshake event: Grandpa Shige ----
    S("wide shot of the handshake event hall, {RURI} on the left behind the long table, {SHIGE} first in line holding "
      "his star fan, {HALL}, {SPACE}",
      L(N, "Saturday. A handshake event. Two thousand fans. And always, first in line...", "warm"),
      L("ruri", "Grandpa Shige! You came again!", "bright, real"), pos="ruri:l",
      bridge="Saturday, a fan handshake event"),
    S("only one person: close-up of {SHIGE} holding Ruri's hand with both of his, beaming, {HALL}",
      L("shige", "Every show since your debut, Ruri-chan. Two hundred and eleven. My wife says I'm a fool.", "proud"),
      L("shige", "I tell her, a fool with good taste.", "chuckling")),
    S("only two people: {TAKUMI} standing behind the table, {SHIGE} holding up his old film camera, {HALL}, {SPACE}",
      L("shige", "Manager-san. You're the one with the thermos. I have you in a hundred photos. Always in the corner.",
        "kind"),
      L("takumi", "That's the job. The corner.", "smiling")),

    # ---- Jealousy: the drama set ----
    S("wide shot of the drama set, {RURI} on the left laughing, {KYOSUKE} carrying her bag on his shoulder, {SET}, "
      "{SPACE}",
      L(N, "Then came the drama. Her first lead role. Opposite Kyosuke Kirishima, the most handsome man on TV.", "dry"),
      L("kyosuke", "Allow me. A princess shouldn't carry her own bag.", "charming"), pos="ruri:l",
      bridge="her first drama, the TV set"),
    S("only one person: close-up of {TAKUMI} at the edge of the set, a metal clipboard bending in his grip, {SET}",
      L("takumi", "...Her schedule doesn't have a princess slot.", "flat"),
      react="takumi:frown:r"),
    S("only two people: {KYOSUKE} on the left leaning in with a grin toward {RURI} on the right, one man and one woman, {SET}, {SPACE}",
      L("kyosuke", "Dinner after the shoot? I know a place with no cameras.", "smooth"),
      L("ruri", "Ask my manager. He's very strict. And very jealous.", "loud, glancing over"), pos="ruri:l"),
    S("only one person: close-up of {TAKUMI} with a sweat drop, looking away, {SET}",
      L("takumi", "I am not jealous. I am professionally concerned about her sodium intake.", "stiff"),
      react="takumi:sweat:r"),
    S("only two people: {SEIRA} on the right holding out a pretty homemade lunch box, {TAKUMI} surprised, in a quiet "
      "corner of the set, {SET}, {SPACE}",
      L("seira", "I made too much. You're always taking care of Ruri. Who takes care of you?", "sweet, soft"),
      pos="seira:r"),
    S("only three people, each drawn once: {RURI} on the left marching in and taking the lunch box, {SEIRA} on the "
      "right, {TAKUMI} in the middle, {SET}, {SPACE}",
      L("ruri", "Wow, thanks Seira! I was starving!", "sweet, deadly"),
      L("seira", "...That was for Takumi.", "smile freezing"), pos=RS),
    S("only one person: close-up of {RURI} eating from the lunch box with a sharp look, {SET}",
      L("ruri", "He's MY manager. He eats what I eat. That's in the contract.", "bratty"),
      L("takumi", "It is not in the contract.", "tired"), react="ruri:pout:l"),
    S("only two people: {SEIRA} on the right brushing her hair at the light-bulb mirror, {TAKUMI} by the door holding "
      "a costume bag, {DRESSING}, {SPACE}",
      L("seira", "Can I tell you something? Ruri laughs about you with the staff. She calls you her dog with a "
                 "thermos.", "concerned"),
      L("takumi", "She calls me worse to my face. It's fine.", "easy"), pos="seira:r",
      bridge="that evening, the dressing room after the shoot"),
    S("only one person: close-up of {SEIRA} turning from the mirror with soft pleading eyes, {DRESSING}",
      L("seira", "You deserve someone who sees you, Takumi. Not someone who uses you.", "soft, intimate")),
    S("only one person: close-up of {TAKUMI} answering calmly, {DRESSING}",
      L("takumi", "Seira, Ruri knows my shoe size, my bad knee and how I take my coffee. She's never once used any of "
                  "it against me.", "kind, firm"),
      L("seira", "...Of course. I'm just worried about you.", "sweet")),
    S("only one person: close-up of {SEIRA} alone at the mirror, her smile slipping, {DRESSING}",
      L("seira", "Two years. And he's never once looked at me.", "whisper, bitter")),

    # ---- Why he quits ----
    S("only one person: close-up of {TAKUMI} standing outside the president's office door at night, listening, "
      "{AGENCY}",
      L(N, "Two weeks before Budokan, I went back to the office for her contract papers. Kuga's door was open.", "tense"),
      bridge="two weeks before Budokan, the agency at night"),
    S("only one person: {KUGA} at his glass desk on the phone, laughing, his feet on the desk, {AGENCY}",
      L("kuga", "Ruri's contract? Yours after Budokan. Three hundred million. Work her as hard as you like.", "pleased"),
      L("kuga", "The girl collapses, you send her back, I find another. Idols are seasonal.", "laughing")),
    S("only one person: close-up of {TAKUMI} with his fist clenched against the wall, {AGENCY}",
      L(N, "Crown Star Asia. Three of their idols had ended up in the hospital last year.", "cold")),
    S("only two people: {TAKUMI} standing in front of the desk, {KUGA} leaning back smiling, {AGENCY}, {SPACE}",
      L("takumi", "You're selling her. To people who break girls.", "controlled"),
      L("kuga", "Nonaka. You're a manager. Managers carry bags. They don't have opinions.", "pleasant"),
      L("takumi", "Her contract says you can't transfer her without her consent.", "tight"),
      L("kuga", "Unless there's a scandal. Read clause nine. I wrote it myself. It's my favorite.", "smiling")),
    S("only one person: close-up of {KUGA} tapping a pen, smiling, {AGENCY}",
      L("kuga", "Tell her, and I'll make sure no agency in Japan hires either of you again. Go home.", "soft, cold"),
      react="takumi:shock:r"),
    S("only one person: close-up of {TAKUMI} alone at a tiny kitchen table at night writing a letter by lamplight, "
      "a bank book open beside him, {W}",
      L(N, "Inside, I couldn't stop it. Outside, I could hire her a lawyer.", "quiet"),
      L(N, "I had four million yen saved for my knee surgery. Lawyers cost about that.", "dry"),
      L(N, "So I wrote a resignation letter.", "soft"), place="TAKUMI_HOME",
      bridge="that night, at his small apartment"),
    S("only two people: {RURI} on the left holding the torn pieces of an envelope, {TAKUMI} by the mirror, "
      "{DRESSING}, {SPACE}",
      L(N, "Which brings us back to the confetti.", "dry"),
      L("ruri", "Is it Seira? Is it the money? I'll take half my pay. I'll stop complaining about the tea.", "desperate"),
      pos="ruri:l", bridge="back to the dressing room, six days before Budokan"),
    S("only one person: close-up of a single man standing alone, {TAKUMI} looking down to the side with his lips pressed, unable to say it, {DRESSING}",
      L("takumi", "It's not the tea. Ruri, I can't tell you yet. Just trust me for one week.", "pained")),
    S("only one person: close-up of {RURI} with tears she refuses to drop, chin up, {DRESSING}",
      L("ruri", "Everyone who says trust me leaves anyway. ...Go. Your hands are cold anyway.", "proud, breaking")),

    # ---- The night of the photo ----
    S("wide shot of the small hospital entrance at midnight, {RURI_HIDE} stumbling and falling on the steps, {SPACE}",
      L(N, "That Sunday night, the hospital called her. Grandma Fumi had a bad night.", "tense"),
      L(N, "Ruri ran there straight from rehearsal. She hadn't eaten since morning.", "tense"),
      place="HOSP_OUT", bridge="that Sunday night, the hospital"),
    S("only two people: {TAKUMI} carrying {RURI_HIDE} in his arms toward the glowing glass doors, her eyes closed, "
      "{HOSP_OUT}, {SPACE}",
      L(N, "I was there because I still followed her phone on Sundays. Old habit.", "soft"),
      L("takumi", "Ruri! Ruri, open your eyes. I've got you. Two more steps.", "urgent")),
    S("close-up of a bright camera flash bursting in the dark between bare trees across the street, a silhouette "
      "half hidden, no faces, {HOSP_OUT}",
      L(N, "I didn't see the flash. Not then.", "ominous")),
    S("only two people: {RURI} on the left lying in a hospital bed with a drip, {TAKUMI} asleep in a chair beside "
      "the bed, dawn light, {HOSP_ROOM}, {SPACE}",
      L("ruri", "...You're still here. Your hands are warm.", "whisper"),
      L("takumi", "Low blood sugar. You'll be fine. Eat something, you brat.", "half asleep, relieved"), pos="ruri:l",
      bridge="later that night, a hospital bed"),
    S("only two people: {FUMI} sitting up in her hospital bed, {TAKUMI} on a chair beside her holding a paper cup, "
      "early dawn light, {HOSP_ROOM}, {SPACE}",
      L("fumi", "So she fainted at my door. Silly girl. She never eats when she's scared.", "frail, fond"),
      L("takumi", "She'll be fine. The doctor says rice and sleep.", "gentle"),
      bridge="at dawn, upstairs in Grandma Fumi's room"),
    S("only one person: close-up of a single old woman sitting alone, {FUMI} with a knowing little smile, looking to the side, {HOSP_ROOM}",
      L("fumi", "She told me you're leaving her. She cried on the phone for an hour, then said it was allergies.",
        "dry"),
      L("fumi", "Whatever you're doing, young man, do it quickly. She's not as strong as her voice.", "serious")),
    S("only one person: close-up of {TAKUMI} bowing his head, {HOSP_ROOM}",
      L("takumi", "Six days, Grandma Fumi. I promise.", "quiet"),
      L("fumi", "Good. And make the tea less sweet. She lies about that too.", "smiling")),

    # ---- Meanwhile: the betrayal ----
    S("only two people: {SEIRA} on the right showing a phone to {KUGA} at his desk, both smiling, {AGENCY}, {SPACE}",
      L(N, "Meanwhile, at the agency.", "dark"),
      L("seira", "Midnight. Him carrying her into a building. You can't see what building.", "sweet"),
      pos="seira:r", bridge="meanwhile, at the agency"),
    S("only one person: close-up of {KUGA} holding the phone up admiringly, {AGENCY}",
      L("kuga", "Perfect. A scandal before Budokan. The contract opens, Crown Star pays, and you're the center.",
        "delighted")),
    S("only one person: close-up of {SEIRA} smiling sweetly with cold eyes, {AGENCY}",
      L("seira", "Five years I smiled for the camera next to her. Five years in the corner.", "soft, bitter"),
      L("seira", "Post it at midnight, President. I want to see her face at breakfast.", "sweet"),
      react="seira:smirk:r"),

    # ---- The scandal ----
    S("close-up of a phone in a hand, {SCREEN}: a dark grainy photo of a man carrying a young woman into a building at "
      "night, no faces visible, {RURI_APT}",
      L(N, "At six in the morning, it was everywhere.", "heavy"),
      L("staff", "Breaking: STELLAR's Ruri, secret midnight date with her manager!", "news anchor"),
      bridge="the next morning, the photo is on every phone"),
    S("wide shot of the press conference room, {KUGA} bowing deeply at the long table, flashes going off, {PRESS}, "
      "{SPACE}",
      L("kuga", "The manager has been dismissed. Ruri is suspended. STELLAR will play the Budokan with Seira as "
                "center.", "grave, sincere"),
      L(N, "He bowed so low. He looked so sorry.", "bitter"), bridge="that afternoon, the press conference"),
    S("only one person: close-up of {SEIRA} at the end of the press table wiping a tear with a handkerchief, {PRESS}",
      L("seira", "I'll protect STELLAR for Ruri. Until she can come back. If she ever can.", "tearful, gentle")),
    S("{KYOSUKE} standing on the right with his arms crossed and a cold stare, and on the left edge in the foreground "
      "the back of a short heavy man in a black cap and a gray windbreaker holding a phone, seen only from behind, "
      "{SET}, {SPACE}",
      L("guest", "We're recasting her role. The sponsors are calling. The scandal girl is out.", "harried"),
      L("kyosuke", "Then recast mine too. I don't act opposite a replacement for a girl who did nothing.", "cold"),
      bridge="the same day, the drama set"),
    S("only one person: close-up of {KYOSUKE} with a lopsided smile, {SET}",
      L("kyosuke", "I asked her to dinner five times. She said no five times. And every time, she talked about her "
                   "manager's bad knee.", "dry"),
      L("kyosuke", "Nobody sneaks around with a man and talks about his knee.", "amused")),
    S("only two people: {RURI} on the left by the window, {KUGA} sitting on her white sofa among the plush toys, "
      "{RURI_APT}, {SPACE}",
      L("kuga", "Sign the transfer to Crown Star, and I'll say it was a misunderstanding. Refuse, and you never "
                "sing in Japan again.", "pleasant"), pos="ruri:l", bridge="that night, Kuga visits her apartment"),
    S("only one person: close-up of {RURI} glaring, fists shaking, {RURI_APT}",
      L("ruri", "He was carrying me to the hospital. I fainted.", "shaking"),
      L("kuga", "Which hospital, Ruri? Tell the press, and they'll find your grandmother by dinner.", "smiling")),
    S("only one person: close-up of {KUGA} at the apartment door putting on his coat, {RURI_APT}",
      L("kuga", "You have until Budokan. Six days. Think about Grandma.", "cheerful"), react="ruri:sad:l"),

    # ---- The low point ----
    S("only one person: close-up of {RURI} sitting on the floor of the dark apartment hugging the dented silver "
      "thermos, {RURI_APT}",
      L(N, "I wasn't there for that. I only know because she told me later.", "soft"),
      L("ruri", "...He left it. Even the tea. He left the tea.", "crying quietly")),
    S("only one person: close-up of {RURI} holding a phone to her ear, eyes red, {RURI_APT}",
      L("ruri", "Pick up. Takumi, pick up. Please.", "whisper")),
    S("only one person: {TAKUMI} sitting alone on a park bench at night, his phone buzzing in his hand, a knee brace "
      "on his leg, {PARK}",
      L(N, "I was two streets away. On a bench. My knee had given out on the stairs.", "quiet"),
      L(N, "If I answered, someone would photograph that too. And the lie would be true.", "heavy"),
      bridge="two streets away, a park bench"),
    S("only one person: close-up of {TAKUMI} pressing the phone against his forehead, eyes shut, {PARK}",
      L("takumi", "Sorry. Just a few more days. Hang on, Ruri.", "barely audible")),

    # ---- The turn: Grandpa Shige ----
    S("only two people: {SHIGE} walking slowly up the park path toward {TAKUMI} on the bench, {PARK}, {SPACE}",
      L("shige", "Manager-san. I thought it was you. Nobody else sits like a man guarding a door.", "kind"),
      L("takumi", "Grandpa Shige? What are you doing out here at this hour?", "surprised")),
    S("only two people: {SHIGE} sitting beside {TAKUMI} on the bench, holding out his old film camera, {PARK}, {SPACE}",
      L("shige", "My wife is in that same hospital. Third floor. I visit every Sunday night.", "gentle"),
      L("shige", "I was there, son. I saw her fall. I take pictures of everything. It's a sickness.", "wry")),
    S("close-up of one single glossy photograph lying on a wooden bench under a streetlight, no newspaper, no writing, "
      "the photo shows a man carrying an unconscious young woman with long black hair in both arms, her eyes closed and one arm hanging limp, toward glowing glass doors, a big plain red cross shape glowing above the doors, no signs, no numbers, {PARK}",
      L(N, "The same moment. But not cropped.", "intense"),
      L(N, "The red cross over the door. Her limp arm. And in the corner of the frame...", "intense")),
    S("close-up of the corner of a photograph: a young woman with light-brown hair tied with a pale blue ribbon, "
      "hiding behind a tree, holding up a phone, {PARK}",
      L("takumi", "...Seira.", "stunned"), react="takumi:shock:r"),
    S("only one person: close-up of {SHIGE} taking off his glasses, serious, {PARK}",
      L("shige", "Two hundred and eleven shows, son. I know when a girl is happy on stage. Ruri wasn't happy because "
                 "of the lights.", "gentle"),
      L("shige", "She was happy because you were in the corner.", "warm")),
    S("only one person: close-up of {TAKUMI} standing up from the bench despite his knee, determined, {PARK}",
      L("takumi", "Grandpa Shige. Do you have a ticket for Budokan?", "steady"),
      L("shige", "Row one. Seat one. Since the day it went on sale.", "proud")),
    S("only one person: close-up of {TAKUMI} on the phone under the streetlight, {PARK}",
      L("takumi", "Ruri. It's me. Don't hang up.", "soft"),
      L("ruri", "...You idiot. You absolute idiot. Where are you?", "crying, furious")),
    S("only one person: close-up of {TAKUMI} smiling for the first time in days, {PARK}",
      L("takumi", "Do you still want to sing at the Budokan?", "steady"),
      L("ruri", "...More than anything.", "small")),
    S("only one person: close-up of {RURI} on the floor of her dark apartment with the phone, wiping her eyes, "
      "{RURI_APT}",
      L("ruri", "I can't. If I talk, Kuga goes after Grandma. He said so.", "scared"),
      bridge="on the other end of the line, her apartment"),
    S("only one person: close-up of {TAKUMI} under the streetlight with a dry smile, {PARK}",
      L("takumi", "I asked her this morning. She said, and I quote: tell that man I've survived worse landlords.",
        "amused"),
      L("ruri", "...That sounds exactly like her.", "laughing through tears"),
      bridge="back in the park"),
    S("only one person: close-up of {TAKUMI} serious, {PARK}",
      L("takumi", "Eat something. Sleep. And on Saturday, bring the white dress.", "steady"),
      L("ruri", "I'm suspended, genius. They won't let me in the building.", "sniffling"),
      L("takumi", "Leave the building to me. You just bring your voice.", "calm")),

    # ---- Budokan ----
    S("wide shot of the huge octagonal arena from the stage, thousands of light sticks glowing in the dark, colored "
      "spotlights, nobody on the stage yet, {ARENA}",
      L(N, "Six days later. The Budokan. Fourteen thousand people.", "big"),
      L(N, "And the center was supposed to be Seira.", "dark"), bridge="time card: six days later, the Budokan"),
    S("only two people: {SEIRA_STAGE} on the right in the wings adjusting her microphone, {KUGA} beside her patting "
      "her shoulder, {WINGS}, {SPACE}",
      L("kuga", "Smile wide, center. Crown Star's people are in box seats tonight.", "pleased"),
      L("seira", "I always smile wide, President.", "sweet"), pos="seira:r", bridge="backstage in the wings"),
    S("only two people: {TAKUMI_SUIT} kneeling and tying the white boots of {RURI_STAGE} on the left, by a dark "
      "service door, {WINGS}, {SPACE}",
      L(N, "At the stage door, an old friend from my dancing days owed me one. Two staff passes.", "low"),
      L("ruri", "Double knot.", "nervous"),
      L("takumi", "Double knot. If you fall, it's my fault forever.", "warm"), pos="ruri:l"),
    S("only one person: a sepia memory, {TAKUMI_DANCER} in mid-leap on a big concert stage, {MEMORY}",
      L(N, "Six years ago, I fell on a stage like this. Knee first. I never danced again.", "soft"),
      L(N, "I promised myself that if I ever stood near a stage again, I'd keep someone else on her feet.", "soft"),
      place="MEMORY", bridge="a memory: his last show as a dancer"),
    S("only one person: close-up of {RURI_STAGE} standing backstage behind black curtains, a normal human girl, taking a deep breath, gripping a microphone, "
      "{WINGS}",
      L("ruri", "If this goes wrong, I'll never sing again.", "trembling"),
      L("takumi", "Then sing like it's the last time. You always do anyway.", "steady"),
      bridge="back in the wings, the lights going down"),
    S("wide shot of the arena, {SEIRA_STAGE} alone in the center spotlight on the huge stage about to sing, the sea of "
      "light sticks, {ARENA}",
      L(N, "The intro started. Seira stepped into the center light.", "tense"), bridge="on stage, the show begins"),
    S("wide shot of the arena, {RURI_STAGE} on the left walking out alone onto the stage from the side, the crowd "
      "turning, {SEIRA_STAGE} on the right frozen in the spotlight, {ARENA}",
      L(N, "And then a second spotlight found a girl in white.", "rising"),
      L("staff", "Is that... RURI?!", "shouting from crowd"), pos=RS),
    S("only one person: close-up of {RURI_STAGE} lowering her microphone stand, facing fourteen thousand people, "
      "{ARENA}",
      L("ruri", "I'm sorry. I'm not supposed to be here. I'm suspended. I'll leave after I tell you one thing.",
        "shaking, clear")),
    S("only one person: close-up of {RURI_STAGE} with tears shining, speaking into the microphone, {ARENA}",
      L("ruri", "Every Sunday for five years, I skipped rehearsal. I was at the hospital, holding my grandmother's "
                "hand.", "trembling"),
      L("ruri", "She raised me. She sold her house for my dance shoes. That night in the photo, I fainted at her "
                "hospital door.", "breaking")),
    S("only one person: close-up of {RURI_STAGE} looking toward the wings, {ARENA}",
      L("ruri", "And the man carrying me is the only person who never once asked me to smile for him.", "soft"),
      react="seira:shock:r"),
    S("wide shot of the arena, the giant screen above the stage showing one single photograph of a man carrying a young "
      "woman at night under a small red cross lamp, {SCREEN}, the stage below the screen empty, {ARENA}",
      L(N, "That was my cue. The tech booth put up a photo from row one, seat one.", "intense"),
      L("staff", "That's a hospital! That's a hospital sign!", "crowd")),
    S("only one person: close-up of {SHIGE} in the front row holding up his star fan with both hands, proud, tears in "
      "his eyes, {FRONT_ROW}",
      L("shige", "Two hundred and twelve, Ruri-chan!", "shouting, proud"), bridge="row one, seat one"),
    S("wide shot of the arena, the giant screen showing a close photograph of a young woman with a pale blue ribbon "
      "hiding behind a tree holding up a phone, {SCREEN}, {SEIRA_STAGE} on the right on stage turning pale, {ARENA}",
      L(N, "And then, the corner of the photo.", "cold"),
      L("staff", "Wait. Pale blue ribbon... is that SEIRA?", "crowd, shocked"),
      bridge="back on stage, the next photo"),

    # ---- Seira breaks ----
    S("only two people: {KUGA} storming into the wings, {TAKUMI_SUIT} blocking his way, {WINGS}, {SPACE}",
      L("kuga", "Cut the power! Cut the screen! Nonaka, you are finished in this industry!", "roaring"),
      L("takumi", "I was finished six years ago, President. It turned out fine.", "calm"),
      bridge="in the wings, Kuga arrives"),
    S("only one person: close-up of {KUGA} red-faced with his tie crooked, {WINGS}",
      L("kuga", "An old man's photo? I have six lawyers!", "spitting"),
      L("takumi", "You also have fourteen thousand witnesses. And Crown Star in the box seats.", "quiet")),
    S("only one person: close-up of {SEIRA_STAGE} on stage gripping her microphone, mascara running, {ARENA}",
      L("seira", "He told me to. He promised me the center. Five years in her shadow, and he promised me.",
        "breaking"), bridge="on stage, Seira"),
    S("only one person: close-up of {SEIRA_STAGE} holding up her phone to the microphone, defiant through tears, "
      "{ARENA}",
      L("seira", "I'm not going down alone. I kept his voice message. For insurance.", "shaking, bitter"),
      L("kuga", "...Post it at midnight, Seira. Her contract opens, Crown Star pays, and the center is yours.",
        "recorded, tinny")),
    S("wide shot of the arena, fourteen thousand people on their feet in shock, light sticks frozen in the air, the "
      "stage bright, {ARENA}",
      L(N, "Fourteen thousand people heard it. So did the men from Crown Star in the box seats.", "heavy")),
    S("only two people: {SEIRA_STAGE} on the right sobbing, {KUGA} in the wings in front of a dark curtain shouting "
      "at her, {WINGS}, {SPACE}",
      L("seira", "You PROMISED me center!", "screaming"),
      L("kuga", "I promise everyone center! That's what center is for!", "snapping"), pos="seira:r",
      bridge="in the wings, the two of them face off"),
    S("only one man in a suit: {KUGA} walking alone down a backstage corridor with his head down, his tie crooked, "
      "a gray-haired man in a navy suit, crew in black far away in the background, {WINGS}, {SPACE}",
      L(N, "The Crown Star people left before the second song. The board of the agency met at midnight.", "dry"),
      L(N, "By morning, President Kuga wasn't a president anymore.", "dry")),
    S("only two people: {RURI_STAGE} on the left and {SEIRA_STAGE} on the right face to face on the bright stage, "
      "Seira crying, {ARENA}, {SPACE}",
      L("ruri", "When Grandma got sick the first time, you were the one I called. You held my hand all night.",
        "quiet, hurt"),
      L("seira", "And the next morning you got center. Again. Do you know what it's like being the nice one?",
        "sobbing"), pos=RS, bridge="back on stage, the two of them alone in the light"),
    S("only one person: close-up of {RURI_STAGE} with a sad steady look, {ARENA}",
      L("ruri", "No. I'm the brat. Everybody knows that.", "small laugh"),
      L("ruri", "But I never sold you, Seira. Not once.", "soft")),
    S("only one person: close-up of {SEIRA_STAGE} lowering her microphone, broken, {ARENA}",
      L("seira", "...I'm sorry. I'm so sorry, Ruri.", "broken")),

    # ---- The show goes on ----
    S("only one person: close-up of {RURI_STAGE} looking out at the crowd, wiping her eyes, {ARENA}",
      L("ruri", "I'm still suspended. So I'll just sing one song. As a fan.", "shaky laugh"),
      L("staff", "ONE MORE! RURI! RURI!", "crowd chanting"), bridge="back on stage, the crowd chanting"),
    S("wide shot of the arena, {RURI_STAGE} singing in a single white spotlight, the whole crowd waving light sticks "
      "in white, {ARENA}",
      L(N, "She sang the song from her debut. The one she sang to her grandmother on the phone every Sunday.", "warm"),
      L("takumi", "Fourteen thousand white lights. Look at that, Ruri.", "whisper, to himself")),
    S("only two people: {RURI_STAGE} on the left running off the stage into the wings into the arms of {TAKUMI_SUIT}, "
      "hugging him tightly, her face hidden in his shoulder, {WINGS}, {SPACE}",
      L("ruri", "My knot held.", "laughing and crying"),
      L("takumi", "Double knot.", "smiling"), pos="ruri:l", bridge="after the song, the wings"),

    # ---- Three months later ----
    S("wide shot of a tiny new office with one desk and cardboard boxes, {TAKUMI} sitting at the desk, {RURI} on the "
      "left signing a document on the desk, morning light, {OFFICE}, {SPACE}",
      L(N, "Three months later. Nonaka Office. One desk. One talent. One very old thermos.", "warm"),
      L("ruri", "There. Signed. Ten years. Now you can never quit.", "smug"), pos="ruri:l",
      bridge="time card: three months later, his new office"),
    S("only one person: close-up of {TAKUMI} leaning back in his chair with a dry smile, {OFFICE}",
      L("takumi", "Ruri. I'm the president now. I'm the one who can't be quit.", "dry")),
    S("only one person: close-up of {RURI} leaning over the desk, pouting and blushing, {OFFICE}",
      L("ruri", "...Then you're not allowed to fire me either. That's fair.", "bratty, shy"),
      L("ruri", "And Sundays are still Grandma's. Put it in the contract.", "softer")),
    S("only two people: {FUMI} wearing a lilac cardigan instead of a gown, sitting in a wheelchair by the office "
      "window, {SHIGE} beside her holding his camera, both laughing, {OFFICE}, {SPACE}",
      L(N, "Grandma Fumi came home in spring. She comes to every show now. Row one, seat two.", "warm"),
      L("shige", "Two hundred and forty, Fumi-san. Your granddaughter has terrible taste in managers.", "teasing"),
      L("fumi", "Terrible tea, too. She drinks all of it.", "laughing")),
    S("close-up of a dented silver thermos and two paper cups on a small desk in morning sunlight, no faces, {OFFICE}",
      L("ruri", "Too hot. Too sweet. Too ginger.", "fond"),
      L("takumi", "You drank all of it.", "warm")),
    S("only two people: {TAKUMI} kneeling and tying the white boots of {RURI_STAGE} on the left before a show, both "
      "smiling, {WINGS}, {SPACE}",
      L(N, "Before every show, I still tie her boots.", "soft"),
      L("ruri", "Hey, Takumi. When I'm thirty and retired... who ties my shoes then?", "shy, looking away"),
      L("takumi", "Same guy. Double knot.", "warm"), pos="ruri:l", bridge="that night, before her comeback show"),
    S("only one person: close-up of {RURI_STAGE} with soft pink blushing cheeks and a wide embarrassed grin, {WINGS}",
      L("ruri", "...That sounded like a proposal, President.", "flustered, delighted"),
      L("takumi", "It's a work schedule.", "deadpan")),

    # ---- Episode 2 door ----
    S("only one person: a tall woman in a dark suit and sunglasses standing at the back of a dark arena, holding an "
      "old photograph, {FRONT_ROW}",
      L(N, "And at the back of the hall that night, someone was watching me. Not Ruri. Me.", "mysterious"),
      bridge="that night, the back of the arena"),
    S("close-up of an old photograph in a gloved hand: a young male dancer in a black costume with a silver jacket "
      "mid-leap on a big stage, no text, {FRONT_ROW}",
      L("staff", "Takumi Nonaka. Twenty-one. The best dancer this country ever lost.", "cool, interested"),
      L("staff", "Let's see if he can still jump.", "smiling")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "Row one, seat one! Grandpa Shige is the real hero!", "teary, excited"),
      L("host", "And I will not be taking questions!", "teary, excited"), pos="host:br", place="HOST",
      bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "Who's the woman with the photo? Comment OSHI for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACE_DESC = {"ruri": f"Ruri ({RURI_FACE}, wearing an oversized white hoodie)"}  # no skirt, so she is drawn head and shoulders
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing below the chest, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("I Tried to Quit as Manager of Japan's Brattiest Idol... She Tore Up My Resignation, Then Someone "
              "Leaked a Fake Scandal Photo of Us | Manga Dub"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "takumi", "ruri", "seira", "kuga", "kyosuke", "shige", "fumi", "guest",
                             "staff"]},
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
