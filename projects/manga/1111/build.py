"""Builds script.json for 11:11, a ~17-minute "manga dub" story video (16:9), episode 1.

Run: python3 projects/manga/1111/build.py
Original story and characters. Every night at 11:11 p.m., Sora calls his late girlfriend Natsu's phone to hear her
voicemail. Natsu died on Tanabata night, a year ago, on her way to meet him, the night he meant to propose. One night,
a girl answers: Hina, a patient in room 302 who has been hearing his messages for a month. They talk every night, then
she vanishes; at the hospital he learns she had a heart transplant on Tanabata night a year ago, in the same hospital
where Natsu, a registered donor, died. Is he falling for Hina, or for the heart inside her? Natsu's mother Mrs. Kanzaki
refuses to meet "the girl who's alive because my daughter isn't", until Hina's body starts rejecting the heart.
Ending: Hina was sent Natsu's lost phone in an unmarked package, with a voice memo Natsu once recorded for whoever got
her heart: "Please take care of the boy who keeps calling my phone." Who sent it is the door to episode 2.
Same format as KOE: one illustrated panel per beat, grown-up Sora narrating in a white box at the top, the other
characters (and voices on the phone) in oval speech bubbles (blue for male speakers, pink for female ones), every line
acted with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

HINA_FACE = ("a 23-year-old Japanese woman with long straight black hair, pale skin, gentle dark eyes, a soft shy smile "
             "and a slender build")
# Fixed character descriptions, repeated in every prompt; the key before "_" names the reference portrait used.
C = {
    "SORA": ("Sora (a 26-year-old Japanese man with messy black hair, tired dark eyes and light stubble, wearing a gray "
             "hoodie)"),
    "SORA_PAST": ("Sora (24 years old, a Japanese man with neat short black hair, dark eyes and a shy smile, clean-shaven, "
                  "wearing a white shirt under a navy jacket)"),
    "SORA_PAST_PANIC": ("Sora (24 years old, a Japanese man with neat short black hair, dark eyes, clean-shaven, "
                        "wearing a white shirt under a navy jacket)"),  # no smile: the night Natsu died
    "NATSU": ("Natsu (a cheerful 23-year-old Japanese woman with shoulder-length light brown hair, a small orange flower "
              "hair clip, big bright brown eyes and a wide smile, wearing a yellow cardigan over a white T-shirt)"),
    "HINATA": f"Hina ({HINA_FACE}, wearing a pale green cardigan over a white dress)",
    "HINATA_HOSP": f"Hina ({HINA_FACE}, wearing a light blue hospital gown)",
    "MOM": ("Mrs. Kanzaki (a 52-year-old Japanese woman with short brown hair, a tired stern face, wearing a green flower "
            "shop apron over a beige sweater)"),
    "DAIKI": ("Daiki (a 26-year-old stocky Japanese man with a buzz cut and a big friendly grin, wearing an orange bomber "
              "jacket)"),
    "NURSE": ("Nurse Maeda (a 40-year-old Japanese nurse with short black hair and a friendly round face, wearing a "
              "white nurse uniform)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {ROOM} etc. in the prompts
P = {
    "ROOM": "inside a small dark Tokyo studio apartment at night, a bed by the window, city lights outside",
    "WARD": ("inside a quiet hospital room at night, a single bed by a window, moonlight, a train bridge far away "
             "outside the window"),
    "CORRIDOR": "in a bright quiet hospital corridor",
    "TRAIN": "inside a nearly empty late-night Tokyo train carriage, city lights streaking past the windows",
    "SHOP": ("inside a tiny flower shop on a Tokyo side street, buckets of colorful flowers and sunflowers everywhere, "
             "warm light"),
    "PARK": "in a riverside park in Tokyo, a wooden bench under a big cherry tree full of green summer leaves, afternoon",
    "FESTIVAL": "at a Japanese summer night festival, food stalls and glowing paper lanterns",
    "BAR": "inside a small cozy izakaya at night, a wooden counter, paper lanterns",
    "ROOF": "on the rooftop of a hospital at night, city lights below, a starry sky",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

CAST = {
    "narrator": "cjVigY5qzO86Huf0OWal",   # Eric: Sora telling the story
    "sora": "cjVigY5qzO86Huf0OWal",       # Eric
    "natsu": "cgSgspJ2msm6clMCkdW9",      # Jessica: bright, bubbly (her voicemail and her voice memo)
    "hinata": "XrExE9yKIg1WjnnlVkGX",     # Matilda: soft and warm
    "mom": "Xb7hH8MSUJpSbSDYk0k2",        # Alice: Mrs. Kanzaki
    "daiki": "IKne3meq5aSn9XLyUdCD",      # Charlie: Sora's loud best friend
    "nurse": "FGY2WhTYpPnrIDTdsKH5",      # Laura: Nurse Maeda
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["sora", "daiki"]
FEMALE = ["natsu", "hinata", "mom", "nurse", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_eric", "sora": "am_eric", "natsu": "af_bella", "hinata": "af_nicole", "mom": "bf_isabella",
          "daiki": "am_puck", "nurse": "af_sarah", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="sora:l,hinata:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE, "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: 11:11 ----
    S("close-up of a smartphone glowing in the dark on a rumpled bed, a call screen lit up, a dark room at night",
      (N, "Every night at eleven-eleven, I call a dead girl's phone.", "quiet, intimate")),
    S("{SORA} lying on his bed in the dark holding a phone to his ear, eyes red and tired, {ROOM}",
      L("natsu", "Hi, it's Natsu! I can't pick up right now... so say something nice~!", "bright, bubbly, voicemail greeting")),
    S("close-up of {SORA} with a phone at his ear, smiling sadly with tears on his cheeks, {ROOM}",
      L("sora", "Day three hundred and forty-one. Hey, Natsu. I tried to make your curry today. It was terrible.", "soft, trying to smile"),
      L("sora", "...I still can't sleep.", "broken whisper")),
    S("a framed photo of {NATSU} laughing on a bedside table next to a small closed ring box, a dark room lit only by a "
      "phone's glow",
      (N, "Natsu died last summer. On Tanabata night... the night of wishes.", "low"),
      (N, "I never deleted her number. I paid her phone bill every month, just so I could keep hearing her voice.", "quiet")),
    S("{SORA} sitting on the edge of his bed in the dark staring at the phone in his hand, {ROOM}",
      (N, "Then, on day three hundred and forty-two, I called at eleven-eleven like always...", "slow, tense"),
      (N, "...and it didn't go to voicemail.", "tense whisper")),
    S("close-up of {SORA} frozen in shock with a phone at his ear, eyes wide, {ROOM}",
      L("hinata", "...Please stop crying.", "soft, nervous"),
      L("hinata", "I'll answer. Okay? From now on... I'll answer.", "gentle")),
    S("{SORA} jumping up from his bed in the dark, gripping his phone, shocked and angry, {ROOM}",
      L("sora", "Who is this?! This is Natsu's phone! Why do you have her phone?!", "shocked, angry")),
    S("{HINATA_HOSP} sitting up in a hospital bed at night holding a phone to her ear with both hands, guilty and gentle, "
      "{WARD}",
      L("hinata", "I'm sorry. This phone came to me a month ago. And every night at eleven-eleven... your messages came.", "apologetic"),
      L("hinata", "I listened to all of them. I'm so sorry. I couldn't stop.", "ashamed, soft")),
    S("{SORA} sitting on the floor of his dark apartment with his back against the bed, phone at his ear, covering his "
      "eyes with one hand",
      (N, "A stranger had heard every word. Every night I'd cried. Every terrible curry.", "raw, embarrassed"),
      (N, "I should have hung up. But then she said...", "soft")),
    S("close-up of {HINATA_HOSP} in a dim hospital bed with a phone at her ear, a small warm smile, {WARD}",
      L("hinata", "Tell me about her. Tell me about Natsu. ...Please?", "warm, careful")),
    S("{SORA} lying on his bed at night talking on the phone and smiling at the ceiling, {ROOM}",
      (N, "So I did. Every night at eleven-eleven, I called. And she answered.", "warm"),
      (N, "I told her about Natsu. She told me about her ceiling.", "amused")),
    S("a white hospital ceiling seen from a bed at night, a faint brown water stain on it shaped like a whale, moonlight",
      L("hinata", "There's a stain up there that looks like a whale. I named him Kujira-san. He's my only friend in here.", "playful"),
      L("sora", "That's the saddest thing I've ever heard.", "laughing despite himself")),
    S("close-up of {SORA} laughing out loud on the phone in his dark room, surprised at himself, {ROOM}",
      (N, "I laughed. For the first time in a year, I laughed out loud.", "wondering")),
    S("{HINATA_HOSP} hugging her knees in a hospital bed at night with a phone at her ear, smiling, {WARD}",
      (N, "She only told me her first name. Hina. Never where she was, or why.", "curious"),
      L("hinata", "Some things are better over the phone, Sora. Faces make everything complicated.", "wistful")),
    S("close-up of {SORA} with a phone at his ear, worried, the room dark, {ROOM}",
      (N, "Two weeks later, at eleven-eleven, she didn't answer.", "dread"),
      (N, "The next night, a recording: 'This number is not in service.'", "hollow")),
    S("{SORA} sitting up in bed in the dark, eyes wide, remembering something, {ROOM}",
      (N, "I'd already lost one voice without warning. I wasn't going to lose a second one.", "determined"),
      (N, "Then I remembered. Every night, behind her voice, a soft chime... 'Minami General Hospital. Lights out, please.'", "realizing")),
    S("{SORA} running up the front steps of a big modern hospital in the morning, out of breath",
      (N, "Minami General Hospital. She'd once said she could see the train bridge from her window.", "urgent")),
    S("{SORA} leaning over a hospital nurses' station, breathless, talking to {NURSE}, morning",
      L("sora", "A patient called Hina. Long black hair. Her window faces the train bridge...", "breathless"),
      L("nurse", "Room three-oh-two? Mizuno-san? Oh, she went home this morning. Our miracle girl!", "cheerful")),
    S("{SORA} standing in the doorway of an empty hospital room with a freshly made bed by the window, a train bridge far "
      "outside, morning light",
      (N, "Room three-oh-two was empty. The sheets were already changed.", "deflated")),
    S("close-up of {NURSE} smiling fondly, {CORRIDOR}",
      L("nurse", "She came back for her one-year checkup. A whole year since her transplant! A new heart, on Tanabata night...", "fond, chatty"),
      L("nurse", "...Wait. Who did you say you were?", "suddenly suspicious")),
    S("close-up of {SORA} frozen in a hospital corridor, eyes wide with shock, {CORRIDOR}",
      (N, "Tanabata night. One year ago.", "stunned"),
      (N, "The night Natsu died. In this same hospital. Natsu... who always carried a donor card in her wallet.", "breaking")),
    S("close-up of a worn organ donor card in an open wallet, a small heart drawn on it in pen",
      (N, "Natsu's heart was beating inside the girl I'd been talking to every night.", "whisper"),
      (N, "And Hina had known. From the very first call.", "low")),
    S("{SORA} standing alone outside a big hospital at dusk, looking up at its windows, wind in his hair",
      (N, "My name is Sora Aoki. And this is the story of the girl who answered a dead girl's phone.", "resolute"),
      (N, "But first... I have to tell you about Natsu.", "softening")),

    # ---- Natsu ----
    S("{SORA_PAST} sitting tired in a late-night train with his bag on his lap, {NATSU} sitting down next to him hugging "
      "a bucket of sunflowers, {TRAIN}",
      (N, "Three years ago, I was a tired office worker on the last train home. And a girl with a bucket of sunflowers sat down next to me.", "warm, nostalgic")),
    S("close-up of {NATSU} holding up her phone excitedly and grinning, {TRAIN}",
      L("natsu", "Look! It's eleven-eleven! Quick, make a wish! You have to, it's the rule!", "excited"),
      L("sora", "...Whose rule?", "confused"),
      L("natsu", "Mine!", "proud, giggling")),
    S("{SORA_PAST} with his eyes closed making a wish, {NATSU} watching him with a big grin, {TRAIN}",
      (N, "I wished I'd see her again. I didn't tell her that.", "fond"),
      L("natsu", "What did you wish for?", "curious"),
      L("sora", "It's a secret.", "shy"),
      L("natsu", "Boo. Fine. Then I'll make it come true anyway.", "teasing")),
    S("{NATSU} behind the counter of a flower shop laughing, {SORA_PAST} standing in front of her holding one sunflower, "
      "embarrassed, {SHOP}",
      (N, "She worked at her mother's flower shop. I walked past it for two weeks before I dared to go in.", "amused"),
      L("natsu", "Train boy! You came! ...One sunflower? Who's it for?", "delighted"),
      L("sora", "...For you.", "shy")),
    S("{MOM} behind a flower shop counter with her arms crossed, eyeing someone suspiciously, {SHOP}",
      (N, "Her mother, Mrs. Kanzaki, watched me from behind the counter like a hawk.", "wry"),
      L("mom", "If you ever make her cry, I'll bury you under the hydrangeas.", "dry, deadpan")),
    S("{NATSU} standing up in a dark movie theater holding up her glowing phone and grinning, annoyed people turning "
      "around, {SORA_PAST} hiding his face in his hands next to her",
      (N, "We were together for three years. She made me wish at every eleven-eleven. At the station. At the convenience store. Once, in the middle of a movie.", "laughing"),
      L("natsu", "Eleven-eleven! Everybody wish!", "whisper-shouting, giddy")),
    S("{NATSU} filling in a small card with a pen at a kitchen table at night, {SORA_PAST} watching her, surprised, warm "
      "lamp light",
      (N, "One night she filled out an organ donor card at my kitchen table, like it was a grocery list.", "fond"),
      L("natsu", "If anything ever happens to me, give it all away. My eyes, my kidneys, my heart. Someone should use them!", "cheerful, matter-of-fact"),
      L("sora", "Don't say things like that.", "uneasy"),
      L("natsu", "Except you. You're mine. Nobody else gets you.", "playful, tender")),
    S("close-up of {NATSU} sitting on a bed holding her phone close to her mouth, recording, giggling, warm lamp light",
      (N, "She recorded her voicemail greeting fourteen times, until it was 'cute enough'.", "fond"),
      L("natsu", "Hi, it's Natsu! I can't pick up right now... so say something nice~!", "bright, bubbly")),
    S("close-up of a small open ring box with a simple silver ring inside, held in a man's hand, warm light",
      (N, "Last summer, I bought a ring. I was going to propose on Tanabata. At eleven-eleven. Of course.", "warm, then fragile")),
    S("{SORA_PAST} waiting on a bridge over a river at night under colorful Tanabata paper streamers, hiding a ring box "
      "behind his back, checking his phone",
      (N, "I waited for her on the bridge by the river, under the Tanabata streamers.", "quiet"),
      (N, "Her last message said: 'Running late! Don't you dare make the wish without me!'", "smiling, then aching")),
    S("a dark rainy city crossroads at night, an empty overturned bicycle and scattered sunflowers on the wet road, red "
      "ambulance lights reflected in the puddles, nobody in sight",
      (N, "At eleven-oh-four, a truck ran a red light at the corner of her street.", "hollow"),
      (N, "She was carrying sunflowers. For me.", "breaking")),
    S("{SORA_PAST_PANIC} running desperately through the glass doors of a hospital emergency entrance at night, rain-soaked, "
      "his face twisted in panic and despair, eyes wide with terror, mouth open gasping, tears mixing with rain, no smile",
      (N, "By the time I reached Minami General, it was eleven-eleven.", "numb"),
      (N, "I didn't make a wish. I didn't get to say goodbye.", "broken")),
    S("{MOM} sitting in a dim hospital family room signing a paper with a shaking hand, tears on her face, "
      "alone at a small table with a pen and a stack of forms, nobody else in the room",
      (N, "That night, her mother signed the papers. It was what Natsu had asked for. Everything, given away.", "heavy"),
      L("mom", "She'd want this. She'd... she'd scold me if I didn't.", "broken, trembling")),
    S("{MOM} turning away from {SORA_PAST} in a dim hospital corridor at night, both crying",
      L("mom", "She was running to you. If she hadn't been running to you...", "shattered, bitter"),
      (N, "She didn't finish. She didn't have to.", "quiet")),

    # ---- The year after ----
    S("{SORA} lying on the floor of his messy dark apartment staring at the ceiling, empty takeout boxes around him, "
      "{ROOM}",
      (N, "For a year, I went to work, came home, and stared at the ceiling. That was my whole life.", "flat")),
    S("{DAIKI} standing at an apartment door at night holding convenience store bags, grinning, knocking",
      L("daiki", "Oi, Sora! I brought beer, onigiri, and my world-famous terrible jokes! Open up or I'm singing!", "loud, cheerful"),
      (N, "My best friend Daiki came every Friday. Whether I opened the door or not.", "fond")),
    S("{DAIKI} and {SORA} sitting on the floor of a dark apartment with cans of beer, Daiki looking serious, {ROOM}",
      L("daiki", "You still call her number, don't you? Every night?", "gentle"),
      L("sora", "...It's the only place her voice still exists.", "quiet")),
    S("close-up of a phone on a table at night, a red warning notification glowing on its screen",
      (N, "Every month, I paid her bill. Until the month my card expired... and I didn't notice.", "regretful"),
      (N, "Somewhere in that month, someone took her number back... and gave it to a girl in room three-oh-two.", "soft")),

    # ---- Finding Hina ----
    S("{SORA} walking away from a big hospital at dusk with his head down, alone",
      (N, "Back at the hospital, they wouldn't tell me anything else. Patient privacy.", "deflated"),
      (N, "I'd found her and lost her in the same morning.", "quiet")),
    S("{DAIKI} with his mouth hanging open next to {SORA} at a wooden counter, {BAR}",
      L("daiki", "Wait, wait, wait. Natsu's heart? In the phone girl? Sora, that's either a miracle or a horror movie.", "stunned"),
      L("sora", "She knew, Daiki. From the very first call. And she never said a word.", "hurt")),
    S("{DAIKI} resting a hand on {SORA}'s shoulder at a wooden counter, thoughtful, {BAR}",
      L("daiki", "...Or she said everything. She answered, didn't she? Every single night.", "thoughtful")),
    S("{SORA} lying on his bed at night holding his glowing phone above his face, {ROOM}",
      (N, "That night, at eleven-eleven, I didn't know who to call anymore.", "lost"),
      (N, "Then my phone buzzed. A message from a number I didn't know.", "alert")),
    S("close-up of a man's hand holding a glowing phone in the dark, a short message on the screen",
      (N, "'Riverside Park. The bench under the big cherry tree. Tomorrow at four. I'm sorry I ran away. Hina.'", "reading, breathless")),
    S("{HINATA} sitting nervously on a park bench holding a paper fan, {PARK}",
      (N, "She was already there. Long black hair. A cardigan, in the middle of summer.", "soft"),
      (N, "And when she saw me, she put a hand over her chest. Like she was holding something in.", "tender")),
    S("close-up of {HINATA} with a nervous shy smile, {PARK}",
      L("hinata", "Hi, Sora. ...You're taller than your voice.", "nervous, shy"),
      L("sora", "You're... real.", "stunned")),
    S("{SORA} and {HINATA} sitting at opposite ends of a park bench, an awkward gap between them, {PARK}",
      L("sora", "You knew. When you answered, you knew whose heart you had.", "hurt, quiet"),
      L("hinata", "I'm not supposed to know who my donor was. Nobody is. That's the rule.", "careful"),
      L("hinata", "...But yes. I knew.", "honest")),
    S("close-up of {HINATA} looking down at her hands, {PARK}",
      L("sora", "How?", "pressing"),
      L("hinata", "I'll tell you. Just... not today. Today I only wanted to see your face. Is that okay?", "pleading softly")),
    S("close-up of {SORA} looking at her, his face softening, {PARK}",
      (N, "I should have demanded an answer. Instead, I said...", "wry"),
      L("sora", "...Okay.", "gentle")),
    S("{HINATA} holding out a folded handwritten list to {SORA} on a park bench, {PARK}",
      L("hinata", "Also, I have a list. I've been sick my whole life. I've never ridden a bike. Never had shaved ice at a festival. Never seen fireworks up close.", "shy, hopeful"),
      L("hinata", "My doctor says I can do things now. But I'm scared to do them alone.", "small voice")),
    S("close-up of {SORA} with a small real smile, {PARK}",
      (N, "Natsu would have dragged her by the hand to every single one.", "fond"),
      L("sora", "Then let's start with the bike.", "warm")),

    # ---- Summer with Hina ----
    S("{HINATA} wobbling on a bicycle on a park path, screaming and laughing, {SORA} running behind her holding the back "
      "of the seat, summer afternoon",
      L("hinata", "Don't let go! Don't let go! ...Did you let go?!", "screaming, laughing"),
      L("sora", "Thirty seconds ago!", "laughing")),
    S("{HINATA} holding a cup of shaved ice and wincing with brain freeze, {SORA} laughing next to her, {FESTIVAL}",
      L("hinata", "Ow, ow, ow! Why does it hurt?! Nobody told me it hurts!", "pained, laughing")),
    S("{HINATA} laughing under glowing paper lanterns, {SORA} watching her with a warm but troubled look, {FESTIVAL}",
      (N, "She laughed at everything like it was the first time. Because it was.", "warm"),
      (N, "And sometimes, just for a second... she laughed exactly like Natsu.", "unsettled")),
    S("{HINATA} excitedly holding up her glowing phone to {SORA}, {FESTIVAL}",
      L("hinata", "Sora! Look! It's eleven-eleven! Make a wish!", "excited")),
    S("close-up of {SORA} frozen, eyes wide, festival lights blurred behind him",
      (N, "'Eleven-eleven. Make a wish.' Natsu's words. In Natsu's... no. In Hina's voice.", "shaken"),
      L("sora", "Where did you hear that?", "sharp"),
      L("hinata", "Hear what? ...I just like that time.", "confused, hurt")),
    S("{SORA} and {HINATA} walking home in silence along a dark street, a gap between them, lanterns behind them",
      (N, "I didn't make a wish. I just walked her home in silence.", "regretful")),
    S("{SORA} slumped over a wooden counter next to {DAIKI}, {BAR}",
      L("daiki", "So. You like her.", "knowing"),
      L("sora", "I don't know who I like. When she laughs, I hear Natsu. When she says 'make a wish,' I see Natsu.", "tormented")),
    S("{DAIKI} looking at {SORA} seriously at a wooden counter, {BAR}",
      L("daiki", "Then figure it out fast. Before you hurt her. Or yourself.", "serious, kind")),
    S("{SORA} and {HINATA} sitting on the grass of a riverbank at sunset, Hina looking at him gently",
      L("hinata", "Sora. Do you want to hear it?", "soft"),
      (N, "I knew what she meant. I'd wanted to ask since the day I found out.", "quiet")),
    S("close-up of a man's hand resting gently over a young woman's heart, her hand laid over his, a green cardigan, "
      "sunset light",
      (N, "Thump. Thump. Strong and steady.", "hushed"),
      (N, "The heart I used to fall asleep listening to.", "breaking")),
    S("close-up of {SORA} crying with his eyes closed, sunset light",
      L("sora", "Natsu...", "tearful whisper")),
    S("{HINATA} pulling back from {SORA} on a riverbank at sunset, hurt but gentle",
      L("hinata", "...Is that who you're listening to? When you talk to me... who are you talking to, Sora?", "hurt, quiet"),
      (N, "I didn't have an answer. And she saw that I didn't.", "ashamed")),
    S("{HINATA} walking away along a riverbank at dusk, {SORA} sitting alone on the grass behind her",
      L("hinata", "I'm not her. I'm grateful to her every single day. But I'm not her.", "tearful, firm")),

    # ---- The mother ----
    S("{SORA} standing hesitantly outside a tiny flower shop on a Tokyo side street in the morning, buckets of sunflowers "
      "by the door",
      (N, "There was one person I'd avoided for a whole year.", "heavy")),
    S("{MOM} looking up coldly from arranging flowers at her counter, {SHOP}",
      L("mom", "...Sora. You've got some nerve, coming here.", "cold, tired")),
    S("{SORA} bowing deeply in front of {MOM} in a flower shop, {SHOP}",
      L("sora", "Mrs. Kanzaki. I found the person who has Natsu's heart.", "steady")),
    S("close-up of {MOM} in shock, a pair of flower scissors falling from her hand, {SHOP}",
      (N, "The scissors fell out of her hand.", "quiet"),
      L("mom", "...That's not allowed. They're not supposed to tell anyone.", "shaken")),
    S("{MOM} turned away toward the shop window, {SORA} standing behind her, {SHOP}",
      L("sora", "Her name is Hina. She wants to thank you. She's wanted to for a year.", "gentle"),
      L("mom", "No.", "flat, firm")),
    S("close-up of {MOM} with tears in her eyes, jaw clenched, {SHOP}",
      L("mom", "I don't want to meet the girl who's alive because my daughter isn't. I'm sorry. I can't.", "bitter, cracking"),
      L("mom", "And I can barely look at you either, Sora. You know why.", "quiet, cold")),
    S("{SORA} looking down at the floor in a flower shop, {SHOP}",
      L("sora", "Because she was running to me.", "quiet"),
      L("mom", "...Because she was running to you.", "barely audible")),
    S("{MOM} alone at her counter holding a single sunflower and staring at it, the shop door closed, {SHOP}",
      (N, "I left. I didn't see what she did after the door closed.", "soft"),
      (N, "She took one sunflower out of the bucket, and held it for a very long time.", "tender")),

    # ---- Rejection ----
    S("{SORA} sitting on his bed in the dark staring at his phone, hesitating, {ROOM}",
      (N, "A week passed. Hina didn't message me. Every night at eleven-eleven, I stared at her number.", "lonely")),
    S("close-up of {SORA} answering a ringing phone in alarm, {ROOM}",
      (N, "Then it rang. Not her. The hospital.", "dread"),
      L("nurse", "Aoki-san? This is Minami General. Mizuno-san has you as her emergency contact. She collapsed this evening.", "urgent")),
    S("{SORA} running full speed through empty city streets at night under streetlights",
      (N, "Her emergency contact. Me. She'd written my name.", "breathless")),
    S("{HINATA_HOSP} lying unconscious in an intensive care bed with an oxygen mask and monitors, pale, {SORA} watching "
      "through a glass window, {NURSE} beside him",
      L("nurse", "Her body is fighting the new heart. Rejection. The doctors are doing everything they can. The next two days matter.", "grave")),
    S("{SORA} sitting at an intensive care bedside at night holding {HINATA_HOSP}'s hand with both of his, crying",
      (N, "I held her hand all night. And for the first time, I wasn't thinking about whose heart it was.", "quiet"),
      L("sora", "Hina. You still haven't seen fireworks. It's on the list. You can't skip the list.", "crying, pleading")),
    S("{SORA} in a dim hospital corridor at night with a phone at his ear, desperate, {CORRIDOR}",
      (N, "Then I did the only other thing I could think of.", "low"),
      L("sora", "Mrs. Kanzaki. It's Sora. Natsu's heart is in trouble. ...Please. Please come.", "desperate")),
    S("{MOM} standing frozen in her dark closed flower shop at night, a phone in her hand",
      (N, "She hung up without a word.", "flat")),
    S("{SORA} sitting on the floor of a hospital corridor with his head on his knees, early dawn light, {CORRIDOR}",
      (N, "I waited all night.", "exhausted")),
    S("{MOM} running down a hospital corridor at dawn, still wearing her flower shop apron, clutching a bunch of "
      "sunflowers, {CORRIDOR}",
      (N, "At six in the morning, I heard running footsteps. She was still wearing her flower shop apron.", "hopeful")),
    S("{MOM} at an intensive care bedside slowly reaching out a trembling hand toward {HINATA_HOSP}, who is awake and "
      "weak with an oxygen tube",
      L("mom", "...May I?", "whisper"),
      (N, "Hina was awake. She nodded.", "soft")),
    S("close-up of {MOM} crying with her hand resting gently over the heart of {HINATA_HOSP}, who lies in a hospital bed, morning light",
      L("mom", "There you are. ...There you are, Natsu.", "sobbing, tender")),
    S("close-up of {HINATA_HOSP} weakly crying in a hospital bed with an oxygen tube",
      L("hinata", "Thank you. Thank you for letting her stay. I take care of her every day. I promise.", "weak, tearful")),
    S("{MOM} pressing her forehead to {HINATA_HOSP}'s hand at a hospital bedside, crying and smiling",
      L("mom", "Then you have to live. Do you hear me? Live, or I'll bury you under the hydrangeas.", "crying, laughing"),
      (N, "It was the first time I'd heard her laugh since the funeral.", "moved")),
    S("{MOM} touching {SORA}'s arm in a hospital corridor in the morning, {CORRIDOR}",
      L("mom", "Sora. I couldn't blame the truck, so I blamed you. That was cruel. I'm sorry.", "heavy"),
      L("mom", "She was running because she loved you. That's not a crime.", "gentle"),
      L("sora", "...Thank you.", "breaking")),
    S("{HINATA_HOSP} sitting up in a hospital bed on a sunny morning eating a cup of jelly and smiling weakly, sunflowers "
      "in a vase by the window",
      (N, "Three days later, the rejection stopped. The heart stayed.", "relieved"),
      (N, "Natsu's heart had decided to keep going.", "warm")),

    # ---- The truth ----
    S("{HINATA_HOSP} with a cardigan around her shoulders and {SORA} at the railing, {ROOF}",
      (N, "The night before she went home, Hina asked me to take her up to the roof.", "quiet"),
      L("hinata", "I promised I'd tell you how I knew.", "quiet, serious")),
    S("close-up of {HINATA_HOSP} holding out a phone with both hands, {ROOF}",
      L("hinata", "This phone was never mine. A month before I first answered you, a package came to my room. No sender's name.", "careful"),
      L("hinata", "Inside was this phone. Natsu's phone. And a note: 'Answer it at eleven-eleven.'", "mysterious")),
    S("close-up of {SORA} stunned, city lights behind him, {ROOF}",
      L("sora", "Natsu's phone? It disappeared the night she died. Somebody... sent it to you?", "stunned"),
      L("hinata", "And there was one more thing on it. A voice memo. I've listened to it every night since.", "soft")),
    S("close-up of a phone screen glowing in a young woman's hands at night, an audio recording on the screen, {ROOF}",
      L("hinata", "It was never for me, Sora. It's for you.", "gentle")),
    S("{SORA} holding the phone to his ear, eyes wide, {ROOF}",
      L("natsu", "Hi! Um... whoever gets my heart! It's Natsu. This is weird. Sora says it's weird. Sora's always right about weird things.", "bright, nervous laugh")),
    S("{NATSU} sitting on a bed recording a message on her phone and smiling, warm lamp light",
      L("natsu", "If you're hearing this, something happened to me. Sorry! And there's probably a boy who keeps calling my phone. He's stubborn like that.", "soft laugh")),
    S("close-up of {NATSU} smiling gently with tears in her eyes, holding her phone close, warm lamp light",
      L("natsu", "Please take care of him. Make him eat real food. And make him wish at eleven-eleven. He pretends he doesn't, but he does.", "tender")),
    S("close-up of {NATSU} smiling through tears, warm lamp light",
      L("natsu", "And Sora... if you're listening. It's okay. Make a new wish. I already used mine on you.", "tender, tearful")),
    S("close-up of {SORA} breaking down in tears, {ROOF}",
      (N, "I broke. Right there on the roof. A whole year of tears at once.", "raw")),
    S("{HINATA_HOSP} holding {SORA} in her arms as they both cry, {ROOF}",
      L("hinata", "I didn't answer because I have her heart, Sora. I answered because I heard you crying every night. And I couldn't stand it.", "crying")),
    S("{HINATA_HOSP} and {SORA} side by side looking down at a glowing phone together, {ROOF}",
      L("hinata", "...Sora. It's eleven-eleven.", "tearful smile")),
    S("{SORA} and {HINATA_HOSP} with their eyes closed making a wish together under the stars, {ROOF}",
      (N, "For the first time in a year... I made a wish.", "warm"),
      (N, "I won't tell you what it was. It's a secret. That's the rule.", "smiling")),

    # ---- Who sent it? ----
    S("{MOM} shaking her head firmly behind her flower shop counter, {SORA} across from her, {SHOP}",
      (N, "Later, I asked Mrs. Kanzaki if she'd sent the phone. She swore she hadn't. She'd searched for it for a year.", "puzzled")),
    S("{NURSE} at a nurses' station shaking her head and holding up her hands, {CORRIDOR}",
      (N, "The hospital swore they never break the rules. Never.", "doubtful")),
    S("an unmarked brown cardboard package on a hospital bedside table at night, a Tanabata paper wish strip tied to it "
      "with string, moonlight",
      (N, "Natsu's phone vanished on the night she died. A year later, it turned up in a package... in the room of the girl with her heart.", "mysterious"),
      (N, "So who sent it? ...That's another story.", "hushed")),

    # ---- Epilogue ----
    S("{SORA} and {HINATA} tying paper wish strips onto a tall bamboo branch at a Tanabata festival in the evening, "
      "smiling, colorful streamers",
      (N, "On Tanabata, one year after Natsu left, Hina and I hung two wishes on the bamboo.", "warm")),
    S("{MOM} at a small flower stall at a summer festival holding out two sunflowers with a small smile, evening",
      (N, "Mrs. Kanzaki gave us sunflowers. 'Natsu's favorite,' she said. Like we didn't know.", "fond, amused")),
    S("{HINATA} and {SORA} watching big fireworks over a river at night, their faces lit up, Hina amazed",
      L("hinata", "Fireworks. Up close. The last thing on my list.", "awed"),
      L("sora", "Then we'll need a new list.", "warm")),
    S("{SORA} lying on his bed at night smiling with a phone at his ear, {ROOM}",
      (N, "I still call someone every night at eleven-eleven.", "warm"),
      (N, "But now, someone answers. And she always says the same thing.", "smiling")),
    S("{HINATA} lying on her bed at night smiling into her phone, soft lamp light",
      L("hinata", "Make a wish, Sora.", "warm, sleepy")),
    S("{SORA} looking at the viewer with a gentle smile, city lights at night behind him",
      (N, "If you could call one person you've lost... just once... what would you say?", "intimate, direct"),
      (N, "Tell me in the comments.", "warm"), pos="narrator:b"),

    # ---- Host outro ----
    S("close-up of {HOST} sobbing with big tears, clutching a tissue, soft pink sparkly background",
      L("host", "Waaah! The voice memo! Natsu, you were the best girlfriend in the whole world!", "sobbing, sweet")),
    S("{HOST} pointing at the viewer and winking playfully: her left eye wide open and sparkling, her right eye fully closed as one smooth curved line like a happy upside-down U, a cheerful smile, soft pink sparkly background",
      L("host", "So, did you make it without tears? Comment SURVIVED, or the moment you broke! "
        "And if you want to know who sent Hina that phone, comment ELEVEN for episode two!", "energetic, playful")),
]

spec = {
    "title": "For a Year I Called My Dead Girlfriend's Phone... Then Someone Answered | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "sora", "hinata", "natsu", "mom", "daiki", "nurse"]},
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
