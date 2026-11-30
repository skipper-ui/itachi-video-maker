"""Builds script.json for MAWARU, a ~17-minute "manga dub" love story (16:9), episode 1.

Run: python3 projects/manga/mawaru/build.py
Original story and characters. Male lead, told by Yuto. On Christmas Eve, shy designer Yuto finally confesses to his
coworker Izumi under the giant station Christmas tree. She says "I love you too"... and he wakes up on the morning of
December 24th again. Every time she says "I love you", the day restarts. After 42 loops he notices she knows what
is about to happen: her notebook holds 359 tally marks. She has been living this day far longer. At 3:12 a.m., the
night after Christmas Eve, Yuto's old apartment building burns and he dies going back in for Momo, the little girl
next door. Izumi wished on an old shrine charm for a day that never ends; the day restarts whenever she says "I love
you" (and he only started remembering when he said it too: "one 'I love you' restarts the day; it takes two to
remember"). She tried everything; tomorrow always took him. Yuto chooses tomorrow. Using her 359 days of knowledge,
they face the fire together, and Momo and Yuto come out alive. On December 25th she says it, and nothing resets.
Episode 2 door: the charm has two halves; the other half was never returned. Somewhere, someone has been living the
same day for fifty years.
Same format as 11:11: one illustrated panel per beat, Yuto narrating in a white box at the top, the others in oval
speech bubbles (blue for male speakers, pink for female ones), every line acted with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

YUTO_FACE = ("a 25-year-old Japanese man with messy dark brown hair, kind dark eyes behind black-rimmed glasses, "
             "a slim build and a slightly awkward gentle smile")
IZUMI_FACE = ("a 25-year-old Japanese woman with a wavy chestnut-brown bob, a small red ribbon hair clip, warm "
              "hazel eyes and a bright smile")
# Fixed character descriptions, repeated in every prompt; the key before "_" names the reference portrait used.
C = {
    "YUTO": f"Yuto ({YUTO_FACE}, wearing a beige knit cardigan over a white shirt)",
    "YUTO_COAT": f"Yuto ({YUTO_FACE}, wearing a navy duffle coat and a gray scarf)",
    "YUTO_PJ": f"Yuto ({YUTO_FACE}, wearing a gray T-shirt, hair messy from sleep)",
    "YUTO_HOSP": f"Yuto ({YUTO_FACE}, wearing a light blue hospital gown, a bandage on his left arm)",
    "IZUMI": f"Izumi ({IZUMI_FACE}, wearing a cream turtleneck sweater)",
    "IZUMI_COAT": f"Izumi ({IZUMI_FACE}, wearing a camel coat and a red scarf)",
    "SHINJI": ("Shinji (a 26-year-old tall Japanese man with slicked-back black hair and a cheeky grin, wearing a green "
               "parka over a hoodie)"),
    "BOSS": ("Section Chief Kuroki (a 50-year-old Japanese man with gray hair, thick eyebrows and a permanent frown, "
             "wearing a dark suit)"),
    "MOMO": ("Momo (a 6-year-old Japanese girl with two short pigtails and round cheeks, wearing pink pajamas with "
             "little stars)"),
    "OTA": ("Mrs. Ota (a tired 34-year-old Japanese woman with a low ponytail, wearing a convenience store uniform under "
            "a puffy coat)"),
    "GRANNY": ("the old shrine keeper (a tiny 85-year-old Japanese woman with white hair in a bun and a wrinkled smiling "
               "face, wearing a white kimono top and red hakama)"),
    "FIREMAN": ("a Japanese firefighter in a beige fire-resistant suit and a silver helmet, soot on his face"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {APT} etc. in the prompts
P = {
    "APT": ("inside a small cozy Tokyo apartment room on a winter morning, a futon bed, a desk with drawings, pale "
            "morning light through the window"),
    "OFFICE": "inside a small busy Tokyo design agency office, desks with computer monitors, a little Christmas tree",
    "TREE": ("at a Tokyo station plaza on Christmas Eve night, a giant illuminated Christmas tree covered in lights, "
             "light snow falling, couples walking"),
    "STREET": "on a Tokyo shopping street on Christmas Eve, glowing illuminations, light snow",
    "SHRINE": ("at a tiny old Shinto shrine hidden between buildings at night, a small red torii gate, stone lanterns, "
               "light snow"),
    "HALL": "in the narrow outdoor corridor of an old two-story wooden apartment building at night, a dim light",
    "FIRE": ("outside an old two-story wooden apartment building burning at night, orange flames and smoke, fire "
             "trucks with flashing red lights, snow"),
    "WARD": "inside a hospital room on a bright winter morning, sunlight through the window",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Yuto telling the story
    "yuto": "TX3LPaxmHKxFdv7VOQHJ",       # Liam
    "izumi": "EXAVITQu4vr4xnSDxMaL",      # Sarah: warm, bright, hiding something
    "shinji": "bIHbv24MWmeRgasZH58o",     # Will: Yuto's cheeky friend
    "boss": "N2lVS1w4EtoT3dr4eOWO",       # Callum: Section Chief Kuroki
    "momo": "cgSgspJ2msm6clMCkdW9",       # Jessica, acted small: the girl next door
    "ota": "FGY2WhTYpPnrIDTdsKH5",        # Laura: Momo's mother
    "granny": "vFLqXa8bgbofGarf6fZh",     # Grandma Oxley: the shrine keeper
    "fireman": "onwK4e9ZLuTAKqWW03F9",    # Daniel
    "radio": "onwK4e9ZLuTAKqWW03F9",      # Daniel: the morning radio host
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["yuto", "shinji", "boss", "fireman", "radio"]
FEMALE = ["izumi", "momo", "ota", "granny", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_liam", "yuto": "am_liam", "izumi": "af_sarah", "shinji": "am_puck", "boss": "bm_george",
          "momo": "af_bella", "ota": "af_nicole", "granny": "bf_isabella", "fireman": "am_eric", "radio": "am_eric",
          "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="yuto:l,izumi:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE, "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the 42nd confession ----
    S("{YUTO_COAT} standing nervously in front of {IZUMI_COAT} under a giant glowing Christmas tree, holding a small "
      "wrapped gift, {TREE}",
      L("yuto", "Izumi. I've liked you since the day you laughed at my terrible coffee. I love you.", "nervous, sincere")),
    S("close-up of {IZUMI_COAT} with tears running down her cheeks, smiling sadly under Christmas lights, snow falling",
      L("izumi", "I love you too, Yuto.", "tearful, tender"),
      L("izumi", "...I'm sorry.", "whispered, heartbroken")),
    S("the giant Christmas tree and the falling snowflakes frozen in mid-air, the whole night scene cracking apart like "
      "glass into white light",
      (N, "And then, like always... the world shattered.", "hushed")),
    S("close-up of a digital alarm clock on a bedside floor showing seven o'clock in the morning, pale winter light",
      L("radio", "Good morning, Tokyo! It's December twenty-fourth, Christmas Eve, and snow is expected tonight!", "cheerful radio host")),
    S("{YUTO_PJ} sitting up on a futon, staring blankly at the ceiling with dead eyes, {APT}",
      (N, "That was the forty-second time Izumi said she loved me.", "flat, exhausted"),
      (N, "And the forty-second time I woke up on the same morning.", "flat")),
    S("{YUTO_PJ} lying on his futon with an arm over his eyes, a tired bitter smile, {APT}",
      (N, "December twenty-fourth. Again. Every time she says 'I love you', the day starts over.", "bitter")),
    S("{YUTO} standing at the office door at night, looking at {IZUMI} who is asleep at her desk, an open notebook "
      "beside her, {OFFICE}",
      (N, "I thought I was the only one trapped in this day.", "slow"),
      (N, "But on the forty-second loop, I opened her notebook.", "tense")),
    S("close-up of an open notebook page completely covered in rows of small handwritten tally marks in blue pen",
      (N, "Tally marks. Hundreds of them.", "whisper"),
      (N, "Three hundred and fifty-nine.", "stunned")),
    S("close-up of a notebook page with one sentence written in shaky handwriting, a teardrop stain on the paper",
      (N, "And on the last page, one line, written over and over...", "breaking"),
      (N, "'Tomorrow, Yuto dies. Again.'", "shattered whisper")),
    S("close-up of {YUTO} in a dark office holding the notebook with trembling hands, horrified",
      (N, "She hadn't been counting my loops. She'd been counting hers.", "horrified")),
    S("{YUTO} looking at the viewer with a sad determined face, the giant Christmas tree glowing far behind him at night",
      (N, "My name is Yuto Hoshino. This is the story of the girl who loved me the same day, three hundred and fifty-nine times.", "resolute"),
      (N, "Let me go back to the first one I remember.", "softening")),

    # ---- Loop 1 ----
    S("close-up of a digital alarm clock on a bedside floor showing seven o'clock in the morning, pale winter light",
      L("radio", "Good morning, Tokyo! It's December twenty-fourth, Christmas Eve, and snow is expected tonight!", "cheerful radio host")),
    S("{YUTO_PJ} stretching on his futon and smiling nervously at a small wrapped gift box on his desk, {APT}",
      (N, "That first morning, I had one plan. Tonight, at eight o'clock, when the big tree at the station changes color...", "nervous, hopeful"),
      (N, "...I would finally tell Izumi I loved her. After two years of practicing in the mirror.", "self-deprecating")),
    S("{YUTO_COAT} bowing politely in the outdoor corridor of an old wooden apartment building to a small girl {MOMO} "
      "peeking out of the next door, morning, snow on the railing",
      L("momo", "Yuto-nii! Santa's coming tonight! Did you write him a letter?", "excited little girl"),
      L("yuto", "Not yet, Momo. I'm asking for something really hard this year.", "warm, shy")),
    S("close-up of {MOMO} grinning with a missing front tooth, holding up a crayon drawing of Santa, morning",
      L("momo", "Mama works all night again. But Santa knows where I live!", "cheerful, a little lonely"),
      (N, "Momo was six. Her mom worked night shifts at the convenience store. I was the neighbor who fixed her toys.", "fond")),
    S("{YUTO} at his desk in a busy office, flinching as a coffee cup tips over onto his drawings, {OFFICE}",
      (N, "At the office, at nine-oh-five, I spilled coffee on my drawings.", "deadpan")),
    S("{BOSS} glaring down at {YUTO} who is bowing apologetically, {OFFICE}",
      L("boss", "Hoshino! On Christmas Eve? Redo the whole poster by six!", "gruff, angry")),
    S("{SHINJI} leaning over the cubicle wall grinning at {YUTO}, {OFFICE}",
      L("shinji", "So? Tonight's the night? The famous confession you've been rehearsing since the Stone Age?", "teasing"),
      L("yuto", "Shh! She'll hear you!", "panicked whisper")),
    S("{IZUMI} at the next desk laughing and handing {YUTO} a fresh cup of coffee, {OFFICE}",
      L("izumi", "Here. A new coffee for the clumsiest designer in Tokyo.", "playful, warm"),
      (N, "Izumi Sakurai. The first person who ever laughed at my jokes. Even the bad ones. Especially the bad ones.", "smitten")),
    S("flashback: {YUTO} on his first day at a design office, nervously handing a cup of coffee to {IZUMI}, who is "
      "laughing after taking a sip, {OFFICE}",
      (N, "Two years ago, on my first day, I made coffee for the whole team. Izumi took one sip and laughed so hard she cried.", "nostalgic, embarrassed"),
      L("izumi", "This is the worst coffee I've ever had. Make it for me every day, okay?", "laughing, warm")),
    S("{YUTO} and {IZUMI} working late at neighbouring desks, sharing a box of convenience store snacks, {OFFICE}",
      (N, "So I did. Every day for two years. I never got better at it. She never stopped drinking it.", "fond"),
      (N, "And I never once found the courage to tell her why I kept making it.", "rueful")),
    S("close-up of {IZUMI} looking at {YUTO} with a strange sad tenderness, {OFFICE}",
      (N, "She looked at me a little too long that day. I thought it meant she liked me.", "wistful"),
      (N, "I didn't know yet what it really meant.", "ominous")),
    S("{YUTO_COAT} and {IZUMI_COAT} walking side by side down a glowing Christmas street, snow falling, {STREET}",
      (N, "That night, I asked her to walk with me to the station.", "warm")),
    S("{YUTO_COAT} holding out a small gift to {IZUMI_COAT} as the giant Christmas tree turns from gold to blue, {TREE}",
      L("yuto", "Izumi, I... I love you.", "nervous, sincere"),
      L("izumi", "...I love you too, Yuto.", "tearful")),
    S("close-up of {YUTO_COAT} smiling in pure happiness, snowflakes in his hair, Christmas lights behind him",
      (N, "For one second, I was the happiest man in Tokyo.", "glowing")),
    S("the Christmas tree plaza cracking apart like glass into white light",
      (N, "Then the world broke.", "sudden")),

    # ---- Loops ----
    S("close-up of a digital alarm clock on a bedside floor showing seven o'clock in the morning, pale winter light",
      L("radio", "Good morning, Tokyo! It's December twenty-fourth, Christmas Eve...", "cheerful radio host")),
    S("{YUTO_PJ} sitting bolt upright on his futon, sweating, staring at his phone, {APT}",
      L("yuto", "December... twenty-fourth?", "confused, panicked"),
      (N, "I thought it was a dream. Until I spilled the coffee at nine-oh-five. Exactly like before.", "uneasy")),
    S("{BOSS} glaring down at {YUTO} in the office, {OFFICE}",
      L("boss", "Hoshino! On Christmas Eve? Redo the whole poster by six!", "gruff, angry"),
      L("yuto", "...by six. Yes. I know.", "dazed")),
    S("{YUTO_COAT} confessing again to {IZUMI_COAT} under the glowing Christmas tree, {TREE}",
      (N, "I confessed again. I didn't know what else to do.", "unsure"),
      L("izumi", "I love you too.", "soft, tearful")),
    S("the Christmas tree plaza cracking apart like glass into white light",
      (N, "Shatter.", "flat")),
    S("{YUTO_PJ} on his futon pulling his blanket over his head, morning, {APT}",
      (N, "Third time. Fourth time. Fifth time. December twenty-fourth.", "weary"),
      (N, "I started to understand the rule. Not when I confessed. When she said it back.", "realizing")),
    S("{YUTO} catching a falling coffee cup in mid-air with a smug grin at his desk, {OFFICE}",
      (N, "So I got... creative.", "wry"),
      (N, "Loop eight: I caught the coffee.", "proud")),
    S("{YUTO} eating a whole Christmas cake for breakfast at his tiny table, {APT}",
      (N, "Loop eleven: Christmas cake for breakfast. No consequences.", "amused")),
    S("{YUTO} pointing confidently at a shocked {BOSS}, finishing his sentence before him, {OFFICE}",
      L("yuto", "'Redo the whole poster by six.' Already done, Chief. Merry Christmas.", "cocky"),
      L("boss", "...How did you...?", "baffled")),
    S("{SHINJI} staring at {YUTO} with his mouth open across a wooden counter in a cozy izakaya at night, paper lanterns",
      L("shinji", "You're telling me you've lived today fifteen times. And you STILL confessed fifteen times?", "incredulous"),
      L("yuto", "She says yes every time, Shinji. Every single time.", "helpless, smiling")),
    S("{YUTO_COAT} hiding behind a vending machine on a Christmas street, peeking out nervously, {STREET}",
      (N, "Loop twenty, I decided not to confess at all. If she never says it, tomorrow has to come.", "determined")),
    S("{IZUMI_COAT} walking up to {YUTO_COAT} on a snowy bridge at midnight, out of breath, cheeks red",
      L("izumi", "There you are. You weren't at the tree. I waited.", "breathless, hurt")),
    S("close-up of {IZUMI_COAT} on a snowy bridge at midnight saying something with tears in her eyes",
      L("izumi", "Yuto. I love you.", "trembling, determined")),
    S("the snowy midnight bridge cracking apart like glass into white light",
      (N, "She said it first.", "stunned")),
    S("{YUTO_PJ} lying on his futon staring at the ceiling, a small smile despite everything, {APT}",
      (N, "Loop thirty. Loop thirty-five. Loop forty.", "slow"),
      (N, "I should have been going crazy. But every loop, I fell in love with her a little more.", "tender")),
    S("{YUTO_COAT} and {IZUMI_COAT} ice skating hand in hand at an outdoor rink under Christmas lights, Izumi laughing, "
      "Yuto wobbling",
      (N, "On loop twenty-five, I skipped work and took her ice skating. I'd never skated in my life.", "laughing"),
      L("izumi", "You're terrible at this! Don't let go of me!", "laughing"),
      L("yuto", "I'm not letting go. Not ever.", "flustered, sincere")),
    S("{YUTO_COAT} sitting on the ice after falling, {IZUMI_COAT} kneeling beside him laughing, Christmas lights",
      (N, "I fell eleven times. She laughed every single time like it was the first.", "warm"),
      (N, "Maybe, for her, it wasn't.", "uncertain")),
    S("{SHINJI} slapping {YUTO} on the back across a wooden counter in a cozy izakaya at night, paper lanterns",
      L("shinji", "Look at you. Trapped in a time loop and you're happier than I've ever seen you.", "amused"),
      L("yuto", "Is that bad?", "sheepish"),
      L("shinji", "It's the most romantic curse I've ever heard of. Now go break it.", "grinning")),
    S("{YUTO_COAT} and {IZUMI_COAT} sharing a bench on a snowy street, two cans of hot cocoa, {STREET}",
      L("yuto", "Izumi... is something wrong? Sometimes you look so sad.", "careful"),
      L("izumi", "Me? I'm just... really bad at endings. That's all.", "deflecting, forced smile")),
    S("a montage-style panel: {IZUMI} laughing at the office, {IZUMI_COAT} catching snowflakes on her tongue, "
      "{IZUMI_COAT} warming her hands on a can of hot cocoa",
      (N, "I learned that she hums when she's nervous. That she hates the cold but loves snow.", "warm"),
      (N, "That she always buys two cans of hot cocoa, and gives one away.", "warm")),
    S("close-up of {IZUMI} at the office staring out of the window at the falling snow with very sad eyes",
      (N, "And I learned that sometimes, when she thought nobody was looking...", "slow"),
      (N, "...she looked at the snow like she was saying goodbye to it.", "uneasy")),

    # ---- Loop 42: the notebook ----
    S("{YUTO} at his desk watching a coffee cup tip over, and {IZUMI} catching it before it falls, {OFFICE}",
      (N, "Loop forty-two. Nine-oh-five. The coffee tipped.", "tense"),
      (N, "And Izumi caught it. Before it even started to fall.", "shocked")),
    S("close-up of {IZUMI} silently mouthing words with a tired face while {BOSS} shouts in the background, {OFFICE}",
      (N, "Then the Chief shouted, and I watched her lips move along with him. Word for word.", "chilled")),
    S("close-up of {YUTO} at his desk, wide-eyed, a chill running through him, {OFFICE}",
      (N, "She knew. She knew everything that was going to happen.", "whisper")),
    S("{IZUMI} asleep at her desk late at night with her head on her arms, an open notebook beside her, {YUTO} "
      "standing behind her in the dark office, {OFFICE}",
      (N, "That night she stayed late, and fell asleep at her desk. Her notebook was open.", "slow")),
    S("close-up of an open notebook page completely covered in rows of small handwritten tally marks in blue pen",
      (N, "Tally marks. Three hundred and fifty-nine.", "stunned whisper")),
    S("close-up of notebook pages filled with short handwritten notes, each starting with a time",
      (N, "Every page, a different plan. 'Called the fire department at midnight.' 'Pulled the fire alarm.' 'Kept him at my place.'", "reading, horrified"),
      (N, "And under every single one...", "breaking")),
    S("close-up of a notebook page with one sentence written in shaky handwriting, a teardrop stain on the paper",
      (N, "'Three-twelve a.m. Tomorrow, Yuto dies. Again.'", "shattered whisper")),
    S("close-up of {IZUMI} waking up at her desk and seeing the notebook in Yuto's hands, her face going white, {OFFICE}",
      L("izumi", "...Don't. Don't read that.", "frightened whisper")),
    S("{IZUMI_COAT} running out into the snowy night street, {YUTO_COAT} chasing after her, {STREET}",
      (N, "She grabbed her coat and ran. I followed her through the snow.", "urgent")),
    S("{IZUMI_COAT} standing before a tiny snowy shrine at night with her hands pressed together, eyes closed, {SHRINE}",
      L("izumi", "Please. Just one more today. I'm not ready for tomorrow.", "whispered prayer, desperate")),
    S("close-up of a small old shrine charm in a faded red silk bag held in a woman's hands, a pale glow around it, snow",
      (N, "In her hands, a little red charm. It was glowing.", "eerie")),

    # ---- The confession at the shrine ----
    S("{YUTO_COAT} running into the tiny snowy shrine at night holding the notebook, {IZUMI_COAT} turning around in "
      "shock, {SHRINE}",
      L("yuto", "Izumi! Three hundred and fifty-nine?! What is this?", "shaken, loud")),
    S("close-up of {IZUMI_COAT} going pale, the glowing charm clutched to her chest, snow falling, {SHRINE}",
      L("izumi", "...You remember the loops.", "stunned whisper"),
      L("izumi", "Since when? You never remembered. Not once in three hundred days.", "shaking")),
    S("{GRANNY} stepping out of the tiny shrine office holding a paper lantern, smiling knowingly, {SHRINE}",
      L("granny", "Since he said it too, I'd imagine.", "old, wise, gentle")),
    S("close-up of {GRANNY} holding a paper lantern in the snow, kind eyes, {SHRINE}",
      L("granny", "That charm grants one wish: a day that doesn't end. One 'I love you' restarts the day.", "slow, mysterious"),
      L("granny", "But it takes two to remember.", "knowing")),
    S("{IZUMI_COAT} sinking to her knees in the snow in front of the shrine, crying, {YUTO_COAT} kneeling to hold her, "
      "{SHRINE}",
      L("izumi", "I didn't want you to know. I didn't want you to carry this.", "sobbing")),
    S("{YUTO_COAT} holding the shoulders of {IZUMI_COAT} in the snow, both seen from the side facing each other, his face gentle but desperate, her eyes full of tears, {SHRINE}",
      L("yuto", "Tell me. Please. Everything.", "soft, urgent")),

    # ---- Her first December 24th ----
    S("{IZUMI_COAT} standing alone under the giant Christmas tree holding a gift, watching {YUTO_COAT} walk away "
      "without noticing her, {TREE}",
      L("izumi", "My first December twenty-fourth... I was going to confess. But I was a coward. I let you walk home.", "quiet, regretful")),
    S("an old two-story wooden apartment building burning at night, orange flames bursting from the windows, {FIRE}",
      L("izumi", "At three-twelve a.m., an old heater on the first floor caught fire. Your building.", "hollow")),
    S("{YUTO_PJ} carrying a coughing {MOMO} out through thick smoke, then turning back toward the flames, {FIRE}",
      L("izumi", "You carried Momo out. Then you heard her mother's cat... and you went back in.", "breaking")),
    S("{IZUMI_COAT} in pajamas under a coat, standing in the snow in front of the burning building, sobbing and screaming in horror, face twisted "
      "with grief, tears streaming, held back by a firefighter, {FIRE}",
      L("izumi", "You never came out.", "devastated whisper")),
    S("{IZUMI_COAT} kneeling alone in front of the tiny snowy shrine at dawn, sobbing, holding the red charm, {SHRINE}",
      L("izumi", "I found this shrine the next morning. The old lady gave me the charm. I wished for that day back.", "shaking"),
      L("izumi", "I said 'I love you' to your photo... and woke up on December twenty-fourth.", "trembling")),
    S("{IZUMI} at her office desk writing in the notebook, her face exhausted, a little Christmas tree beside her, {OFFICE}",
      L("izumi", "So I tried to save you. Again and again. Over three hundred times.", "tired, hollow")),
    S("{IZUMI} sitting alone on the office rooftop in the snow at dawn, hugging her knees, the notebook beside her",
      L("izumi", "Once, I told you everything. You held my hand and listened. And the next morning you'd forgotten it all.", "lonely"),
      L("izumi", "After that, I stopped telling you. I just... smiled. Every morning. So you'd have a good last day.", "quiet")),
    S("a panel split into three: a phone calling for help at midnight, a hand pulling a red fire alarm, {YUTO_PJ} asleep "
      "on a couch in a different apartment",
      L("izumi", "I called the fire department early. I pulled the alarm. I kept you at my place.", "listing, numb"),
      L("izumi", "Once, the fire never even started.", "quiet")),
    S("close-up of {IZUMI} with tears streaming down her face, staring into nothing",
      L("izumi", "And you still died. A car on an icy road. A fall on the stairs. Your heart, once, in your sleep.", "broken"),
      L("izumi", "Tomorrow always takes you, Yuto. Every time. Every single time.", "sobbing")),
    S("close-up of {YUTO_COAT} in the snowy shrine, stunned, tears forming behind his glasses, {SHRINE}",
      (N, "Over three hundred times, she'd watched me die.", "devastated"),
      (N, "And every single time, she'd come back to try again.", "breaking")),
    S("{IZUMI_COAT} looking up at {YUTO_COAT} with a trembling smile through tears, snow falling around them, {SHRINE}",
      L("izumi", "So I stopped trying to reach tomorrow.", "soft"),
      L("izumi", "I'd rather love you on the same day forever... than live one tomorrow without you.", "tearful, tender")),
    S("close-up of {IZUMI_COAT} smiling with tears, the charm glowing in her hands",
      L("izumi", "It's a good day, Yuto. You catch my coffee sometimes. The tree turns blue. You tell me you love me.", "wistful"),
      L("izumi", "I can live in it forever.", "whispered")),

    # ---- The choice ----
    S("{YUTO_COAT} gently taking the glowing charm from {IZUMI_COAT}'s hands in the snowy shrine, {SHRINE}",
      L("yuto", "Izumi. A day that never ends isn't a life. It's a beautiful cage.", "gentle, firm")),
    S("only one person: close-up of {YUTO_COAT} looking straight ahead with determined eyes, snow in his hair, {SHRINE}",
      L("yuto", "You spent three hundred and fifty-nine days fighting tomorrow alone.", "soft"),
      L("yuto", "This time, let's fight it together.", "determined")),
    S("close-up of {IZUMI_COAT} shaking her head, terrified, {SHRINE}",
      L("izumi", "And if you die again? If this time there's no December twenty-fourth to come back to?", "terrified")),
    S("{YUTO_COAT} pressing his forehead to {IZUMI_COAT}'s forehead in the falling snow, {SHRINE}",
      L("yuto", "Then at least I'll have walked into tomorrow with you. That's worth it.", "tender"),
      L("yuto", "Promise me one thing. Tonight, don't say it. Not until the sun comes up.", "quiet")),
    S("{GRANNY} watching them from the shrine office door with a gentle smile, holding her lantern, {SHRINE}",
      L("granny", "Fate is like snow, young man. You can't stop it falling. But you can choose where you stand.", "wise")),

    # ---- The night of the fire ----
    S("{YUTO_COAT} and {IZUMI_COAT} sitting together on a bench outside an old wooden apartment building at night, a "
      "notebook open between them, snow falling",
      (N, "That night we sat outside my building with her notebook. Three hundred and fifty-nine days of my death, turned into a map.", "focused")),
    S("close-up of {IZUMI_COAT} pointing at notebook pages, focused and serious, a flashlight in her hand",
      L("izumi", "Momo sleeps under her bed when she's scared. The stairs collapse at three-twenty. The back window latch sticks. You have to hit it twice.", "rapid, focused")),
    S("{YUTO_COAT} knocking on a door in a dim old apartment corridor at night, {OTA} answering in her work uniform, "
      "{HALL}",
      L("yuto", "Mrs. Ota, please stay home tonight. Just tonight. I'll explain tomorrow.", "urgent"),
      L("ota", "What? I can't, my shift starts at ten...", "confused, tired")),
    S("{YUTO_COAT} and {IZUMI_COAT} sitting close on a bench in the snow outside an old wooden apartment building at "
      "two in the morning, sharing a blanket, holding hands, a dim street lamp",
      (N, "Two a.m. We sat in the snow and waited. She wouldn't let go of my hand.", "quiet, tense")),
    S("only one person: close-up of {IZUMI_COAT} wrapped in a blanket in the snow at night, smiling softly with tired, loving eyes, a street lamp",
      L("izumi", "Do you know what you say every time you burn your tongue on hot cocoa? 'Worth it.' Every time.", "soft, fond"),
      L("izumi", "Three hundred and fifty-nine days, and I never got tired of you.", "tender")),
    S("only one person: close-up of {YUTO_COAT} in the snow at night, wet eyes behind his glasses, a soft smile, a street lamp",
      L("yuto", "Then let's find out if I get tired of you. In fifty years. Deal?", "trying to smile, emotional"),
      L("izumi", "...Deal.", "teary laugh")),
    S("close-up of a wall clock in a dark room showing twelve minutes past three, a faint orange glow under a door",
      (N, "Three-twelve a.m.", "tense whisper")),
    S("an old two-story wooden apartment building catching fire at night, flames rising from the first floor, {FIRE}",
      (N, "The fire started. Exactly like she said. Even after we'd unplugged the heater, something else caught. Tomorrow wanted me.", "grim")),
    S("{YUTO_COAT} wrapping a wet towel around his face and running into the smoking building, {IZUMI_COAT} shouting "
      "behind him with a terrified face, {FIRE}",
      L("izumi", "Yuto! Third door! Under the bed!", "shouting, terrified")),
    S("{YUTO_COAT} crawling through a smoky dark apartment, finding {MOMO} hiding under a bed, clutching a stuffed bear",
      L("momo", "Yuto-nii! It's hot! I'm scared!", "crying little girl"),
      L("yuto", "I've got you, Momo. Santa sent me.", "calm, gentle")),
    S("a wooden staircase collapsing in flames and sparks in a burning old building",
      (N, "Three-twenty. The stairs went down. Right on schedule.", "tense")),
    S("{YUTO_COAT} holding {MOMO} at a smoky back window, struggling with a stuck latch, flames behind them",
      (N, "The back window. The latch wouldn't move.", "desperate")),
    S("outdoors at night, {IZUMI_COAT} standing in the snow and looking up at a smoking second-floor window of the burning building, terrified, screaming, {FIRE}",
      L("izumi", "Hit it twice, Yuto! TWICE!", "screaming")),
    S("close-up of a hand slamming a window latch with a fist, the window bursting open, smoke pouring out",
      (N, "Once. Twice. It opened.", "breathless")),
    S("{FIREMAN} holding out his arms below a smoking window as {YUTO_COAT} lowers {MOMO} down to him, {FIRE}",
      L("fireman", "I've got her! Now you! Jump!", "shouting")),
    S("{YUTO_COAT} jumping from a smoking second-floor window into the snow, flames behind him, {FIRE}",
      (N, "I jumped.", "sudden")),
    S("{YUTO_COAT} lying in the snow coughing, his coat sleeve burned, {IZUMI_COAT} throwing herself onto him crying, "
      "{FIRE}",
      L("izumi", "You came out. You came out. You came out...", "sobbing, disbelieving")),
    S("only one person, seen from above: close-up of {YUTO_COAT} lying on his back in the snow smiling weakly up at the viewer, soot on his face, his glasses cracked",
      L("yuto", "Don't say it yet. The sun's not up.", "weak, smiling")),
    S("{OTA} running through the snow in her uniform and hugging {MOMO} wrapped in a fire blanket, red lights flashing, "
      "{FIRE}",
      L("ota", "Momo! Momo, Mama's here!", "sobbing")),

    # ---- Tomorrow ----
    S("a hospital window at dawn, the first golden sunlight breaking over snowy Tokyo rooftops",
      (N, "I woke up in a hospital. And the first thing I looked for wasn't a clock. It was the date.", "slow, wondering")),
    S("close-up of a phone screen on a hospital bedside table, a winter sunrise behind it, its display blurred and glowing",
      (N, "December twenty-fifth.", "breathless, overwhelmed")),
    S("{IZUMI} asleep in a chair beside a hospital bed, holding the hand of {YUTO_HOSP}, morning sunlight, {WARD}",
      (N, "Izumi was asleep in the chair, holding my hand. Still holding the notebook.", "tender")),
    S("only one person: close-up of {IZUMI} sitting in a chair, just woken up, staring at someone off-screen in disbelief, her face crumpling into tears, {WARD}",
      L("izumi", "...It's tomorrow.", "whispered, disbelieving"),
      L("yuto", "It's tomorrow.", "soft, smiling")),
    S("close-up of {IZUMI} taking a deep shaky breath, tears in her eyes, sunlight on her face, {WARD}",
      L("izumi", "Yuto. I love you.", "trembling, brave")),
    S("{YUTO_HOSP} in a hospital bed squeezing his eyes shut and bracing himself, {IZUMI} holding his hand, {WARD}",
      (N, "I closed my eyes. Waited for the world to break.", "tense")),
    S("{YUTO_HOSP} and {IZUMI} in a sunlit hospital room, both laughing and crying, foreheads together, {WARD}",
      (N, "It didn't.", "joyful, tearful")),
    S("close-up of {YUTO_HOSP} smiling through tears in the morning light, {WARD}",
      L("yuto", "Say it again.", "laughing, crying"),
      L("izumi", "I love you. I love you. I love you!", "laughing through tears")),
    S("{MOMO} running into the hospital room with a crayon drawing of a man carrying a girl out of a fire, {OTA} behind "
      "her bowing deeply, {WARD}",
      L("momo", "Yuto-nii! I asked Santa for you to be okay. And he did it!", "excited little girl")),
    S("{SHINJI} bursting into a sunny hospital room with balloons, {BOSS} behind him awkwardly holding a fruit basket, "
      "{YUTO_HOSP} in bed, {WARD}",
      L("shinji", "The hero of the evening news! Running into a fire on Christmas Eve! Who ARE you?!", "loud, delighted"),
      L("boss", "...Hoshino. The poster can wait until after New Year.", "gruff, embarrassed, kind")),
    S("close-up of {YUTO_HOSP} laughing in a hospital bed, {WARD}",
      (N, "In two years, the Chief had never given me a single extension. I almost asked if the day was going to restart.", "amused")),

    # ---- The charm ----
    S("{YUTO_COAT} with a bandaged arm and {IZUMI_COAT} handing back a small red charm to {GRANNY} at the snowy shrine, "
      "daytime",
      (N, "A week later, we went back to the shrine to return the charm.", "calm")),
    S("close-up of {GRANNY} turning the faded red charm over in her wrinkled hands, frowning thoughtfully, {SHRINE}",
      L("granny", "Hm. You know, this charm used to have a twin. Two halves, for two hearts.", "thoughtful"),
      L("granny", "The other half was taken fifty years ago. It never came back.", "ominous")),
    S("close-up of {YUTO_COAT} and {IZUMI_COAT} exchanging a worried glance at the snowy shrine",
      L("izumi", "Fifty years... you mean someone has been...", "uneasy"),
      L("granny", "Living the same day, all this time. Yes. I'd imagine so.", "quiet")),
    S("an old man's wrinkled hand holding a faded red charm, sitting alone by a window, a vintage wall calendar "
      "with one date circled behind him, snow outside",
      (N, "Somewhere in this city, someone is still living the same day. And has been for fifty years.", "mysterious"),
      (N, "But that's another story.", "soft")),

    # ---- Epilogue ----
    S("{YUTO_COAT} and {IZUMI_COAT} walking hand in hand down a snowy street in the morning, laughing",
      (N, "These days, I don't know what tomorrow will bring. Sometimes it rains. Sometimes I spill my coffee.", "warm"),
      (N, "And honestly? I love that I don't know.", "content")),
    S("close-up of {IZUMI_COAT} catching a snowflake on her glove and smiling at it, morning light",
      (N, "She still writes in a notebook. But now it's a list of things we haven't done yet.", "tender")),
    S("a notebook page with a cheerful handwritten list and little doodles of a Christmas tree, a sunrise and two "
      "coffee cups",
      L("izumi", "Number one: see what next Christmas looks like.", "happy, reading")),
    S("{YUTO} in a small kitchen handing a cup of coffee to {IZUMI}, who takes a sip and laughs, warm morning light",
      (N, "I still make her terrible coffee every morning.", "warm"),
      L("izumi", "Still the worst coffee in Tokyo. Make it for me tomorrow, too.", "laughing, loving")),
    S("{YUTO_COAT} looking at the viewer with a gentle smile, the giant Christmas tree glowing behind him at night",
      (N, "If you could live one perfect day forever... would you? Or would you risk tomorrow?", "intimate, direct"),
      (N, "Tell me in the comments.", "warm"), pos="narrator:b"),

    # ---- Host outro ----
    S("close-up of {HOST} crying happy tears and hugging a pillow, soft pink sparkly background",
      L("host", "Waaah! 'Hit it twice!' I was screaming at my screen! Three hundred and fifty-nine days, Izumi!", "sobbing, sweet")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Would you stay in the perfect day, or risk tomorrow? Tell me below! "
        "And if you want to know who's been stuck in their day for fifty years, comment MAWARU for episode two!", "energetic, playful")),
]

spec = {
    "title": "Every Time She Said 'I Love You', the Day Restarted | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "yuto", "izumi", "shinji", "momo", "granny", "boss", "ota", "fireman", "radio"]},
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
