"""Builds script.json for KYOUDAI ("siblings"), a ~16-minute "manga dub" rom-com mystery (16:9), episode 1.

Run: python3 projects/manga/kyoudai/build.py
Original story and characters (trend, Oct-Dec 2026: "I Got Sold to a Rich Family, and Their 3 Daughters Fell for Me",
307K views, 6.3x). Takeru Mochizuki (30), a former paramedic working night shifts at a convenience store to pay his
late mother's hospital debt, saves an old man who collapses outside the store and refuses the reward. The man is the
dying tycoon Tetsuzo Hoshimiya; he buys Takeru's debt and hires him for one year as the live-in caretaker of his house
and his three grown daughters, who suspect each other of wanting the inheritance: ice-cold eldest Kaori (32), wild
middle sister Erina (28) and sweet youngest Mai (24). All three fall for him. Takeru keeps a paramedic's care log of
every meal and every dose, and two potted plants on his windowsill. The log shows the old man gets worse only after
Mai's Sunday herb tea; the plant he watered with that tea dies. Mai never knew: her fiance, the family doctor
Kurosu, gave her the "heart blend" every Saturday so the old man would die before changing his will. The truth comes out at Tetsuzo's seventieth birthday dinner.
Theme: who takes care of you when nobody is watching. Adult cast (24-70; Takeru's mother only in a sepia memory).
No kisses; Takeru cares for all three sisters and chooses none of them (the channel owner's call). Fixed sides: Kaori always on the right of the frame, Erina always on the left.
Every change of place is bridged (tools/transitions.py); papers, screens and labels never show real text (STYLE.md).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

TAKERU_FACE = ("a 30-year-old Japanese man with short messy dark brown hair, warm steady brown eyes, a strong jaw and a "
               "thin white scar on the back of his left hand")
KAORI_FACE = ("a beautiful 32-year-old Japanese woman with long glossy jet-black hair tied in a sleek high ponytail, a few loose strands framing her face, cold "
              "narrow dark eyes, red lips and small pearl earrings")
ERINA_FACE = ("a glamorous 28-year-old Japanese woman with wavy ash-blonde hair to her shoulders, a playful smirk, "
              "smoky eye makeup and gold hoop earrings")
MAI_FACE = ("a gentle 24-year-old Japanese woman with soft light-brown hair in a loose low braid over one shoulder, big "
            "innocent eyes and a shy smile")
C = {
    "TAKERU": (f"Takeru ({TAKERU_FACE}, wearing a plain black long-sleeved shirt with the sleeves pushed up, dark "
               "trousers and a black apron)"),
    "TAKERU_STORE": (f"Takeru ({TAKERU_FACE}, wearing a green-and-white convenience store uniform vest over a gray "
                     "shirt)"),
    "TAKERU_SUIT": f"Takeru ({TAKERU_FACE}, wearing a dark gray suit, a white shirt and a black tie)",
    "KAORI": (f"Kaori ({KAORI_FACE}, wearing a fitted black blazer over a white turtleneck and black trousers)"),
    "KAORI_HOME": f"Kaori ({KAORI_FACE}, wearing a long gray knit cardigan over white pajamas)",
    "KAORI_DRESS": f"Kaori ({KAORI_FACE}, wearing a long-sleeved deep red evening dress with a high neck)",
    "ERINA": (f"Erina ({ERINA_FACE}, wearing an oversized cream knit sweater slipping off one shoulder and short "
              "denim shorts)"),
    "ERINA_DRESS": f"Erina ({ERINA_FACE}, wearing a gold off-the-shoulder knee-length cocktail dress)",
    "MAI": (f"Mai ({MAI_FACE}, wearing a soft pastel green cardigan over a white blouse and a long beige skirt)"),
    "MAI_DRESS": f"Mai ({MAI_FACE}, wearing a long-sleeved pale pink dress with a lace collar)",
    "TETSUZO": ("Tetsuzo Hoshimiya (a frail 70-year-old Japanese man with thick white hair swept back, bushy white "
                "eyebrows and a sharp hawk nose, wearing a dark green silk robe over pajamas)"),
    "TETSUZO_COAT": ("Tetsuzo Hoshimiya (a frail 70-year-old Japanese man with thick white hair swept back, bushy "
                     "white eyebrows and a sharp hawk nose, wearing a long black wool coat and a gray scarf)"),
    "KUROSU": ("Dr. Kurosu (a handsome 38-year-old Japanese man with neat slicked-back black hair, rimless glasses and "
               "a soft polite smile, wearing a light gray suit and a lavender tie)"),
    "FUYU": ("Mrs. Fuyu (a small round 68-year-old Japanese housekeeper with gray hair in a tight bun and sharp little "
             "eyes, wearing a black dress with a white apron)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
P = {
    "STORE_OUT": ("outside a small plain convenience store late at night, bright glass windows with nothing stuck on "
                  "them, a plain blank white sign board, a plain white vending machine with no labels, rain on the "
                  "pavement, no writing anywhere"),
    "STORE": ("inside a small convenience store late at night, a counter, shelves of snacks with no writing on the "
              "packages, bright white light"),
    "GATE": ("in front of the tall black iron gates of a huge old Japanese-Western mansion, stone walls, pine trees, "
             "a gray sky"),
    "HALL": ("in the grand entrance hall of an old mansion, a wide wooden staircase, a crystal chandelier, dark wood "
             "panels, a tall grandfather clock"),
    "DINING": ("in a long formal dining room of an old mansion at night, a long table with a white cloth, silver "
               "candlesticks, a chandelier, tall windows"),
    "BEDROOM": ("in an old man's large bedroom in a mansion, a big wooden bed, a bedside table with a water glass and "
                "a teacup, heavy curtains, a reading lamp"),
    "KITCHEN": ("in a big old-fashioned mansion kitchen early in the morning, copper pots on the wall, a wide wooden "
                "table, a window with morning light"),
    "STAFF_ROOM": ("in a small plain staff bedroom in a mansion at night, a narrow bed, a desk with a notebook, a "
                   "windowsill with two small potted plants side by side"),
    "GREENHOUSE": ("inside a glass greenhouse full of potted herbs and small flowers, a wooden bench with a teapot and "
                   "cups, afternoon sunlight"),
    "TERRACE": ("on a wide stone terrace of a mansion at night, a stone railing, a garden with lanterns below, the "
                "moon"),
    "SHOW": ("backstage at a small fashion show at night, racks of colorful dresses, a mirror with round light "
             "bulbs, a curtain to the runway"),
    "STUDY": ("in a dark wood-paneled study at night, a big desk with a green banker's lamp, shelves of books with "
              "plain spines, a leather sofa"),
    "GARDEN": ("in a Japanese garden of a mansion in the morning, a koi pond, a stone bridge, maple trees"),
    "HOSPITAL": ("in a quiet hospital corridor at night, a row of chairs, a vending machine, soft green floor, a "
                 "window with city lights"),
    "BIRTHDAY": ("in a long formal dining room of an old mansion at night decorated for a birthday, a long table with "
                 "a white cloth and a big white cake with no writing, silver candlesticks, a chandelier, guests in "
                 "evening clothes"),
    "MEMORY": ("in warm sepia flashback light, in a small hospital room years ago, a narrow bed, a window, a paper "
               "crane hanging from the curtain rail"),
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
US = "a small round ceramic teapot painted with little green leaves"
PLANTS = ("two small identical potted basil plants side by side on a windowsill, the left one green and healthy, the "
          "right one wilted, brown and drooping")

# ElevenLabs v3 voices (premade, plus the host from the voice library)
CAST = {
    "narrator": "iP95p4xoKVk53GoZ742B",   # Chris: Takeru telling the story
    "takeru": "iP95p4xoKVk53GoZ742B",     # Chris: calm, kind, dry
    "kaori": "pFZP5JQG7iQjIQuC4Bku",      # Lily: cold, precise, soft underneath
    "erina": "cgSgspJ2msm6clMCkdW9",      # Jessica: playful, loud, flirty
    "mai": "EXAVITQu4vr4xnSDxMaL",        # Sarah: sweet, gentle
    "tetsuzo": "pqHfZKP75CvOlQylNhV4",    # Bill: the old tycoon
    "kurosu": "CwhRBWXzGAHq8TQ4Fs17",     # Roger: the smooth doctor
    "fuyu": "Xb7hH8MSUJpSbSDYk0k2",       # Alice: the sharp housekeeper
    "mom": "FGY2WhTYpPnrIDTdsKH5",        # Laura: Takeru's late mother in the memory
    "guest": "onwK4e9ZLuTAKqWW03F9",      # Daniel: the store manager / a guest / a detective
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["takeru", "tetsuzo", "kurosu", "guest"]
FEMALE = ["kaori", "erina", "mai", "fuyu", "mom", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "takeru": "am_michael", "kaori": "bf_emma", "erina": "af_sky", "mai": "af_bella",
          "tetsuzo": "bm_george", "kurosu": "am_eric", "fuyu": "bf_isabella", "mom": "af_heart", "guest": "am_adam",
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
    sc = {"image": image.format(**C, **P, SPACE=SPACE, W=W, US=US, PLANTS=PLANTS) + room + ", " + STYLE,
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
    # ---- Cold open: the birthday ----
    S("only one person: close-up of {TETSUZO} at the head of a long birthday table, gripping the tablecloth, pale and "
      "sweating, a teacup tipped over beside his plate, {BIRTHDAY}",
      L("tetsuzo", "...Again. It's happening again.", "weak, gasping")),
    S("only two people: {ERINA_DRESS} on the left pointing across the table at {KAORI_DRESS} on the right, both "
      "standing, {BIRTHDAY}, {SPACE}",
      L("erina", "You did this! You want the company so badly you can't wait for him to die!", "shrill"),
      L("kaori", "Me? You owe forty million yen to people with tattoos, Erina.", "icy"), pos="erina:l"),
    S("only one person: close-up of {KAORI_DRESS} turning her cold eyes toward the side of the table, pointing, "
      "{BIRTHDAY}",
      L("kaori", "Or him. The caretaker. He brings Father's tray every single night.", "cold"),
      react="takeru:shock:l"),
    S("only two people: {TAKERU_SUIT} kneeling beside the chair of {TETSUZO} who is slumped and pale at the head of the "
      "table, Takeru holding two fingers to the old man's wrist, calm and serious, {BIRTHDAY}",
      L("takeru", "Nobody touch his cup. Nobody leave this room.", "calm, commanding"),
      L(N, "Three months ago, I sold rice balls at three in the morning. Now three heiresses were accusing each other "
           "of murder.", "dry")),
    S("only one person: close-up of {MAI_DRESS} standing behind the others, both hands over her mouth, tears in her eyes, "
      "{BIRTHDAY}",
      L("mai", "Please stop fighting! Papa needs a doctor!", "crying")),
    S("only one person: close-up of {TAKERU_SUIT} looking down at a small notebook in his hand, {BIRTHDAY}",
      L(N, "My name is Takeru Mochizuki. And I already knew which one of them it was.", "quiet")),

    # ---- Three months earlier: the store ----
    S("only one person: {TAKERU_STORE} carrying a bag of trash out of a convenience store into the rain at night, "
      "{STORE_OUT}, {SPACE}",
      L(N, "Three months earlier. The night shift. I used to be a paramedic.", "quiet"),
      L(N, "Then my mother got sick, and I worked three jobs, and she still died. The bills didn't.", "flat"),
      bridge="time card: three months earlier, a convenience store at night"),
    S("only two people: {TAKERU_STORE} kneeling in the rain beside {TETSUZO_COAT} who has collapsed by a vending "
      "machine, Takeru pressing two fingers to the old man's neck, {STORE_OUT}, {SPACE}",
      L("takeru", "Sir! Can you hear me? Stay with me. Look at me.", "urgent, steady"),
      L(N, "Old habits. I knew what to do before I knew I was doing it.", "quiet")),
    S("only one person: close-up of {TETSUZO_COAT} lying on a hospital bed with an oxygen tube, his sharp eyes open, "
      "{HOSPITAL}",
      L("tetsuzo", "The doctor says you saved my life, boy. Name a number.", "gruff"),
      bridge="the next morning, the hospital"),
    S("only one person: close-up of {TAKERU_STORE} shaking his head with a tired small smile, {HOSPITAL}",
      L("takeru", "No number. You'd have done the same.", "simple")),
    S("only one person: close-up of {TETSUZO_COAT} laughing hoarsely, {HOSPITAL}",
      L("tetsuzo", "I would not. I'd have stepped over me. That's how I got rich.", "dry"),
      L("tetsuzo", "Eight million yen. Your mother's hospital bill. I bought it this morning.", "sly")),
    S("only one person: close-up of {TETSUZO_COAT} holding up a blank sheet of paper between two fingers, {W}, "
      "{HOSPITAL}",
      L("tetsuzo", "Now you owe me. One year. Live in my house and take care of it. And my daughters.", "commanding"),
      L(N, "That's how I was sold to the Hoshimiya family.", "dry")),

    # ---- The three sisters ----
    S("wide shot of {TAKERU} standing small in front of huge black iron gates opening slowly, carrying one old "
      "sports bag, {GATE}",
      L(N, "Tetsuzo Hoshimiya. Hotels, shipping, half the harbor. And, the doctors said, maybe one year left.", "low"),
      bridge="three days later, the gates of the Hoshimiya mansion"),
    S("only two people: {FUYU} on the left looking him up and down, {TAKERU} on the right holding his bag, the "
      "grand staircase behind them, {HALL}, {SPACE}",
      L("fuyu", "Fuyu. Housekeeper. Forty years. Six caretakers before you. Longest lasted nine days.", "clipped"),
      L("takeru", "What happened on day ten?", "dry"),
      L("fuyu", "Ask the daughters.", "ominous"), pos="fuyu:l", bridge="inside, the entrance hall"),
    S("only one person, nobody else in the hall: {KAORI} coming down the grand staircase with a tablet, not looking at him, the hall empty, {HALL}, {SPACE}",
      L(N, "The eldest. Kaori. She ran the company while her father was sick. Everyone said she wanted his chair.",
        "low"),
      L("kaori", "A convenience store clerk. Father's taste gets worse every year.", "cold")),
    S("only one person, nobody else in the hall: {ERINA} leaning over the stair railing above with a wicked grin, the hall empty, {HALL}, {SPACE}",
      L(N, "The middle one. Erina. Fashion designer. Famous at every club in Tokyo.", "dry"),
      L("erina", "Ooh, this one's cute. I give him three days.", "teasing")),
    S("only one person: close-up of {MAI} at the foot of the stairs holding a small teapot, smiling shyly, {US}, {HALL}",
      L(N, "And the youngest. Mai. Studying herbal medicine. The only one who said welcome.", "warm"),
      L("mai", "Welcome, Mochizuki-san. I made tea. It's chamomile from my greenhouse.", "sweet")),
    S("only three people: {ERINA} on the left and {KAORI} on the right glaring at each other across a long dinner table, "
      "{MAI} between them looking down at her plate, {DINING}, {SPACE}",
      L("erina", "Pass the salt, Madam President. Or is that in the will too?", "sarcastic"),
      L("kaori", "Pay your tailor, Erina. He called the office again.", "icy"), pos="erina:l,kaori:r",
      bridge="that evening, the first dinner"),
    S("only one person: close-up of a single young woman sitting alone at the table, {MAI} pushing peas around her plate, forcing a smile, nobody else in the picture, {DINING}",
      L("mai", "Um... Mochizuki-san, do you like the soup? I helped Fuyu make it.", "small, hopeful"),
      react="erina:smirk:l"),
    S("only one person: close-up of a single man sitting alone at the table, {TAKERU} with a spoon halfway to his mouth, a big comic sweat drop, nobody else in the picture, {DINING}",
      L("takeru", "It's very good. Is dinner always like this?", "careful"),
      L("erina", "No. Usually someone throws a glass.", "cheerful"), react="kaori:frown:r"),
    S("only one person: close-up of {FUYU} clearing plates, muttering, {DINING}",
      L("fuyu", "Day ten, the last caretaker got the glass. Duck early.", "dry")),

    # ---- The moral choice: the first night ----
    S("only two people: {TETSUZO} sitting up in his bed, {TAKERU} beside the bed writing in a small notebook, "
      "{BEDROOM}, {SPACE}",
      L(N, "That first night, I started a care log. Paramedic habit. Every meal, every pill, every cup.", "quiet"),
      L("tetsuzo", "You write down my tea? What are you, the tax office?", "grumpy"), pos="tetsuzo:l",
      bridge="that night, the old man's bedroom"),
    S("only one person: close-up of {TETSUZO} lowering his voice, eyes sharp, {BEDROOM}",
      L("tetsuzo", "Listen. I'm changing my will on my seventieth birthday. Everything to a children's hospital. "
                   "In my wife's name.", "low"),
      L("tetsuzo", "Somebody in this house would rather I didn't make it to seventy.", "grim")),
    S("only one person: close-up of {TETSUZO} holding out a thick envelope, {W}, {BEDROOM}",
      L("tetsuzo", "Take this. Five million. Tell me which daughter, and you walk away debt-free tomorrow.", "testing"),
      react="takeru:frown:r"),
    S("only one person: close-up of {TAKERU} pushing the envelope back across the bedside table, {BEDROOM}",
      L("takeru", "I'm not a spy, Mr. Hoshimiya. I'm your caretaker.", "firm"),
      L("takeru", "If someone's hurting you, I'll find out. Not for money. Because it's my job.", "steady")),
    S("only one person: close-up of {TETSUZO} smiling slowly for the first time, {BEDROOM}",
      L("tetsuzo", "...Good answer. The last six took the envelope.", "satisfied")),

    # ---- Small things ----
    S("only two people: {TAKERU} frying eggs at a big stove, {FUYU} watching with her arms crossed, {KITCHEN}, {SPACE}",
      L(N, "I cooked. I fixed the boiler. I learned the house.", "warm"),
      L("fuyu", "Too much salt. ...Do it again tomorrow.", "grudging"), bridge="the next morning, the kitchen"),
    S("only one person: close-up of {FUYU} peeling an apple with a small knife, eyes narrowed, {KITCHEN}",
      L("fuyu", "A word of advice, boy. The doctor comes on Mondays. Lately he also comes on Saturdays.", "low"),
      L("fuyu", "Nobody in this house is sick on Saturdays.", "meaningful")),
    S("only one person: close-up of {TAKERU} pausing with the frying pan, thinking, {KITCHEN}",
      L("takeru", "Why tell me?", "curious"),
      L("fuyu", "Because you're the first one who asked how my knee was.", "gruff, warm")),
    S("only one person: {KAORI_HOME} at the kitchen table at two in the morning slurping instant ramen, caught, eyes "
      "wide, {KITCHEN}, {SPACE}",
      L(N, "And I learned that the ice queen couldn't sleep. And ate instant ramen at two in the morning.", "teasing"),
      L("kaori", "If you tell anyone, I'll have you deported.", "mouth full"),
      L("takeru", "I'm Japanese.", "deadpan"), bridge="that night, the kitchen"),
    S("only two people: {TAKERU} on the left setting down a bowl of real homemade ramen with an egg in front of "
      "{KAORI_HOME} on the right, {KITCHEN}, {SPACE}",
      L("takeru", "Instant ramen is a cry for help. Here.", "gentle"),
      L("kaori", "...It has an egg. Nobody makes me an egg.", "quiet, stunned"), pos="kaori:r"),
    S("only one person: close-up of {KAORI_HOME} eating with her eyes lowered, cheeks pink, {KITCHEN}",
      L("kaori", "Everyone thinks I want the company. I want my father to stop dying. That's all.", "small"),
      L(N, "That was the first night she slept more than three hours. She told me that a month later.", "warm")),
    S("only two people: {KAORI} on the right behind a big desk flipping through a small notebook, {TAKERU} on the left "
      "standing in front of the desk, {W}, {STUDY}, {SPACE}",
      L("kaori", "Fuyu says you write everything down. Meals. Pills. Even his tea. Why?", "suspicious"),
      L("takeru", "I was a paramedic. If you don't write it down, it didn't happen.", "simple"), pos="kaori:r",
      bridge="the next day, the study"),
    S("only one person: close-up of a single woman standing alone behind a desk, {KAORI} closing a notebook and looking up, "
      "something changing in her eyes, nobody else in the picture, {STUDY}",
      L("kaori", "A paramedic who sells rice balls at three in the morning.", "quiet"),
      L("takeru", "My mother's bills. Paramedics don't make three jobs' worth.", "dry")),
    S("only one person: close-up of a single woman alone, {KAORI} holding out a small notebook toward the viewer, cheeks faintly pink, nobody else in the picture, {STUDY}",
      L("kaori", "...Keep writing. And add a line. Kaori ate ramen at two a.m. She liked the egg.", "stiff, shy")),
    S("only one person: {ERINA} lounging on the stone railing of the terrace in the moonlight, holding a wine glass, "
      "{TERRACE}, {SPACE}",
      L("erina", "Caretaker! Take care of ME. I'm lonely, and the moon is boring.", "flirty"),
      bridge="a week later, the terrace at night"),
    S("only two people, each with exactly two arms and two hands: {ERINA} on the left standing with both arms crossed "
      "and a flirty smile, {TAKERU} on the right holding one neatly folded beige blanket in both hands against his chest, "
      "calm and unimpressed, a small gap between them, {TERRACE}, {SPACE}",
      L("erina", "Everyone in this house wants something from Daddy. What do you want, cutie?", "sultry"),
      L("takeru", "For you to put on a blanket. It's eight degrees.", "deadpan"), pos="erina:l"),
    S("only one person: close-up of {ERINA} with a thick beige wool blanket draped over her back and around both shoulders like a cape, her two hands pulling its two front edges together closed in front of her chest, laughing with her cheeks a little pink, exactly two arms and two hands, {TERRACE}",
      L("erina", "Ugh, you're a grandpa. ...Fine. You're the first man who ever gave me a blanket instead of a drink.",
        "softening")),
    S("only one person, nobody else in the picture: close-up of {KAORI} standing alone inside at a dark window, looking down through the glass, frowning, moonlight on her face, {TERRACE}",
      L(N, "Somebody was watching from the window upstairs.", "teasing"), react="kaori:frown:r"),
    S("only two people: {ERINA} on the left kneeling and pinning the hem of a simple blue dress on a mannequin, "
      "{TAKERU} on the right holding a box of pins, {SHOW}, {SPACE}",
      L("erina", "Everyone thinks the forty million went on parties. Want to know where it really went?", "quiet"),
      pos="erina:l", bridge="that weekend, backstage at Erina's show"),
    S("only one person, nobody else in the picture: close-up of {ERINA} holding a small red pin cushion, looking down and away, a bitter little smile, {SHOW}",
      L("erina", "A sewing school. For girls with no money. Daddy calls it my expensive hobby.", "bitter"),
      L("erina", "Tell anyone and I'll dress you in sequins.", "threatening, soft")),
    S("only one person: close-up of {TAKERU} smiling gently, {SHOW}",
      L("takeru", "Your secret's safe. The sequins too.", "warm"), react="erina:pout:l"),
    S("only three people: {ERINA} on the left sitting on the kitchen counter, {KAORI_HOME} on the right in the doorway "
      "frozen, {TAKERU} at the stove between them holding a ladle, {KITCHEN}, {SPACE}",
      L("erina", "Oh! Big sister! Takeru makes ramen at two a.m. Did you know? We're on a date.", "teasing"),
      L("kaori", "That is MY ramen. He makes it for ME.", "furious, blushing"), pos="erina:l,kaori:r",
      bridge="that night, the kitchen at two a.m."),
    S("only one person: close-up of {TAKERU} sweating, holding two bowls, {KITCHEN}",
      L("takeru", "There's enough for both of you. Please don't throw a glass.", "nervous")),
    S("only two people: {MAI} on the left pouring tea from {US} into two cups, {TAKERU} on the right on a wooden bench, "
      "{GREENHOUSE}, {SPACE}",
      L("mai", "I make Papa's Sunday tea myself. My own herbs. It's the only thing he lets me do.", "sweet"),
      L("mai", "Everyone treats me like a baby. Even Papa.", "sad"), pos="mai:l",
      bridge="Sunday afternoon, Mai's greenhouse"),
    S("only one person: close-up of {MAI} smiling at him over her teacup, {GREENHOUSE}",
      L("mai", "You're the only one who listens to me, Mochizuki-san.", "soft"), react="takeru:sweat:r"),
    S("only two people: {TETSUZO} on the left in his bed and {TAKERU} on the right on a chair, a wooden shogi board "
      "on a tray between them, {BEDROOM}, {SPACE}",
      L("tetsuzo", "My wife used to beat me at this. Mai has her hands. Gentle. She was four when her mother died.",
        "soft"),
      L("takeru", "Do you tell her that?", "quiet"), pos="tetsuzo:l", bridge="that evening, the old man's bedroom"),
    S("only one person: close-up of {TETSUZO} looking at the shogi pieces, ashamed, {BEDROOM}",
      L("tetsuzo", "I never tell any of them anything. That's how I raised three strangers.", "regretful"),
      L("tetsuzo", "Your move, caretaker.", "gruff")),

    # ---- The pattern ----
    S("close-up of a small open notebook on a desk under a lamp, a pen, {W}, no faces, {STAFF_ROOM}",
      L(N, "Six weeks of care log. And a pattern I didn't want to see.", "low"),
      L(N, "Every Monday morning, he was worse. Dizzy, sweating, his heart racing.", "low"),
      bridge="six weeks later, Takeru's room at night"),
    S("only one person: close-up of {TAKERU} at his desk at night staring at the notebook, troubled, {STAFF_ROOM}",
      L(N, "Every Sunday afternoon, he drank one thing nobody else touched.", "slow"),
      L(N, "Mai's tea.", "cold")),
    S("only one person: close-up of {TAKERU} rubbing his face with both hands, {STAFF_ROOM}",
      L("takeru", "No. Not her. She cries when Fuyu kills a spider.", "denial")),
    S("only one person: {TAKERU} watering one of two small identical potted basil plants on a windowsill with tea from "
      "a cup, the other plant beside it, {STAFF_ROOM}, {SPACE}",
      L(N, "So I did the only honest thing I could think of.", "quiet"),
      L(N, "Two plants. One got water. One got the tea she poured for her father.", "quiet")),

    # ---- Kurosu ----
    S("only two people: {KUROSU} on the left closing a doctor's bag beside the bed, {TETSUZO} on the right asleep, "
      "{BEDROOM}, {SPACE}",
      L(N, "And there was Dr. Kurosu. The family doctor. And Mai's fiancé.", "low"),
      L("kurosu", "His heart is simply old, Mochizuki-san. You worry too much. Leave the medicine to doctors.",
        "smooth"), pos="kurosu:l", bridge="Monday morning, the old man's bedroom"),
    S("only one person: close-up of {KUROSU} smiling politely with cold eyes behind rimless glasses, {BEDROOM}",
      L("kurosu", "A convenience store clerk with a notebook. How sweet.", "condescending"),
      react="takeru:frown:r"),
    S("only two people: {MAI} on the left resting her head on the shoulder of {TAKERU} on the right on the greenhouse "
      "bench, a teacup in his hands untouched, {GREENHOUSE}, {SPACE}",
      L("mai", "I'm so tired, Mochizuki-san. Can I stay like this a little?", "sleepy, sweet"),
      L(N, "I held the cup. I didn't drink it. I hated myself for not drinking it.", "low"), pos="mai:l",
      bridge="Sunday afternoon, the greenhouse"),
    S("only one person: close-up of {KAORI} at the greenhouse door, gripping the frame, jaw tight, {GREENHOUSE}",
      L("kaori", "Mai. Father's asking for you.", "tight"),
      L("kaori", "And you. My study. Now. The log is late.", "jealous, icy")),
    S("only two people: {KUROSU} on the left blocking {TAKERU} on the right in the dim entrance hall at night, "
      "smiling, {HALL}, {SPACE}",
      L("kurosu", "Mai says you didn't drink her tea today. That hurt her feelings.", "soft, threatening"),
      L("takeru", "I'm a coffee man.", "flat"), pos="kurosu:l", bridge="that night, the entrance hall"),
    S("only one person, nobody else in the hall: close-up of {KUROSU} leaning in toward the viewer, rimless glasses glinting, the dark hall empty behind him, {HALL}",
      L("kurosu", "Caretakers come and go, Mochizuki-san. Six before you. Be careful you're not the seventh.",
        "whisper, cold"), pos="kurosu:tl", react="takeru:frown:r"),

    # ---- The jealousy ----
    S("only two people: {ERINA} on the left grabbing the arm of {TAKERU} at the foot of the stairs, {KAORI} on the "
      "right coming down with a cold glare, {HALL}, {SPACE}",
      L("erina", "Takeru's driving me to my fashion show tonight. Right, Takeru?", "sweet, possessive"),
      L("kaori", "Takeru is driving Father to the cardiologist tonight. He's not your chauffeur.", "icy"),
      pos="erina:l,kaori:r", bridge="that evening, the entrance hall"),
    S("only one person, nobody else in the hall: close-up of {ERINA} sticking her tongue out teasingly, the hall empty behind her, {HALL}",
      L("erina", "Since when do you call him Takeru, big sister?", "teasing"), react="kaori:pout:r"),
    S("only one person: close-up of {KAORI} blushing furiously and turning away, {HALL}",
      L("kaori", "Since he became an employee of this house. It's a name. People have them.", "flustered")),
    S("only one person: close-up of {TAKERU} sweating between them with his car keys raised, {HALL}",
      L("takeru", "I'm driving your father. Then I'm sleeping. Both of you, eat something.", "exhausted")),

    # ---- Meanwhile ----
    S("only two people: {KUROSU} on the left handing a small cloth pouch of dried leaves to {MAI} on the right on the "
      "greenhouse bench at night, {GREENHOUSE}, {SPACE}",
      L(N, "Meanwhile, in the greenhouse.", "neutral"),
      L("kurosu", "A new blend for your father's heart, Mai. From a specialist. A little more in Sunday's pot.",
        "soft, kind"), pos="kurosu:l", bridge="meanwhile, the greenhouse at night"),
    S("only one person: close-up of {MAI} hugging the little pouch to her chest, eyes shining, {GREENHOUSE}",
      L("mai", "Really? I can help Papa? Kaori runs the company, Erina's famous... I just make tea.", "happy, shy"),
      L("mai", "Thank you, Kurosu-san. You're the only one who lets me help.", "grateful")),
    S("only one person: close-up of {KUROSU} alone in the dark greenhouse after she leaves, his smile turning cold, "
      "{GREENHOUSE}",
      L("kurosu", "He changes the will on his birthday. Before that, the old man has to go.", "cold, quiet"),
      L("kurosu", "Mai brews it. The caretaker carries it. And the doctor signs the certificate.", "smug")),

    # ---- The memory ----
    S("only two people: a young version of Takeru at 25 in a paramedic uniform sitting beside a hospital bed, holding "
      "the hand of a thin smiling middle-aged woman in the bed, {MEMORY}, {SPACE}",
      L("mom", "Takeru. Don't save me. Save the ones nobody's watching.", "weak, smiling"),
      L(N, "My mother's last words. She never liked a fuss.", "soft"), bridge="memory: five years earlier"),
    S("only one person: close-up of a single man standing alone, {TAKERU} seen from the side at his window at night, looking down at two small potted plants on the sill, nobody else in the room, {STAFF_ROOM}",
      L(N, "Somebody was hurting the old man while everyone watched the wrong daughter.", "quiet"),
      bridge="back to the present, Takeru's room"),

    # ---- The setup ----
    S("only three people: {KUROSU} holding up a small pill bottle with no label in front of {KAORI} and {TAKERU}, "
      "{BEDROOM}, {SPACE}",
      L("kurosu", "I found this in the caretaker's room. Heart pills. The wrong ones. Hidden in his desk.", "grave"),
      L(N, "Two days before the birthday, it happened. Exactly the way he planned.", "cold"),
      bridge="two days before the birthday, the old man's bedroom"),
    S("only one person: close-up of {KAORI} looking at Takeru, torn and pale, {BEDROOM}",
      L("kaori", "Takeru. Tell me that isn't yours.", "shaking")),
    S("only one person: close-up of a single man alone, {TAKERU} facing the viewer, meeting her eyes calmly, nobody else in the picture, {BEDROOM}",
      L("takeru", "It isn't mine. But I can't prove it tonight. Give me until the birthday.", "steady")),
    S("only one person: close-up of {ERINA} in the doorway with her arms crossed, unusually serious, {BEDROOM}",
      L("erina", "Oh, please. Takeru gave me a blanket. Poisoners don't give blankets.", "dry"),
      L("erina", "...I'm with him. Weirdly.", "grudging")),
    S("only one person: close-up of {KAORI} closing her eyes, then nodding once, {BEDROOM}",
      L("kaori", "Until the birthday. If you're wrong, I'll call the police myself.", "quiet, iron")),

    # ---- The night before ----
    S("only two people: {KAORI_HOME} on the left sitting on the edge of his narrow bed, {TAKERU} on the right at his "
      "desk, the two potted plants on the windowsill between them, {STAFF_ROOM}, {SPACE}",
      L(N, "The night before the birthday, she came to my room. For the first time.", "quiet"),
      L("kaori", "I lied. I never thought it was you. Not for one second.", "soft"), pos="kaori:r",
      bridge="the night before the birthday, Takeru's room"),
    S("only one person: close-up of {KAORI_HOME} looking at the windowsill, {STAFF_ROOM}",
      L("kaori", "Why is one of your plants dead?", "curious")),
    S("close-up of {PLANTS}, a teacup beside the wilted one, moonlight, no faces, {STAFF_ROOM}",
      L("takeru", "The healthy one gets water. The dead one got three Sundays of your father's tea.", "quiet"),
      L("kaori", "Three Sundays... and it's dead?", "whisper")),
    S("only one person: close-up of {KAORI_HOME} with her hand over her mouth, eyes filling with tears, {STAFF_ROOM}",
      L("kaori", "Mai...? No. Mai cries over spiders.", "breaking"),
      L("takeru", "Not Mai. Mai only brews what she's given. Who gives Mai the leaves, Kaori?", "quiet")),
    S("only two people: {TAKERU} on the left holding both her hands, {KAORI_HOME} on the right crying, {STAFF_ROOM}, "
      "{SPACE}",
      L("takeru", "Fuyu sees the doctor in the greenhouse every Saturday. With a little cloth pouch.", "gentle"),
      L("kaori", "Kurosu... Then protect Mai tomorrow. Whatever happens. Promise me.", "crying, fierce"),
      pos="kaori:r"),
    S("only two people: {TETSUZO} on the left sitting up in bed, {TAKERU} on the right showing him the notebook, "
      "{BEDROOM}, {SPACE}",
      L("takeru", "Tonight, drink only a sip of the tea. Mai doesn't know what's in it. Her fiancé does.", "quiet, urgent"),
      L("tetsuzo", "Kurosu? The boy I trusted with my heart...", "shaking"), pos="tetsuzo:l",
      bridge="the morning of the birthday, the old man's bedroom"),
    S("only one person: close-up of {TETSUZO} with tears in his eyes, gripping the bedsheet, {BEDROOM}",
      L("tetsuzo", "If you're wrong, I'll throw you in the harbor myself.", "breaking"),
      L("tetsuzo", "...And Mai trusted him because I never once looked at her. That part is my fault.", "quiet")),
    S("only two people: {ERINA} on the left and {KAORI} on the right standing side by side on the terrace at night, not "
      "looking at each other, {TERRACE}, {SPACE}",
      L("erina", "Takeru told me everything. About the doctor. And poor Mai.", "quiet"),
      L("kaori", "Then you know I need you tonight. Can you play the brat one more time?", "tired"),
      pos="erina:l,kaori:r", bridge="the evening of the birthday, the terrace"),
    S("only one person: close-up of {ERINA} smiling sadly, {TERRACE}",
      L("erina", "Big sister. I've been practicing my whole life.", "sad, wry")),

    # ---- The birthday ----
    S("wide shot of the long birthday table seen from the far end, guests in black evening clothes seated along both "
      "sides, and at the far head of the table one single old man, {TETSUZO}, the only person in a green robe, a big "
      "white cake, {BIRTHDAY}",
      L(N, "His seventieth birthday. Lawyers. Guests. The new will on a silver tray.", "tense"),
      bridge="the birthday dinner"),
    S("only one person: close-up of a single young woman alone, {MAI_DRESS} pouring tea from {US} into a small white "
      "teacup on the table, a sweet smile, nobody else in the picture, {BIRTHDAY}",
      L("mai", "Your favorite, Papa. Happy birthday.", "sweet")),
    S("only one person: close-up of {TETSUZO} at the head of a long birthday table, gripping the tablecloth, pale and "
      "sweating, a teacup tipped over beside his plate, {BIRTHDAY}",
      L(N, "He had only touched the cup to his lips. It was enough.", "tense")),
    S("only two people: {ERINA_DRESS} on the left pointing across the table at {KAORI_DRESS} on the right, both "
      "standing, {BIRTHDAY}, {SPACE}",
      L("erina", "Everyone stop! Let Takeru talk!", "shouting"),
      L("kaori", "...Erina, that's not what we rehearsed.", "whisper"),
      pos="erina:l"),
    S("only two people: {TAKERU_SUIT} kneeling beside the chair of {TETSUZO} who sits pale and tired at the head of "
      "the table, Takeru holding two fingers to the old man's wrist and looking up, {BIRTHDAY}",
      L("takeru", "His pulse is fast but steady. He'll be fine. He only drank a sip.", "calm"),
      L("takeru", "I made sure of that this morning. I told him to drink only a sip tonight.", "steady")),
    S("only one person: head-and-shoulders close-up of {KUROSU} alone, his polite mask slipping, eyes wide and furious behind his glasses, teeth clenched, sweat on his temple, jabbing a finger at the viewer, the dark dining room blurred behind him, {BIRTHDAY}",
      L("kurosu", "This is absurd! The pills were in YOUR room! Somebody call the police!", "urgent")),
    S("only one person: close-up of {KAORI_DRESS} standing up, cold and absolute, {BIRTHDAY}",
      L("kaori", "Sit down, Doctor. My caretaker is speaking.", "iron"), react="kurosu:shock:l"),
    S("only one person: close-up of {TAKERU_SUIT} holding up his small worn notebook, {BIRTHDAY}",
      L("takeru", "Please do. Twelve Sundays. Twelve Mondays. Every meal, every pill, every cup. Written down.", "clear"),
      L("takeru", "He got worse after one thing only. The Sunday tea.", "clear")),
    S("only one person: {TAKERU_SUIT} standing behind the white tablecloth, setting down {PLANTS}, on the table "
      "between him and the viewer, guests leaning in behind him, {BIRTHDAY}, {SPACE}",
      L("takeru", "Same soil. Same window. One got water. One got that teapot.", "quiet")),
    S("only one person: close-up of {MAI_DRESS} frozen in shock with the teapot in her hands, eyes wide, mouth open, pale and trembling, not smiling, {US}, {BIRTHDAY}",
      L("mai", "No... It's a heart blend. For Papa. Kurosu-san gave it to me. Every Saturday.", "trembling"),
      react="kaori:sad:r"),
    S("only one person: close-up of {KUROSU} standing and pointing at Mai, his voice sharp, {BIRTHDAY}",
      L("kurosu", "She grows the herbs! She brews the tea! I'm a doctor, I never touched that pot!", "loud, cold"),
      react="mai:sad:l"),
    S("only one person: close-up of {TAKERU_SUIT} holding up a small cloth pouch of dried leaves, calm, {BIRTHDAY}",
      L("takeru", "Mai grows chamomile. These aren't chamomile. They came in your pouch, Doctor.", "clear"),
      L("takeru", "I took one from her shelf a week ago. The police lab has the rest.", "clear")),
    S("only one person: close-up of {FUYU} stepping forward from the wall, stern, {BIRTHDAY}",
      L("fuyu", "Every Saturday, Doctor, I watched you hand her that pouch. Long after visiting hours.", "sharp"),
      L("fuyu", "Forty years in this house. I see everything.", "iron")),
    S("only one person: close-up of {MAI_DRESS} sobbing, tears streaming down her face, mouth open crying, both hands "
      "raised empty and shaking, the small leaf-painted teapot falling to the floor in front of her, not smiling, "
      "{BIRTHDAY}",
      L("mai", "You said it would make Papa strong! You said I was finally helping!", "sobbing, screaming"),
      L("mai", "I gave it to him every Sunday... I gave it to him with my own hands...", "sobbing")),
    S("only two people: {TETSUZO} on the right standing up from his chair, reaching out a shaking hand with wet eyes "
      "toward {MAI_DRESS} on the left, who is crying with both hands over her face, {BIRTHDAY}, {SPACE}",
      L("tetsuzo", "Mai. Come here. You made me tea every Sunday because you love me. He used that.", "broken, gentle"),
      L("tetsuzo", "That's his crime. Not yours.", "firm")),
    S("only one person: close-up of {KUROSU} backing away toward the door, {BIRTHDAY}",
      L("kurosu", "This is slander. I'm leaving. I have patients.", "panicking")),
    S("only one person: close-up of a single woman alone, {ERINA_DRESS} leaning in a doorway with her arms crossed, "
      "smiling dangerously, nobody else in the picture, {BIRTHDAY}",
      L("erina", "Leaving? I called the police an hour ago, Doctor. Takeru told me to.", "sweet, dangerous"),
      pos="erina:br", react="kurosu:shock:r"),

    # ---- After ----
    S("only two adult women, both grown-ups of the same height and size: {KAORI_DRESS} on the right and {MAI_DRESS} on "
      "the left kneeling face to face on the floor, Kaori's arms around Mai's shoulders, Mai crying with her forehead on "
      "Kaori's shoulder, both adults in their twenties and thirties, both crying, nobody smiling, {BIRTHDAY}, {SPACE}",
      L("kaori", "You silly girl. You were only trying to help him. We should have helped YOU.", "crying"),
      L(N, "Kurosu was arrested that night. Mai stayed home. With her family.", "quiet"), pos="kaori:r"),
    S("only two people: {TETSUZO} on the left in his bed, {TAKERU} on the right sitting beside it holding the old "
      "notebook, {BEDROOM}, {SPACE}",
      L("tetsuzo", "Five million. You turned it down. Then you saved my life twice.", "gruff, emotional"),
      L("tetsuzo", "Your debt's gone. You're free. Leave if you want.", "quiet"), pos="tetsuzo:l",
      bridge="a week later, the old man's bedroom"),
    S("only one person: close-up of {TAKERU} smiling and writing in his notebook, {BEDROOM}",
      L("takeru", "Who'll write down your tea, then?", "warm"),
      L("tetsuzo", "...Stubborn idiot. Exactly what this family needs.", "laughing hoarsely")),

    # ---- Three months later ----
    S("only three people: {ERINA} on the left, {MAI} in the middle and {KAORI_HOME} on the right sitting at the big "
      "kitchen table with bowls of ramen with eggs, all three looking up toward the stove, {KITCHEN}, {SPACE}",
      L(N, "Three months later. Breakfast had become a war.", "warm"),
      L("erina", "Takeru! Mine has one egg. Kaori's has two. Explain.", "accusing"),
      L("kaori", "Seniority.", "smug"), pos="erina:l,kaori:r", bridge="time card: three months later, the kitchen"),
    S("only one person: close-up of {MAI} holding up her bowl shyly, {KITCHEN}",
      L("mai", "Um... can mine have a smiley face? Like yesterday?", "shy"),
      L(N, "Mai brings her father water on Sundays now. Just water. He says it's the best tea he's ever had.", "soft")),
    S("only one person: close-up of {TAKERU} at the stove holding a frying pan, sweating and smiling, {KITCHEN}",
      L("takeru", "Everybody gets two eggs! And a smiley face! Nobody throws a glass!", "exasperated, warm")),
    S("only three people: {ERINA} on the left, {MAI} in the middle and {KAORI_HOME} on the right all leaning across the "
      "kitchen table toward the camera at once, {KITCHEN}, {SPACE}",
      L("erina", "So which one of us do you like best?", "teasing"),
      L("kaori", "Answer carefully.", "dangerous"), pos="erina:l,kaori:r"),
    S("only one person: close-up of {TAKERU} smiling warmly, cheeks a little red, {KITCHEN}",
      L("takeru", "I take care of this family. All of it. I'm not choosing.", "warm, firm")),
    S("only one person: close-up of {TETSUZO} in his robe in the kitchen doorway with a cane, laughing, {KITCHEN}",
      L("tetsuzo", "Good answer, caretaker. Coward's answer. But good.", "laughing"),
      L(N, "I was sold to this family for one year. I think I'll stay a little longer.", "warm")),

    # ---- Episode 2 door ----
    S("only one person: {TETSUZO} alone in his dark study holding an old photograph, a lamp on, {STUDY}, {SPACE}",
      L(N, "That night, the old man asked me to bring him an old box from his study.", "mysterious"),
      bridge="that night, the study"),
    S("close-up of an old faded photograph in a wrinkled hand: a young woman in a paramedic uniform holding a baby girl, "
      "no text, {STUDY}",
      L("tetsuzo", "There's a fourth daughter, Takeru. I've never met her.", "low"),
      L("tetsuzo", "And she was your mother's patient.", "grave")),

    # ---- Host outro ----
    S("{HOST} waving at the viewer with one open hand raised beside her face, a normal anime hand with a thumb and four "
      "fingers, five fingers in total, a big cheerful smile, soft pink sparkly background",
      L("host", "The dead basil plant was the real detective!", "teary, excited"),
      L("host", "And poor Mai! Two eggs AND a smiley face for her, please!", "excited"), pos="host:br", place="HOST",
      bridge="the host outro"),
    S("{HOST} pointing up with a small neat hand and a short natural index finger, a cheerful closed-eye smile, soft "
      "pink sparkly background",
      L("host", "Who is the fourth sister? Comment KYOUDAI for episode two!", "energetic, playful")),
]

# Faces for the reaction circles (tools/draw_faces.py draws them from each character's portrait), drawn head and
# shoulders (a full outfit in the prompt makes FLUX draw the whole body, and the circle crops the top of the picture).
FACE_DESC = {
    "takeru": f"Takeru ({TAKERU_FACE}, wearing a plain black shirt)",
    "kaori": f"Kaori ({KAORI_FACE}, wearing a black blazer over a white turtleneck)",
    "erina": f"Erina ({ERINA_FACE}, wearing a cream knit sweater)",
    "mai": f"Mai ({MAI_FACE}, wearing a pastel green cardigan)",
    "kurosu": ("Dr. Kurosu (a handsome 38-year-old Japanese man with neat slicked-back black hair, rimless glasses, "
               "wearing a light gray suit and a lavender tie)"),
}
FACES = {f"{who}_{face}": {"image": f"only one person: extreme close-up portrait of the head and shoulders of "
                                    f"{FACE_DESC.get(who, C[FACE_KEY[who]])}, the face filling the frame, nothing "
                                    f"below the chest, {EXPR[face]}, looking at the viewer, plain soft pastel "
                                    f"background, " + STYLE,
                           "refs": [who]}
         for who, face in sorted(USED_FACES)}

spec = {
    "title": ("A Dying Billionaire Bought My Debt and Made Me Live With His Three Daughters... One of Them Is "
              "Poisoning Him | Manga Dub"),
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "takeru", "kaori", "erina", "mai", "tetsuzo", "kurosu", "fuyu", "mom", "guest"]},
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
