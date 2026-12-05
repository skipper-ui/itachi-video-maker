"""Builds script.json for HISHO ("assistant"), an ~11-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/hisho/build.py
Original story and characters (PITCHES.md #20, rebuilt on the panel craft in REFERENCE.md). Storyboard: SCRIPT.md;
characters: CHARACTERS.md. Itsuki Morikawa (27), a makeup artist hired by Rouge Lune Cosmetics for its spring
campaign, between two directors fighting for the Vice President's chair: ice-cold Mizuki Shirasagi and fiery Akane
Kagura. The president's nephew Kensuke tries to bribe him with a burn cream, steals the two lipsticks Itsuki mixed
for them, sells both campaigns to a rival and smears each woman's color on the other's stolen files. The card lock on
the makeup-room door and the receipt in the jar's pharmacy bag give him away at the launch.
Adult cast only (25-66). Spicy but YouTube-safe: the closeness is in the makeup scenes and the jealousy, no kisses,
Itsuki stays loyal. Fixed sides: Mizuki always on the left of the frame, Akane always on the right.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

ITSUKI_FACE = ("a slim 27-year-old Japanese man with soft messy dark brown hair falling over his forehead, gentle dark "
               "eyes and a small silver stud earring in one ear")
MIZUKI_FACE = ("a cool elegant 31-year-old Japanese woman with glossy black hair in a smooth elegant high chignon held "
               "with a silver hairpin, a few loose strands framing her face, "
               "sharp dark eyes, thin elegant eyebrows, plum lipstick and small diamond stud earrings")
AKANE_FACE = ("a vivid 30-year-old Japanese woman with big voluminous wavy dark-red curls past her shoulders, bright "
              "amber eyes, orange-red lipstick and gold hoop earrings")
KENSUKE_FACE = ("a 34-year-old Japanese man with slicked-back black hair, narrow eyes and a thin charming smile")
C = {
    "ITSUKI": (f"Itsuki ({ITSUKI_FACE}, wearing a black shirt with the sleeves rolled up and a black leather belt full "
               "of makeup brushes around his waist)"),
    "MIZUKI": (f"Mizuki ({MIZUKI_FACE}, wearing a fitted white suit jacket, a white pencil skirt, a white silk blouse "
               "buttoned high and a slim silver watch)"),
    "MIZUKI_BARE": (f"Mizuki ({MIZUKI_FACE.replace('in a smooth elegant high chignon held with a silver hairpin, a few loose strands framing her face', 'let down, long and loose past her shoulders').replace(', plum lipstick', ', no makeup at all')}, "
                    "wearing her white suit jacket and white blouse)"),
    "AKANE": (f"Akane ({AKANE_FACE}, wearing a red blazer over a black high-neck top and black fitted trousers)"),
    "KENSUKE": (f"Kensuke ({KENSUKE_FACE}, wearing a navy three-piece suit, a lavender tie and a gold watch)"),
    "PRESIDENT": ("the president (a stern 66-year-old Japanese man, mostly bald with short gray hair at the sides, thick "
                  "gray eyebrows, wearing a charcoal suit)"),
    "SEIRA": ("Seira (a confident 25-year-old Japanese woman with long straight light-brown hair, sunglasses pushed up "
              "on her head, wearing a cream trench coat)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "MAKEUP": ("in a small bright makeup room with a big mirror framed by round light bulbs, a makeup chair, a table "
               "covered with brushes, palettes and lipsticks"),
    "CEO": "in a tall modern CEO office at the top of a tower, a big desk, floor-to-ceiling windows over Tokyo",
    "CORRIDOR": "in a sleek empty office corridor with glass walls and a small side table",
    "ELEVATOR": "inside a mirrored office elevator",
    "CAFETERIA": "in a bright staff cafeteria with a glass wall looking onto the corridor",
    "KENSUKE_OFFICE": "in a dim stylish office at night, a desk, a city view through the window",
    "ROOF": "on the company rooftop at night, a railing, the Tokyo city lights all around",
    "VENDING": "in a dim office corridor at night beside a glowing drinks vending machine",
    "OFFICE_A": "in a modern marketing office at night, a big monitor on the desk",
    "OFFICE_M": "in a cool white minimalist office at night, a big monitor on the desk",
    "GLASS": "in a bright office with a glass-walled meeting room",
    "LAUNCH": ("in a glittering product launch hall, a stage with a podium and a big screen, rows of press with "
               "cameras"),
    "COUNTER": "at a bright department-store cosmetics counter",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Itsuki telling the story (about 15% of the video)
    "itsuki": "cjVigY5qzO86Huf0OWal",     # Eric: gentle, observant
    "mizuki": "Xb7hH8MSUJpSbSDYk0k2",     # Alice: crisp, cool
    "akane": "cgSgspJ2msm6clMCkdW9",      # Jessica: bright, loud, warm
    "kensuke": "iP95p4xoKVk53GoZ742B",    # Chris: easy charm
    "president": "JBFqnCBsd6RMkjVDRZzb",  # George: gruff and fair
    "seira": "pFZP5JQG7iQjIQuC4Bku",      # Lily: the daughter from Paris (episode 2 door)
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["itsuki", "kensuke", "president"]
FEMALE = ["mizuki", "akane", "seira", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "itsuki": "am_michael", "mizuki": "bf_emma", "akane": "af_nicole",
          "kensuke": "am_puck", "president": "bm_george", "seira": "af_bella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on his forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "glare": "glaring with narrowed jealous eyes",
    "frown": "frowning sternly",
}
FACE_KEY = {"itsuki": "ITSUKI", "mizuki": "MIZUKI", "akane": "AKANE", "kensuke": "KENSUKE", "president": "PRESIDENT"}
USED_FACES = set()


def S(image, *lines, pos=None, react=None):
    """One panel. Its lines all play over the same picture (a held shot).
    pos="mizuki:l,akane:r" keeps those speakers' bubbles on that side (default: the emptiest corner).
    react="itsuki:sweat,kensuke:smirk" adds reaction circles (the listener's face at the side of the frame)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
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


MA = "mizuki:l,akane:r"
scenes = [
    # ---- Cold open: the makeup room ----
    S("only two people: {MIZUKI} sitting in the makeup chair on the left with her eyes closed, {ITSUKI} standing behind "
      "her holding a makeup brush near her cheek, their reflections in the big mirror, wide shot, {MAKEUP}",
      L("mizuki", "If you do her face tomorrow, you're fired.", "cold, calm, eyes closed"), pos="mizuki:l"),
    S("only one person: close-up of {ITSUKI}'s face reflected in a lit makeup mirror, his brush frozen in the air, "
      "nervous, {MAKEUP}",
      L("itsuki", "Director Kagura said the exact same thing to me an hour ago.", "nervous, careful")),
    S("only one person: close-up of {MIZUKI} in the makeup chair slowly opening her eyes, cold and sharp, {MAKEUP}",
      L("mizuki", "...", "silent, icy")),
    S("wide shot: {AKANE} leaning in the open doorway on the right with her arms crossed and a confident smirk, {MIZUKI} "
      "in the makeup chair on the left turning her head, {ITSUKI} standing between them holding a brush, {MAKEUP}",
      L("akane", "Because I meant it.", "confident, teasing"), pos="akane:r", react="itsuki:sweat:r"),
    S("close-up of {ITSUKI} in the middle of a lit makeup mirror looking nervous, the reflections of {MIZUKI} on the "
      "left and {AKANE} on the right on either side of him in the mirror, {MAKEUP}",
      L(N, "Two directors. One makeup artist. And one week ago, somebody offered me a million yen to ruin one of "
        "them.", "calm, wry")),

    # ---- One week earlier: the CEO's office ----
    S("wide shot of a tall CEO office: {PRESIDENT} behind his big desk, {MIZUKI} standing on the left, {AKANE} "
      "standing on the right, a young man with a black makeup case standing by the door seen from behind, {CEO}",
      L(N, "My name is Itsuki Morikawa. I do faces. Rouge Lune Cosmetics hired me for one campaign.", "calm, warm"),
      L("president", "Spring launch. Two campaigns, one winner. Whoever wins becomes Vice President.", "gruff, firm")),
    S("only two people: {MIZUKI} on the left and {AKANE} on the right turning to face each other and glaring, sparks "
      "between their eyes, waist up, {CEO}",
      L("mizuki", "Then it's mine.", "cool, certain"), L("akane", "Cute. In your dreams.", "sharp, grinning"), pos=MA),
    S("only one person: {KENSUKE} leaning by the window holding a glass of water, a thin charming smile, {CEO}",
      L("kensuke", "Good luck, ladies. May the best face win.", "smooth, amused")),
    S("exactly three people, each one only once: {MIZUKI} walking toward the door on the left with her black hair up in "
      "a high chignon, {AKANE} walking out on the right, {ITSUKI} by the door glancing uneasily back toward the window, "
      "wide shot, {CEO}",
      L("itsuki", "...Why is he smiling like that?", "under his breath, uneasy"), react="kensuke:smirk:r"),

    # ---- The corridor: the bribe ----
    S("only two people: {KENSUKE} catching up with {ITSUKI} in an empty corridor and throwing a friendly arm around his "
      "shoulders, wide shot, {CORRIDOR}",
      L("kensuke", "Morikawa! A word.", "friendly, too friendly")),
    S("only two people: {KENSUKE} opening a black makeup case on a small side table and looking through the brushes and "
      "palettes, {ITSUKI} watching him uneasily, {CORRIDOR}",
      L("kensuke", "Nice kit. Very... thorough.", "smooth"),
      L("kensuke", "Akane has a press event on Friday. You'll be doing her makeup.", "casual")),
    S("close-up of a man's hand in a navy suit sleeve with a gold watch putting a small white cosmetic jar and a thick "
      "white envelope into an open black makeup case, no faces, {CORRIDOR}",
      L("kensuke", "Use this cream on her. It's just a little... irritating. And this is a million yen.", "low, smiling")),
    S("only one person: close-up of {ITSUKI}, shocked, eyes wide, {CORRIDOR}",
      L("itsuki", "That would burn her skin. In front of the cameras.", "shocked, quiet")),
    S("only two people: {ITSUKI} pushing a thick envelope back into the hands of {KENSUKE} while holding up a small white "
      "jar in a paper pharmacy bag in his other hand, {CORRIDOR}",
      L("itsuki", "Take your money. I'm keeping this.", "firm"), L("kensuke", "Keeping it?", "amused"),
      L("itsuki", "So it doesn't end up in someone else's kit.", "steady")),
    S("only one person: close-up of {KENSUKE} with his smile turning cold, narrow eyes, {CORRIDOR}",
      L("kensuke", "Your contract is three months, Morikawa. Think about who renews it.", "cold, quiet threat")),
    S("close-up of a hand dropping a small white jar inside a paper pharmacy bag with a receipt into the bottom drawer of "
      "an open black makeup case, no faces, warm light",
      L(N, "I keep everything. It's a makeup artist's habit.", "calm")),

    # ---- 8 a.m.: Mizuki ----
    S("only two people: wide shot of the makeup room in the morning, {MIZUKI} walking in, {ITSUKI} laying out brushes "
      "on the table, {MAKEUP}",
      L("mizuki", "You're two minutes early. Good.", "cool, approving")),
    S("only two people: close-up of {ITSUKI}'s hand gently tilting up the chin of {MIZUKI}, her eyes closed, him "
      "studying her face carefully, {MAKEUP}",
      L("itsuki", "Your skin's fine. But you're grinding your teeth. You don't sleep, do you?", "gentle, observant")),
    S("only one person: close-up of {MIZUKI} in the makeup chair opening her eyes in surprise, {MAKEUP}",
      L("mizuki", "...No one has ever noticed that.", "quiet, surprised")),
    S("only two people: {MIZUKI} in the makeup chair and {ITSUKI} behind her reflected in the mirror, Itsuki holding up "
      "an open plum-colored lipstick between them, {MAKEUP}",
      L("itsuki", "I mixed this for you last night. I call it Snow Plum. Cold outside, warm underneath.", "gentle, proud"),
      L("mizuki", "...Warm underneath.", "softly, to herself")),
    S("only one person: close-up of {MIZUKI} looking at her reflection in the lit mirror, plum lipstick, a very small "
      "smile, {MAKEUP}",
      L("mizuki", "Same time tomorrow. Don't you dare be late.", "cool, a hint of warmth"), react="itsuki:smile:r"),

    # ---- 1 p.m.: Akane ----
    S("only one person: close-up of {AKANE} in the makeup chair reflected in the lit mirror, her eyes sharp, looking "
      "down at a lipstick tray, {MAKEUP}",
      L("akane", "Plum. That's new. Who's it for?", "suspicious, sharp")),
    S("only two people: {AKANE} in the makeup chair leaning toward the lipstick tray, {ITSUKI} frozen behind her holding "
      "a brush, {MAKEUP}",
      L("itsuki", "A... client.", "nervous"), L("akane", "A client in a white suit, I bet.", "dry, teasing"),
      react="mizuki:smirk:l"),
    S("close-up of a man's hand opening a lipstick of a deep orange-red color above a table of brushes, no faces, "
      "{MAKEUP}",
      L("itsuki", "And this one's for you. Ember. It burns, but it keeps you warm.", "gentle, smiling")),
    S("only one person: close-up of {AKANE} softening, quiet for once, looking at an orange-red lipstick, {MAKEUP}",
      L("akane", "...", "silent, touched"), L("akane", "Nobody's ever made me anything.", "quiet, surprised")),

    # ---- The elevator ----
    S("exactly three people alone in a mirrored elevator, no one else: {MIZUKI} on the left with glossy black hair in a "
      "high chignon and no red in her hair, {AKANE} on the right with her red curls, {ITSUKI} squeezed in the middle "
      "holding a black makeup case, wide shot, {ELEVATOR}",
      L("mizuki", "Thirty.", "cool"), L("akane", "Thirty-one.", "sharp"), pos=MA),
    S("only one person: close-up of {MIZUKI} glancing sideways with cold eyes, {ELEVATOR}",
      L("mizuki", "...", "silent")),
    S("only one person: extreme close-up of the lips of {AKANE} with orange-red lipstick, a gold hoop earring and red "
      "curls, {ELEVATOR}",
      L("mizuki", "That color's new.", "cold")),
    S("{MIZUKI} on the left and {AKANE} on the right facing each other across {ITSUKI} in the middle of the elevator, "
      "both glaring, {ELEVATOR}",
      L("akane", "Custom-made. Somebody mixed it just for me.", "smug"), L("mizuki", "...Somebody.", "flat"),
      L("akane", "Jealous?", "teasing"), L("mizuki", "Of a lipstick? Please.", "icy"), pos=MA, react="itsuki:sweat:r"),
    S("only one person: close-up of {AKANE} leaning in and staring with wide outraged eyes, {ELEVATOR}",
      L("akane", "Wait. Plum. That's HIS color too, isn't it?", "outraged, realizing")),
    S("close-up of {ITSUKI} in the middle sweating, {MIZUKI} on the left and {AKANE} on the right both slowly turning "
      "their heads toward him, comic anime style, {ELEVATOR}",
      L(N, "Thirty floors. It was the longest ride of my life.", "wry")),

    # ---- Two lunches ----
    S("only one person: {ITSUKI} sitting alone at a table with a sandwich, wide shot, {CAFETERIA}",
      L(N, "Lunch is the only hour of the day that's mine.", "calm")),
    S("two bento boxes landing on a cafeteria table at the same moment, one from a hand in a white suit sleeve on the "
      "left and one from a hand in a red blazer sleeve on the right, {ITSUKI} startled behind the table, {CAFETERIA}",
      L("mizuki", "Lunch.", "flat"), L("akane", "Lunch.", "bright"), pos=MA),
    S("{MIZUKI} sitting on the left and {AKANE} sitting on the right at the cafeteria table, {ITSUKI} between them with "
      "two open bento boxes in front of him, {CAFETERIA}",
      L("mizuki", "I made mine. Balanced. Six hundred calories.", "precise"),
      L("akane", "I made mine too! ...Mostly. The fried chicken's from the convenience store.", "proud, then sheepish"),
      L("mizuki", "Of course it is.", "dry"), L("akane", "At least mine tastes like something.", "snapping"), pos=MA),
    S("only one person: close-up of {ITSUKI} holding two pairs of chopsticks, sweating, comic anime style, {CAFETERIA}",
      L("itsuki", "I'll... eat both. Thank you. Really.", "nervous, polite")),
    S("wide shot from behind the cafeteria table where {MIZUKI}, {ITSUKI} and {AKANE} sit, and through the glass wall "
      "far down the corridor a small figure of a man in a navy suit stepping out of a door and slipping something into "
      "his pocket, {CAFETERIA}",
      L("akane", "So. Which one tasted better?", "sweetly dangerous"), L("mizuki", "Yes. Which one?", "cool"),
      L("itsuki", "They were both perfect.", "cheeks full, muffled"), L("mizuki", "Liar.", "flat"),
      L("akane", "Liar.", "at the same time"), pos=MA),

    # ---- Meanwhile: Kensuke's office ----
    S("close-up of a small clear plastic bag on a dark desk holding two lipstick testers, one plum and one orange-red, "
      "no people, dim light",
      L(N, "What I didn't know was that someone had just visited my makeup room.", "low, ominous")),
    S("only one person: {KENSUKE} standing at the window on the phone, smiling, a small plastic bag on the desk, "
      "{KENSUKE_OFFICE}",
      L("kensuke", "Mr. Daimon. Both campaigns, the night before launch. Photos, formulas, everything.", "smooth"),
      L("kensuke", "And I've got a little something that will make them blame each other. They already hate each "
        "other. I'm just... helping.", "amused")),
    S("close-up of a framed photo on a dark desk: a stern bald older man in a suit standing beside a young boy who looks "
      "up at him, the man not looking at the boy, no other people, dim light",
      L("kensuke", "Vice President. Then you'll finally look at me, Uncle.", "quiet, bitter")),

    # ---- The rooftop: Mizuki without makeup ----
    S("wide shot of the rooftop at night: {MIZUKI_BARE} alone at the railing with her long black hair down, {ITSUKI} "
      "coming through the rooftop door with a black makeup case, {ROOF}",
      L("itsuki", "Director? You missed your evening touch-up, so I...", "hesitant")),
    S("only one person: close-up of {MIZUKI_BARE} turning, startled, raising a hand to hide her face, her long hair "
      "blowing in the wind, {ROOF}",
      L("mizuki", "Don't look at me.", "startled, vulnerable")),
    S("only two people: {ITSUKI} setting his makeup case down and staying a few steps away from {MIZUKI_BARE} at the "
      "railing, the city lights behind them, {ROOF}",
      L("itsuki", "I've seen a thousand faces. Yours is a good one.", "gentle"),
      L("mizuki", "My mother used to say my face was the only thing I had. So I made it perfect. Every day. For "
        "twenty years.", "quiet, bitter")),
    S("only one person: close-up of {ITSUKI} with a gentle sincere face, night, {ROOF}",
      L("itsuki", "You're more than a face. I'd know. I do faces.", "gentle, sincere")),
    S("only one person: close-up of {MIZUKI_BARE} with a small surprised laugh and one tear on her cheek, {ROOF}",
      L("mizuki", "...That's the stupidest, kindest thing anyone has ever said to me.", "laughing softly, teary")),
    S("only two people: {MIZUKI_BARE} lowering her hand and looking at {ITSUKI}, a soft moment, {ROOF}",
      L("mizuki", "Don't tell Kagura you saw me like this.", "soft, wry"),
      L("itsuki", "I'm a makeup artist. Keeping secrets is half the job.", "smiling")),

    # ---- The vending machine: Akane ----
    S("only two people: wide shot of {AKANE} leaning on a glowing drinks vending machine holding two cans, {ITSUKI} "
      "walking in from the left, {VENDING}",
      L("akane", "There you are. I bought you a coffee an hour ago. It's warm now. Not hot. Warm.", "annoyed, pouting")),
    S("only two people: {ITSUKI} and {AKANE} standing side by side at the glowing vending machine, {VENDING}",
      L("akane", "You were with her, weren't you?", "flat"), L("itsuki", "She needed a touch-up.", "careful"),
      L("akane", "At nine p.m.?", "skeptical"), L("itsuki", "...A long touch-up.", "sheepish"), pos="akane:r"),
    S("only one person: close-up of {AKANE} looking down at the can in her hands, quiet, {VENDING}",
      L("akane", "Everyone always picks the cool, quiet one. I'm just... loud.", "small, quiet"),
      L("akane", "I grew up with four brothers. If I didn't shout, nobody heard me at dinner. I never learned to stop.",
        "wry, a little sad")),
    S("only one person: close-up of {ITSUKI} looking at her kindly, {VENDING}",
      L("itsuki", "I hear you. Even when you're quiet. Like now.", "soft")),
    S("only one person: close-up of {AKANE} blushing hard and glaring, comic anime style, {VENDING}",
      L("akane", "...Shut up. Drink your warm coffee.", "flustered")),
    S("close-up of a smartphone lying on top of a glowing vending machine, its screen lit up with a notification, no "
      "people, night",
      L("akane", "...What?", "alarmed")),

    # ---- The leak ----
    S("{AKANE} with her red curls at the center, crowded around a big monitor with three marketing staff (two young men "
      "in white shirts and a young woman with short black hair), the monitor showing a website with glamorous cosmetics "
      "ads, all shocked, only one red-haired woman, {OFFICE_A}",
      L("akane", "That's our campaign. Our photos. Our formula. On Daimon's website.", "furious, shaking")),
    S("close-up of printed documents on a desk with a smear of plum-colored lipstick on the corner, no people, "
      "{OFFICE_A}",
      L("akane", "...Plum.", "low, stunned"), react="akane:shock:r"),
    S("only one person: {MIZUKI} at her desk staring at a big monitor showing a website with cosmetics ads, cold fury, "
      "{OFFICE_M}",
      L("mizuki", "My campaign. All of it.", "cold, quiet")),
    S("close-up of printed documents on a white desk with a short waxy swipe of orange lipstick on the corner, clearly a "
      "lipstick mark, a dry crayon-like streak, not a liquid stain, no people, {OFFICE_M}",
      L("mizuki", "...Ember.", "icy"), react="mizuki:shock:l"),
    S("only two people: {KENSUKE} leaning into an office doorway with a sad sympathetic face, {AKANE} at her desk "
      "looking up, {OFFICE_A}",
      L("kensuke", "I'm so sorry, Akane. I saw Mizuki near your office last night. I'm just saying.", "soft, sympathetic")),
    S("only two people: {KENSUKE} leaning into an office doorway with a sad sympathetic face, {MIZUKI} at her desk "
      "looking up, {OFFICE_M}",
      L("kensuke", "Mizuki, Akane was asking all about your files yesterday. I thought you should know.",
        "soft, sympathetic")),
    S("only one person: {KENSUKE} walking away down a dark corridor, his smile coming back, {CORRIDOR}",
      L("kensuke", "Fight, ladies. Fight.", "whispering, gleeful")),

    # ---- The glass wall ----
    S("only two people: {MIZUKI} on the left and {AKANE} on the right on opposite sides of a glass wall, both slamming "
      "their palms on the glass at the same moment, furious, {GLASS}",
      L("mizuki", "You sold my campaign.", "cold, furious"),
      L("akane", "YOU sold mine! Your lipstick is all over my files!", "shouting"),
      L("mizuki", "And yours is all over mine.", "icy"), pos=MA),
    S("{ITSUKI} in his black shirt with the brush belt running in between {MIZUKI} in her white suit on the left and "
      "{AKANE} in her red blazer on the right, by the glass wall, the man wears black, the woman on the left wears white, "
      "{GLASS}",
      L("itsuki", "Stop! Both of you!", "shouting")),
    S("{MIZUKI} on the left and {AKANE} on the right turning on {ITSUKI} in the middle, {GLASS}",
      L("mizuki", "Morikawa. Who did you give my color to?", "cold"), L("akane", "And mine?", "sharp"),
      L("itsuki", "No one. There's one of each. I made them by hand.", "earnest"), pos=MA),
    S("only two people: close-up of {MIZUKI} on the left and {AKANE} on the right, both cold and suspicious, {GLASS}",
      L("mizuki", "Then one of us is lying.", "cold"), L("akane", "Or he is.", "cold"), pos=MA),
    S("only one person: close-up of {ITSUKI}, hurt but steady, {GLASS}",
      L("itsuki", "Give me until the launch. Please.", "steady"), L("mizuki", "Until the launch.", "cold"),
      L("akane", "Then you pick a side.", "hard"), react="kensuke:smirk:r"),

    # ---- The makeup room: the empty slots ----
    S("only one person: {ITSUKI} alone opening his black makeup case on the table under the mirror lights, wide shot, "
      "{MAKEUP}",
      L(N, "Two lipsticks. One of each. I made them myself.", "quiet")),
    S("close-up of an open lipstick tray in a makeup case: a neat row of eight lipsticks with two clearly empty slots in "
      "the middle of the row, the two dark gaps very visible, no people, {MAKEUP}",
      L("itsuki", "The testers... are gone.", "stunned, quiet")),
    S("only one person: close-up of {ITSUKI} looking up at the door, thinking hard, {MAKEUP}",
      L("itsuki", "This room has a card lock. Who's been in here?", "focused")),
    S("close-up of a small glowing digital card-lock screen beside a door, no people",
      L("itsuki", "The door log. Tuesday, twelve forty... K. Ogata. I was eating two lunches.", "slowly, realizing")),
    S("close-up of the bottom drawer of a black makeup case opening, a small white jar inside a paper pharmacy bag with "
      "a receipt sticking out, no people",
      L("itsuki", "And I kept everything. Even the receipt. With his name on it.", "quiet, determined")),

    # ---- One room, two directors ----
    S("wide shot of the makeup room: {MIZUKI} sitting in a chair on the left, {AKANE} sitting in a chair on the right, "
      "{ITSUKI} standing between them with his black makeup case open, {MAKEUP}",
      L("mizuki", "You have five minutes.", "cold"), L("akane", "Three.", "sharp"), pos=MA),
    S("close-up of an open lipstick tray in a black makeup case with two empty slots, no people, {MAKEUP}",
      L("itsuki", "Both testers vanished on Tuesday at twelve forty. While you two were feeding me.", "calm")),
    S("close-up of a small glowing digital card-lock screen beside a door, no people",
      L("itsuki", "And the door remembers who came in. Kensuke Ogata.", "calm"),
      L("mizuki", "...Kensuke.", "stunned"), L("akane", "That smiling snake.", "furious"),
      react="mizuki:shock:l,akane:shock:r"),
    S("only two people: {ITSUKI} placing a small white jar on the table in front of {AKANE}, {MAKEUP}",
      L("itsuki", "On my first day he offered me a million yen to put this on your face before your press event, "
        "Director Kagura. It burns.", "quiet")),
    S("only one person: close-up of {AKANE} looking up from a small white jar, moved, {MAKEUP}",
      L("akane", "You said no to a million yen? For me?", "stunned"),
      L("itsuki", "For your face. It's a good one.", "gentle")),
    S("only one person: close-up of {MIZUKI} narrowing her eyes, dry, {MAKEUP}",
      L("mizuki", "He says that to everyone.", "dry"), react="itsuki:sweat:r"),
    S("only two people: {MIZUKI} on the left and {AKANE} on the right facing each other, not glaring for once, small "
      "reluctant smiles, {MAKEUP}",
      L("akane", "I still don't like your white suits.", "grudging"), L("mizuki", "I still don't like your volume.", "dry"),
      L("akane", "Truce?", "holding out a hand"), L("mizuki", "Until he's gone.", "taking it"), pos=MA),
    S("only one person: close-up of {ITSUKI}, determined, {MAKEUP}",
      L("itsuki", "Then let's give him the stage he wants.", "determined")),

    # ---- The launch ----
    S("wide shot of a launch hall: {KENSUKE} at the podium on stage speaking into a microphone, press with cameras in "
      "rows, {LAUNCH}",
      L("kensuke", "Before we begin, some sad news. Both of our directors' campaigns were leaked to a rival.", "grave, performing"),
      L("kensuke", "And each of them left her lipstick on the other's files.", "sorrowful, performing")),
    S("only one person: {KENSUKE} on stage holding up two printed documents, each with one small swipe of lipstick in "
      "the corner, a purple lipstick mark on one and an orange lipstick mark on the other, no fruit, no red drops or "
      "splatter, {LAUNCH}",
      L("kensuke", "Tragic. Clearly, neither of them can be trusted with this company.", "smooth"),
      react="president:frown:l"),
    S("{ITSUKI} walking down the aisle of the launch hall with {MIZUKI} on his left and {AKANE} on his right, all three "
      "determined, press cameras turning, {LAUNCH}",
      L(N, "For the first time, I did both of their faces in the same room.", "proud, calm")),
    S("only one person: close-up of {KENSUKE} at the podium, his smile cracking, {LAUNCH}",
      L("kensuke", "...What are you doing here?", "thrown")),
    S("only two people: {ITSUKI} at the microphone on stage, {KENSUKE} stiff beside him, {LAUNCH}",
      L("itsuki", "Those two colors exist in exactly one kit. Mine. The testers were taken from my room on Tuesday at "
        "twelve forty.", "calm, clear")),
    S("wide shot of a big screen behind a stage showing a door security log, the press audience gasping, {LAUNCH}",
      L("itsuki", "The door remembers who opened it. Kensuke Ogata.", "calm"), react="president:shock:l"),
    S("close-up of a small white jar and a pharmacy receipt set down on a podium beside a microphone, no faces, {LAUNCH}",
      L("itsuki", "And on my first day, Mr. Ogata gave me this and a million yen to burn Director Kagura's face. The "
        "receipt is still in the bag. His name is on it.", "steady")),
    S("only two people: {MIZUKI} on the left and {AKANE} on the right stepping up to the podium, Mizuki holding her "
      "phone, {LAUNCH}",
      L("mizuki", "Daimon Beauty just pulled our campaigns from their site.", "cool"),
      L("akane", "Turns out they don't like buying stolen goods in front of the press.", "sharp, satisfied"), pos=MA),
    S("only one person: close-up of {PRESIDENT} standing up in the front row, stern, {LAUNCH}",
      L("president", "Kensuke. Is this true?", "grave")),
    S("only one person: close-up of {KENSUKE}, his face falling apart, eyes wet, {LAUNCH}",
      L("kensuke", "You never once looked at me the way you look at them, Uncle. I just wanted the chair.",
        "breaking, bitter")),
    S("only one person: close-up of {PRESIDENT}, stern and sad, {LAUNCH}",
      L("president", "A chair isn't a face you can paint on, Kensuke. You have to earn it. Clear your desk.", "stern, sad")),
    S("only two people: {MIZUKI} on the left and {AKANE} on the right at the front of the stage smiling, the big screen "
      "behind them showing a glamorous ad of the two women side by side, {LAUNCH}",
      L("mizuki", "Rouge Lune's spring campaign...", "proud"), L("akane", "...is Two Faces.", "proud, bright"), pos=MA,
      react="itsuki:smile:r"),

    # ---- Epilogue ----
    S("a bright department-store cosmetics counter with a big poster of {MIZUKI} and {AKANE} side by side, a queue of "
      "happy customers, {COUNTER}",
      L(N, "Two Faces sold out in four days. Daimon Beauty paid us a very large apology.", "warm"),
      L(N, "Kensuke left the company. I hear he's selling lipstick at a counter in Osaka, and he's actually good at "
        "it.", "wry"),
      L(N, "The president gave the Vice President's chair to both of them. My contract was renewed for five years.",
        "warm")),

    # ---- Ending: dinner ----
    S("only two people: wide shot of the makeup room at night, {ITSUKI} packing his black makeup case, {MIZUKI} "
      "standing in the doorway on the left, {MAKEUP}",
      L("mizuki", "Dinner. Tonight. I booked somewhere quiet.", "cool, a little shy"), pos="mizuki:l"),
    S("{AKANE} in her red blazer pushing into the doorway on the right beside {MIZUKI} in her white suit on the left, "
      "the woman on the left wears white and has black hair in a chignon, {ITSUKI} at the table, {MAKEUP}",
      L("akane", "Nope! He's eating with ME. I booked the loud place with karaoke.", "loud, grinning"), pos=MA),
    S("only one person: close-up of {ITSUKI} sweating, comic anime style, {MAKEUP}",
      L("itsuki", "Could I... eat both?", "hopeful, sweating"), L("mizuki", "No.", "flat"),
      L("akane", "NO.", "at the same time"), react="mizuki:glare:l,akane:glare:r"),
    S("close-up of {ITSUKI} in the middle of a lit makeup mirror smiling helplessly, the reflections of {MIZUKI} on the "
      "left and {AKANE} on the right on either side of him in the mirror, {MAKEUP}",
      L(N, "I do faces for a living. I never thought I'd be the one everybody was looking at.", "warm, wry")),

    # ---- Episode 2 door ----
    S("only two people: {PRESIDENT} standing in the makeup-room doorway next to {SEIRA}, who smiles confidently, "
      "{MAKEUP}",
      L("president", "Morikawa. My daughter is back from Paris.", "gruff"),
      L("seira", "I hear you're the best. I want you. Exclusively.", "playful, confident")),
    S("only two people: {MIZUKI} on the left and {AKANE} on the right side by side, both horrified, comic anime style, "
      "{MAKEUP}",
      L("mizuki", "Exclusively?!", "horrified"), L("akane", "EXCLUSIVELY?!", "horrified, louder"), pos=MA),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "Snow Plum or Ember? And now a third lipstick?! Who should Itsuki have dinner with?", "excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "For episode two, comment HISHO!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": "The Two Most Dangerous Women in the Company Both Want Me... and Someone Wants Me to Ruin Them | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "itsuki", "mizuki", "akane", "kensuke", "president", "seira"]},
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
print(f"{len(spec['scenes'])} scenes, {len(lines)} lines, {words} words (~{words / 150:.1f} min of speech), "
      f"~{chars} ElevenLabs characters")
