"""Builds script.json for FUTAGO, a ~15-minute "manga dub" revenge love story with betrayals (16:9), episode 1.

Run: python3 projects/manga/futago/build.py
Original story and characters. Male lead, told by Shion. Shion Mikami (29), heir to the Mikami resort group, is
engaged to Kaede. His identical twin Rei (eleven minutes younger, the one their father never chose) pushes him off
the cliff at the family villa in a storm, after Kaede slipped a pill into his wine. Old fisherman Tetsu pulls him out
of the sea. Rei plays the grieving brother, becomes president and takes over the engagement. Two months later Shion
confronts Rei at the villa; Rei attacks him again, the old railing breaks and Rei falls into the sea (Tetsu sees it).
Coming back now would make Shion the man whose twin vanished the night he returned, so he puts on Rei's earring and
becomes Rei. Rei's phone gets messages from "K"; Shion is sure K is Kaede. Tells: Shion writes with his left hand,
says "please" to waiters, kisses differently. Kaede breaks down to "Rei": he told her it was only a sleeping pill so he
could forge Shion's signature on a share transfer, and showed her fake photos of Shion with other women; she loved
Shion. While she is standing there, a message from K arrives: K isn't Kaede.
Cold open (and climax): the wedding. At the altar Kaede whispers "Or should I call you Shion?" When the officiant asks
for objections, stepmother Kyoko stands: "That man is not Rei. He killed his brother!" Shion texts K; Kyoko's handbag
buzzes. Kaede plays Rei's secret voice memo ("his insurance"), found in his study: Kyoko planned the cliff. With both
twins gone, the company would have been hers. Everyone tells the police the truth, Kaede included (the pill).
Ending: the court rules Rei's fall self-defense; on the cliff Shion gives the sea back Rei's earring and proposes as
himself. Episode 2 door: in a small hospital far down the coast, a man with no memory wakes up and whispers "Shion".
Same format as MAWARU: one illustrated panel per beat, Shion narrating in a white box at the top, the others in oval
speech bubbles (blue for male speakers, pink for female ones), every line acted with ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

TWIN_FACE = ("a 29-year-old Japanese man with short black hair, sharp dark eyes, a lean athletic build and a "
             "handsome serious face")
REI_LOOK = "his hair styled with a side part, a small silver stud earring in his left ear"
KAEDE_FACE = ("a 27-year-old Japanese woman with long straight black hair with blunt bangs, sharp amber cat-like eyes, "
              "red lips and an elegant cool beauty")
# Fixed character descriptions, repeated in every prompt. The key before "_" names the reference portrait used; the
# twins share Shion's portrait (identical faces), so Rei's keys map to "shion" below.
C = {
    "SHION": f"Shion ({TWIN_FACE}, wearing a navy suit and a white shirt)",
    "SHION_HURT": f"Shion ({TWIN_FACE}, pale, a bandage on his forehead, wearing a faded navy work jacket over a gray T-shirt)",
    "SHION_COAT": f"Shion ({TWIN_FACE}, a small scar on his forehead, wearing a long black coat)",
    "SHION_ASREI": f"Shion ({TWIN_FACE}, {REI_LOOK}, wearing a burgundy suit with an open collar)",
    "SHION_TUX": f"Shion ({TWIN_FACE}, {REI_LOOK}, wearing a white wedding tuxedo)",
    "SHION_CASUAL": f"Shion ({TWIN_FACE}, wearing a white shirt and a dark gray cardigan)",
    "REI": f"Rei (Shion's identical twin brother, {TWIN_FACE}, {REI_LOOK} and a cocky smirk, wearing a burgundy suit "
           "with an open collar)",
    "REI_BLACK": f"Rei (Shion's identical twin brother, {TWIN_FACE}, {REI_LOOK}, wearing a black suit and black tie)",
    "REI_RAIN": f"Rei (Shion's identical twin brother, {TWIN_FACE}, {REI_LOOK}, wearing a soaking wet black raincoat)",
    "KAEDE": f"Kaede ({KAEDE_FACE}, wearing an elegant black dress)",
    "KAEDE_CASUAL": f"Kaede ({KAEDE_FACE}, wearing a cream knit sweater)",
    "KAEDE_BRIDE": f"Kaede ({KAEDE_FACE}, wearing a white wedding dress and a long lace veil)",
    "KYOKO": ("Kyoko (an elegant 55-year-old Japanese woman with silver-streaked black hair in a neat bun, a pearl "
              "necklace and a gentle smile that doesn't reach her eyes, wearing a lavender kimono)"),
    "TETSU": ("old Tetsu (a 70-year-old Japanese fisherman with a sun-tanned wrinkled face, white stubble and a towel "
              "tied around his head, wearing a worn navy work jacket and rubber boots)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: "shion" if k.startswith("REI") else k.split("_")[0].lower() for k in C}
# Places, used as {CHAPEL} etc. in the prompts
P = {
    "CHAPEL": ("inside a white seaside wedding chapel with tall windows overlooking the ocean, white flowers, guests "
               "in formal wear on wooden pews"),
    "DINNER": "inside an elegant villa dining room at night, candles on the table, rain lashing the windows",
    "CLIFF": "on a rocky cliff edge at night in a thunderstorm, heavy rain, the dark sea far below",
    "TERRACE": ("on the stone terrace of a cliff-top villa at night in a storm, an old metal railing, the dark sea far "
                "below"),
    "HUT": "inside an old fisherman's house in a small seaside village, tatami floor, fishing nets on the wall",
    "HARBOR": "at a small fishing harbor at dawn, old wooden boats, seagulls, a calm gray sea",
    "OFFICE": "inside a modern luxury executive office high in a Tokyo skyscraper, daytime, the city through the glass",
    "PENTHOUSE": "inside a dark luxury penthouse living room at night, rain streaming down tall windows, city lights",
    "STUDY": "inside a dim wood-paneled study at night, tall bookshelves, a single desk lamp",
    "RESTAURANT": "inside an elegant French restaurant at night, candlelight, white tablecloths",
    "SUNSET": "on a grassy cliff top at sunset, a calm golden sea, soft warm light",
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE

CAST = {
    "narrator": "iP95p4xoKVk53GoZ742B",   # Chris: Shion telling the story
    "shion": "iP95p4xoKVk53GoZ742B",      # Chris
    "rei": "iP95p4xoKVk53GoZ742B",        # Chris, acted cocky: the twins sound the same
    "kaede": "pFZP5JQG7iQjIQuC4Bku",      # Lily: cool, elegant, guilty
    "kyoko": "Xb7hH8MSUJpSbSDYk0k2",      # Alice: the stepmother
    "tetsu": "pqHfZKP75CvOlQylNhV4",      # Bill: the old fisherman
    "officiant": "onwK4e9ZLuTAKqWW03F9",  # Daniel
    "officer": "CwhRBWXzGAHq8TQ4Fs17",    # Roger
    "guest": "bIHbv24MWmeRgasZH58o",      # Will: a shocked wedding guest
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["shion", "rei", "tetsu", "officiant", "officer", "guest"]
FEMALE = ["kaede", "kyoko", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "shion": "am_michael", "rei": "am_michael", "kaede": "bf_emma",
          "kyoko": "bf_isabella", "tetsu": "bm_lewis", "officiant": "am_eric", "officer": "am_adam",
          "guest": "am_puck", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="shion:l,kaede:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P) + ", " + STYLE, "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the wedding ----
    S("only one person: {SHION_TUX} standing alone at the altar waiting, guests watching, {CHAPEL}",
      (N, "Today is my wedding day. And everyone in this chapel thinks I'm Rei Mikami.", "low, controlled")),
    S("only one person: close-up of {SHION_TUX} touching the silver earring in his left ear, cold eyes, {CHAPEL}",
      (N, "My twin brother. The man who threw me off a cliff three months ago.", "cold")),
    S("only one person: {KAEDE_BRIDE} walking slowly down the aisle holding a bouquet of white roses, {CHAPEL}",
      (N, "And the bride walking toward me... is the woman who helped him do it.", "bitter, quiet")),
    S("only one person: {KYOKO} sitting in the front pew dabbing her eyes with a handkerchief and smiling, {CHAPEL}",
      (N, "My stepmother is crying happy tears. The whole world believes Shion Mikami is dead.", "dry")),
    S("{KAEDE_BRIDE} reaching the altar and smiling up at {SHION_TUX}, {CHAPEL}",
      L("kaede", "You look handsome today, Rei.", "sweet, soft")),
    S("only one person: close-up of {SHION_TUX} smiling coldly, {CHAPEL}",
      L("shion", "So do you.", "smooth, cold"),
      (N, "My name is Shion. And today, I'm going to take back everything they stole.", "steely")),
    S("{KAEDE_BRIDE} leaning close to whisper into the ear of {SHION_TUX} with a sweet smile, {CHAPEL}",
      L("kaede", "...Or should I call you Shion?", "whispered, sweet, dangerous")),
    S("only one person: close-up of {SHION_TUX} frozen in shock, eyes wide, {CHAPEL}",
      (N, "She knew.", "stunned whisper")),
    S("a luxury villa on top of a black cliff at night in a violent thunderstorm, lightning over the sea",
      (N, "To understand how I ended up marrying the woman who helped kill me... we have to go back to the night I "
         "died.", "hushed, ominous")),

    # ---- The night I died ----
    S("{SHION}, {KAEDE} and {REI} at a candlelit dinner table, wine glasses, {DINNER}",
      (N, "Three months ago. Our family villa on the cliffs of Izu. A dinner for my engagement.", "remembering")),
    S("only one person: {REI} standing and raising a wine glass with a mocking grin, {DINNER}",
      L("rei", "To my big brother! Eleven minutes older, and he gets everything. The company. The house. The girl.", "cocky, drunk, mocking")),
    S("only one person: {SHION} sighing with a tired look, {DINNER}",
      L("shion", "Sit down, Rei. You're drunk.", "tired")),
    S("{SHION} with champagne dripping down his face while {KAEDE} holds an empty glass and glares at him, a "
      "glittering rooftop business party at night",
      (N, "Kaede was the daughter of our biggest rival. The first time we met, she threw champagne in my face.", "amused, remembering"),
      L("kaede", "That's for buying my father's hotel.", "furious, proud")),
    S("only one person: {SHION} wiping his face with a handkerchief and smiling for the first time, a glittering "
      "rooftop business party at night",
      L("shion", "It was for sale. ...Have dinner with me, and I'll tell you how to buy it back.", "dry, intrigued")),
    S("{SHION} and {KAEDE} laughing together on a beach in winter, wrapped in one big scarf, gray sea behind them",
      (N, "Six months later she was wearing my ring. She was the only person who ever made me laugh.", "tender")),
    S("two identical twin boys about ten years old in matching school uniforms, an adult's hand resting on only one "
      "boy's head while the other boy looks away hurt, a big old Japanese house",
      (N, "Rei and I had the same face. It was the only thing we ever shared.", "quiet"),
      (N, "Father gave me the company. He gave Rei an allowance. Rei never forgave either of us.", "heavy")),
    S("close-up of the hand of {KAEDE} pouring red wine into a glass, her hand trembling, candlelight",
      (N, "Kaede poured my wine. Her hand was shaking.", "suspicious"),
      (N, "I thought she was nervous about the wedding.", "rueful")),
    S("only one person: {SHION} holding his head, dizzy, stumbling out a door into the storm, {TERRACE}",
      (N, "Twenty minutes later, the room started spinning. I went outside for air.", "woozy")),
    S("{REI_RAIN} standing behind {SHION} on the cliff edge in the rain, cold expression, {CLIFF}",
      L("rei", "You never noticed, did you? Every time Father looked at us, he only saw you.", "cold, bitter")),
    S("only one person: {SHION} on his knees in the rain, looking up, struggling to focus, {CLIFF}",
      L("shion", "Rei... what did you put in my drink?", "slurring, weak"),
      L("rei", "Not me, brother. Your sweet fiancée did.", "cruel smile")),
    S("{REI_RAIN} shoving {SHION} backward over the edge of the cliff, lightning, {CLIFF}",
      L("rei", "Goodbye, Shion. Don't worry. I'll take good care of everything.", "cold, almost gentle")),
    S("{SHION} falling backward through the rain toward the dark crashing waves far below, seen from above",
      (N, "The last thing I saw was my own face... smiling down at me.", "fading, haunted")),

    # ---- The fisherman ----
    S("{TETSU} dragging a limp {SHION} out of the water onto the rocks with a rope, gray dawn, {HARBOR}",
      L("tetsu", "Oi! Oi, you alive? Tough one, ain't ya.", "gruff, surprised")),
    S("only one person: {SHION_HURT} waking up slowly on a futon, confused, {HUT}",
      (N, "An old fisherman called Tetsu pulled me out of the sea. I slept for nine days.", "weak")),
    S("{TETSU} sitting cross-legged on the floor watching an old small TV while {SHION_HURT} lies on a futon behind "
      "him, {HUT}",
      L("tetsu", "TV says the Mikami heir fell off a cliff, drunk. Body never found.", "flat"),
      L("tetsu", "...That you?", "squinting")),
    S("an old small TV screen showing {REI_BLACK} at a press conference holding the hand of {KAEDE}, camera flashes",
      L("rei", "My brother had been drinking. I tried to stop him. I'll never forgive myself.", "fake grief, on TV")),
    S("only one person: close-up of {SHION_HURT} gripping his blanket in a shaking fist, eyes burning, {HUT}",
      (N, "Her hand. In his.", "shaking with rage")),
    S("{TETSU} pouring tea for {SHION_HURT}, both sitting on the tatami, {HUT}",
      L("tetsu", "You gonna call the police?", "gruff"),
      L("shion", "And tell them what? That my twin pushed me? He's the grieving brother. I'm the drunk who fell.", "bitter")),
    S("only one person: {SHION_HURT} clumsily mending a fishing net on a dock, sunlight, {HARBOR}",
      (N, "So I stayed. I learned to walk again. I learned to fish... badly. And I watched.", "dry, quiet")),
    S("{TETSU} and {SHION_HURT} sitting side by side on a dock at sunset, Tetsu looking out at the sea, {HARBOR}",
      L("tetsu", "Sea took my son, twenty years back. Never gave him back.", "quiet, gruff"),
      L("tetsu", "Gave me you instead. Strange trade.", "softer, a small smile")),
    S("an old small TV screen showing {REI} smiling and cutting a ribbon in front of a luxury hotel",
      (N, "Rei became president. And my engagement passed to him, like everything else of mine.", "bitter")),

    # ---- Face to face ----
    S("{REI} turning around in shock in the dark villa terrace doorway, seeing {SHION_COAT} standing in the rain, "
      "{TERRACE}",
      (N, "Two months later, Rei came back to the villa alone. I was waiting for him.", "cold")),
    S("only one person: close-up of {REI} pale with terror, rain on his face, {TERRACE}",
      L("rei", "No... no, no! You're dead! I watched you fall!", "terrified")),
    S("only one person: {SHION_COAT} stepping forward in the rain, {TERRACE}",
      L("shion", "You should have watched longer.", "ice cold")),
    S("only one person: {REI} with a twisted furious face, lunging forward, {TERRACE}",
      L("rei", "Then I'll do it properly this time!", "screaming, rage")),
    S("{REI} and {SHION_COAT} struggling against an old metal railing that is snapping apart, rain, lightning, "
      "{TERRACE}",
      (N, "He came at me. The old railing gave way.", "fast, tense")),
    S("{SHION_COAT} reaching out his hand desperately as {REI} falls away into the dark stormy sea, seen from above",
      L("shion", "REI!", "desperate scream")),
    S("only one person: {SHION_COAT} on his knees at a broken railing in the rain, staring down at the sea, {TERRACE}",
      (N, "I reached for him. I swear I reached for him. The sea took him anyway.", "broken")),
    S("{TETSU} standing behind {SHION_COAT} holding a flashlight in the rain, a grim face, {TERRACE}",
      L("tetsu", "I saw it, boy. He came at you. You didn't push him.", "grim, steady")),
    S("only one person: {SHION_COAT} sitting against the wall of the villa in the rain, staring at nothing, {TERRACE}",
      (N, "If I went to the police now, the story would be: Shion Mikami comes back from the dead... and the same "
         "night, his twin vanishes.", "hollow")),
    S("a smartphone lying face up on a wet stone terrace floor, its screen glowing in the rain",
      (N, "Rei's phone was lying on the terrace. Buzzing. One new message from someone called 'K'.", "tense")),
    S("close-up of {SHION_COAT} reading a glowing phone screen in the dark, rain, his face lit from below",
      (N, "'Is it handled? Don't call me. The wedding is in three weeks.'", "reading, chilling"),
      (N, "K. Kaede.", "bitter, certain")),
    S("only one person: {SHION_COAT} in front of a bathroom mirror, putting a small silver stud earring into his left "
      "ear, a dim bathroom at night",
      (N, "So I made a choice. I put on my brother's earring. I parted my hair his way.", "determined")),
    S("only one person: {SHION_ASREI} smirking at his own reflection in a mirror, a dim bathroom at night",
      L("shion", "Hey, gorgeous. Miss me?", "practicing a cocky voice"),
      (N, "And Shion Mikami stayed dead.", "cold")),

    # ---- Becoming Rei ----
    S("only one person: {SHION_ASREI} walking into a glass office lobby with his hands in his pockets while staff "
      "bow, daytime",
      (N, "Being Rei was easy. Show up late. Smile too much. Sign whatever they give you.", "sardonic")),
    S("{KYOKO} hugging {SHION_ASREI} warmly, {OFFICE}",
      L("kyoko", "Rei, darling, you look so pale. You're still grieving your brother, aren't you?", "sweet, motherly")),
    S("only one person: {KYOKO} smiling gently with her hands folded, {OFFICE}",
      (N, "My stepmother, Kyoko. She raised us after Mom died.", "warm"),
      (N, "She was the only one who ever told Rei she loved him.", "soft")),
    S("{KYOKO} pouring green tea for {SHION_ASREI} at a low table, watching him closely with a gentle smile, "
      "a traditional Japanese room",
      L("kyoko", "No sugar today? Hm. Your brother drank it like that too.", "light, watchful"),
      (N, "Rei took three sugars. I made a note. I should have made a bigger one.", "uneasy")),
    S("{KAEDE} closing the office door behind her and leaning on it with her arms crossed, {OFFICE}",
      L("kaede", "Where were you last night? You didn't answer a single call.", "cold, suspicious")),
    S("only one person: close-up of {KAEDE} walking toward the viewer with a cool, unreadable look, {OFFICE}",
      (N, "And there she was. The woman who drugged my wine.", "bitter")),
    S("{KAEDE} kissing {SHION_ASREI}, who stands stiffly with his eyes open, {OFFICE}",
      (N, "She kissed me. I kissed her back. Because Rei would have.", "cold, conflicted")),
    S("only one person: close-up of {KAEDE} pulling back with narrowed eyes, studying him, {OFFICE}",
      L("kaede", "...You kiss differently lately.", "low, suspicious"),
      L("shion", "Grief changes a man.", "smooth"),
      L("kaede", "Hm.", "unconvinced")),
    S("{SHION_ASREI} and {KAEDE} at a candlelit dinner table, {RESTAURANT}",
      L("shion", "Could I get some water, please? Thank you.", "polite, to a waiter"),
      L("kaede", "...Since when do you say please to waiters?", "puzzled")),
    S("close-up of {SHION_ASREI} signing a receipt with a pen held in his left hand, candlelight",
      L("kaede", "And since when do you write with your left hand?", "sharp")),
    S("only one person: {SHION_ASREI} freezing with a forced smile, {RESTAURANT}",
      L("shion", "Sprained my right wrist. Tennis.", "too quick"),
      L("kaede", "You hate tennis.", "flat")),
    S("only one person: {SHION_ASREI} sweating with a frozen smile, a chibi-style comic sweat drop, {RESTAURANT}",
      (N, "Rule one of becoming your twin: know what he hates. I didn't.", "wry, embarrassed")),
    S("{KAEDE} pinning {SHION_ASREI} against a wall in a dim hallway, her face very close to his, at night",
      L("kaede", "Tell me something only we know, Rei. What did you whisper to me the night of the gala?", "low, testing")),
    S("only one person: close-up of {SHION_ASREI} with his back against a wall, bluffing with a smirk, a dim hallway",
      L("shion", "...That you were the most beautiful woman in the room.", "bluffing, smooth")),
    S("only one person: close-up of {KAEDE} smiling slowly, dangerously, a dim hallway",
      L("kaede", "Wrong. You didn't say anything. You were too drunk to stand.", "soft, dangerous"),
      (N, "She walked away. My heart didn't slow down for an hour.", "shaken")),
    S("{KAEDE_CASUAL} creeping into a dark study with a phone flashlight, searching the drawers of a desk, {STUDY}",
      (N, "Some nights I followed her. She was searching Rei's study. Every drawer. Every shelf.", "suspicious")),
    S("only one person: {SHION_ASREI} watching from behind a half-open door in the dark, a dark hallway",
      (N, "She's covering her tracks, I told myself. Destroying evidence before the wedding.", "cold, certain")),

    # ---- The confession ----
    S("only one person: {KAEDE_CASUAL} standing by a rainy window holding a glass of wine, her back to the viewer, "
      "{PENTHOUSE}",
      (N, "One week before the wedding, she finally broke.", "quiet")),
    S("{KAEDE_CASUAL} turning around with tears in her eyes to face {SHION_ASREI}, {PENTHOUSE}",
      L("kaede", "Rei. I can't do this anymore.", "shaking")),
    S("only one person: close-up of {KAEDE_CASUAL} crying, {PENTHOUSE}",
      L("kaede", "You told me it was only a sleeping pill. You said you only needed him asleep for one night.", "tearful, angry"),
      L("kaede", "'Just long enough to put his seal on the share transfer,' you said. 'Nobody gets hurt.'", "bitter, mimicking")),
    S("only one person: close-up of {SHION_ASREI} stunned, lips parted, {PENTHOUSE}",
      (N, "A sleeping pill. A forged signature. Not murder.", "stunned")),
    S("only one person: {KAEDE_CASUAL} gripping her own arms, sobbing, {PENTHOUSE}",
      L("kaede", "And he walked out into that storm because of what I gave him. I killed him, Rei. I killed the man "
        "I...", "sobbing, breaking off")),
    S("only one person: {SHION_ASREI} stepping toward her, his voice barely steady, {PENTHOUSE}",
      L("shion", "The man you what?", "barely steady")),
    S("only one person: {KAEDE_CASUAL} screaming through tears, {PENTHOUSE}",
      L("kaede", "The man I loved! Are you happy now?!", "screaming, sobbing")),
    S("photographs scattered on a glass table showing a man with short black hair laughing with different women at "
      "night, rain light from a window",
      L("kaede", "You showed me those photos. Shion with other women. You said he'd ruin my father's company after "
        "the wedding.", "bitter")),
    S("only one person: close-up of {KAEDE_CASUAL} with tears falling, laughing bitterly at herself, {PENTHOUSE}",
      L("kaede", "And I believed you. Because you have his face.", "hollow, bitter")),
    S("only one person: {KAEDE_CASUAL} sinking down to sit on the floor against the window, hugging her knees, "
      "{PENTHOUSE}",
      L("kaede", "You know what he said to me that night, before dinner? 'Next winter, let's go back to the sea. Just "
        "us.'", "broken, remembering"),
      L("kaede", "And I still poured the wine.", "whisper")),
    S("only one person: {SHION_ASREI} staring at the scattered photos, {PENTHOUSE}",
      (N, "Fake photos. Rei had always been good with a camera.", "quiet fury")),
    S("{KAEDE_CASUAL} slamming an engagement ring down on a glass table, {PENTHOUSE}",
      L("kaede", "After the wedding, I'm telling the police everything. Even if I go to prison too.", "determined, wrecked")),
    S("only one person: close-up of {SHION_ASREI} reaching toward her, about to speak, {PENTHOUSE}",
      (N, "I almost told her. Right there. 'It's me, Kaede. I'm alive.'", "aching")),
    S("close-up of a smartphone vibrating in the hand of {SHION_ASREI}, a new message glowing on the screen, "
      "{PENTHOUSE}",
      (N, "Then Rei's phone buzzed in my pocket. A message from 'K'.", "tense")),
    S("only one person: {KAEDE_CASUAL} standing with empty hands, crying, her own phone lying on the table behind "
      "her, {PENTHOUSE}",
      (N, "And Kaede was standing right in front of me. Her phone was on the table.", "realizing")),
    S("only one person: extreme close-up of the wide eyes of {SHION_ASREI}, phone light on his face",
      (N, "K wasn't Kaede.", "shocked whisper")),
    S("a glowing phone screen in the dark, rain-streaked window reflections",
      (N, "'She's been in your study. Is she becoming a problem? Handle her before the wedding. Like you handled your "
         "brother.'", "reading, chilling")),

    # ---- Who is K ----
    S("only one person: {SHION_ASREI} alone in the dark, typing on a phone with a hard face, {PENTHOUSE}",
      (N, "I answered as Rei: 'Let's talk in person.'", "cold")),
    S("a phone screen glowing in a dark room, a single short reply",
      (N, "The answer came one minute later. 'Not before the wedding. Be patient, darling.'", "reading, eerie"),
      (N, "Then K went silent. I should have known I'd made a mistake.", "uneasy")),
    S("{TETSU} and {SHION_ASREI} sitting on a dock at night, Tetsu smoking a pipe, {HARBOR}",
      L("tetsu", "So you're marrying a girl to catch a snake?", "gruff"),
      L("shion", "I'm marrying her to protect her. Whoever K is, they'll be at that wedding.", "determined")),
    S("only one person: {TETSU} laughing hoarsely, {HARBOR}",
      L("tetsu", "Ha! Marrying to protect, marrying to steal. Rich folks have strange weddings.", "amused, wheezy")),
    S("{KAEDE_CASUAL} standing in the doorway of a dark room at night, looking at {SHION_ASREI}, {PENTHOUSE}",
      L("kaede", "If you want to call off the wedding, now's the time.", "quiet"),
      L("shion", "No. We're getting married tomorrow.", "firm")),
    S("only one person: close-up of {KAEDE_CASUAL} looking down at his left hand for a long moment, {PENTHOUSE}",
      L("kaede", "...Why?", "soft"),
      L("shion", "Because I need you to trust me. Just for one day.", "low, sincere")),
    S("only one person: {KAEDE_CASUAL} giving a small, strange smile as she turns away, {PENTHOUSE}",
      (N, "She looked at my hand for a long time. Then she smiled. I didn't understand why.", "puzzled")),

    # ---- The wedding ----
    S("wide view of a beautiful wedding ceremony, {CHAPEL}",
      (N, "Which brings us back to the altar.", "tense")),
    S("{KAEDE_BRIDE} whispering to {SHION_TUX} at the altar, both facing each other, {CHAPEL}",
      L("shion", "How long have you known?", "whispered"),
      L("kaede", "Since the restaurant. Rei never said please to anyone in his life.", "whispered, wry")),
    S("only one person: close-up of {KAEDE_BRIDE} with glistening eyes under her veil, {CHAPEL}",
      L("kaede", "But really, I knew the first time you kissed me, Shion. You still kiss like you're apologizing.", "whispered, trembling")),
    S("only one person: {SHION_TUX} swallowing hard, eyes wet, {CHAPEL}",
      L("kaede", "Whoever you're hunting... let me help you finish it.", "whispered, fierce")),
    S("only one person: a dignified officiant in white robes at the altar raising his hand to the guests, {CHAPEL}",
      L("officiant", "If anyone here objects to this marriage, speak now, or forever hold your peace.", "formal")),
    S("only one person: {KYOKO} standing up in the front pew, {CHAPEL}",
      L("kyoko", "I object.", "calm, icy")),
    S("only one person: {KYOKO} pointing at the viewer, her gentle face turned cruel, {CHAPEL}",
      L("kyoko", "That man is not my son Rei. He is Shion!", "loud, accusing"),
      L("kyoko", "He came back from the dead and murdered his brother to steal his place!", "dramatic, outraged")),
    S("guests in the pews gasping and standing up, two police officers stepping in through the chapel doors, "
      "{CHAPEL}",
      L("guest", "Shion?! But he's dead!", "shocked"),
      L("kyoko", "Officers! Arrest him!", "commanding")),
    S("only one person: close-up of {SHION_TUX} perfectly calm, {CHAPEL}",
      (N, "Of course. Rei had stopped answering her the way Rei would. She'd worked it out.", "cold, calm"),
      (N, "And with both twins gone, the whole company would fall to her.", "realizing")),
    S("only one person: {SHION_TUX} slowly taking a smartphone out of his jacket, {CHAPEL}",
      L("shion", "Stepmother. How did you know Rei was gone?", "quiet, dangerous"),
      L("kyoko", "A mother always knows.", "smooth")),
    S("close-up of a thumb pressing send on a smartphone held in a man's left hand, {CHAPEL}",
      (N, "I sent one message to K.", "cold")),
    S("an elegant purple handbag on a chapel pew buzzing loudly, glowing light inside it, guests staring at it",
      (N, "Her handbag started buzzing.", "deadly calm")),
    S("only one person: {KYOKO} frozen, her face draining of color, clutching her pearl necklace, {CHAPEL}",
      L("shion", "'Handle her before the wedding. Like you handled your brother.' That was you, Mother.", "cold, hurt")),
    S("only one person: {KYOKO} lifting her chin defiantly, {CHAPEL}",
      L("kyoko", "A text message proves nothing.", "icy")),
    S("only one person: close-up of {SHION_TUX} with wet eyes and a tight jaw, {CHAPEL}",
      L("shion", "You read us bedtime stories. You held my hand at Mom's funeral.", "hurt, quiet")),
    S("only one person: close-up of {KYOKO} with a thin cold smile, {CHAPEL}",
      L("kyoko", "I held Rei's hand, darling. You just happened to be standing next to him.", "cold, cruel")),
    S("only one person: {KAEDE_BRIDE} lifting her veil and holding up a small digital voice recorder, {CHAPEL}",
      L("kaede", "Then maybe this will.", "fierce")),
    S("only one person: {KAEDE_BRIDE} facing the guests with blazing eyes, {CHAPEL}",
      L("kaede", "I searched Rei's study for a month. He kept voice memos of everything. His 'insurance', he called it.", "steady, fierce")),
    S("a small digital voice recorder held up high in a woman's hand, the whole chapel silent",
      L("kyoko", "The cliff, Rei. Make it look like he was drunk. Then the company is ours.", "recording, cold, cruel")),
    S("guests staring in horror at {KYOKO}, who steps backward, {CHAPEL}",
      (N, "Three hundred people heard my stepmother plan my death.", "grim")),
    S("only one person: {KYOKO} screaming with a twisted face, {CHAPEL}",
      L("kyoko", "I gave twenty years to that family! And your father left everything to you!", "screaming, unhinged"),
      L("kyoko", "Rei was mine. You were always his father's boy!", "screaming")),
    S("two police officers leading {KYOKO} out of the chapel by the arms, {CHAPEL}",
      (N, "Kyoko Mikami left her stepson's wedding in handcuffs.", "cold")),
    S("only one person: a police officer in uniform turning to the viewer with a stern face, {CHAPEL}",
      L("officer", "Mr. Mikami... Shion Mikami. You'll need to come with us too. About your brother.", "stern")),
    S("{TETSU} stepping out from the back of the chapel in his old work jacket and rubber boots, guests staring, "
      "{CHAPEL}",
      L("tetsu", "I'll tell 'em what I saw on that terrace, boy. Every word.", "gruff, loyal")),
    S("{KAEDE_BRIDE} holding both hands of {SHION_TUX} at the altar, both crying, {CHAPEL}",
      L("kaede", "And I'll tell them about the pill. All of it. No more lies. Not from either of us.", "tearful, firm"),
      L("shion", "Not from either of us.", "quiet")),

    # ---- After ----
    S("only one person: {SHION} walking down the steps of a courthouse into sunlight, his hair without a side part, "
      "no earring",
      (N, "Kaede told the police about the pill. Tetsu told them about the railing. I told them everything else.", "quiet"),
      (N, "Rei's fall was ruled self-defense. Kaede got a suspended sentence. Kyoko didn't.", "measured")),
    S("{SHION_CASUAL} handing a heavy envelope to {TETSU} on a dock, Tetsu pushing it back with a gruff frown, "
      "{HARBOR}",
      L("tetsu", "Keep your money. Buy me a new boat if you must. And learn to fish properly.", "gruff, fond"),
      L("shion", "Deal. Two boats.", "warm")),
    S("only one person: {SHION_CASUAL} standing on a cliff edge at sunset, dropping a small silver earring into the "
      "sea, {SUNSET}",
      (N, "I went back to the cliff one last time... and gave my brother back his earring.", "sad, tender")),
    S("{KAEDE_CASUAL} standing beside {SHION_CASUAL} on the cliff, the wind in her hair, {SUNSET}",
      L("kaede", "Do you hate me?", "quiet"),
      L("shion", "I should.", "honest")),
    S("only one person: close-up of {KAEDE_CASUAL} with a sad smile, {SUNSET}",
      L("kaede", "That's not an answer.", "soft")),
    S("only one person: {SHION_CASUAL} holding out a ring box toward the viewer, {SUNSET}",
      L("shion", "Then here's one. Marry me. Properly this time. As me.", "tender, steady")),
    S("only one person: {KAEDE_CASUAL} laughing and crying, {SUNSET}",
      L("kaede", "Only if you sign the papers with your left hand.", "laughing through tears")),
    S("{SHION_CASUAL} and {KAEDE_CASUAL} kissing on the cliff top at sunset, {SUNSET}"),

    # ---- Episode 2 door ----
    S("a small old rural hospital room at night, moonlight through the window, a man lying in bed with his head and "
      "face wrapped in bandages",
      (N, "But three hundred kilometers down the coast, in a little fishing-town hospital...", "mysterious")),
    S("close-up of a bandaged man's eye opening in the moonlight, a small silver earring hole in his left ear",
      (N, "...a man the sea had washed up weeks ago, a man with no name and no memory, opened his eyes.", "eerie")),
    S("close-up of a bandaged man's lips whispering, moonlight",
      L("rei", "...Shion.", "weak, rasping whisper"),
      (N, "But that's another story.", "mysterious")),

    # ---- Ending ----
    S("{SHION} looking at the viewer with a small serious smile, the sea behind him at dusk",
      (N, "Would you forgive someone who betrayed you... if they'd been lied to as well?", "intimate, direct"),
      (N, "Tell me in the comments.", "warm"), pos="narrator:b"),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "The STEPMOTHER?! I knew that pearl necklace was evil! And Kaede, you kissed the wrong twin!", "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Would you forgive Kaede? Tell me below! And if you want to know if Rei is really alive, "
        "comment FUTAGO for episode two!", "energetic, playful")),
]

spec = {
    "title": "My Twin Brother Stole My Fiancée and My Name... So I Became Him | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "shion", "kaede", "rei", "kyoko", "tetsu", "officiant", "officer", "guest"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character; Rei uses Shion's (identical twins).
    "characters": {REFS[k]: PORTRAIT.format(who=C[k]) for k in C if "_" not in k and not k.startswith("REI")},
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
