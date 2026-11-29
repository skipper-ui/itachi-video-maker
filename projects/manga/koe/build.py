"""Builds script.json for KOE, a ~18-minute "manga dub" story video (16:9), episode 1.

Run: python3 projects/manga/koe/build.py
Original story and characters. The night before her wedding, Yui finds 260 blue notebooks in her deaf father's closet:
since the day she was born, Takeshi has written down every word she ever said, because he could never hear them. In
the last one: he has practised a spoken wedding speech 400 times (he hasn't spoken aloud since he was ten), and a letter
from an eye clinic says he is going blind. She reads his whole life with her in one night: her mother leaving, the
lamp that flashed when she cried, her first word, the hands she hid at seven, the school where he became the custodian
"to spend my eyes on her", the "OK" texts he copied down. At the wedding he speaks for the first time in 46 years, and
she answers in the sign language she'd given up. Her mother-in-law Reiko walks out in tears with an old photo of
Yui's mother: the door to episode 2.
Same format as KIZUNA: one illustrated panel per beat, grown-up Yui narrating in a white box at the top, her father's
notebook read in his (imagined) voice in the same box, the other characters in oval speech bubbles (blue for male
speakers, pink for female ones), every line acted with ElevenLabs v3. His signing is voiced by the warm voice Yui
imagines; his real spoken voice at the wedding is a different, rougher one ("dadvoice").
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"
NB = "notebook"  # Takeshi's notebook entries, read in the voice Yui imagines for him, shown in the narration box

DAD_FACE = "a Japanese man with a gentle face, kind crinkled eyes and a lean build"
YUI_FACE = "a Japanese woman with shoulder-length dark brown hair, soft brown eyes and a gentle face"
# Fixed character descriptions, repeated in every prompt; the key before "_" names the reference portrait used.
C = {
    "DADYOUNG": (f"young Takeshi (30 years old, {DAD_FACE}, short black hair, a small blue notebook in his shirt pocket "
                 "and a pencil behind his ear, wearing a dark blue work jumpsuit)"),
    "DAD": (f"Takeshi (46 years old, {DAD_FACE}, short black hair graying at the temples, a pencil behind his ear and a "
            "small blue notebook in his chest pocket, wearing a gray custodian coverall)"),
    "DAD_OLD": (f"Takeshi (56 years old, {DAD_FACE}, short mostly gray hair, thick glasses, a small blue notebook in his "
                "chest pocket, wearing a brown cardigan over a white shirt)"),
    "DAD_SUIT": (f"Takeshi (56 years old, {DAD_FACE}, short mostly gray hair, thick glasses, wearing a slightly too-big "
                 "black formal suit with a white tie)"),
    "YUICHILD": ("little Yui (a tiny 5-year-old Japanese girl, a small young child with chubby cheeks, a short dark "
                 "brown bob haircut with bangs and big round brown eyes, wearing a red cardigan over a white dress)"),
    "YUITEEN": ("Yui (a 16-year-old Japanese girl with long dark brown hair in a low ponytail, brown eyes, wearing a "
                "navy blazer school uniform with a red ribbon tie and a pleated gray skirt)"),
    "YUI": f"Yui (26 years old, {YUI_FACE}, wearing a cream knit sweater)",
    "YUI_DRESS": f"Yui (26 years old, {YUI_FACE}, her hair pinned up, wearing a white wedding dress)",
    "CHIYO": ("Grandma Chiyo (a tiny old Japanese woman with white hair in a bun, round glasses and a wrinkled kind "
              "face, wearing a purple cardigan)"),
    "HITOMI": ("Hitomi (a 24-year-old Japanese woman with long wavy black hair and sad tired eyes, wearing a beige "
               "coat)"),
    "SHUN": ("Shun (a 28-year-old Japanese man with neat short black hair, warm eyes and a kind smile, wearing a navy "
             "suit)"),
    "SHUN_TUX": ("Shun (a 28-year-old Japanese man with neat short black hair, warm eyes and a kind smile, wearing a "
                 "white wedding tuxedo)"),
    "REIKO": ("Reiko Takamiya (an elegant 56-year-old Japanese woman with short black hair streaked with silver, a "
              "pearl necklace and a cold polite smile, wearing a dark purple dress)"),
    "REIKO_KIMONO": ("Reiko Takamiya (an elegant 56-year-old Japanese woman with short black hair streaked with silver "
                     "and a cold polite face, wearing a black formal kimono)"),
    "KANA": ("Kana (a 16-year-old Japanese girl with wavy dyed light-brown hair and a mocking smirk, wearing a navy "
             "blazer school uniform with a red ribbon tie)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

CAST = {
    "narrator": "EXAVITQu4vr4xnSDxMaL",   # Sarah: grown-up Yui telling the story
    "yui": "EXAVITQu4vr4xnSDxMaL",        # Sarah
    "yuiteen": "EXAVITQu4vr4xnSDxMaL",    # Sarah, acted younger
    "yuichild": "cgSgspJ2msm6clMCkdW9",   # Jessica, acted small: Yui as a little girl
    "dad": "nPczCjzI2devNBz1zQrb",        # Brian: the warm voice Yui hears in her head when he signs
    "notebook": "nPczCjzI2devNBz1zQrb",   # Brian: his notebook, in the same imagined voice
    "dadvoice": "pqHfZKP75CvOlQylNhV4",   # Bill: his real voice, spoken aloud for the first time at the wedding
    "chiyo": "vFLqXa8bgbofGarf6fZh",      # Grandma Oxley (ElevenLabs voice library)
    "hitomi": "pFZP5JQG7iQjIQuC4Bku",     # Lily
    "shun": "bIHbv24MWmeRgasZH58o",       # Will
    "reiko": "Xb7hH8MSUJpSbSDYk0k2",      # Alice
    "kana": "FGY2WhTYpPnrIDTdsKH5",       # Laura
    "boy": "cgSgspJ2msm6clMCkdW9",        # Jessica: a mean boy in the school yard
    "mc": "onwK4e9ZLuTAKqWW03F9",         # Daniel: the wedding MC
    "guest": "CwhRBWXzGAHq8TQ4Fs17",      # Roger: a whispering guest
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["dad", "dadvoice", "shun", "boy", "mc", "guest"]
FEMALE = ["yui", "yuiteen", "yuichild", "chiyo", "hitomi", "reiko", "kana", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "af_sarah", "yui": "af_sarah", "yuiteen": "af_sarah", "yuichild": "af_sky", "dad": "am_michael",
          "notebook": "am_michael", "dadvoice": "bm_george", "chiyo": "bf_emma", "hitomi": "af_nicole",
          "shun": "am_puck", "reiko": "bf_isabella", "kana": "af_bella", "boy": "af_sky", "mc": "bm_daniel",
          "guest": "am_echo", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="yui:l,dad:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C) + ", " + STYLE, "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image)})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


CLOSET = ("inside a small old Japanese apartment at night, an open closet with shelves packed from floor to ceiling with "
          "hundreds of identical blue notebooks, one bare light bulb")
APT = "inside a small old one-room Japanese apartment with a tatami floor and a low wooden table, warm lamp light"
APT_NIGHT = "inside a small old one-room Japanese apartment at night, tatami floor, a low wooden table, one dim lamp"
PAGE = ("close-up of an open old blue notebook on a low wooden table, the page filled with neat handwritten lines, a "
        "pencil resting on it, warm lamp light")
HALL = "in a bright Japanese high school hallway with windows and shoe lockers, afternoon light"
DINNER = "inside an elegant private dining room of a luxury Tokyo restaurant, a chandelier, white tablecloths, evening"
WEDDING = ("inside a grand Japanese hotel wedding banquet hall with round tables with white tablecloths, white "
           "flowers and crystal chandeliers")
CHIYO_ROOM = "inside a cozy old Japanese apartment full of potted plants and framed photos, warm lamp light, at night"

scenes = [
    # ---- Cold open: the notebooks ----
    S(f"{CLOSET}, dust floating in the light, nobody in the room",
      (N, "My father has never heard my voice. Not once. Not in his whole life.", "quiet"),
      (N, "So how does he know every word I've ever said?", "haunted, soft")),
    S("{YUI} kneeling on the floor in front of an open closet at night, surrounded by stacks of identical blue "
      "notebooks, stunned, one bare light bulb",
      (N, "The night before my wedding, I went back to my father's apartment to borrow my mother's old hairpin.", "low"),
      (N, "Instead, I found these. Two hundred and sixty notebooks. All in my father's handwriting.", "stunned")),
    S("close-up of a woman's hands opening a very old faded blue notebook, the first page covered in neat handwriting, "
      "dim lamp light",
      (N, "The first one was so old the cover was coming apart. At the top of the first page, it said: Day one.", "soft")),
    S("{DADYOUNG} in a dim hospital room at night holding a tiny newborn baby wrapped in a white blanket, his palm "
      "resting gently on the baby's chest, tears in his eyes",
      (NB, "Day one. The nurse says she is crying. I cannot hear it. So I put my hand on her chest... and I feel it.", "gentle, wondering"),
      (NB, "My daughter's first word to the world. I heard it with my hand.", "tender, moved")),
    S("close-up of {YUI} sitting on the floor of a dim apartment at night, one hand over her mouth, eyes filling with tears",
      (N, "He'd started on the day I was born. And he never stopped.", "trembling")),
    S("{YUITEEN} in a school hallway glaring and whispering angrily at {DAD}, who holds a mop and smiles kindly, other "
      "students watching in the background, afternoon light",
      (N, "Ten years ago, I said this to him in the hallway of my high school.", "ashamed"),
      L("yuiteen", "Don't wave at me. Ever. When we're at school... pretend you don't know me.", "cold whisper")),
    S("{DAD} alone in an empty school hallway, smiling sadly while he mops the floor, long afternoon shadows",
      (N, "He couldn't hear me. He read it on my lips. He nodded. He smiled. And he kept mopping.", "quiet, guilty")),
    S(f"{PAGE}, a tiny pencil drawing of a hand over a heart in the corner of the page",
      (NB, "Yui says I must not wave at school. She is right. Sixteen is a hard age.", "calm, gentle"),
      (NB, "From now on, I will wave with my heart instead. She will not see it. That is alright.", "gentle, a little sad")),
    S("{YUI} sitting on the floor of a dim apartment at night hugging an old blue notebook to her chest, crying silently",
      (N, "I'd forgotten I ever said that. He hadn't. He wrote it down. He wrote everything down.", "breaking")),
    S("{REIKO} at an elegant restaurant table raising a glass of wine with a cold polite smile, well-dressed guests "
      f"laughing around her, {DINNER}",
      (N, "One week ago, at dinner with my fiancé's family...", "low"),
      L("reiko", "And the bride's father... will he be giving a speech at the wedding? How, exactly?", "sweet, mocking"),
      L("reiko", "Should we hire someone to wave their hands around for him?", "light laugh")),
    S("{DAD_OLD} at the far end of a long elegant dinner table, smiling politely, not hearing the laughter around him, "
      + DINNER,
      (N, "Everyone laughed. My father smiled, because everyone else was smiling. He didn't know they were laughing at him.", "bitter, quiet")),
    S("{YUI} sitting at an elegant restaurant table looking down at her plate, forcing a small smile, ashamed, " + DINNER,
      L("yui", "He... doesn't need to give a speech. Shun's father can do it.", "small, ashamed"),
      (N, "I didn't defend him. Again.", "flat, ashamed")),
    S(f"{PAGE}, a thin blue ribbon bookmark lying across the page",
      (NB, "Seven days until Yui's wedding. I read her lips at dinner. 'He doesn't need to.'", "quiet"),
      (NB, "I understand. But I will practice anyway. Just in case she wants one.", "gentle, hopeful")),
    S("{DAD_OLD} alone in a small dim apartment at night standing in front of a small mirror, holding a sheet of paper, "
      "one hand on his own throat, his mouth open, trying hard to make a sound",
      (NB, "Four hundred times now. I will say it with my own mouth. Even if they laugh. Even if it sounds strange.", "determined"),
      (NB, "My daughter deserves to hear her father's voice. Just once.", "soft, resolute")),
    S("{YUI} sitting on a tatami floor at night staring at an open notebook in shock, notebooks scattered around her",
      (N, "My father hasn't spoken a single word out loud since he was ten years old.", "stunned"),
      (N, "The other children laughed at his voice. So he stopped. Forty-six years ago.", "quiet")),
    S("close-up of a white envelope slipping out of an old blue notebook and falling onto a tatami floor, dim light",
      (N, "Then an envelope slipped out of the last page.", "hushed")),
    S("close-up of a woman's trembling hands holding a medical letter from an eye clinic, a small diagram of an eye "
      "printed on it, dim lamp light",
      (N, "An eye clinic. Retinitis pigmentosa. Advanced.", "reading, numb"),
      (N, "Progressive loss of sight. The patient has been advised...", "voice breaking")),
    S("close-up of {YUI} with tears streaming down her face, staring at a letter, shelves of blue notebooks behind her",
      (N, "My father couldn't hear. And now... he was going blind.", "devastated"),
      (N, "And he hadn't told me. He hadn't told anyone.", "whisper")),
    S("{YUI} sitting alone in the middle of a dark small apartment late at night surrounded by open blue notebooks, one "
      "lamp on, a determined face",
      (N, "My wedding was in fourteen hours. I had two hundred and sixty notebooks.", "steadying"),
      (N, "So I started again from day one.", "resolute"),
      (N, "My name is Yui Sakuma. And this is my father's story.", "soft, steady")),

    # ---- The beginning ----
    S("{HITOMI} standing at the door of a small old apartment at night holding a suitcase, looking back over her "
      "shoulder with sad tired eyes, rain outside",
      (N, "My mother left when I was one year old. She left a note on the table.", "flat, distant")),
    S("close-up of a short handwritten note on a low wooden table next to a baby bottle, lamp light",
      L("hitomi", "I'm sorry. I can't do this.", "tired, broken whisper")),
    S("{DADYOUNG} sitting on a tatami floor at night holding a crying baby wrapped in a blanket, looking lost and "
      "scared, " + APT_NIGHT,
      (N, "A deaf man, thirty years old, alone with a baby who cried all night long. And he couldn't hear a single cry.", "heavy")),
    S("{CHIYO} standing in an apartment doorway at night with her hands on her hips, stern but kind, {DADYOUNG} holding "
      "a baby in front of her",
      L("chiyo", "I live upstairs. I've heard that baby crying for three nights straight.", "gruff"),
      L("chiyo", "You can't hear her? Fine. Then I'll be your ears, until you figure something out.", "gruff, kind")),
    S("{DADYOUNG} at a low table at night building a small gadget from wires, a baby monitor and a desk lamp, focused, "
      "a baby asleep in a basket nearby",
      (N, "He figured something out.", "warm"),
      (N, "He wired a baby monitor to a lamp beside his pillow. When I cried, the light flashed.", "warm, a little proud")),
    S("a dark small bedroom at night, a bright lamp flashing beside a futon, {DADYOUNG} sitting up from his futon wide "
      "awake, a baby basket next to him",
      (NB, "Day forty. The light flashed six times tonight. I woke up six times.", "tired, smiling"),
      (NB, "I am the happiest tired man in Japan.", "warm, amused")),
    S("{DADYOUNG} mopping the floor of a big empty office building at night, rows of dark desks, city lights outside",
      (N, "He cleaned office buildings at night, so he could take care of me during the day.", "warm"),
      (N, "Chiyo-san watched me while he worked. She wouldn't take a single yen for it.", "fond")),
    S("{CHIYO} sitting on a tatami floor holding a giggling baby girl on her lap, {DADYOUNG} kneeling in front of them, "
      "watching her lips eagerly, " + APT,
      (N, "So when I said my first word, it was Chiyo-san who heard it.", "warm"),
      L("chiyo", "She said it, Takeshi! Clear as a bell! She said Papa!", "overjoyed")),
    S("close-up of {DADYOUNG} with tears in his eyes, smiling, writing in a small blue notebook with a pencil",
      (NB, "Day three hundred and forty-one. Yui said her first word. Papa.", "moved, wondering"),
      (NB, "I could not hear it. So I wrote it down. So that no word of hers is ever lost. Even the ones I cannot hear.", "tender, resolute")),
    S("a small stack of blue notebooks on a low wooden table next to a baby's rattle and a tiny sock, warm lamp light",
      (N, "That was the second notebook. By my third birthday, there were ten.", "soft")),
    S("{DADYOUNG} kneeling on a tatami floor making hand signs to {YUICHILD}, who copies the hand shapes, both "
      "laughing, a small sunny apartment",
      (N, "He taught me to talk with my hands before I could even write.", "warm"),
      L("dad", "This sign is 'Yui.' And this one... is 'I love you.'", "gentle, warm")),
    S("{YUICHILD} making a sign with her small hands and beaming proudly, a sunny small apartment",
      L("yuichild", "Papa! I love you too!", "bright, proud")),
    S("close-up of {YUICHILD} with her small hands raised in a sign, a soft golden glow around her",
      (N, "When he signed, I heard a voice in my head. Warm and slow and kind.", "dreamy"),
      (N, "I always imagined that was his real voice.", "soft")),
    S("{YUICHILD} sitting on {DADYOUNG}'s lap with her cheek pressed against his chest, singing with her eyes closed, "
      "he smiles with his eyes closed, a cozy apartment in the evening",
      L("yuichild", "Papa, can you hear me singing?", "sweet, curious"),
      L("dad", "Right here. I hear you right here, in my chest.", "tender"), pos="yuichild:l,dad:r"),
    S(f"{PAGE}, a tiny pencil drawing of a frog in the corner of the page",
      (NB, "She sang the frog song today. Chiyo-san says she was off-key.", "amused"),
      (NB, "I say she was perfect. I felt every note.", "warm, proud")),
    S("a small dark apartment during a typhoon at night, rain lashing the window, the power out, one candle, "
      "{DADYOUNG} lying awake beside {YUICHILD} asleep on a futon, his hand resting gently on her chest",
      (N, "When a typhoon knocked out the power, the light couldn't flash.", "hushed"),
      (N, "So he lay awake all night with his hand on my chest. Just to feel me breathing.", "tender")),
    S(f"{PAGE}, a melted candle beside the notebook",
      (NB, "No light tonight. That is alright. My hand works fine.", "calm, gentle")),

    # ---- The hands behind her back ----
    S("{YUICHILD} at an elementary school gate making hand signs to {DADYOUNG}, while other children behind her point "
      "and laugh",
      (N, "Then I started school. And the other kids saw us talking with our hands.", "uneasy")),
    S("a group of elementary school children in a school yard laughing and flapping their hands wildly in mockery",
      L("boy", "Yui's dad talks like a monkey! Ooh ooh! He can't even say his own name!", "mocking, cruel")),
    S("{YUICHILD} standing still in a school yard with her hands hidden behind her back, her face red with shame, "
      "children laughing in the background",
      (N, "That day, I put my hands behind my back. And I stopped signing.", "small, ashamed"),
      (N, "I was seven years old.", "quiet")),
    S("{DADYOUNG} kneeling in front of {YUICHILD} at home making a sign, she turns her face away with her arms crossed, "
      + APT,
      L("dad", "Yui? What did you do at school today?", "gentle, hopeful"),
      (N, "I just shrugged. For weeks.", "flat")),
    S(PAGE,
      (NB, "Yui did not sign today. Or yesterday. Or the day before.", "quiet"),
      (NB, "That is alright. I will learn to read her lips better.", "gentle, determined")),
    S("{DADYOUNG} alone at night sitting close to a small old TV with the sound off, watching the news anchor's lips, a "
      "notebook in his hand, " + APT_NIGHT,
      (N, "Every night, he watched the news with the sound off, reading the anchors' lips...", "soft"),
      (N, "...until he could read mine from across a room.", "soft, aching")),
    S("{DADYOUNG} sitting in an eye doctor's office, an old doctor in a white coat pointing at an eye chart, "
      "{DADYOUNG} holding a paper, stunned",
      (N, "That same year, he went to an eye doctor. He kept walking into things at night.", "uneasy")),
    S(PAGE,
      (NB, "The doctor says my eyes will slowly go dark. Not this year. Not for many years. But they will.", "calm, heavy")),
    S("{DADYOUNG} sitting alone on a park bench at dusk watching {YUICHILD} play on a slide, his eyes full of love and "
      "quiet sadness",
      (NB, "I cannot hear her. One day I will not see her.", "quiet"),
      (NB, "So I will spend my eyes on her. Every day that I still can.", "tender, resolute")),
    S("{YUI} on the floor of a dim apartment at night surrounded by notebooks, sobbing, one hand over her mouth",
      (N, "He knew. He'd known for twenty years.", "breaking")),

    # ---- High school ----
    S("the gate of a Japanese high school in spring with cherry blossoms, students in navy blazers walking in",
      (N, "When I got into the best high school in our city, I thought my life was finally starting.", "bright, then wry")),
    S("{YUITEEN} frozen in horror in a school hallway, staring at {DAD} in a gray custodian coverall holding a bucket and "
      "a mop, smiling and starting to raise his hand to wave",
      (N, "On my first day, I turned a corner... and there he was.", "dread"),
      (N, "My father had taken a job as the school's custodian.", "flat, mortified")),
    S("{YUITEEN} shouting angrily at {DAD} in a small apartment, her school bag thrown on the tatami floor",
      L("yuiteen", "Why HERE? Of all the jobs in this city, why my school?!", "furious, humiliated")),
    S("{DAD} making signs calmly at a low wooden table, a gentle smile, " + APT,
      L("dad", "The pay is better. And there's health insurance.", "calm, gentle"),
      (N, "That's what he told me. It wasn't the real reason.", "quiet")),
    S(PAGE,
      (NB, "I took the job at Yui's school. Now I can see her every single day. In the hallway. At lunch. At the gate.", "warm"),
      (NB, "While I still can.", "soft")),
    S("{KANA} and two other schoolgirls in a school hallway laughing and flapping their hands in mockery, {DAD} mopping "
      "nearby with his back to them, unaware",
      L("kana", "Did you hear the janitor sneeze? It sounded like a goat!", "mocking"),
      L("kana", "Hello? Mister Goat? Oh wait, he can't hear us!", "cruel, laughing")),
    S("{YUITEEN} standing with {KANA} and the other schoolgirls in a hallway, forcing a laugh, looking guilty",
      (N, "Nobody at school knew he was my father. And I laughed with them.", "ashamed"),
      (N, "So nobody would ever find out.", "small")),
    S(PAGE,
      (NB, "Yui laughed with the girls today. Then she looked at me.", "quiet"),
      (NB, "I smiled, so she would know I was not hurt. I was only a little hurt.", "gentle, a little sad")),
    S("{KANA} pouring a carton of juice onto a school hallway floor right in front of {DAD}, smirking",
      L("kana", "Oops. Clean it up, Mister Goat.", "smirking")),
    S("{DAD} kneeling and wiping juice off a school hallway floor with a cloth, calm and dignified, {YUITEEN} watching "
      "from far down the hallway, fists clenched",
      (N, "He wiped it up. He didn't even look angry.", "quiet"),
      (N, "And I said nothing. That was the week I told him to pretend he didn't know me.", "ashamed")),
    S("{DAD} standing at a school gate in the evening holding his hand low against his chest in a small hidden wave, "
      "smiling, students walking past him",
      (N, "After that, he never waved at me again. Not once.", "quiet"),
      (N, "At least... that's what I thought.", "soft")),
    S(f"{PAGE}, a tiny pencil drawing of a hand over a heart in the corner of the page",
      (NB, "Waved at Yui at the gate today. With my heart. She didn't see. She looked happy with her friends. Good.", "gentle"),
      (N, "Three years. Every school day. He wrote 'waved with my heart' over five hundred times.", "breaking")),
    S("{YUITEEN} running into a small apartment in the evening holding an acceptance letter, out of breath",
      (N, "When I got into a university in Tokyo, I ran all the way home.", "breathless, bright")),
    S("{YUITEEN} holding up a sheet of paper with writing on it to {DAD}, who reads it and bursts into tears, covering "
      "his face, " + APT,
      (N, "I didn't sign it. I wrote it on a piece of paper. 'I got in.'", "quiet"),
      (N, "He cried so hard he had to sit down.", "soft")),
    S(PAGE,
      (NB, "Yui got into a university in Tokyo. She told me with a pen, not with her hands.", "proud, gentle"),
      (NB, "But she told me first. Before anyone else. That is enough. That is more than enough.", "moved")),
    S("a train platform in the morning, {YUITEEN} stepping onto a train with a suitcase without looking back, {DAD} on "
      "the platform behind her with his hand half raised",
      (N, "When I left for Tokyo, I didn't look back from the train window.", "flat"),
      (N, "If I had, I would have seen him waving. Finally. With his whole arm.", "aching")),
    S("close-up of a smartphone screen showing a chat with very short messages, in a small dim apartment",
      (N, "In Tokyo, I texted him once a week. Then once a month.", "quiet"),
      (N, "'OK.' 'Busy.' 'Talk later.'", "flat")),
    S(f"{PAGE}, an old smartphone lying beside the notebook",
      (NB, "Yui wrote 'OK' today.", "soft"),
      (NB, "I wrote it down.", "softer")),
    S("{YUI} on the floor of a dim apartment at night holding a thin notebook, crying with her forehead on her knees",
      (N, "Whole notebooks. Full of my one-word texts. He'd copied down every single one.", "sobbing")),

    # ---- Shun, and Reiko ----
    S("{YUI} and {SHUN} laughing together at a small table in a cozy Tokyo cafe, warm light",
      (N, "At twenty-four, I met Shun. Kind. Patient. Funny. The first person I ever told about my father.", "warming")),
    S("{SHUN} smiling and fumbling with his hands, trying to make a sign, {YUI} laughing at him fondly, a cozy cafe",
      L("shun", "So 'nice to meet you' is... like this? Or did I just say 'I'm a potato'?", "playful"),
      L("yui", "You said potato.", "laughing"), pos="shun:l,yui:r"),
    S("{REIKO} sitting very straight on a sofa in the elegant living room of a luxurious house, looking at {YUI} with a "
      "cold polite smile, a cup of tea in her hand",
      (N, "His mother was another story.", "dry"),
      L("reiko", "The Takamiyas are an old family, Yui. Appearances matter. I'm sure you understand.", "cool, polite")),
    S("{REIKO} holding a small photograph and freezing, her eyes widening slightly, in an elegant living room",
      (N, "The first time she saw a photo of my father and me, she went very quiet.", "puzzled"),
      (N, "I thought she was disgusted. I didn't know what she was really thinking.", "quiet, ominous")),
    S("{DAD_OLD} sitting at a low table in a small apartment making excited hand signs to a tablet propped up for a "
      "video call",
      (N, "When I told Dad I was getting married, he signed so fast I could barely follow.", "fond"),
      L("dad", "Is he kind? Does he make you laugh? Does he look at you like you're the sun?", "excited, tender")),
    S("{YUI} on a video call on her laptop, smiling and nodding, in a small Tokyo apartment",
      L("yui", "Yes, Dad. All three.", "warm"),
      (N, "I said it out loud. He read my lips.", "soft, guilty")),
    S(PAGE,
      (NB, "Yui is getting married. She said 'yes' three times. I counted.", "joyful"),
      (NB, "I will give a speech. A father's speech. With my own voice.", "determined")),
    S("{DAD_OLD} standing nervously at the door of an old apartment at night, holding a sheet of paper, about to knock",
      (N, "That night, my father climbed the stairs to Chiyo-san's apartment.", "soft")),

    # ---- 2 a.m. ----
    S("{YUI} on a tatami floor at night making a phone call, open notebooks scattered everywhere around her",
      (N, "It was two in the morning. I called her anyway.", "urgent")),
    S("{CHIYO} sitting up in bed at night holding an old phone to her ear, a knowing sad smile, " + CHIYO_ROOM,
      L("chiyo", "...So. You found the notebooks.", "tired, knowing"),
      L("chiyo", "He made me promise not to tell you until after the wedding.", "gentle")),
    S("{CHIYO} guiding {DAD_OLD}'s hand to her own throat while he holds his other hand on his own throat, practicing a "
      "word, both concentrating, " + CHIYO_ROOM,
      L("chiyo", "Every night for five months, he came upstairs. I put his hand on my throat so he could feel the sounds.", "warm"),
      L("chiyo", "Yu... i. Your name alone took him three weeks.", "fond")),
    S("{DAD_OLD} with tears in his eyes and his hand on his throat, mouth open mid-word, {CHIYO} clapping beside him, "
      + CHIYO_ROOM,
      L("chiyo", "The first time he said it right, he cried like a baby. Then he said it a thousand more times.", "laughing, teary")),
    S("close-up of {YUI} crying on the phone at night in a dim apartment",
      L("yui", "Grandma Chiyo... his eyes. Did you know?", "broken")),
    S("close-up of {CHIYO} in bed at night with the phone to her ear, eyes closed, sad",
      L("chiyo", "He only sees shapes now. Light. Faces, if they're close. He memorized every road he walks.", "heavy"),
      L("chiyo", "He said... 'I want her to look at me with happy eyes on her wedding day. Not sad ones.'", "gentle, breaking")),
    S("{YUI} sitting frozen on the floor at night, a phone in her lap, staring down at her own open hands",
      (N, "Then I looked at my own hands.", "quiet"),
      (N, "The hands I'd hidden behind my back when I was seven.", "aching")),
    S("{YUI} in a dark apartment slowly raising her hands into a sign, tears falling, lamp light glowing",
      (N, "I hadn't signed in nineteen years. I thought I'd forgotten everything.", "trembling"),
      (N, "My hands hadn't.", "soft, amazed")),
    S("{YUI} sitting in front of a tablet on a video call with {CHIYO}, both making hand signs, the sky through the "
      "window turning pale blue at dawn",
      (N, "Chiyo-san stayed up with me until the sun came up. Every sign I'd lost, my hands found again.", "warm, tired")),
    S("piles of blue notebooks on a tatami floor at dawn, one open notebook with a pencil resting on it, soft sunlight "
      "through the window",
      (N, "At six in the morning, I closed the last notebook. Day nine thousand, five hundred and twelve.", "quiet, resolved"),
      (N, "And I went to get married.", "steady")),

    # ---- The wedding ----
    S(f"wide shot {WEDDING}, guests in black formal clothes taking their seats",
      (N, "Two hundred guests. Almost all of them from Shun's side.", "neutral")),
    S("{DAD_SUIT} sitting alone at a small table in the far back corner of a wedding banquet hall beside the kitchen "
      "doors, smiling, squinting toward the front",
      (N, "Shun's mother had seated my father at the very back. Next to the kitchen doors.", "cold"),
      (N, "Where he couldn't see a thing.", "cold, angry")),
    S("{YUI_DRESS} walking straight down the middle of a wedding banquet hall between the tables carrying a chair, "
      "guests staring at her in shock",
      (N, "Before the ceremony started, I walked to the back of the hall. In my wedding dress.", "determined")),
    S("{YUI_DRESS} setting a chair down right next to the head table, {DAD_SUIT} looking up at her in surprise, "
      + WEDDING,
      L("yui", "Dad. You sit here. Right next to me. Where you can see.", "firm, gentle")),
    S("close-up of {DAD_SUIT} staring at a pair of hands making a sign in front of him, his eyes filling with tears, "
      + WEDDING,
      (N, "And I signed it. For the first time in nineteen years.", "emotional"),
      L("dad", "Yui... your hands...", "stunned, breaking")),
    S("{REIKO_KIMONO} at the head table of a wedding hall frowning with her lips pressed together, watching",
      L("reiko", "Yui, the seating was arranged. People are looking.", "tight, cold"),
      L("yui", "Let them look.", "calm, unshakable"), pos="reiko:l,yui:r"),
    S("{SHUN_TUX} pulling out a chair at the head table for {DAD_SUIT} and bowing deeply to him, " + WEDDING,
      L("shun", "Father. Welcome.", "warm, respectful"),
      (N, "And Shun bowed to him. Deeply. In front of everyone.", "moved")),
    S("{SHUN_TUX} and {YUI_DRESS} standing together at the front of a wedding hall raising champagne glasses, guests "
      "applauding",
      (N, "The ceremony was beautiful. I barely remember it. I kept looking at my father's face.", "soft")),
    S("a wedding MC in a tuxedo standing at a microphone stand beside the stage holding a card, " + WEDDING,
      L("mc", "And now, words from the families. First, the groom's father, Mr. Takamiya.", "formal, smooth")),
    S("an elegant older Japanese man in a black suit giving a polished speech at a microphone, guests clapping politely, "
      + WEDDING,
      (N, "Shun's father spoke for ten minutes about business and family names. Everyone clapped.", "dry")),
    S("a wedding MC at a microphone looking down at his card, a little uncertain, " + WEDDING,
      L("mc", "And the bride's father... ah, I was told there would be no speech, so we'll move on to...", "uncertain")),
    S("close-up of {REIKO_KIMONO} at the head table with a small satisfied smile",
      (N, "Shun's mother smiled.", "cold")),
    S("{DAD_SUIT} slowly standing up from his chair at the head table holding a folded sheet of paper in shaking hands, "
      "the whole wedding hall turning to look at him",
      (N, "And then my father stood up.", "hushed")),
    S("wedding guests at round tables whispering to each other and exchanging looks, some of them smirking, " + WEDDING,
      L("guest", "Is he going to... do the hand thing?", "whispering, snickering")),
    S("{DAD_SUIT} walking slowly toward a microphone at the front of a wedding hall, one hand brushing the edge of each "
      "table to find his way, squinting",
      (N, "He walked to the microphone touching the edge of every table. He'd counted them on his way in.", "tense, soft")),
    S("close-up of {DAD_SUIT} at a microphone holding a sheet of paper up close to his eyes, taking a deep breath, "
      "terrified but determined, bright stage light",
      (N, "He held the paper up close to his eyes. His hands were shaking. Then he opened his mouth.", "breathless")),
    S("a silent wedding banquet hall, every guest frozen and staring toward the stage, " + WEDDING,
      L("dadvoice", "Y... Yui.", "halting, careful, every sound an effort"),
      (N, "Two hundred people went silent.", "hushed")),
    S("close-up of {YUI_DRESS} with both hands over her mouth, tears in her eyes, " + WEDDING,
      (N, "It didn't sound anything like the voice in my head. It was rough, and slow, and uneven...", "overwhelmed"),
      (N, "...and it was the most beautiful sound I have ever heard. The first time in my life I heard my father's voice.", "weeping")),
    S("{DAD_SUIT} at a microphone speaking slowly with great effort, his eyes closed, the paper trembling in his hand",
      L("dadvoice", "I... have never... heard... your voice. Not... one time.", "slow, effortful, gentle"),
      L("dadvoice", "But... I know... every word... you ever said.", "slow, effortful, tender")),
    S("close-up of {DAD_SUIT} at a microphone, a gentle smile through tears",
      L("dadvoice", "Your first word... was... Papa.", "slow, effortful, smiling")),
    S("wedding guests at the tables wiping tears, an old man taking off his glasses, a young woman covering her mouth, "
      + WEDDING,
      (N, "Nobody was laughing anymore.", "quiet")),
    S("{DAD_SUIT} at a microphone looking toward the head table with clouded gentle eyes behind his glasses, trembling",
      L("dadvoice", "Soon... my eyes... will close too.", "slow, effortful, trembling"),
      L("dadvoice", "So today... I am looking... at you... very hard. I will... remember... this face.", "slow, effortful, tender")),
    S("close-up of {DAD_SUIT} with a single tear on his cheek, smiling warmly",
      L("dadvoice", "Thank you... for letting me... be your father.", "slow, effortful, warm"),
      L("dadvoice", "That is... all.", "simple, soft")),
    S("{DAD_SUIT} bowing deeply at a microphone, the whole wedding hall completely silent and still",
      (N, "He bowed. And for a long moment, nobody moved.", "hushed")),
    S("{YUI_DRESS} standing up at the head table, tears streaming down her face, raising her hands, " + WEDDING,
      (N, "I stood up. He couldn't hear me. So I answered him the only way he ever could.", "resolute, crying")),
    S("close-up of a bride's hands making a sign, wedding hall lights glowing softly behind them",
      L("yui", "Dad. I'm sorry I hid my hands. I'm sorry I told you to pretend you didn't know me.", "signing, crying")),
    S("{DAD_SUIT} at a microphone leaning forward, squinting hard toward the head table, his mouth trembling",
      (N, "He couldn't see my hands from there. So I walked to him.", "soft")),
    S("{YUI_DRESS} standing right in front of {DAD_SUIT}, making hand signs close to his face so he can see them, both "
      "crying, " + WEDDING,
      L("yui", "I'm proud you're my father. I always was. I was just a coward.", "crying, signing"),
      L("yui", "So please... wave at me. In front of everyone. For the rest of my life.", "crying, smiling")),
    S("{DAD_SUIT} raising his whole arm high and waving at {YUI_DRESS}, crying and laughing at the same time, " + WEDDING,
      (N, "And my father waved. With his whole arm. In front of two hundred people.", "joyful, weeping")),
    S("the whole wedding hall on its feet applauding, many guests crying, " + WEDDING,
      (N, "Someone started clapping. Then everyone did.", "swelling")),
    S("{SHUN_TUX} beside {YUI_DRESS} making a clumsy hand sign to {DAD_SUIT}, who laughs through his tears, " + WEDDING,
      L("shun", "Father. I'll take care of her. ...Wait. Did I just say potato again?", "nervous, tender"),
      L("dad", "You said 'potato.'", "laughing through tears"), pos="shun:l,dad:r"),
    S("{DAD_SUIT} hugging {SHUN_TUX} tightly, {YUI_DRESS} laughing and crying beside them, " + WEDDING,
      (N, "He did. Dad hugged him anyway.", "laughing, crying")),
    S("{REIKO_KIMONO} at the head table frozen with tears running down her face, staring at {DAD_SUIT}, then rising "
      "abruptly from her seat",
      (N, "And Shun's mother... was crying. Then she got up and walked out of the hall.", "puzzled, quiet")),
    S("{REIKO_KIMONO} alone in a dim hotel corridor leaning against the wall, taking an old faded photograph out of her "
      "handbag",
      (N, "I only found out much later what she did in that corridor.", "ominous")),
    S("close-up of an old faded photograph held in a trembling hand: two young Japanese women smiling side by side in "
      "front of a hospital, one of them holding a newborn baby wrapped in a blanket",
      L("reiko", "Hitomi...", "whisper, shaking"),
      L("reiko", "Your daughter grew up so beautifully. And I said nothing. For twenty-six years.", "whisper, guilty, crying")),
    S("close-up of {REIKO_KIMONO} in a dim hotel corridor crying, clutching an old photograph to her chest, guilt in "
      "her eyes",
      (N, "The young woman in that photo, holding the baby... was my mother.", "slow, heavy"),
      (N, "But that's another story.", "soft, ominous")),

    # ---- Epilogue ----
    S("{DAD_OLD} and {YUI} sitting together on a bench by the sea at sunset, she makes hand signs close to his face, he "
      "watches and smiles",
      (N, "My father's eyes get a little darker every month.", "gentle")),
    S("{YUI} writing in a brand-new blue notebook at a table by a sunny window, a small smile",
      (N, "So now I keep a notebook too.", "warm"),
      L("yui", "Day one. Today, my father waved at me in front of two hundred people.", "soft, smiling")),
    S("close-up of {DAD_OLD}'s hands holding {YUI}'s hands, feeling her fingers form a sign, warm sunset light",
      (N, "When he can't see my hands anymore, I'll sign into his. He'll feel the words.", "tender"),
      (N, "The way he felt my very first cry.", "tender, full")),
    S("an open closet with shelves of old blue notebooks, one new blue notebook placed on top of the pile, warm "
      "morning light",
      (N, "He wrote down every word I ever said. Now I'll write down everything he can't see.", "warm"),
      (N, "That was my father's voice. And now it's mine.", "warm, final")),
    S("{YUI} looking at the viewer with a gentle tearful smile, sunset light behind her",
      (N, "If someone in your family embarrassed you when you were young... did you ever tell them you were sorry?", "intimate, direct"),
      (N, "Tell me in the comments. And then... maybe go tell them.", "warm"), pos="narrator:b"),

    # ---- Host outro ----
    S("close-up of {HOST} sobbing with big tears, clutching a tissue, soft pink sparkly background",
      L("host", "Waaah! I'm not crying, YOU'RE crying! Mr. Takeshi, you deserve the whole world!", "sobbing, sweet")),
    S("{HOST} pointing at the viewer with a determined wink, soft pink sparkly background",
      L("host", "So, did you make it without tears? Comment SURVIVED, or the moment you broke! "
        "And if you want to know who Yui's mother really was, comment KOE for episode two!", "energetic, playful")),
]

spec = {
    "title": "My Father Never Heard My Voice... But He Wrote Down Every Word I Ever Said | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "notebook", "yui", "dad", "dadvoice", "yuichild", "yuiteen", "chiyo", "reiko",
                             "shun", "kana", "hitomi", "mc", "boy", "guest"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator", "notebook"],  # the notebook is read in the narration box, not a bubble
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
