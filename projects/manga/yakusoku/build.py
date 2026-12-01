"""Builds script.json for YAKUSOKU, a ~15-minute "manga dub" love story with betrayals (16:9), episode 1.

Run: python3 projects/manga/yakusoku/build.py
Original story and characters. Male lead, told by Riku. Riku Tachibana (28), the icy president of the Tachibana hotel
group, must bring a fiancée to his grandfather Genzo's 80th birthday in 30 days or the company goes to his cousin
Seiji. At 2 a.m. a night cleaner on the 40th floor hums the lullaby a girl hummed to him at 16, the night he ran away
in the snow and collapsed outside a little bakery. He hires her: Ayame Kosaka, 30 days, ten million yen, three rules
(no questions about the past, touch only in public, never fall in love).
Twists: (1) cold open: at the party Ayame exposes the fake engagement in front of 300 guests; (2) day 12: his loyal
secretary Onoda shows him that Ayame takes Seiji's money, and that Seiji put her on his floor and told her to hum: the
song was bait; (3) day 20, in the rain, she confesses (Seiji holds her late mother's bakery debt) and Riku turns her:
they plan the exposure together, to let Seiji gloat on stage; (4) at the party Ayame goes off-script and plays a
recording: the one who sold Riku's secret to Seiji is Onoda, the only person Riku ever told about the song (he also
showed Riku the photo so he'd drop her before the party); (5) she recognized Riku's scar the first night: she kept
the other red mitten for twelve years and took Seiji's job because it was him. He proposes for real.
Episode 2 door: grandfather Genzo knew all along. Twelve years ago Ayame's mother phoned the house to say the boy was
safe; and an old photo shows a young Genzo outside the same bakery. "I owed that family more than you know."
Same format as MAWARU: one illustrated panel per beat, Riku narrating in a white box at the top, the others in oval
speech bubbles (blue for male speakers, pink for female ones), every line acted with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

RIKU_FACE = ("a tall 28-year-old Japanese man with neat black hair swept back, sharp cool gray eyes, a cold handsome "
             "face and a thin white scar across the back of his left hand")
AYAME_FACE = ("a 26-year-old Japanese woman with long dark brown hair, soft brown eyes, a small beauty mark under her "
              "left eye and a gentle tired smile")
# Fixed character descriptions, repeated in every prompt; the key before "_" names the reference portrait used.
C = {
    "RIKU": f"Riku ({RIKU_FACE}, wearing a black three-piece suit and a dark tie)",
    "RIKU_NIGHT": f"Riku ({RIKU_FACE}, wearing a white shirt with the sleeves rolled up and a loosened dark tie)",
    "RIKU_TUX": f"Riku ({RIKU_FACE}, wearing a black tuxedo with a bow tie)",
    "RIKU_APRON": f"Riku ({RIKU_FACE}, wearing a white shirt with rolled-up sleeves and a brown baker's apron)",
    "AYAME": f"Ayame ({AYAME_FACE}, wearing a light gray cleaning staff uniform, her hair in a low ponytail)",
    "AYAME_CASUAL": f"Ayame ({AYAME_FACE}, wearing a white blouse and a beige cardigan, her hair down)",
    "AYAME_DRESS": f"Ayame ({AYAME_FACE}, wearing an elegant red evening dress, her hair down in soft waves)",
    "AYAME_APRON": f"Ayame ({AYAME_FACE}, wearing a white blouse and a brown baker's apron, her hair tied up)",
    "YOUNGRIKU": ("young Riku (a thin 16-year-old Japanese boy with messy black hair, gray eyes and a pale sad face, "
                  "wearing a black school uniform and no coat)"),
    "YOUNGAYAME": ("young Ayame (a 14-year-old Japanese girl with dark brown hair in two braids, brown eyes, a smudge of "
                   "flour on her cheek, wearing a red sweater under a white apron)"),
    "MOM": ("Ayame's mother (a gentle 40-year-old Japanese woman with her hair in a bun and kind eyes, wearing a "
            "white baker's apron)"),
    "SEIJI": ("Seiji (a 30-year-old Japanese man with bleached light brown hair styled up, a smug smirk and a silver "
              "earring, wearing a white suit with an open collar)"),
    "ONODA": ("Mr. Onoda (a 45-year-old Japanese man with neat graying hair, round glasses and a kind polite face, "
              "wearing a gray suit)"),
    "GENZO": ("Grandfather Genzo (a stern 80-year-old Japanese man with white hair and a thick white mustache, wearing "
              "a dark kimono and haori, holding a wooden cane)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {OFFICE} etc. in the prompts
P = {
    "OFFICE": ("inside a sleek dark president's office on the 40th floor at night, floor-to-ceiling windows with the "
               "glittering Tokyo skyline, a large black desk"),
    "HALLWAY": "in an empty dim office corridor on the 40th floor at night, glass walls, city lights outside",
    "BALLROOM": ("in a luxurious hotel ballroom at night, crystal chandeliers, a small stage, round tables and "
                 "hundreds of guests in formal wear"),
    "TATAMI": "inside a traditional Japanese tatami study with sliding paper doors open to a winter garden",
    "BAKERY": ("inside a tiny old Japanese bakery at midnight, warm yellow light, shelves of bread, snow falling "
               "outside the window"),
    "SNOW": "on a quiet Tokyo backstreet on a snowy winter night, streetlights",
    "RAIN": "on a Tokyo street at night in heavy rain, glowing neon reflections on the wet pavement",
    "CAR": "in the back seat of a black luxury car at night, city lights passing outside",
    "BALCONY": "on the balcony of a high-rise penthouse at night, the glittering Tokyo skyline behind",
    "SHOP": "inside a small bright bakery on a spring morning, fresh bread on the shelves, sunlight through the window",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Riku telling the story, cool and controlled
    "riku": "cjVigY5qzO86Huf0OWal",       # Eric
    "youngriku": "cjVigY5qzO86Huf0OWal",  # Eric, acted younger
    "ayame": "XrExE9yKIg1WjnnlVkGX",      # Matilda: warm, guarded
    "youngayame": "cgSgspJ2msm6clMCkdW9", # Jessica, acted young: Ayame at fourteen
    "mom": "Xb7hH8MSUJpSbSDYk0k2",        # Alice: Ayame's mother
    "seiji": "N2lVS1w4EtoT3dr4eOWO",      # Callum: the smug cousin
    "onoda": "JBFqnCBsd6RMkjVDRZzb",      # George: the loyal secretary
    "genzo": "pqHfZKP75CvOlQylNhV4",      # Bill: the grandfather
    "guest": "CwhRBWXzGAHq8TQ4Fs17",      # Roger: a shocked guest
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["riku", "youngriku", "seiji", "onoda", "genzo", "guest"]
FEMALE = ["ayame", "youngayame", "mom", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_eric", "riku": "am_eric", "youngriku": "am_puck", "ayame": "af_sarah",
          "youngayame": "af_bella", "mom": "af_nicole", "seiji": "am_puck", "onoda": "bm_george",
          "genzo": "bm_lewis", "guest": "am_adam", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="riku:l,ayame:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE, "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: she sells him out ----
    S("{AYAME_DRESS} standing alone on a small stage holding a microphone under a spotlight, hundreds of guests "
      "watching, {BALLROOM}",
      (N, "Three hundred guests. My grandfather's eightieth birthday. And my fiancée had the microphone.", "tense, low")),
    S("only one person: close-up of {AYAME_DRESS} speaking into a microphone with tears in her determined eyes, "
      "spotlight, chandeliers blurred behind",
      L("ayame", "Everyone... I'm sorry. This engagement is fake.", "shaking, determined"),
      L("ayame", "Riku Tachibana paid me ten million yen to pretend to love him.", "loud, breaking")),
    S("a crowd of shocked guests in formal wear gasping, a champagne glass falling and shattering on the floor, "
      "{BALLROOM}",
      L("guest", "Fake?! The president bought himself a fiancée?!", "shocked whisper turning loud")),
    S("{AYAME_DRESS} on the stage holding up a signed contract document high for everyone to see, spotlight",
      L("ayame", "Here's the contract. Thirty days. Signed by both of us.", "firm, trembling")),
    S("only one person: {SEIJI} smirking and raising a champagne glass toward the viewer, {BALLROOM}",
      (N, "Across the room, my cousin Seiji raised his glass to me.", "cold"),
      L("seiji", "Happy birthday, Grandfather. Looks like your heir is a liar.", "smug, delighted")),
    S("only one person: {GENZO} gripping his cane with both hands, furious, glaring, {BALLROOM}",
      L("genzo", "Riku. Is this true?", "low, furious")),
    S("{RIKU_TUX} standing perfectly still in the middle of the ballroom while every guest around him turns to "
      "stare at him",
      (N, "Thirty days ago, I hired a stranger to be my fiancée. Tonight, she sold me out in front of everyone.", "calm, bitter"),
      (N, "And the strangest part? I didn't stop her.", "quiet")),
    S("only one person: close-up of {RIKU_TUX} with a faint cold smile, his gray eyes calm, chandelier light",
      (N, "Because I knew she would betray me. I'd known for weeks.", "controlled"),
      (N, "What I didn't know... was who had really betrayed me.", "ominous")),
    S("a tall glass office tower at night with one window lit on the top floor, the Tokyo skyline",
      (N, "To understand, you have to go back thirty days. To two a.m.... and a song.", "hushed, mysterious")),

    # ---- The ultimatum ----
    S("{GENZO} sitting on a cushion facing {RIKU} kneeling formally across a low table, {TATAMI}",
      L("genzo", "In thirty days I turn eighty. Bring your fiancée to my party.", "stern"),
      L("genzo", "No fiancée, and the presidency goes to Seiji.", "final")),
    S("only one person: close-up of {RIKU} with a cold, tight expression, {TATAMI}",
      L("riku", "Seiji would sell every hotel we own within a year.", "cold, controlled"),
      L("genzo", "Then don't let him.", "flat")),
    S("{SEIJI} leaning in an open sliding door with his arms crossed, grinning, {TATAMI}",
      L("seiji", "Relax, cousin. Who would marry a man made of ice?", "mocking")),
    S("{RIKU} and {ONODA} sitting in the back of a car, Onoda holding a tablet, {CAR}",
      L("onoda", "Shall I contact the candidates again, sir? The Saionji family's daughter is still—", "polite, careful"),
      L("riku", "Three engagements. Three women who loved my bank account. No.", "cold")),
    S("only one person: {ONODA} smiling kindly and bowing slightly, {CAR}",
      (N, "Onoda had been my secretary for ten years. The only person in the world I trusted.", "warm, sincere")),

    # ---- 2 a.m., the song ----
    S("only one person: {RIKU_NIGHT} sitting alone at a large desk covered in papers, exhausted, {OFFICE}",
      (N, "That night, like every night, I couldn't sleep. Two a.m., fortieth floor. Just me and the city.", "tired")),
    S("only one person: {AYAME} mopping the floor alone in the dim corridor, eyes half closed, humming softly to "
      "herself, {HALLWAY}",
      L("ayame", "[humming softly] Mm-mm, mm-mm-mm... la, la, lu...", "humming a gentle lullaby, tired, to herself")),
    S("close-up of a man's hand with a thin white scar dropping a fountain pen, the pen falling toward the desk",
      (N, "My pen hit the desk.", "stunned")),
    S("only one person: close-up of {RIKU_NIGHT} frozen with wide eyes, the city lights behind him, {OFFICE}",
      (N, "I knew that song. Nobody else in the world should have known that song.", "breathless")),
    S("{RIKU_NIGHT} standing in the office doorway while a startled {AYAME} holds her mop, {HALLWAY}",
      L("riku", "That song. Where did you learn it?", "urgent, sharp"),
      L("ayame", "Ah! I'm sorry, sir, I didn't know anyone was still here...", "startled")),
    S("only one person: {AYAME} looking down nervously and holding her mop handle tightly, {HALLWAY}",
      L("riku", "Answer me.", "demanding"),
      L("ayame", "My mother used to sing it. She made it up herself. Nobody else knows it.", "quiet, wary")),
    S("only one person: close-up of {RIKU_NIGHT} looking down at the scar on the back of his own hand, shaken",
      (N, "Twelve years I had searched for that song. Every music app. Every old record shop in Japan.", "intense, low")),
    S("{RIKU_NIGHT} staring intensely at a nervous {AYAME}, {HALLWAY}",
      L("riku", "What's your name?", "intense"),
      L("ayame", "Ayame. Ayame Kosaka. Did I do something wrong?", "nervous")),
    S("{RIKU_NIGHT} sitting at his desk sliding a contract across it toward {AYAME}, who stands holding her mop, "
      "{OFFICE}",
      L("riku", "I need a fiancée for thirty days. Ten million yen. No feelings.", "businesslike, cold")),
    S("only one person: {AYAME} staring in disbelief with her mouth open, {OFFICE}",
      L("ayame", "Are you insane? I clean your floors!", "outraged, disbelieving"),
      L("riku", "Exactly. Nobody will see you coming.", "dry")),
    S("only one person: {AYAME} looking at her phone screen with a painful, worried face, {OFFICE}",
      (N, "She almost walked out. Then her phone buzzed: another letter about her late mother's bakery.", "quiet")),
    S("only one person: close-up of {AYAME} signing a document with a pen, her jaw set, {OFFICE}",
      L("ayame", "Ten million. And when it's over, we never see each other again.", "firm, guarded"),
      L("riku", "That's the idea.", "cold")),
    S("only one person: {RIKU_NIGHT} alone by the window at night looking at the scar on his hand, {OFFICE}",
      (N, "She didn't remember me. And I couldn't tell her why I'd chosen her.", "aching, quiet")),

    # ---- Twelve years ago ----
    S("only one person: {YOUNGRIKU} walking alone through falling snow with his head down, {SNOW}",
      (N, "I was sixteen. On the night of my mother's funeral, my father said one sentence to me.", "distant, sad"),
      (N, "'Tachibanas don't cry.' So I ran. Into the snow, without a coat.", "bitter")),
    S("only one person: {YOUNGRIKU} collapsed in the snow outside a tiny old bakery whose window glows warm yellow, "
      "night, snow falling",
      (N, "I collapsed outside a tiny bakery. It was midnight, and its lights were still on.", "faint")),
    S("{YOUNGAYAME} opening the bakery door in surprise, looking down at {YOUNGRIKU} lying in the snow, warm light "
      "spilling out",
      L("youngayame", "Hey! Are you okay?! Mom! Mom, there's a boy in the snow!", "alarmed, young girl")),
    S("{YOUNGRIKU} wrapped in a blanket on a stool while {YOUNGAYAME} holds out a round melon bread to him, {BAKERY}",
      L("youngayame", "Eat. It's melon bread. It fixes everything.", "bossy, kind, young girl")),
    S("only one person: {MOM} kneading dough and smiling warmly over her shoulder, {BAKERY}",
      L("mom", "You can cry here, you know. Bread doesn't tell anyone.", "gentle, warm")),
    S("{YOUNGRIKU} crying while eating melon bread as {YOUNGAYAME} sits beside him humming with her eyes closed, "
      "{BAKERY}",
      (N, "I cried like a little kid. And she sat next to me and hummed. That song.", "tender, choked")),
    S("{YOUNGAYAME} wrapping a bandage around the bleeding back of {YOUNGRIKU}'s left hand, {BAKERY}",
      L("youngayame", "You cut your hand when you fell. Hold still.", "focused, young girl"),
      (N, "I'd cut my hand on the ice. She bandaged it. Then she gave me her red mittens.", "soft")),
    S("{YOUNGRIKU} wearing red knitted mittens at the bakery door at dawn, turning back to {YOUNGAYAME}, who waves, "
      "snow",
      L("youngriku", "I'll come back. I'll pay you back for the bread. I promise.", "earnest, teenage boy"),
      L("youngayame", "Then come back hungry!", "cheerful, young girl")),
    S("a tiny old bakery with its metal shutters pulled down and a faded empty sign, gray afternoon",
      (N, "Two years later I came back. The bakery was gone. Shutters down. No address.", "hollow")),
    S("a single small red knitted mitten lying on a black desk, night city light",
      (N, "All I had left was one red mitten, a scar... and a song I couldn't find anywhere.", "quiet")),

    # ---- The rules ----
    S("{RIKU} sitting behind his desk across from {AYAME_CASUAL}, daytime, sunlight through the tall windows, "
      "a sleek president's office on the 40th floor",
      L("riku", "Three rules. One: no questions about the past.", "businesslike")),
    S("only one person: {AYAME_CASUAL} raising an eyebrow, arms crossed, a sleek office in daylight",
      L("riku", "Two: we only touch in public.", "flat"),
      L("ayame", "Gladly.", "dry")),
    S("only one person: close-up of {RIKU} looking very serious, a sleek office in daylight",
      L("riku", "Three: never fall in love.", "serious")),
    S("only one person: {AYAME_CASUAL} smirking playfully with one hand on her hip, a sleek office in daylight",
      L("ayame", "With you? Don't worry, Mr. President. You're not my type.", "teasing smirk")),
    S("only one person: {RIKU} turning away to look out the window, a sleek office in daylight",
      (N, "She said it with a smile. It shouldn't have hurt.", "wry")),
    S("close-up of {RIKU} sliding a diamond engagement ring onto the finger of {AYAME_CASUAL}, both hands visible",
      L("ayame", "Your hands are cold.", "soft, surprised"),
      L("riku", "They always are.", "quiet")),

    # ---- Meeting the family ----
    S("{AYAME_CASUAL} bowing politely to {GENZO}, who sits frowning on a cushion, {TATAMI}",
      L("genzo", "A cleaner? Hmph. My grandson brings me a cleaner.", "disdainful")),
    S("only one person: {AYAME_CASUAL} looking up with a calm honest smile, {TATAMI}",
      L("ayame", "Yes, sir. I clean his floor at two a.m. He's always still working. Someone has to make him eat.", "calm, honest")),
    S("only one person: {GENZO} laughing loudly with his head thrown back, {TATAMI}",
      L("genzo", "Ha! Finally, someone who isn't afraid of him!", "booming laugh")),
    S("in a traditional Japanese house corridor, {SEIJI} leaning close to whisper something into the ear of "
      "{AYAME_CASUAL}, who has gone pale",
      (N, "Later I saw Seiji whisper something in her ear. She went white.", "suspicious"),
      (N, "I told myself it was nothing.", "dismissive")),

    # ---- The thirty days ----
    S("only one person: close-up of a round melon bread wrapped in paper on a black office desk, morning light",
      (N, "Day three. A melon bread appeared on my desk. Day four, another one.", "amused")),
    S("{RIKU} at his desk holding a melon bread while {AYAME_CASUAL} smiles at him from the doorway",
      L("riku", "I don't eat sweets.", "flat"),
      L("ayame", "You ate the last two.", "teasing")),
    S("{RIKU_NIGHT} and {AYAME_CASUAL} practicing a waltz alone in an empty ballroom, their faces very close, "
      "chandeliers dimmed",
      L("ayame", "Ow! That was my foot!", "annoyed"),
      L("riku", "Then stop trying to lead.", "dry")),
    S("only one person: close-up of {AYAME_CASUAL} blushing and looking up, chandelier light",
      L("ayame", "...You're very close.", "flustered, quiet"),
      L("riku", "Rule two. We're practicing for public.", "low, a little flustered")),
    S("{SEIJI} dancing with {AYAME_DRESS} at a glittering gala, {BALLROOM}",
      (N, "At the hotel gala, Seiji asked her to dance.", "tight")),
    S("only one person: {RIKU_TUX} gripping a champagne glass hard, jaw clenched, staring at someone across the "
      "room, {BALLROOM}",
      (N, "I had never wanted to break a glass so badly.", "jealous, controlled")),
    S("{RIKU} holding a black umbrella over {AYAME_CASUAL} in the rain, his own shoulder soaked, {RAIN}",
      L("ayame", "Your shoulder's soaking wet.", "concerned"),
      L("riku", "It's an expensive suit. It can handle it.", "deadpan")),
    S("{AYAME} gently laying a blanket over {RIKU_NIGHT}, who is asleep with his head on his desk, {OFFICE}",
      (N, "Some nights I pretended to be asleep, just to hear her hum.", "tender, embarrassed")),

    # ---- Day 12: the photo ----
    S("{ONODA} holding out a tablet to {RIKU} with a pained face, {CAR}",
      L("onoda", "Sir... I'm sorry. I had her followed.", "reluctant, sorry")),
    S("at night on a city street, {AYAME_CASUAL} taking a thick envelope from {SEIJI}, who leans out of the window of "
      "a white sports car",
      L("onoda", "She meets your cousin every week. She takes his money.", "grave")),
    S("only one person: close-up of {RIKU} with a cold, furious face, {CAR}",
      L("onoda", "And sir, the cleaning company... Seiji got her that job on your floor. Three days before she "
        "started humming.", "careful, heavy")),
    S("only one person: {RIKU_NIGHT} sitting alone in the dark holding a small red knitted mitten, his face hidden "
      "by shadow, {OFFICE}",
      (N, "The song. The one thing in my life that was real. It was bait.", "devastated, quiet"),
      (N, "Seiji had found the girl from the bakery. And he'd sent her to destroy me.", "bitter")),
    S("{ONODA} bowing beside {RIKU_NIGHT}, who stares out the window, {OFFICE}",
      L("onoda", "Shall I end the contract, sir?", "gentle"),
      L("riku", "No. Let's see how far she goes.", "ice cold")),

    # ---- Testing her ----
    S("only one person: close-up of {RIKU_NIGHT} placing a thick folder on the corner of his desk, {OFFICE}",
      (N, "I left a folder on my desk. Fake numbers. A fake merger.", "calculating")),
    S("only one person: {AYAME} alone in the dark office photographing pages of a folder with her phone, guilty and "
      "afraid, {OFFICE}",
      (N, "At two-fourteen a.m., she photographed every page.", "cold, hurt")),
    S("{SEIJI} standing and talking smugly at the head of a glass boardroom table while executives listen, daytime",
      (N, "By noon, Seiji was telling the board all about my 'secret merger'.", "dry, bitter")),
    S("{AYAME_CASUAL} holding out a melon bread to {RIKU}, who doesn't look up from his papers, a sleek office in "
      "daylight",
      L("riku", "I'm not hungry.", "cold"),
      L("ayame", "...Did something happen?", "worried"),
      L("riku", "Rule one. No questions.", "icy")),
    S("only one person: close-up of {AYAME_CASUAL} looking hurt, holding the melon bread, a sleek office in daylight",
      (N, "She looked hurt. Good actress, I thought.", "bitter")),

    # ---- Day 20: the rain ----
    S("{RIKU} facing {AYAME_CASUAL} in heavy rain, both soaked to the skin, no umbrella, {RAIN}",
      L("riku", "How much is Seiji paying you?", "quiet, deadly")),
    S("only one person: close-up of {AYAME_CASUAL} frozen in the rain, wet hair, eyes wide, {RAIN}",
      L("ayame", "...How long have you known?", "barely a whisper"),
      L("riku", "Since day twelve. The song, the job, the folder. All of it.", "cold, hurt")),
    S("only one person: {AYAME_CASUAL} crying in the rain with her hands clenched, {RAIN}",
      L("ayame", "He bought my mother's bakery's debt. If I don't help him, he tears it down. It's all I have left "
        "of her.", "sobbing, desperate")),
    S("only one person: {AYAME_CASUAL} looking down in the rain, ashamed, {RAIN}",
      L("ayame", "I was supposed to prove the engagement was fake. And expose you at the party.", "ashamed")),
    S("only one person: close-up of {RIKU} in the rain, water running down his face, {RAIN}",
      L("riku", "And the song? Was that his idea too?", "raw")),
    S("only one person: {AYAME_CASUAL} hugging herself in the rain, avoiding his eyes, {RAIN}",
      L("ayame", "He told me to hum it. He never told me why.", "quiet, hiding something"),
      L("ayame", "Fire me. Call the police. I deserve it.", "broken")),
    S("{RIKU} gently lifting the chin of a crying {AYAME_CASUAL} so she looks at him, in the rain, {RAIN}",
      L("riku", "No. You're going to do exactly what he asked.", "low, steady"),
      L("ayame", "...What?", "confused")),
    S("only one person: close-up of {RIKU} with a dangerous little smile, rain, {RAIN}",
      L("riku", "Expose me. At the party. In front of everyone.", "cool, certain")),
    S("only one person: {AYAME_CASUAL} staring at him in shock in the rain, {RAIN}",
      L("ayame", "You'll lose the company!", "alarmed"),
      L("riku", "Let Seiji think he's won. A man who thinks he's won talks too much.", "calm, sharp")),
    S("{RIKU_NIGHT} and {AYAME_CASUAL} sitting on the office floor at night surrounded by papers and a laptop, "
      "planning, wrapped in towels, {OFFICE}",
      (N, "That night, my fake fiancée and I made a very real plan. She would keep spying for Seiji... and "
         "recording every word he said.", "conspiratorial")),
    S("only one person: {AYAME_CASUAL} frowning thoughtfully at the viewer, wrapped in a towel, {OFFICE}",
      L("ayame", "One thing bothers me. Who told Seiji about the song? Who knew about it?", "thoughtful"),
      L("riku", "Only one person. Onoda. And Onoda's been with me for ten years.", "dismissive, certain")),

    # ---- Day 29: rule three ----
    S("{RIKU_NIGHT} and {AYAME_CASUAL} leaning on a railing side by side, {BALCONY}",
      L("ayame", "Can I ask about the past? Just once.", "soft"),
      L("riku", "...Once.", "hesitant")),
    S("only one person: close-up of {AYAME_CASUAL} looking at him with gentle eyes, {BALCONY}",
      L("ayame", "That song. Why did it make you drop your pen?", "gentle")),
    S("only one person: {RIKU_NIGHT} looking down at the scar on the back of his hand, {BALCONY}",
      L("riku", "Someone sang it to me on the worst night of my life. I never found her again.", "vulnerable, quiet")),
    S("only one person: close-up of {AYAME_CASUAL} staring at his hand with tears in her eyes, {BALCONY}",
      (N, "She looked at my hand for a long time. I didn't understand why.", "puzzled, soft")),
    S("{RIKU_NIGHT} and {AYAME_CASUAL} face to face, very close, about to kiss, {BALCONY}",
      (N, "I don't know who moved first.", "breathless")),
    S("silhouette of {RIKU_NIGHT} and {AYAME_CASUAL} kissing against the glittering city lights, {BALCONY}"),
    S("{AYAME_CASUAL} gently pulling back with her hand on the chest of {RIKU_NIGHT}, eyes lowered, {BALCONY}",
      L("ayame", "...Rule three.", "whispered, pained"),
      L("riku", "Right. Rule three.", "hoarse")),
    S("only one person: {AYAME_CASUAL} looking back over her shoulder as she walks away, {BALCONY}",
      L("ayame", "Riku. Tomorrow, whatever happens... trust me.", "serious, soft")),

    # ---- Day 30: the party ----
    S("wide view of a glittering party, {BALLROOM}",
      (N, "Day thirty. My grandfather's eightieth birthday.", "tense")),
    S("only one person: {GENZO} raising a glass and smiling stiffly, {BALLROOM}",
      L("genzo", "And now, let us hear from my grandson's fiancée.", "formal")),
    S("{AYAME_DRESS} on the stage at the microphone, the guests staring up at her, spotlight, {BALLROOM}",
      (N, "And she did exactly what we'd planned.", "steady"),
      L("ayame", "This engagement is fake. He paid me ten million yen.", "clear, steady")),
    S("{SEIJI} striding up onto the stage and grabbing the microphone, arms spread wide, triumphant, {BALLROOM}",
      L("seiji", "You heard her! He lied to all of you! To Grandfather, to the board, to every shareholder!", "triumphant, loud")),
    S("only one person: {SEIJI} on stage pointing at the viewer with a gloating grin, {BALLROOM}",
      L("seiji", "A man who buys love can't run this company. I'll take it from here.", "gloating")),
    S("only one person: {RIKU_TUX} standing calmly with his hands in his pockets, guests staring, {BALLROOM}",
      L("genzo", "Riku. Do you have anything to say?", "grave"),
      L("riku", "Yes. I paid her.", "calm")),
    S("only one person: close-up of {RIKU_TUX} touching the phone in his jacket pocket, a calm cold smile, "
      "{BALLROOM}",
      (N, "My turn. In my pocket: twenty days of Ayame's recordings. Seiji's bribes, his threats, the bakery.", "cool"),
      (N, "But before I could take it out—", "fast")),
    S("{AYAME_DRESS} snatching the microphone back from a surprised {SEIJI} on the stage, {BALLROOM}",
      L("ayame", "I'm not finished.", "sharp")),
    S("only one person: {RIKU_TUX} looking up in surprise, {BALLROOM}",
      (N, "That wasn't in the plan.", "thrown")),
    S("only one person: {AYAME_DRESS} on the stage looking straight at someone in the crowd, eyes blazing, "
      "{BALLROOM}",
      L("ayame", "Seiji paid me to spy on Riku. But Seiji isn't the one who sold Riku's secrets.", "cold, clear")),
    S("a giant screen above the ballroom stage showing {SEIJI} and {ONODA} shaking hands in a dark underground "
      "parking garage, guests looking up",
      L("onoda", "He trusts me like a brother. That's what makes it so easy.", "recording, cold, unfamiliar"),
      L("seiji", "Once I'm president, we sell the hotels and split it fifty-fifty.", "recording, greedy")),
    S("hundreds of guests turning in shock to stare at {ONODA}, who stands frozen in the crowd, {BALLROOM}",
      (N, "Three hundred heads turned. Toward Onoda.", "stunned")),
    S("only one person: close-up of {RIKU_TUX} devastated, eyes wide and shaking, {BALLROOM}",
      (N, "I'd told only one person about the song. Drunk, on my twenty-first birthday. Onoda.", "shattered"),
      (N, "And that photo of her in Seiji's car... he showed me so I'd throw her away before tonight.", "realizing, bitter")),
    S("only one person: {ONODA} pale and sweating, his round glasses crooked, hands raised, {BALLROOM}",
      L("onoda", "Sir, I can explain—", "panicked"),
      L("riku", "Ten years, Onoda.", "quiet, broken")),
    S("only one person: {ONODA} shouting with a twisted, bitter face, {BALLROOM}",
      L("onoda", "Ten years of carrying your bags, and you never once said thank you! I deserved my share!", "snapping, bitter")),
    S("only one person: {GENZO} standing tall and slamming his cane on the floor, {BALLROOM}",
      L("genzo", "Security. Both of them. Out of my party.", "thunderous")),
    S("{SEIJI} being dragged away by two security guards in black suits, shouting, {BALLROOM}",
      L("seiji", "This isn't over, Riku! You hear me?!", "screaming")),
    S("{AYAME_DRESS} stepping down from the stage toward {RIKU_TUX}, the crowd parting, {BALLROOM}",
      L("riku", "How did you know?", "hoarse"),
      L("ayame", "You said only Onoda knew about the song. I wasn't your traitor. So I followed Seiji to his last "
        "meeting.", "steady, gentle")),

    # ---- The promise ----
    S("{AYAME_DRESS} tearing a contract in half in front of {RIKU_TUX}, paper pieces falling, {BALLROOM}",
      L("ayame", "One more thing. Our contract. I'm breaking it.", "firm, tearful")),
    S("only one person: close-up of {AYAME_DRESS} smiling through tears, chandelier light",
      L("ayame", "Rule one, no questions about the past. You made that rule. So I obeyed it.", "tearful, warm"),
      L("ayame", "Even though I recognized you the very first night.", "soft")),
    S("only one person: close-up of {RIKU_TUX} stunned, lips parted, {BALLROOM}",
      L("riku", "...What?", "stunned whisper")),
    S("only one person: {AYAME_DRESS} holding up a single small red knitted mitten in her hands, chandelier light",
      L("ayame", "You took one mitten. You left me the other. I kept it for twelve years.", "tearful")),
    S("close-up of two small matching red knitted mittens held side by side in a man's scarred hand and a woman's "
      "hand, warm light"),
    S("only one person: close-up of {AYAME_DRESS} touching the scar on the back of a man's hand",
      L("ayame", "I saw this scar when you picked up your pen. I bandaged it myself.", "tender")),
    S("only one person: {AYAME_DRESS} crying and smiling, {BALLROOM}",
      L("ayame", "When Seiji came looking for someone to hum a song to his cousin... I knew it was you.", "emotional"),
      L("ayame", "I took his money because I was desperate. But I took the job because it was you.", "breaking, honest")),
    S("{RIKU_TUX} and {AYAME_DRESS} face to face in the middle of the ballroom, guests watching silently",
      L("riku", "Then why didn't you tell me?", "choked"),
      L("ayame", "Because I wanted you to choose me now. Not the girl with the bread.", "soft")),
    S("only one person: {RIKU_TUX} kneeling on one knee and opening a small ring box, {BALLROOM}",
      L("riku", "I promised I'd come back and pay for the bread. I'm twelve years late.", "emotional, steady"),
      L("riku", "So let me pay for it... for the rest of my life.", "tender")),
    S("only one person: close-up of {AYAME_DRESS} laughing and crying at the same time, {BALLROOM}",
      L("ayame", "No contract?", "teary"),
      L("riku", "No rules.", "warm"),
      L("ayame", "...Then yes. You idiot.", "laughing, crying")),
    S("{RIKU_TUX} and {AYAME_DRESS} kissing in the middle of the ballroom as guests clap and cheer, confetti, "
      "{BALLROOM}"),
    S("only one person: {GENZO} smiling to himself and wiping one eye, {BALLROOM}",
      (N, "And for the first time in my life, my grandfather smiled at me.", "warm")),

    # ---- Episode 2 door ----
    S("{GENZO} and {RIKU_TUX} standing side by side on a terrace at night, the party lights behind them",
      L("genzo", "Did you really think it was luck, Riku? Seiji's spy turning out to be your bakery girl?", "sly")),
    S("only one person: {GENZO} looking out at the night with a faraway expression, terrace at night",
      L("genzo", "Twelve years ago, a woman called this house at dawn. She said a boy was safe at her bakery.", "quiet"),
      L("genzo", "I never forgot her name. Kosaka.", "meaningful")),
    S("only one person: close-up of {RIKU_TUX} staring at his grandfather in shock, terrace at night",
      (N, "My grandfather knew. All along.", "stunned")),
    S("an old faded sepia photograph of a young man in a 1960s suit standing with a young woman in a baker's apron "
      "in front of a tiny bakery",
      L("genzo", "Her family saved my grandson. And I owed that family long before that.", "heavy, secret"),
      (N, "But that's a story for another day.", "mysterious")),

    # ---- Epilogue ----
    S("{RIKU_APRON} with flour on his cheek and {AYAME_APRON} laughing behind the counter, {SHOP}",
      (N, "The bakery reopened in spring. Ten million yen. Not for a fake fiancée. For a real bakery.", "warm")),
    S("{RIKU_APRON} eating a melon bread while {AYAME_APRON} grins at him, {SHOP}",
      L("riku", "I still don't eat sweets.", "deadpan"),
      L("ayame", "That's your third one.", "teasing")),
    S("{AYAME_CASUAL} humming softly beside {RIKU_NIGHT}, who pretends to sleep with a little smile, a cozy dim "
      "living room at night",
      (N, "At two a.m., she still hums that song. And I still pretend to be asleep.", "tender")),
    S("{RIKU} looking at the viewer with a small smile, the Tokyo skyline at night behind him",
      (N, "Would you forgive someone who betrayed you... if they did it to save you?", "intimate, direct"),
      (N, "Tell me in the comments.", "warm"), pos="narrator:b"),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "Wait, wait, WAIT! Onoda?! The nice secretary with the glasses?! I trusted him!", "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Would you forgive Ayame? Tell me below! And if you want to know what Grandpa Genzo is hiding, "
        "comment YAKUSOKU for episode two!", "energetic, playful")),
]

spec = {
    "title": "I Paid a Stranger to Be My Fake Fiancée... She Was Sent to Betray Me | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "riku", "ayame", "seiji", "onoda", "genzo", "youngayame", "youngriku",
                             "mom", "guest"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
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
