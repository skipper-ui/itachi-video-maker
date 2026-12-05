"""Builds script.json for SHIKI ("ceremony"), an ~11-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/shiki/build.py
Original story and characters. Storyboard: SCRIPT.md; characters: CHARACTERS.md. Haruki Aoyama (28), a small-time
wedding planner who keeps every promise in a blue notebook, is hired by his ex Erika Tachibana to plan her wedding to
the charming Takuma. Her little sister Hinako, the wedding photographer, says the groom is a fraud: his family is
rented from an agency and the hotel's deed is all he wants.
Adult cast only (22-63). Spicy but YouTube-safe; no kisses, Haruki stays loyal. Fixed sides: Erika always on the left
of the frame, Hinako always on the right.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

HARUKI_FACE = "a 28-year-old Japanese man with neat short black hair and gentle dark eyes"
ERIKA_FACE = ("an elegant 28-year-old Japanese woman with long wavy light-brown hair, cool gray-brown eyes and pearl "
              "earrings")
HINAKO_FACE = ("a lively 24-year-old Japanese woman with black hair in a high ponytail tied with a yellow scrunchie and "
               "big bright eyes")
C = {
    "HARUKI": (f"Haruki ({HARUKI_FACE}, wearing a navy vest over a white shirt with the sleeves rolled up, a small "
               "blue notebook in his chest pocket and two safety pins on his vest, nothing behind his ears, no pencil on his head)"),
    "ERIKA": f"Erika ({ERIKA_FACE}, wearing a cream silk blouse and a beige skirt)",
    "ERIKA_GOWN": f"Erika ({ERIKA_FACE}, wearing a white wedding gown with long lace sleeves and a high lace neckline)",
    "HINAKO": (f"Hinako ({HINAKO_FACE}, wearing a light denim jacket over a yellow sundress, a camera on a strap around "
               "her neck)"),
    "TAKUMA": ("Takuma (a handsome 32-year-old Japanese man with wavy dark hair and a dazzling smile, wearing a light "
               "gray suit and an expensive watch)"),
    "MOTHER": ("Mrs. Shiba (a 55-year-old Japanese woman with graying hair in a neat bun and a warm overdone smile, "
               "wearing an elegant lilac kimono)"),
    "FATHER": ("Mr. Tachibana (a stern tired 63-year-old Japanese man with gray swept-back hair, wearing a dark suit)"),
    "BUNTA": ("Bunta (a big round cheerful 22-year-old Japanese man with buzz-cut hair, wearing an orange hoodie)"),
    "KANNA": ("Kanna (a sweet 25-year-old Japanese woman with short brown hair, wearing a white-and-black waitress "
              "uniform)"),
    "DAIGO": ("Daigo (a tanned 27-year-old Japanese carpenter with a white headband, wearing gray work clothes and a "
              "tool belt)"),
    "GONDO": ("Mrs. Gondo (a rich 60-year-old Japanese woman with big curled gray hair, wearing a purple dress, a fur "
              "stole and big rings)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "SHOP": ("in a tiny cozy wedding-planning shop on a shopping street, ribbons and lace, a wedding dress on a "
             "mannequin, a small desk covered with folders"),
    "SUITE": "in a bright bridal suite at a seaside hotel, a fitting platform, a tall mirror, the sea through the window",
    "LOBBY": "in the lobby of a grand but faded old seaside hotel, worn red carpet, peeling paint, big windows on the sea",
    "TERRACE": "on a hotel terrace above the sea on a sunny day",
    "TASTING": "in a bright tasting room with a long table covered with wedding cakes",
    "CARPARK": "in a hotel car park at dusk",
    "BEACH": "on a beach by a low sea wall at sunset",
    "MEETING": "in a hotel meeting room with a big seating chart spread on the table",
    "CORRIDOR": "in a dim hotel corridor at night, a window with the moon over the sea",
    "HALL": "in a seaside wedding reception hall full of sunflowers, round tables, a big screen behind the head table",
    "CHAPEL": "in a small white chapel by the sea with big windows facing the water",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Haruki telling the story (about 15% of the video)
    "haruki": "TX3LPaxmHKxFdv7VOQHJ",     # Liam: calm, kind, quietly funny
    "erika": "pFZP5JQG7iQjIQuC4Bku",      # Lily: elegant, proud
    "hinako": "cgSgspJ2msm6clMCkdW9",     # Jessica: bright, teasing
    "takuma": "N2lVS1w4EtoT3dr4eOWO",     # Callum: slick charm
    "mother": "XrExE9yKIg1WjnnlVkGX",     # Matilda: the rented mother
    "father": "pqHfZKP75CvOlQylNhV4",     # Bill: the proud tired father
    "bunta": "IKne3meq5aSn9XLyUdCD",      # Charlie: the cheerful assistant
    "kanna": "FGY2WhTYpPnrIDTdsKH5",      # Laura: the waitress bride
    "daigo": "onwK4e9ZLuTAKqWW03F9",      # Daniel: the carpenter
    "gondo": "vFLqXa8bgbofGarf6fZh",      # Grandma: the rich client
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["haruki", "takuma", "father", "bunta", "daigo"]
FEMALE = ["erika", "hinako", "mother", "kanna", "gondo", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "haruki": "am_michael", "erika": "bf_emma", "hinako": "af_nicole",
          "takuma": "am_puck", "mother": "bf_isabella", "father": "bm_george", "bunta": "am_eric",
          "kanna": "af_sky", "daigo": "bm_lewis", "gondo": "af_bella", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


EXPR = {
    "sweat": "nervous and sweating, a big comic sweat drop on his forehead",
    "smile": "smiling warmly",
    "smirk": "a sly cold smirk",
    "shock": "shocked, eyes wide, mouth open",
    "glare": "glaring with narrowed jealous eyes",
    "frown": "frowning sternly",
    "sad": "sad, tears in her eyes",
}
FACE_KEY = {k.lower(): k for k in C if "_" not in k}
USED_FACES = set()


def S(image, *lines, pos=None, react=None):
    """One panel. Its lines all play over the same picture (a held shot).
    pos="erika:l,hinako:r" keeps those speakers' bubbles on that side (default: the emptiest corner).
    react="haruki:sweat,takuma:smirk" adds reaction circles (the listener's face at the side of the frame)."""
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


EH = "erika:l,hinako:r"
scenes = [
    # ---- Cold open: the bridal suite ----
    S("only two people: wide shot, {ERIKA_GOWN} standing on a fitting platform on the left, {HARUKI} kneeling at the hem "
      "of her gown with safety pins, the sea through the window, {SUITE}",
      L("erika", "Do you still think about us?", "soft, testing"), pos="erika:l"),
    S("only one person: close-up of {HARUKI} kneeling with a safety pin between his lips, looking down at a lace hem, "
      "calm, {SUITE}",
      L("haruki", "I think about your hem. It's two centimeters too long.", "calm, dry")),
    S("only one person: close-up of {ERIKA_GOWN} looking down, hurt and a little amused, {SUITE}",
      L("erika", "...You always did that. Answered a question with a measurement.", "wry, hurt")),
    S("wide shot: {HINAKO} flinging open the door on the right with her camera raised and a bright flash going off, "
      "{ERIKA_GOWN} on the fitting platform on the left turning around, {SUITE}",
      L("hinako", "Sis. Your fiancé is a liar. And I can prove it.", "bold, serious"), pos="hinako:r",
      react="haruki:shock:r"),
    S("close-up of {HARUKI} in the middle of a tall mirror, the reflection of {ERIKA_GOWN} on the left and {HINAKO} on "
      "the right on either side of him, {SUITE}",
      L(N, "Three weeks ago, my ex walked into my shop and asked me to plan her wedding.", "calm, wry")),

    # ---- Three weeks earlier: Hikari Weddings ----
    S("only two people: wide shot, {HARUKI} at his desk writing in a small blue notebook, {BUNTA} eating a slice of "
      "cake sample by the counter, {SHOP}",
      L(N, "My name is Haruki Aoyama. I plan weddings. Small ones, mostly.", "calm, warm"),
      L(N, "I write down every promise my couples make me. Even the little ones.", "calm")),
    S("close-up of a small open blue notebook on a desk: neat handwriting and tiny drawings of flowers and a chapel by "
      "the sea, a pencil beside it, no people",
      L("haruki", "Kanna and Daigo, June first. The little chapel by the sea. Her grandmother wants to see the water from "
        "her seat.", "gentle, reading")),
    S("only one person: {GONDO} striding in through the shop door with her chin up and her hands empty, a small handbag "
      "on her arm, haughty, wide shot, {SHOP}",
      L("gondo", "You're the planner who has the seaside chapel on June first?", "imperious")),
    S("only two people: {GONDO} leaning over the desk toward {HARUKI}, who looks up from his notebook, {SHOP}",
      L("gondo", "My daughter wants that date. Tell your little couple the chapel flooded. I'll pay you three times your "
        "fee.", "smooth, commanding")),
    S("only one person: close-up of {BUNTA} frozen with a fork in his mouth, wide-eyed, comic anime style, {SHOP}",
      L("bunta", "Boss. Three times. That's half our year.", "whispering, panicking"), react="haruki:frown:r"),
    S("only one person: close-up of {HARUKI} gently closing the blue notebook, calm and firm, {SHOP}",
      L("haruki", "I'm sorry. I promised them June first.", "polite, firm")),
    S("only two people: {GONDO} straightening up with a cold glare, {HARUKI} at the desk looking up at her, serious and "
      "tense, not smiling, {SHOP}",
      L("gondo", "Then you'll never plan a wedding for anyone I know. And I know everyone.", "icy")),
    S("only two people: wide shot of the shop, the door swinging shut, {HARUKI} at the desk and {BUNTA} at the counter in "
      "the sudden quiet, {SHOP}",
      L("bunta", "We have three months of rent left.", "deflated"),
      L("haruki", "Then we'd better be good for three months.", "quietly determined")),

    # ---- The same afternoon: the ex ----
    S("close-up of a small brass bell over a shop door, ringing, no people, {SHOP}",
      L(N, "That same afternoon, the bell rang again.", "calm, ominous")),
    S("only two people: wide shot of the shop doorway, {ERIKA} on the left holding hands with {TAKUMA}, {SHOP}",
      L("erika", "Hello, Haruki.", "cool, careful"), pos="erika:l"),
    S("only one person: close-up of {HARUKI} at his desk, his pen dropping from his fingers onto the desk, stunned, {SHOP}",
      L("haruki", "...", "stunned silence")),
    S("only three people: {ERIKA} on the left and {TAKUMA} beside her sitting across the desk from {HARUKI}, {SHOP}",
      L("erika", "I'm getting married. In one month, at my family's hotel. I want you to plan it.", "cool, businesslike"),
      L("takuma", "Takuma Shiba. She says you're the best. Oh, and I'm allergic to peanuts. Deathly. Please write that "
        "down.", "charming, breezy"), pos="erika:l,takuma:l"),
    S("close-up of a hand writing with a pencil in a small blue notebook, a tiny drawing of a peanut crossed out, no "
      "faces",
      L("haruki", "Peanuts. Noted.", "calm")),
    S("only one person: close-up of {BUNTA} behind the counter holding up a rent bill and mouthing urgently, comic anime "
      "style, {SHOP}",
      L("bunta", "Boss. Rent.", "whispering"), react="haruki:sweat:r"),
    S("only one person: close-up of {HARUKI} looking at her calmly, {SHOP}",
      L("haruki", "All right. I'll make it the best day of your life. That's a promise.", "calm, sincere")),
    S("only one person: close-up of {ERIKA}, her polite smile faltering for a second, {SHOP}",
      L("erika", "...You still say that like you mean it.", "quiet, unsettled")),
    S("wide shot: {HINAKO} bursting in through the door on the right, a camera flash going off in the face of {HARUKI}, "
      "{ERIKA} on the left, {SHOP}",
      L("hinako", "Sorry I'm late! So you're the famous ex. Huh. Cuter than she said.", "teasing, bright"), pos=EH),
    S("only two people: {ERIKA} on the left glaring at {HINAKO} on the right, who grins with her camera, {SHOP}",
      L("erika", "Hinako. Behave.", "sharp"), L("hinako", "I'm the photographer. Photographers don't behave.", "cheeky"),
      pos=EH, react="haruki:sweat:r"),

    # ---- The Tachibana hotel ----
    S("only two people: wide shot of a grand but faded seaside hotel with peeling paint, {HARUKI} and {BUNTA} arriving "
      "with folders, the sea behind",
      L(N, "The Tachibana hotel. Sixty years by the sea. It looked tired.", "calm")),
    S("only two people: {FATHER} looking down at {HARUKI} in the lobby, {LOBBY}",
      L("father", "The planner. The one my daughter almost threw her life away for.", "cold"),
      L("haruki", "Good afternoon, Mr. Tachibana. I'll need your guest list by Friday.", "polite, unbothered")),
    S("only one person: {KANNA} stopping short with a tray of glasses, surprised and delighted, {LOBBY}",
      L("kanna", "Mr. Aoyama?! You're planning a wedding HERE?", "surprised")),
    S("only two people: {KANNA} whispering to {HARUKI} behind her tray, {LOBBY}",
      L("kanna", "Daigo told me what you did. Turning down that rich lady for us. If you ever need anything here, "
        "anything, you ask me.", "grateful, whispering"),
      L("haruki", "Just get married on June first. That's all I need.", "warm")),
    S("only two people: {ERIKA} on the left looking at the sea, {HARUKI} beside her with his blue notebook, {TERRACE}",
      L("erika", "Sunflowers. I want sunflowers everywhere.", "wistful"), pos="erika:l"),
    S("close-up of an open blue notebook: an old page with a small drawing of sunflowers, a newer page beside it with "
      "the same sunflowers, no people",
      L("haruki", "You wanted sunflowers three years ago too.", "quiet")),
    S("only one person: close-up of {ERIKA}, caught off guard, {TERRACE}",
      L("erika", "...You kept that?", "soft, shaken")),
    S("exactly three people, each only once: {HINAKO} in the terrace doorway on the right lowering her camera, watching "
      "{ERIKA} and {HARUKI} (in his navy vest and long trousers) standing together by the railing on the left, {TERRACE}",
      L("hinako", "...Huh.", "to herself, curious"), pos="hinako:r"),

    # ---- The cake tasting ----
    S("wide shot: {ERIKA} on the left and {TAKUMA} beside her at a long table of wedding cakes, {HINAKO} with her camera "
      "on the right, a planner at the head of the table, {TASTING}",
      L("haruki", "Five cakes. Bunta has already tested three of them.", "dry"),
      L("bunta", "For quality.", "mouth full"), pos=EH),
    S("only one person: {MOTHER} gliding in through the door with a big warm smile, {TASTING}",
      L("mother", "Takuma, darling! Mother's here!", "gushing")),
    S("only two people: {MOTHER} pointing at a cake with a nutty praline topping, {TAKUMA} beside her, {TASTING}",
      L("mother", "Oh, the peanut praline! Takuma's favorite since he was a little boy!", "gushing")),
    S("only one person: close-up of {HARUKI} looking down at the blue notebook in his hand, {TASTING}",
      L("haruki", "...", "silent, thinking")),
    S("close-up of an open blue notebook held in a hand, on the page a small hand-drawn pencil sketch of a peanut with a "
      "big red X drawn over it, a pencil doodle, no real food, no faces",
      L(N, "Peanuts. Deathly.", "quiet")),
    S("only one person: close-up of {TAKUMA}, his smile frozen for half a second, sweat on his temple, {TASTING}",
      L("takuma", "Mother, you're thinking of my cousin. Ha ha. She's always mixing us up.", "laughing it off, tense")),
    S("only one person: close-up of {HINAKO} behind her camera, the shutter clicking, eyes narrowed, {TASTING}",
      L("hinako", "Click.", "quiet, under her breath"), react="haruki:frown:l"),

    # ---- Meanwhile: the car park ----
    S("only one person: wide shot of {TAKUMA} beside an expensive car on the phone, not smiling at all, a cold hard "
      "scheming face, narrowed eyes, {CARPARK}",
      L(N, "What I didn't know yet was what happened after the tasting.", "low"),
      L("takuma", "The old man signs the hotel over as a wedding gift. At the reception. Then we sell it and we're gone.",
        "cold, low")),
    S("close-up of a thick envelope handed through a car window to a hand in a lilac kimono sleeve, dusk, no faces",
      L("takuma", "And tell your uncles to stop overacting. Peanuts. Really.", "irritated")),

    # ---- The beach at sunset: Hinako ----
    S("only two people: wide shot of {HINAKO} sitting on a low sea wall with her camera, {HARUKI} walking up with two "
      "cans of juice, {BEACH}",
      L("haruki", "You took a picture of the cake. Why?", "curious")),
    S("only two people: {HINAKO} and {HARUKI} sitting side by side on the sea wall, Hinako showing him photos on her "
      "camera screen, {BEACH}",
      L("hinako", "I take pictures of things that don't fit. That mother doesn't fit. Neither does his family. Forty "
        "relatives and nobody has a baby photo of him.", "serious"), pos="hinako:r"),
    S("only one person: close-up of {HINAKO} with a teasing smile, the sunset behind her, {BEACH}",
      L("hinako", "Do you still love my sister?", "teasing")),
    S("only one person: close-up of {HARUKI} looking at the sea, calm, {BEACH}",
      L("haruki", "I love weddings. Hers is a job.", "calm")),
    S("only one person: close-up of {HINAKO} quieter, the camera lowered in her lap, {BEACH}",
      L("hinako", "Everyone always looks at Erika. I'm the spare. So I stand behind the camera. Nobody looks at the one "
        "holding it.", "quiet, honest")),
    S("only one person: close-up of {HARUKI} turning to her with a gentle look, {BEACH}",
      L("haruki", "I'm looking.", "gentle")),
    S("only one person: close-up of {HINAKO} blushing hard and lifting her camera in front of her face, comic anime "
      "style, {BEACH}",
      L("hinako", "...Don't say stuff like that to a girl with a camera. I'll print it.", "flustered")),
    S("only one person: wide shot from a hotel balcony at sunset, {ERIKA} at the railing looking down at two small "
      "figures sitting on the sea wall below",
      L("erika", "...", "silent, watching")),

    # ---- The seating chart ----
    S("wide shot: {ERIKA} on the left and {HINAKO} on the right at a table with a big seating chart, {HARUKI} in the "
      "middle holding name cards, {MEETING}",
      L("haruki", "The family table. Bride, groom, parents...", "businesslike"), pos=EH),
    S("close-up of a woman's hand in a cream silk sleeve slapping a small name card down on a seating chart, no faces, "
      "{MEETING}",
      L("erika", "I'll sit here for the rehearsal dinner. I need my planner close.", "cool, possessive")),
    S("close-up of a woman's hand in a denim sleeve slapping a second name card down on the other side, no faces, "
      "{MEETING}",
      L("hinako", "And I'll sit here. I need my subject close.", "cheeky")),
    S("{ERIKA} on the left and {HINAKO} on the right glaring at each other across {HARUKI} in the middle, sparks "
      "between their eyes, {MEETING}",
      L("erika", "You're spending a lot of time with my planner.", "cold"), L("hinako", "Your EX planner.", "sweet"),
      L("erika", "Hinako.", "warning"), L("hinako", "Sis.", "unbothered"), pos=EH, react="bunta:smile:r"),
    S("only one person: close-up of {HARUKI} holding a single empty name card, comic anime style, {MEETING}",
      L(N, "The groom's card was the only one nobody fought over.", "dry")),

    # ---- Night: the hotel corridor ----
    S("only two people: wide shot of a dim hotel corridor at night, {ERIKA} at a window in a cardigan over her blouse, "
      "{HARUKI} passing with a box of sunflowers, {CORRIDOR}",
      L("erika", "Haruki. Wait.", "quiet")),
    S("only two people: {ERIKA} and {HARUKI} by the window, the moon over the sea, {CORRIDOR}",
      L("erika", "I left because Dad said a planner couldn't keep a hotel alive. The bank was calling every day. I was "
        "scared.", "quiet, honest"),
      L("haruki", "And Takuma can?", "gentle"), L("erika", "He's buying the debts. He's saving us.", "defensive"),
      pos="erika:l"),
    S("only one person: close-up of {HARUKI}, {CORRIDOR}",
      L("haruki", "Do you love him?", "quiet")),
    S("only one person: close-up of {ERIKA} looking away, a long silence, {CORRIDOR}",
      L("erika", "...He's saving the hotel.", "small")),
    S("only one person: close-up of {HARUKI}, gentle, {CORRIDOR}",
      L("haruki", "That's not what I asked.", "gentle")),

    # ---- The shop at midnight: the rented family ----
    S("only two people: wide shot of the shop at night, {HARUKI} and {BUNTA} at the desk with a guest list, two phones "
      "and photos spread out, {SHOP}",
      L(N, "So I did what planners do. I called the guest list.", "calm")),
    S("only one person: close-up of {BUNTA} on the phone, confused, {SHOP}",
      L("bunta", "Uncle Shiba? ...The same man answered as Cousin Shiba. And Grandpa Shiba.", "confused")),
    S("close-up of a printed photo on a desk: a woman in a lilac kimono laughing with a group of people outside a small "
      "office with a smiling-family logo sign, no text",
      L("haruki", "Smile Family Staffing. Relatives for rent.", "grim")),
    S("only two people: {KANNA} in her waitress uniform bursting in through the shop door out of breath, {DAIGO} behind "
      "her, {SHOP}",
      L("kanna", "Mr. Aoyama! I heard him. In the hotel bar, on the phone. After the old man signs, we're gone.",
        "breathless, urgent")),
    S("only one person: close-up of {HARUKI} standing up with the blue notebook in his hand, grim, {SHOP}",
      L("haruki", "Then the wedding gift isn't a gift. It's the hotel.", "grim"), react="kanna:shock:l,bunta:shock:r"),

    # ---- Fired ----
    S("wide shot: {ERIKA_GOWN} on the left, {HARUKI} in the middle holding photos, {HINAKO} on the right, {SUITE}",
      L("haruki", "His mother is an actress. His relatives are rented. He wants the deed, Erika.", "steady"), pos=EH),
    S("only one person: close-up of {ERIKA_GOWN}, cold fury, {SUITE}",
      L("erika", "You're jealous. You want me back, so you'll ruin my wedding.", "cold, furious")),
    S("only two people: {HINAKO} on the right stepping in front of {HARUKI}, {SUITE}",
      L("hinako", "He's not jealous! I took those photos!", "angry"),
      L("erika", "Of course you'd take his side. You've been chasing him since day one.", "bitter, off-screen"),
      pos="hinako:r,erika:l"),
    S("only one person: close-up of {ERIKA_GOWN} pointing at the door, {SUITE}",
      L("erika", "Haruki. You're fired. Get off my wedding.", "icy")),
    S("only one person: wide shot of {HARUKI} at the open door, looking back once, safety pins on his vest, {SUITE}",
      L("haruki", "...Your hem is still two centimeters too long.", "quiet, sad")),
    S("only one person: close-up of {ERIKA_GOWN} alone, her hand clutching the lace hem, shaking, {SUITE}",
      L("erika", "...", "silent, shaking")),

    # ---- The plan ----
    S("exactly three people, each only once: {HARUKI} on the left, {HINAKO} in the middle and {KANNA} on the right around "
      "the desk in the shop at night, determined, {SHOP}",
      L("hinako", "I'm still the photographer. I run the slideshow at the reception.", "determined"),
      L("kanna", "I'm serving the head table.", "determined"),
      L("daigo", "I'm building the arch. Nobody looks at the carpenter.", "gruff, grinning, off-screen")),
    S("only one person: close-up of {HARUKI} opening the blue notebook to a fresh page, determined, {SHOP}",
      L("haruki", "Then we keep one promise. The best day of her life. Even if she hates me for it.", "determined")),

    # ---- The wedding day ----
    S("wide shot: {ERIKA_GOWN} in her white lace wedding gown and {TAKUMA} in his light gray suit sitting side by side at "
      "the head table on the left, {FATHER} standing beside them with a document and a pen, guests at round tables, {HALL}",
      L("father", "As our family tradition, a wedding gift. The deed to the Tachibana hotel.", "formal, proud")),
    S("close-up of a fountain pen hovering above the signature line of a formal document, no faces, {HALL}",
      L("takuma", "Go ahead, Father.", "smiling, eager")),
    S("only one person: wide shot of {HARUKI} in his navy vest walking in through the tall hall doors, {HALL}",
      L("haruki", "Excuse me. I'm the planner.", "calm, clear"), react="erika:shock:l"),
    S("only one person: close-up of {ERIKA_GOWN} standing up at the head table, {HALL}",
      L("erika", "I fired you!", "shocked, angry")),
    S("only one person: close-up of {HARUKI}, calm and steady, {HALL}",
      L("haruki", "I promised you the best day of your life. I keep my promises.", "steady")),
    S("wide shot: the big screen behind the head table lighting up, {HINAKO} at a projector on the right with a remote, "
      "{HALL}",
      L("hinako", "Slideshow time! Let's meet the groom's family!", "bright, dangerous"), pos="hinako:r"),
    S("close-up of a big screen showing a photo of a smiling older woman in a lilac kimono with a gray bun, standing "
      "outside a small office with a group of middle-aged men and women, all holding white envelopes of money and "
      "laughing, guests watching in the foreground, {HALL}",
      L("hinako", "Here's Mother on Tuesday. Getting paid.", "sweet, deadly"), react="father:shock:l"),
    S("close-up of a big screen showing a photo of a wedding cake with a nutty praline topping, {HALL}",
      L("haruki", "And here's the cake his mother ordered. His favorite. He's deathly allergic to peanuts. He told me "
        "himself.", "calm")),
    S("only two people: {KANNA} setting down a tray beside {FATHER} at the head table, speaking quietly but clearly, "
      "{HALL}",
      L("kanna", "And I heard him in the bar, sir. After you sign, they sell the hotel and disappear.", "brave")),
    S("only one person: close-up of {MOTHER} in her lilac kimono, embarrassed and cracking, {HALL}",
      L("mother", "I'm so sorry, dear. They paid us ten thousand yen each. I don't even like peanuts.", "embarrassed")),
    S("only one person: close-up of {TAKUMA}, not smiling, bitter and defeated, his jaw clenched, eyes dark, {HALL}",
      L("takuma", "Do you know what it's like to be nobody? Every promise I made got me further than the truth ever "
        "did.", "bitter")),
    S("only one person: close-up of {HARUKI}, {HALL}",
      L("haruki", "Promises only work if you keep them. That's the whole trick.", "quiet, firm")),
    S("close-up of an old man's hands in dark suit sleeves ripping a formal document into two pieces, the paper torn "
      "down the middle, pieces flying, no faces, {HALL}",
      L("father", "The police are already in the lobby. Kanna called them twenty minutes ago.", "hard"),
      react="erika:sad:l"),
    S("only one person: wide shot of {TAKUMA} being led out between two police officers, head down, ashamed, not smiling, "
      "guests standing, {HALL}",
      L(N, "The groom left before the cake. He wouldn't have eaten it anyway.", "dry")),

    # ---- The beach: Erika ----
    S("only two people: wide shot of {ERIKA_GOWN} barefoot at the water's edge at sunset, {HARUKI} a few steps behind "
      "her, {BEACH}",
      L("erika", "You were right. About him. And about me, three years ago.", "quiet")),
    S("only two people: {ERIKA_GOWN} turning to {HARUKI} with a sad smile, {BEACH}",
      L("erika", "I was scared, so I chose the safe promise. And it was the fake one.", "sad, honest"),
      L("haruki", "Next time, choose someone you're not scared to choose.", "gentle"),
      L("erika", "...Like Hinako chose you?", "knowing"), pos="erika:l"),
    S("only one person: close-up of {HARUKI}, caught off guard, blushing slightly, {BEACH}",
      L("haruki", "...Your hem is wet.", "flustered, dry"), react="erika:smile:l"),

    # ---- Epilogue ----
    S("wide shot of a small white chapel by the sea on a sunny day: Kanna (a sweet 25-year-old Japanese woman with short "
      "brown hair) as a bride in a long white wedding dress with long lace sleeves and a veil, and Daigo (a tanned "
      "27-year-old Japanese man with short black hair, no headband) in a black wedding suit, at the altar, the only "
      "bride and groom, an old grandmother in the front row looking out at the sea, guests smiling, {CHAPEL}",
      L(N, "On June first, Kanna and Daigo got married in the little chapel. Her grandmother saw the sea from her seat.",
        "warm"),
      L(N, "Mrs. Gondo came to the reception. The next week, she booked me for her daughter. Full price.", "wry, warm"),
      L(N, "The Tachibana hotel found a new investor. One who reads the guest list.", "warm")),

    # ---- Ending: the shop ----
    S("only two people: wide shot of the shop on a sunny day, {HARUKI} at his desk, {HINAKO} on the right leaning over "
      "the desk with her camera, {SHOP}",
      L("hinako", "So. Planner. Ever going to plan one for yourself?", "teasing"), pos="hinako:r"),
    S("only one person: close-up of {HARUKI} looking up from his desk, {SHOP}",
      L("haruki", "I'd need a promise first.", "quiet, smiling")),
    S("close-up of a woman's hand in a denim sleeve writing in a small blue notebook with a pencil, no faces, {SHOP}",
      L("hinako", "There. Now it's in the book. You have to keep it.", "soft, playful")),
    S("wide shot: {ERIKA} in the shop doorway on the left with sunglasses on her head and a confident smile, {HARUKI} at "
      "the desk, {HINAKO} on the right, {SHOP}",
      L("erika", "Haruki. I want to hire you again.", "confident"), L("haruki", "For what?", "wary"),
      L("erika", "To help me win you back.", "playful, bold"), pos=EH),
    S("only one person: close-up of {HINAKO} horrified, comic anime style, {SHOP}",
      L("hinako", "OVER MY DEAD BODY, SIS!", "shouting, outraged"), react="haruki:sweat:l"),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with a big cheerful smile, soft pink sparkly background",
      L("host", "The ex who wants him back or the little sister with the camera?! Who keeps the promise?", "excited")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "For episode two, comment SHIKI!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait).
FACES = {f"{who}_{face}": {"image": f"only one person: close-up of the face and shoulders of {C[FACE_KEY[who]]}, "
                                    f"{EXPR[face]}, looking at the viewer, plain soft pastel background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": "My Ex Hired Me to Plan Her Wedding... and Her Little Sister Says the Groom Is a Fraud | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "haruki", "erika", "hinako", "takuma", "father", "mother", "bunta", "kanna", "daigo", "gondo"]},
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
