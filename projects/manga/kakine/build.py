"""Builds script.json for KAKINE ("the hedge"), a ~12-minute "manga dub" love story with a betrayal twist (16:9),
episode 1.

Run: python3 projects/manga/kakine/build.py
Original story and characters (premise from the channel owner). Male lead, told by Kaito. Kaito Saionji (24) and
Ayaka Tojo (24) grew up in two wealthy mansions side by side, with a camellia hedge between the gardens and a gap at
the bottom of it that was their secret door. Their mothers, Kimie Saionji and Sayuri Tojo, have hated each other for
25 years and can't look each other in the eye. At 17, the night Kaito and Ayaka confess under the hedge, the mothers
catch them: the hedge is torn out, a concrete wall goes up and Ayaka is sent to London. Seven years later she comes
home, and Sayuri engages her to Kaito's best friend Sho Kuroda, the son of the lawyer who has served both families
for thirty years.
Twists: (1) the mothers were best friends; Kimie cut the gap in the hedge herself, the year she married in;
(2) 25 years ago Kimie got photos of her husband meeting Sayuri at a hotel, and Sayuri got a cheque "signed" by
Kimie's husband that sank her store's big deal, both brought by the kind lawyer Kuroda; the hotel meetings were her
husband and Sayuri planning Kimie's surprise 20th birthday (the banner is still in his study), and his diary says
the cheque was forged; (3) Kuroda has been robbing both families' accounts for 25 years, which only works while the
mothers never talk; (4) Sho is the one who told the mothers about the gap at 17, and is marrying Ayaka for her
shares. Ayaka records them. At the engagement party Kaito climbs the wall, both mothers face each other, the banner
and the recording end the war; Kuroda is arrested. Kaito proposes in the new hedge.
Episode 2 door: from the police car, Kuroda: "I only kept the fire going. Ask your mothers who burned the old
greenhouse." The two mothers exchange a guilty look.
Everyone in the romance is an adult (24-25); the children appear only in the "seventeen years earlier" flashback.
Clothes always fully covering, the romance wholesome (no kisses).
Format: one illustrated panel per beat, the story told almost entirely in oval speech bubbles (Kaito's thoughts too;
narration only for three short time cards), blue words for male speakers, pink for female ones, every line acted
with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

KAITO_FACE = ("a tall 24-year-old Japanese man with neat short black hair and a soft side fringe, calm warm dark brown "
              "eyes and a kind serious face")
AYAKA_FACE = ("a 24-year-old Japanese woman with long slightly wavy chestnut-brown hair down her back, a red camellia "
              "hairpin, bright hazel eyes and a playful smile")
KIMIE_FACE = ("a beautiful mature Japanese woman in her late thirties with a curvy hourglass figure, black hair in a "
              "neat low bun with a silver hairpin, sharp narrow eyes and a cold elegant face")
SAYURI_FACE = ("a glamorous mature Japanese woman in her late thirties with a curvy hourglass figure, big voluminous "
               "wavy auburn hair, bold red lipstick, large pearl earrings and sunglasses pushed up on her head")
SHO_FACE = ("a 25-year-old Japanese man with neatly styled light brown hair, narrow friendly fox-like eyes and an "
            "easy charming smile")
AYAKA_DRESS = "a long-sleeved high-necked cream blouse and a long navy skirt"
# Fixed character descriptions, repeated in every prompt. The key before "_" names the reference portrait used.
C = {
    "KAITO": f"Kaito ({KAITO_FACE}, wearing a charcoal gray suit with a white shirt and no tie)",
    "KAITO_SUIT": f"Kaito ({KAITO_FACE}, wearing a navy three-piece suit with a dark red tie)",
    "KAITO_HOME": f"Kaito ({KAITO_FACE}, wearing a white knit sweater and dark trousers)",
    "KAITO_TEEN": ("17-year-old Kaito (a slim Japanese teenage boy with neat short black hair and a soft side fringe, "
                   "warm dark brown eyes, wearing a white T-shirt under an open light blue shirt and jeans)"),
    "KAITO_KID": ("7-year-old Kaito (a small Japanese boy with short black hair, big dark brown eyes, wearing a white "
                  "polo shirt and navy shorts)"),
    "AYAKA": f"Ayaka ({AYAKA_FACE}, wearing {AYAKA_DRESS})",
    "AYAKA_COAT": f"Ayaka ({AYAKA_FACE}, wearing a long beige trench coat buttoned up to the neck)",
    "AYAKA_PARTY": (f"Ayaka ({AYAKA_FACE}, her hair up, wearing a pale blue long-sleeved evening gown with a high "
                    "neckline of lace lined with solid pale blue fabric, nothing see-through, covering her chest and shoulders completely)"),
    "AYAKA_GOWN": (f"Ayaka ({AYAKA_FACE}, her hair up, wearing a pale blue long-sleeved evening gown with a high round "
                   "collar, the collar and bodice made of solid opaque pale blue satin embroidered with small pale blue "
                   "flowers, no lace, nothing see-through, covering her chest and shoulders completely)"),
    "AYAKA_TEEN": ("17-year-old Ayaka (a Japanese teenage girl with long chestnut-brown hair and a red camellia "
                   "hairpin, bright hazel eyes, wearing a white long-sleeved summer dress buttoned to the collar and a "
                   "pale yellow cardigan)"),
    "AYAKA_KID": ("7-year-old Ayaka (a small Japanese girl with chestnut-brown pigtails and bright hazel eyes, wearing "
                  "a red dress with a white collar and white knee socks)"),
    "KIMIE": f"Kimie ({KIMIE_FACE}, wearing a fitted dark purple kimono with a white crane pattern, the collar worn elegantly low at the back and slightly open at the front to show her neck and collarbone, a modest neckline)",
    "KIMIE_YOUNG": ("17-year-old Kimie (a Japanese teenage girl with long straight black hair and sharp narrow eyes, "
                    "smiling, wearing a navy sailor school uniform)"),
    "SAYURI": (f"Sayuri ({SAYURI_FACE}, wearing a fitted off-the-shoulder emerald green evening dress with a modest neckline showing her shoulders and collarbone, and a gold shawl draped over her arms)"),
    "SAYURI_YOUNG": ("17-year-old Sayuri (a Japanese teenage girl with big wavy auburn hair and a huge grin, wearing a "
                     "navy sailor school uniform)"),
    "SHO": f"Sho ({SHO_FACE}, wearing a beige suit and a light blue tie)",
    "SHO_TEEN": ("17-year-old Sho (a Japanese teenage boy with light brown hair and narrow fox-like eyes, wearing a "
                 "gray hoodie)"),
    "KURODA": ("Mr. Kuroda (a 58-year-old Japanese lawyer with silver hair combed back, a neat silver mustache and a "
               "gentle grandfatherly smile, wearing a dark three-piece suit with a gold watch chain)"),
    "TOME": ("Tome (a small 70-year-old Japanese housekeeper with gray hair in a bun, a round kind wrinkled face and "
             "sharp twinkling eyes, wearing a plain brown kimono with a white apron)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {HEDGE} etc. in the prompts
P = {
    "HOUSES": ("two large elegant Japanese mansions side by side on a quiet green hillside street in Tokyo, one "
               "traditional with a tiled roof, one Western-style with white walls, gardens behind them"),
    "HEDGE": ("in a beautiful Japanese garden beside a tall thick camellia hedge full of red flowers, a small gap at "
              "the bottom of the hedge, sunny afternoon"),
    "HEDGE_NIGHT": ("in a dark garden beside a tall camellia hedge with red flowers on a summer night, fireworks "
                    "bursting over the city lights in the distance"),
    "WALL": ("in a quiet Japanese garden beside a tall plain gray concrete wall between two mansions, a small drain "
             "gap at the bottom of the wall"),
    "WINDOW": ("at the open window of an elegant bedroom at night, a tall gray wall below and the lit window of the "
               "mansion next door across it"),
    "GREENHOUSE": ("inside an old half-burned glass greenhouse at night, cracked glass panes, blackened wooden beams, "
                   "overgrown green plants, string lights, moonlight"),
    "SAIONJI": ("in an elegant traditional Japanese tatami room with sliding shoji doors, a low table with green tea, "
                "a garden view"),
    "TOJO": "in a lavish Western-style living room with a crystal chandelier, gold furniture and tall windows",
    "GALA": "in a grand hotel ballroom at a charity gala, crystal chandeliers, guests in formal wear",
    "BAR": "in a quiet stylish bar in the evening, warm lights, a long wooden counter, bottles on shelves",
    "KURA": "inside an old Japanese storehouse with wooden shelves, old boxes and dusty beams of sunlight",
    "STUDY": ("in a quiet Western-style study with tall bookshelves, a wooden desk, a green desk lamp and a framed "
              "photo of a gentle man with glasses"),
    "OFFICE": ("in the dim hallway of a modern law office at night, a frosted glass door left slightly open with light "
               "spilling out"),
    "PARTY": ("at an elegant garden party at night in a lavish Western-style garden, glowing lanterns, a small stage, "
              "guests in formal wear, a tall gray wall at the edge of the garden"),
    "DRIVE": "in front of a mansion gate at dawn, a black car with the back door open, gray sky",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
GUESTS = "guests in formal suits and long-sleeved evening dresses"

CAST = {
    "narrator": "bIHbv24MWmeRgasZH58o",   # Will: Kaito telling the story (3 time cards)
    "kaito": "bIHbv24MWmeRgasZH58o",      # Will: young, warm, calm
    "ayaka": "EXAVITQu4vr4xnSDxMaL",      # Sarah: bright, teasing, brave
    "kimie": "Xb7hH8MSUJpSbSDYk0k2",      # Alice: crisp, cold, elegant
    "sayuri": "pFZP5JQG7iQjIQuC4Bku",     # Lily: dramatic, theatrical
    "sho": "iP95p4xoKVk53GoZ742B",        # Chris: easy charm (the best friend)
    "kuroda": "JBFqnCBsd6RMkjVDRZzb",     # George: warm grandfatherly lawyer (until he isn't)
    "tome": "vFLqXa8bgbofGarf6fZh",       # Grandma: the old housekeeper
    "kid_ayaka": "FGY2WhTYpPnrIDTdsKH5",  # Laura: Ayaka at seven
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: a party guest
    "guest2": "XrExE9yKIg1WjnnlVkGX",     # Matilda: a party guest
    "auctioneer": "onwK4e9ZLuTAKqWW03F9", # Daniel: the gala auctioneer
    "officer": "CwhRBWXzGAHq8TQ4Fs17",    # Roger: the police officer
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["kaito", "sho", "kuroda", "guest", "auctioneer", "officer"]
FEMALE = ["ayaka", "kimie", "sayuri", "tome", "kid_ayaka", "guest2", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "kaito": "am_michael", "ayaka": "af_nicole", "kimie": "bf_emma",
          "sayuri": "af_bella", "sho": "am_puck", "kuroda": "bm_george", "tome": "bf_isabella", "kid_ayaka": "af_sky",
          "guest": "am_eric", "guest2": "bf_isabella", "auctioneer": "am_eric", "officer": "bm_lewis", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None, ayaka_face=None):
    """One panel. pos="kimie:l,sayuri:r" puts those speakers' bubbles on that side (default: bottom centre).
    ayaka_face replaces Ayaka's default "playful smile" when the panel needs another expression."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    img = image.format(**C, **P, GUESTS=GUESTS)
    if ayaka_face:
        img = img.replace("bright hazel eyes and a playful smile", "bright hazel eyes and " + ayaka_face)
    sc = {"image": img + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the engagement party ----
    S("only one person: {SAYURI} on a small stage raising a champagne glass with a dazzling smile, {PARTY}",
      L("sayuri", "Thank you all for coming! Tonight, my daughter Ayaka is engaged to Sho Kuroda!",
        "theatrical, proud, loud")),
    S("{AYAKA_PARTY} standing stiffly beside {SHO}, who smiles at the guests, Ayaka looking away from him with sad "
      "eyes and a forced, empty little smile, her hands clenched, {PARTY}",
      L("sho", "I'll make her happy, Mrs. Tojo. I promise.", "smooth, charming"),
      ayaka_face="a sad, unhappy face"),
    S("only one person: {KAITO_SUIT} sitting on top of a tall gray garden wall at night, looking down at a glowing "
      "garden party below with a pained face",
      L("kaito", "My best friend. Engaged to the girl I've loved since I was seven.",
        "thinking, under his breath, bitter")),
    S("{KIMIE} and {TOME} standing on the balcony of a traditional Japanese mansion at night, Kimie frowning toward "
      "the wall next door, Tome smiling",
      L("kimie", "Tome. Why is my son sitting on the wall?", "icy, disbelieving"),
      L("tome", "Love, madam. It makes young men climb things.", "dry, amused")),
    S("{KAITO_SUIT} standing up straight on the grass in the middle of the party, calmly straightening his tie, "
      "{GUESTS} gasping and stepping back, {PARTY}",
      L("kaito", "Sorry to interrupt. I have something to say.", "calm, determined")),
    S("only one person: close-up of {SAYURI} shrieking and pointing, her glass shaking, {PARTY}",
      L("sayuri", "SAIONJI?! Who let a Saionji into my garden?!", "shrieking, outraged")),
    S("only one person: close-up of {AYAKA_PARTY} looking at the viewer with teary eyes and a small brave smile, "
      "{PARTY}",
      L("ayaka", "Kaito... you're late.", "soft, relieved, trembling")),
    S("only one person: {KAITO_SUIT} standing in the lantern light facing the stage, the wall behind him, {PARTY}",
      L("kaito", "To understand how we got here... you have to know about the hedge.",
        "thinking, under his breath, wistful")),

    # ---- The hedge ----
    S("a wide view of {HOUSES}, a tall camellia hedge with red flowers between the two gardens, a sunny afternoon",
      L(N, "Seventeen years earlier.", "calm, warm")),
    S("{KAITO_KID} stuck halfway through a small gap at the bottom of a camellia hedge, {AYAKA_KID} crouching in "
      "front of him holding a round cookie tin, {HEDGE}",
      L("kid_ayaka", "You're stuck.", "little girl, matter-of-fact"),
      L("kaito", "I'm not stuck. I'm... exploring.", "as a small boy, proud, embarrassed")),
    S("{AYAKA_KID} pulling {KAITO_KID} out of the hedge by both hands, both covered in leaves and laughing, {HEDGE}",
      L("kid_ayaka", "I'm Ayaka. This gap is mine. If you use it, you pay a toll.", "little girl, bossy, giggling"),
      L("kaito", "...A toll?", "as a small boy, worried")),
    S("only one person: {AYAKA_KID} holding up one finger with a serious face, {HEDGE}",
      L("kid_ayaka", "One cookie. Every day.", "little girl, very serious")),
    S("{KAITO_KID} and {AYAKA_KID} sitting inside the hedge gap sharing cookies from a round tin, drawings on paper "
      "between them, {HEDGE}",
      L("kaito", "So every day after school, I paid the toll. We called the cookie tin our post office.",
        "thinking, under his breath, fond")),
    S("{AYAKA_KID} whispering behind her hand to {KAITO_KID}, both giggling, {HEDGE}",
      L("kid_ayaka", "Mama says your mama is a snake in a kimono.", "little girl, whispering, giggling"),
      L("kaito", "Mine says yours is a peacock with a credit card.", "as a small boy, whispering, giggling")),
    S("only one person: {AYAKA_KID} proudly holding out a little ring made from a camellia stem and a red flower, "
      "{HEDGE}",
      L("kid_ayaka", "When we grow up, we'll get married. Right here in the hedge!", "little girl, beaming")),
    S("{KAITO_KID} looking doubtfully at the small gap in the hedge while {AYAKA_KID} puts the flower ring on his "
      "finger, {HEDGE}",
      L("kaito", "In the hedge? There's no room.", "as a small boy, doubtful"),
      L("kid_ayaka", "Then we'll MAKE room!", "little girl, determined")),
    S("only one person: {KAITO_KID} smiling shyly at the flower ring on his finger, red petals falling, {HEDGE}",
      L("kaito", "I said yes. I was seven. I meant it.", "thinking, under his breath, tender")),

    # ---- The fireworks ----
    S("{KAITO_TEEN} and {AYAKA_TEEN} sitting side by side inside the gap of the camellia hedge, watching fireworks "
      "far away, {HEDGE_NIGHT}",
      L(N, "Ten years later.", "calm")),
    S("{AYAKA_TEEN} glancing nervously toward the mansions while {KAITO_TEEN} smiles, {HEDGE_NIGHT}",
      L("ayaka", "Kaito... if our mothers ever find out about this gap...", "whispering, worried"),
      L("kaito", "They won't. Only Sho knows about it.", "reassuring")),
    S("only one person: close-up of {AYAKA_TEEN} blushing deeply, fireworks reflected in her eyes, {HEDGE_NIGHT}",
      L("ayaka", "Then... I'll say it first. I like you. I always have.", "shy, brave, soft")),
    S("{KAITO_TEEN} and {AYAKA_TEEN} holding hands and both blushing, fireworks behind them, {HEDGE_NIGHT}",
      L("kaito", "That's not fair. I was going to say it first.", "flustered, smiling")),
    S("bright flashlight beams suddenly hitting {KAITO_TEEN} and {AYAKA_TEEN}, both frozen in shock, still holding "
      "hands, {HEDGE_NIGHT}",
      L("kimie", "KAITO. Step away from that girl.", "icy, furious, off-screen")),
    S("{SAYURI} in a silk robe over pajamas pointing a flashlight through the hedge, furious, {HEDGE_NIGHT}",
      L("sayuri", "Ayaka! Get away from the Saionji boy this instant!", "shrieking")),
    S("{KIMIE} and {SAYURI} on either side of the camellia hedge, glaring at each other with flashlights, "
      "{HEDGE_NIGHT}",
      L("sayuri", "Your son has been sneaking into my garden for TEN YEARS?!", "outraged"),
      L("kimie", "Your daughter has been luring him for ten years.", "cold, cutting"),
      pos="sayuri:r,kimie:l"),
    S("workers tearing out the camellia hedge with machines, red flowers scattered on the ground, {KAITO_TEEN} "
      "watching from the garden, gray morning",
      L("kaito", "The next morning, they tore out the hedge.", "thinking, under his breath, numb")),
    S("workers building a tall plain gray concrete wall between the two gardens, cement mixers, gray sky",
      L("kaito", "And they built a wall.", "thinking, under his breath, hollow")),
    S("{AYAKA_TEEN} in the back seat of a black car pressing her hand against the window, crying, {SAYURI} beside "
      "her looking away, {DRIVE}",
      L("sayuri", "London. Boarding school. You'll forget him.", "firm, cold"),
      L("ayaka", "Never.", "crying, defiant")),
    S("{SHO_TEEN} putting a hand on the shoulder of {KAITO_TEEN} beside the new gray wall, both sad, {WALL}",
      L("sho", "I'm sorry, Kaito. Who could've told them?", "sympathetic, gentle"),
      L("kaito", "I don't know. But one day I'll find out.", "quiet, hurt")),

    # ---- She comes home ----
    S("only one person: {KAITO_HOME} at his bedroom window at night looking up in surprise as a light turns on in "
      "the window across the wall, {WINDOW}",
      L(N, "Seven years later.", "calm"),
      L("kaito", "That window... it's been dark for seven years.", "thinking, under his breath, stunned")),
    S("only one person: {AYAKA} standing behind the glass of her lit bedroom window at night, holding up a sketchbook "
      "page and smiling, seen from outside the house",
      L("ayaka", "Still awake?", "whispering, teasing")),
    S("only one person: {KAITO_HOME} grinning and holding up a notebook page at his window, {WINDOW}",
      L("kaito", "You're back.", "breathless, happy")),
    S("only one person: {AYAKA} leaning on her windowsill with her chin in her hand, smiling, seen from the window "
      "opposite at night",
      L("ayaka", "Seven years. Did you miss me?", "playful")),
    S("only one person: {KAITO_HOME} holding up a notebook with a serious face, {WINDOW}",
      L("kaito", "...Every single day.", "quiet, sincere")),
    S("only one person: {AYAKA} hiding her blushing face behind her sketchbook, only her eyes showing, seen from the "
      "window opposite at night",
      L("ayaka", "...Idiot. You can't just say that.", "muffled, flustered, happy")),
    S("{KAITO_HOME} crouching by a small drain gap at the bottom of the gray wall, pulling out an old round cookie "
      "tin, {WALL}",
      L("kaito", "The next morning, the old cookie tin was waiting in the gap under the wall.",
        "thinking, under his breath, warm")),
    S("close-up of hands opening an old round cookie tin, inside a dried camellia flower ring on a folded piece of "
      "paper, morning light",
      L("kaito", "She kept it. All this time.", "thinking, under his breath, moved")),
    S("{KAITO} and {AYAKA_COAT} meeting secretly inside an old half-burned greenhouse, Ayaka smiling, {GREENHOUSE}",
      L("ayaka", "Nobody comes to the old greenhouse. It burned down before we were born.", "whispering, excited"),
      L("kaito", "Perfect. Our mothers have spies everywhere else.", "dry, amused")),
    S("{AYAKA_COAT} sighing and sitting on an old wooden bench, {KAITO} beside her, {GREENHOUSE}",
      L("ayaka", "Mama wants me married by summer. To 'a sensible man'.", "tired, mocking her mother"),
      L("kaito", "My mother put eleven marriage interview photos on my desk this morning.", "flat")),
    S("only one person: {AYAKA_COAT} turning to him with narrowed jealous eyes and puffed cheeks, {GREENHOUSE}",
      L("ayaka", "Eleven?! ...Were they pretty?", "jealous, pouting")),
    S("{KAITO} smirking and leaning closer to {AYAKA_COAT}, who looks away blushing, {GREENHOUSE}",
      L("kaito", "Jealous?", "teasing"),
      L("ayaka", "Furious.", "flustered, honest")),
    S("{KAITO} taking the hand of {AYAKA_COAT}, both serious, moonlight through the cracked glass, {GREENHOUSE}",
      L("kaito", "Ayaka. This time I won't let them decide for us.", "firm, tender"),
      L("ayaka", "Then we end the war. We find out why they hate each other.", "determined")),

    # ---- Two mothers ----
    S("side view of a narrow one-lane hillside road with stone walls on both sides, two black luxury sedans facing each "
      "other head-on in the middle of the road, the left car pointing right and the right car pointing left, their "
      "front bumpers almost touching, headlights to headlights, neither able to pass, a chauffeur in white gloves in "
      "each driver's seat, a sunny morning, two large mansions on the hill behind",
      L("kaito", "In our neighborhood, even the cars are at war.", "thinking, under his breath, weary")),
    S("side view of two black luxury sedans facing each other head-on on a narrow hillside road, their front bumpers "
      "almost touching; on the left, {KIMIE} sits in the back seat of the left car and glares out of its open rear "
      "window toward the right; on the right, {SAYURI} sits in the back seat of the right car and glares out of its "
      "open rear window toward the left; the two women stare each other down across the two touching hoods, a "
      "chauffeur in each driver's seat, a sunny morning",
      L("kimie", "Back up, Sayuri.", "icy, without looking"),
      L("sayuri", "YOU back up. This road is older than your marriage!", "loud, sneering"),
      pos="kimie:l,sayuri:r"),
    S("only one person: {KIMIE} folding her hands calmly in the back seat of a black car, eyes closed",
      L("kimie", "Driver. Turn off the engine. We'll wait.", "serene, deadly")),
    S("only one person: {SAYURI} in the back seat of a black car holding up a box of chocolates with a defiant grin",
      L("sayuri", "Fine! I have all day. I brought snacks!", "triumphant, childish")),
    S("a long line of honking cars and a garbage truck stuck behind the two black cars on the narrow hillside road, "
      "comic anime style",
      L("kaito", "Forty minutes. Neither of them moved. The garbage truck gave up and went home.",
        "thinking, under his breath, deadpan")),
    S("{KIMIE} and {SAYURI} entering a ballroom from opposite sides, both turning their backs at the exact same "
      "moment, {GUESTS} staring, {GALA}",
      L("guest", "There they go. Twenty-five years, and they still can't look at each other.", "whispering, amused")),
    S("{KIMIE} sipping tea with a cold face while {TOME} stands behind her, {GALA}",
      L("kimie", "Tome. The peacock is wearing my color again.", "icy, disgusted")),
    S("{SAYURI} flipping her hair dramatically with her back turned, {GALA}",
      L("sayuri", "Darling, I wore green first. In nineteen ninety-nine.", "loud, theatrical, smug")),

    # ---- The face-off ----
    S("an auctioneer in a tuxedo at a podium beside a framed painting of red camellias on an easel, {GALA}",
      L("auctioneer", "Lot twelve. 'Camellias in the Garden.' We'll start at one million yen.", "formal, pleasant")),
    S("only one person: {KIMIE} calmly raising a white auction paddle without looking up, {GALA}",
      L("kimie", "Two million.", "calm, bored")),
    S("only one person: {SAYURI} shooting up from her chair and thrusting her paddle in the air, {GALA}",
      L("sayuri", "FIVE million!", "loud, fierce")),
    S("{KAITO} and {AYAKA} at separate tables across the ballroom exchanging horrified looks, {GUESTS} between them, "
      "{GALA}",
      L("kimie", "Ten.", "icy, off-screen"),
      L("kaito", "Oh no. Here we go.", "thinking, under his breath, dread")),
    S("only one person: {SAYURI} slamming her hand on the table, her glass jumping, {GALA}",
      L("sayuri", "TWENTY million!", "shouting")),
    S("only one person: a chubby bald middle-aged auctioneer with round glasses and a gray mustache at the podium sweating nervously and loosening his collar, {GALA}",
      L("auctioneer", "T-twenty million... to Mrs. Tojo?", "nervous, squeaky")),
    S("only one person: {KIMIE} rising slowly from her chair and turning around to face the room, {GALA}",
      L("kimie", "Fifty.", "quiet, deadly")),
    S("{KIMIE} and {SAYURI} walking toward each other across the ballroom floor as {GUESTS} step back to clear a "
      "path, {GALA}",
      L("guest2", "They're... they're actually going to face each other!", "whispering, shocked")),
    S("{KIMIE} and {SAYURI} standing face to face in the middle of the ballroom, glaring, sparks between their eyes, "
      "{GALA}",
      L("sayuri", "Fifty million, just to take something from me. Again.", "low, shaking with anger"),
      L("kimie", "I take nothing, Sayuri. You simply lose things.", "cold, cutting"),
      pos="kimie:l,sayuri:r"),
    S("only one person: close-up of {KIMIE} with a cold thin smile, {GALA}",
      L("kimie", "Your fortune. Your taste. Your friends.", "slow, merciless")),
    S("only one person: close-up of {SAYURI} with fury in her eyes and a sharp smile, {GALA}",
      L("sayuri", "At least I HAD friends! Who stands next to you, Kimie? Your tea set?", "furious, mocking")),
    S("{KIMIE} and {SAYURI} nose to nose, both raising their wine glasses, a lightning bolt effect between them, "
      "comic anime style, {GALA}",
      L("kimie", "Careful. Peacocks who shriek get plucked.", "hissing"),
      L("sayuri", "And snakes who hiss get stepped on.", "hissing back"),
      pos="kimie:l,sayuri:r"),
    S("{KAITO} grabbing the arm of {KIMIE} and {AYAKA} grabbing the arm of {SAYURI}, pulling them apart, {GALA}",
      L("kaito", "Mother. Enough.", "firm, low"),
      L("ayaka", "Mama! People are filming!", "panicked")),
    S("only one person: {KIMIE} turning away with her head high, her kimono sleeves swinging, {GALA}",
      L("kimie", "Let her have it. Camellias always suited a liar.", "icy, final")),
    S("only one person: {SAYURI} snapping her auction paddle in half with a furious glare at the camellia painting, "
      "{GALA}",
      L("sayuri", "I don't want her leftovers. Burn it!", "seething, venomous")),
    S("{AYAKA} whispering to {KAITO} at the edge of the ballroom, both pale, {GALA}",
      L("ayaka", "Twenty-five years, and it only gets worse. What did they DO to each other?", "whispering, shaken"),
      L("kaito", "Whatever it was... it's going to bury us too.", "grim")),
    S("only one person: {KIMIE} standing alone with folded arms, looking up coldly at the tall gray wall, which has a "
      "fresh extra row of concrete blocks on top and two empty ladders leaning against it, a sunny morning, {WALL}",
      L("kimie", "One more meter. I don't want to see her roof.", "icy, satisfied")),
    S("only one person: {SAYURI} on her balcony at night pointing at huge bright floodlights aimed over the wall at "
      "the house next door, with a wicked grin",
      L("sayuri", "Then let's see her sleep with THESE on all night!", "gleeful, vicious")),
    S("only one person: {KAITO_HOME} in his bedroom at night, squinting and covering his eyes from a blinding white "
      "light pouring through the window, comic anime style",
      L("kaito", "Every week the war got worse. And Ayaka and I were standing in the middle of it.",
        "thinking, under his breath, weary")),

    # ---- Two secrets ----
    S("{KIMIE} kneeling at a low table pouring tea, {KAITO_HOME} sitting across from her, {SAIONJI}",
      L("kaito", "Mother. Why do you hate Mrs. Tojo?", "careful")),
    S("only one person: close-up of {KIMIE} setting down her teacup with a sharp click, her eyes hard as ice, "
      "{SAIONJI}",
      L("kimie", "Some things are never forgiven, Kaito. Speak her name in this house again, and you'll regret it.",
        "cold, steady, threatening")),
    S("{SAYURI} lying dramatically on a gold sofa with {AYAKA} sitting beside her, {TOJO}",
      L("ayaka", "Mama, what did Mrs. Saionji ever do to you?", "gentle")),
    S("only one person: {SAYURI} sitting up sharply on the sofa with blazing eyes, gripping a cushion, {TOJO}",
      L("sayuri", "That snake stabbed me in the back! And I was stupid enough to call her my best friend!",
        "furious, loud")),
    S("only one person: {SAYURI} throwing the cushion across the room, {TOJO}",
      L("sayuri", "Never again. Now eat your salad!", "snapping, vicious")),
    S("{AYAKA} and {KAITO} side by side in the greenhouse, Ayaka wide-eyed, {GREENHOUSE}",
      L("ayaka", "Her best friend, Kaito. She said 'best friend'.", "excited, whispering"),
      L("kaito", "Then who? My mother doesn't have friends. She has staff.", "puzzled, dry")),

    # ---- Sho ----
    S("{KAITO} and {SHO} sitting at a bar counter with drinks, Sho laughing, {BAR}",
      L("kaito", "She's back, Sho.", "quiet, happy"),
      L("sho", "Ayaka? ...Good for you. Just be careful. Your mothers will bury you both.", "warm, joking")),
    S("only one person: {SHO} raising his glass with a friendly grin, {BAR}",
      L("sho", "Twenty years of friendship, Kaito. If you need anything, I'm here.", "warm, sincere")),
    S("{KURODA} walking up behind {KAITO} and {SHO} at the bar and patting Kaito's shoulder kindly, {BAR}",
      L("kuroda", "Kaito-kun! Give my regards to your mother. And stay away from the Tojo girl, hm? For everyone's "
                  "peace.", "warm, grandfatherly")),
    S("only one person: {KAITO} sitting at the bar counter, glancing over his shoulder with a polite, thoughtful smile, {BAR}",
      L("kaito", "Mr. Kuroda. Sho's father. He's handled both our families' money for thirty years.",
        "thinking, under his breath")),
    S("{SAYURI} proudly holding up a photo of a young man to {AYAKA}, who looks horrified, {TOJO}",
      L("sayuri", "I've arranged your engagement! Sho Kuroda. Good family, a lawyer, and he's neutral!",
        "delighted, loud")),
    S("only one person: close-up of {AYAKA} in shock, {TOJO}",
      L("ayaka", "SHO?! He's Kaito's best friend!", "shocked")),
    S("only one person: {SAYURI} smiling coldly while filing her nails, {TOJO}",
      L("sayuri", "Exactly. Then that boy will finally give up. The party is in three weeks.", "sweet, ruthless")),
    S("{KAITO} grabbing the collar of {SHO} outside the bar at night, Sho calm with his hands up, a dark street",
      L("kaito", "You said YES?!", "angry, betrayed"),
      L("sho", "Mrs. Tojo asked my father. What was I supposed to do?", "calm, defensive")),
    S("only one person: {SHO} straightening his tie with a cold little smile, a dark street at night",
      L("sho", "Besides... you never could protect her, Kaito. Maybe I can.", "cool, cutting")),
    S("only one person: {KAITO} standing alone under a street lamp, fists clenched, a dark street at night",
      L("kaito", "That was the first time my best friend looked at me like a stranger.",
        "thinking, under his breath, hurt")),

    # ---- The photo ----
    S("{TOME} handing an old photo album to {KAITO_HOME}, {KURA}",
      L("tome", "Young master. If you want to know about the war... start here.", "low, knowing")),
    S("close-up of an old faded photo held in a hand: {KIMIE_YOUNG} and {SAYURI_YOUNG} with their arms around "
      "each other, laughing in front of a camellia hedge",
      L("kaito", "Mother... and Mrs. Tojo? Laughing? Together?!", "stunned")),
    S("{TOME} nodding gently to {KAITO_HOME}, {KURA}",
      L("tome", "Best friends since they were seven. When your mother married into this house, the first thing she "
                "did... was cut a gap in that hedge.", "warm, sad")),
    S("only one person: close-up of {KAITO_HOME} wide-eyed, dust in the sunlight, {KURA}",
      L("kaito", "...Our gap. Mother made it.", "whispering, shaken")),
    S("{TOME} sitting on an old wooden box with a serious face, {KAITO_HOME} kneeling to listen, {KURA}",
      L("tome", "Twenty-five years ago, the week of your mother's twentieth birthday, it all ended.", "grave")),
    S("only one person: a 20-year-old elegant Japanese woman with black hair in a low bun and sharp narrow eyes, in a "
      "dark purple kimono, tearing photos in half with a cold furious face, alone at a low table, {SAIONJI}, a sepia memory",
      L("tome", "Someone brought her photos. Mrs. Tojo, meeting your father in secret. At a hotel. Three times.",
        "grave, quiet")),
    S("only one person: a 20-year-old glamorous Japanese woman with big wavy auburn hair and red lipstick, in a "
      "long-sleeved green dress, crumpling a cheque in her fist with a furious glare, {TOJO}, a sepia memory",
      L("tome", "And that same week, the Tojo store lost its biggest deal. Mrs. Tojo was shown a cheque. Signed by "
                "your father.", "grave")),
    S("only one person: a 33-year-old Japanese lawyer with black hair combed back and a thin black mustache, in a "
      "dark three-piece suit, handing over an envelope with a kind concerned face, a sepia memory",
      L("tome", "The photos and the cheque were brought by the same kind man. Mr. Kuroda.", "slow, bitter")),
    S("only one person: {KAITO_HOME} clenching the old photo, {KURA}",
      L("kaito", "Sho's father. The man who never let them speak again.", "thinking, under his breath, cold")),

    # ---- The banner ----
    S("{KAITO} and {AYAKA_COAT} kneeling over old papers by flashlight, {GREENHOUSE}",
      L("ayaka", "Mama still keeps the cheque. Your father's signature, paid to the rival who stole her deal.",
        "serious, whispering"),
      L("kaito", "My father was the kindest man alive. He'd never do that.", "firm")),
    S("{KAITO_HOME} and {AYAKA_COAT} sneaking into a dark study with a flashlight, {STUDY}",
      L("kaito", "Nobody has opened Father's study since he died. Five years.", "whispering")),
    S("{KAITO_HOME} pulling a long rolled-up cloth banner out of a cabinet, {AYAKA_COAT} holding the flashlight, "
      "{STUDY}",
      L("ayaka", "Kaito. What's that?", "whispering, curious")),
    S("{KAITO_HOME} and {AYAKA_COAT} unrolling a long hand-painted cloth banner decorated with painted camellias and "
      "balloons, {STUDY}",
      L("kaito", "'Happy twentieth, Kimie. From your two best friends.'", "reading slowly, stunned")),
    S("only one person: close-up of {AYAKA_COAT} with her hand over her mouth, eyes filling with tears, {STUDY}",
      L("ayaka", "Your father... and my mother. The hotel meetings...", "realizing, emotional")),
    S("only one person: {KAITO_HOME} staring at the banner, {STUDY}",
      L("kaito", "They weren't an affair. They were planning her surprise party.", "quiet, overwhelmed")),
    S("close-up of hands holding an old leather diary open under a desk lamp, neat handwriting on the pages",
      L("kaito", "'The cheque Kuroda showed Sayuri is not mine. My name, but not my hand. I'll tell Kimie after the "
                 "party.'", "reading, his voice catching")),
    S("{AYAKA_COAT} and {KAITO_HOME} looking at each other in the lamp light, {STUDY}",
      L("ayaka", "But the party never happened.", "sad"),
      L("kaito", "Because the photos arrived first.", "grim")),
    S("only one person: {KAITO_HOME} thinking hard with a cold expression, {STUDY}",
      L("kaito", "Kuroda manages both families' money. As long as our mothers never talk... nobody ever compares the "
                 "accounts.", "cold, slow, piecing it together")),

    # ---- The betrayal ----
    S("{AYAKA_COAT} and {KAITO} in the greenhouse, Ayaka with a bold smile, Kaito unhappy, {GREENHOUSE}",
      L("ayaka", "We need proof. Let me get close to Sho. I'm his fiancée, after all.", "bold"),
      L("kaito", "...I hate this plan.", "flat, jealous")),
    S("only one person: {AYAKA_COAT} winking at him with a teasing smile, {GREENHOUSE}",
      L("ayaka", "Jealous?", "teasing")),
    S("only one person: {KAITO} looking away with a sulky blush, {GREENHOUSE}",
      L("kaito", "Furious.", "deadpan, sulky")),
    S("only one person: {AYAKA_COAT} standing very still in a dark hallway holding her phone low, listening at a "
      "slightly open door, {OFFICE}",
      L("ayaka", "Sho's office. Voices. Two of them.", "thinking, whispering, tense")),
    S("{KURODA} and {SHO} talking in a modern office at night, Kuroda pouring whisky with a cold smile, city lights "
      "behind them",
      L("kuroda", "Once you marry the Tojo girl, her shares come under our management. The Saionji money is already "
                  "ours.", "smooth, cold")),
    S("only one person: {SHO} sitting back in a leather chair, swirling a glass, a modern office at night",
      L("sho", "And Kaito?", "casual")),
    S("only one person: {KURODA} smiling thinly, a modern office at night",
      L("kuroda", "A sentimental fool. Just like his father.", "contemptuous, quiet")),
    S("only one person: {SHO} looking down at his glass with a guilty face, a modern office at night",
      L("sho", "Seven years ago I told the mothers about the gap, just like you said. I still feel sick about it.",
        "uneasy, low")),
    S("only one person: {KURODA} smiling coldly with a glass of whiskey in his hand, a modern office at night",
      L("kuroda", "Feelings don't pay the bills, son.", "cold, fatherly")),
    S("only one person: {AYAKA_COAT} in the dark hallway, frozen in shock with wide eyes and her lips pressed "
      "together in anger, no tears, holding her phone low as its screen glows red while it records, {OFFICE}",
      L("ayaka", "Sho... it was you.", "thinking, whispering, heartbroken"),
      ayaka_face="a shocked, angry face"),
    S("{AYAKA_COAT} holding the hands of {KAITO}, who sits stunned on the bench, {GREENHOUSE}",
      L("kaito", "Twenty years. He was my best friend for twenty years.", "broken, quiet"),
      L("ayaka", "And he chose money. We choose each other.", "gentle, fierce")),
    S("{KAITO} standing up with a determined look, {AYAKA_COAT} beside him, {GREENHOUSE}",
      L("kaito", "The engagement party. Both mothers, Kuroda, everyone. We end it there.", "determined")),
    S("{AYAKA_COAT} smiling slyly at {KAITO}, {GREENHOUSE}",
      L("kaito", "But your mother will never let a Saionji through the gate.", "doubtful"),
      L("ayaka", "Then don't use the gate.", "sly, smiling")),

    # ---- The party ----
    S("{KAITO_SUIT} facing {SAYURI} in the middle of the party, {GUESTS} watching, {PARTY}",
      L("kaito", "Mrs. Tojo. Before your daughter gets engaged, there's something you need to see.", "calm, firm"),
      L("sayuri", "Security! Throw him out!", "shrieking")),
    S("{KIMIE} walking through the garden gate in her kimono with {TOME} behind her, {GUESTS} parting in shock, "
      "{PARTY}",
      L("kimie", "Touch my son, Sayuri, and I will buy this house and turn it into a parking lot.",
        "icy, regal, dangerous")),
    S("{KIMIE} and {SAYURI} face to face glaring with pure hatred, the lanterns between them, {GUESTS} holding "
      "their breath, {PARTY}",
      L("sayuri", "You. In MY garden.", "venomous"),
      L("kimie", "Don't flatter yourself. I came for my son.", "icy, contemptuous"),
      pos="sayuri:r,kimie:l"),
    S("only one person: {KURODA} raising both hands with a soothing smile, {PARTY}",
      L("kuroda", "Ladies, ladies. Please. Kaito-kun, this is very inappropriate.", "soothing, smooth")),
    S("only one person: {KAITO_SUIT} staring coldly to the side, {PARTY}",
      L("kaito", "Mr. Kuroda. Twenty-five years ago you brought my mother photos of my father with Mrs. Tojo. Do you "
                 "know why they met?", "cold, controlled")),
    S("only one person: {KURODA} smiling politely, {PARTY}",
      L("kuroda", "I'm sure I don't.", "smooth, dismissive")),
    S("{KAITO_SUIT} and {AYAKA_PARTY} unrolling the long hand-painted camellia banner in front of everyone, "
      "{GUESTS} staring, {PARTY}",
      L("kaito", "They were planning your twentieth birthday, Mother.", "gentle, clear")),
    S("only one person: close-up of {KIMIE} staring at the banner, her cold face cracking, {PARTY}",
      L("kimie", "That's... Sayuri's handwriting.", "whispering, shaking")),
    S("only one person: close-up of {SAYURI} crying, her mascara running, {PARTY}",
      L("sayuri", "I painted it with your husband. We were going to surprise you. And then you... you never spoke to "
                  "me again.", "crying, raw")),
    S("only one person: {KIMIE} with tears falling down her face, {PARTY}",
      L("kimie", "And you... you believed he would cheat you. Over a cheque.", "breaking, quiet")),
    S("{AYAKA_PARTY} stepping forward holding up an old leather diary, {KURODA} behind her, {PARTY}",
      L("ayaka", "The cheque was forged, Mr. Kuroda. Mr. Saionji wrote it in his own diary.", "firm"),
      L("kuroda", "A dead man's diary proves nothing.", "smooth, a little tight")),
    S("only one person: {AYAKA_PARTY} holding up her phone with a fierce smile, {PARTY}",
      L("ayaka", "Then how about a living man's voice?", "fierce, triumphant")),
    S("{AYAKA_PARTY} holding up her phone as sound plays, {GUESTS} gasping, {KURODA} going pale, {PARTY}",
      L("kuroda", "Once you marry the Tojo girl, her shares come under our management.", "recorded, tinny"),
      L("sho", "Seven years ago I told the mothers about the gap.", "recorded, tinny")),
    S("only one person: {SHO} looking down, ashamed, his face pale, {PARTY}",
      L("sho", "Kaito... I...", "ashamed, quiet")),
    S("only one person: {KAITO_SUIT} turning his face away with his eyes closed in pain, {PARTY}",
      L("kaito", "Don't. Not today.", "low, hurt, final")),
    S("{SAYURI} turning slowly toward {KURODA} with a terrifying glare, {PARTY}",
      L("sayuri", "Twenty-five years you sat at my table.", "low, furious")),
    S("{KIMIE} stepping up beside {SAYURI}, both glaring at {KURODA}, {PARTY}",
      L("kimie", "And at mine. Drinking my tea.", "icy, deadly")),
    S("{KIMIE} and {SAYURI} side by side, exchanging a quick sideways glance, {PARTY}",
      L("kimie", "Sayuri. Shall we?", "cool")),
    S("only one person: {SAYURI} with a fierce smile, rolling up her sleeves, {PARTY}",
      L("sayuri", "For once in your life, Kimie... yes.", "fierce, smiling")),
    S("{KIMIE} and {SAYURI} both splashing their drinks in the face of {KURODA} at the same time, {GUESTS} gasping, "
      "comic anime style, {PARTY}",
      L("guest2", "Oh my! Both of them!", "shocked, delighted")),
    S("a police officer in uniform leading {KURODA} away by the arm, a police car with flashing lights at the gate, "
      "{PARTY}",
      L("officer", "Mr. Kuroda. We'd like to talk about twenty-five years of forged accounts.", "firm, formal")),
    S("{SHO} stopping in front of {AYAKA_GOWN} on his way out, his head down, {PARTY}",
      L("sho", "For what it's worth... I really thought you'd be happier with me.", "quiet, regretful"),
      L("ayaka", "I was never yours, Sho.", "calm, firm")),

    # ---- The hedge again ----
    S("workers knocking down the tall gray wall between two gardens, dust and sunlight, a sunny morning",
      L("kaito", "One month later, the wall came down.", "thinking, under his breath, happy")),
    S("{KIMIE} and {SAYURI} kneeling side by side planting young camellia bushes, both wearing gardening gloves and "
      "arguing, {HEDGE}",
      L("sayuri", "Red camellias. Obviously.", "bossy"),
      L("kimie", "White. Red is vulgar.", "cool")),
    S("only one person: {TOME} with her hands folded, smiling fondly at something off to the side, {HEDGE}",
      L("tome", "They've been arguing for an hour. Just like old times.", "fond, chuckling")),
    S("{KAITO} kneeling at a small gap in a young camellia hedge, holding up a small ring box, {AYAKA} in front of "
      "him with her hands over her mouth, {HEDGE}",
      L("kaito", "Seventeen years ago, you made me a ring in this hedge. Now it's my turn.", "nervous, tender")),
    S("only one person: {AYAKA} laughing through happy tears, {HEDGE}",
      L("ayaka", "Kaito Saionji. Are you proposing in a hedge?", "laughing, crying")),
    S("only one person: {KAITO} kneeling on one knee in front of the hedge, looking up with a warm smile, {HEDGE}",
      L("kaito", "We'll make room.", "warm, smiling")),
    S("{AYAKA} hugging {KAITO} as he stands up, red petals falling around them, {HEDGE}",
      L("ayaka", "Yes! Yes, you idiot!", "joyful, crying")),
    S("{KIMIE} and {SAYURI} popping up from behind the hedge at the same time, both pointing at each other, comic "
      "anime style, {HEDGE}",
      L("sayuri", "The wedding is at OUR house!", "loud"),
      L("kimie", "Over my dead body. It's at ours.", "icy"),
      pos="sayuri:r,kimie:l"),
    S("{KAITO} and {AYAKA} shouting together with exasperated faces, comic anime style, {HEDGE}",
      L("kaito", "It's in the hedge!", "shouting, exasperated"),
      L("ayaka", "It's in the hedge!", "shouting, laughing")),
    S("{KIMIE} and {SAYURI} sitting together at a garden table drinking tea and still bickering, {KAITO} watching "
      "from a distance, {HEDGE}",
      L("kaito", "Our mothers still argue every day. But now... they do it over tea.", "thinking, under his breath, "
                                                                                       "content")),

    # ---- Episode 2 door ----
    S("only one person: {KURODA} in the back seat of a police car at night, looking out of the window with a sly "
      "smile, flashing lights",
      L("kuroda", "You think I started this war, boy? I only kept the fire going.", "quiet, amused")),
    S("only one person: close-up of {KURODA} smiling in the dark police car",
      L("kuroda", "Ask your mothers who burned the old greenhouse.", "soft, sinister")),
    S("{KIMIE} and {SAYURI} freezing mid-sip at a garden table and exchanging a guilty sideways look, {HEDGE}",
      L("kimie", "...", "silent, guilty")),

    # ---- Ending ----
    S("only one person: {KAITO} looking at the viewer with a wry smile, {HEDGE}",
      L("kaito", "Would you ever forgive Sho? Tell me in the comments.", "intimate, direct")),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "SHO, how could you?! And those moms... what did they BURN?!", "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Team Kimie or Team Sayuri? Tell me below! And for episode two, comment KAKINE!",
        "energetic, playful")),
]

spec = {
    "title": "Our Mothers Are Sworn Enemies... Now My Best Friend Is Engaged to the Girl I Love | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "kaito", "ayaka", "kimie", "sayuri", "sho", "kuroda", "tome", "kid_ayaka",
                             "guest", "guest2", "auctioneer", "officer"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character (the younger versions use the grown-up portrait).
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
