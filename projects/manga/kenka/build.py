"""Builds script.json for KENKA, a ~12-minute "manga dub" rom-com with a betrayal twist (16:9), episode 1.

Run: python3 projects/manga/kenka/build.py
Original story and characters (premise from the channel owner). Male lead, told by Minato. Minato Aizawa (20), an
ordinary university student who lives alone (parents working overseas), takes the riverbank shortcut home for cheap eggs and
walks into the Friday fight between two girl gangs: Rin Kurosawa's Black Lilies (black jackets) and Tsubaki Hino's
Red Fangs (red jackets). A brick is thrown from the bridge into the brawl; Minato shields a little
girl, Koharu, takes the hit and breaks his right arm. Both leaders feel responsible and insist on taking care of him
for a month, arguing the whole time (bag tug-of-war, burnt-looking curry that tastes amazing vs. a perfect bento with
salt instead of sugar, two spoons at once, homework). Each has half of the same heart charm: they were best friends
at a karate dojo until, eight years ago, each got a letter "from the other" ending the friendship. Neither wrote it.
Both letters were delivered by little Nagisa, now Rin's sweet vice-captain with round glasses. Summer festival: they
both almost confess; the fireworks drown it out. Twist: Nagisa forged the letters (she wanted Rin to herself), threw
the brick from the bridge to start a real war for the boys' gang leader Gouda, and lures Minato to a harbor warehouse
with Rin's phone. Minato saw through the text and sent two messages first: Tsubaki ("bring Rin") and his friend Taichi
("eggs" = call the police). Rin and Tsubaki fight back to back for the first time in eight years. One month later the
gangs are allies, the charm is whole, and on the rooftop both girls confess at once: "Choose. Me or her!"
Episode 2 door: transfer student Hotaru, leader of the strongest gang in the next district: "You're mine now."
University setting: the main characters are 20 (Nagisa 19, Gouda 22); Koharu is 7. Casual clothes, no uniforms.
Tsubaki has a curvier figure than Rin and teases her about it (two light, non-explicit beats); her tops are always
high-necked and fully covering. The romance stays wholesome: no kisses.
Format: one illustrated panel per beat, the story told almost entirely in oval speech bubbles (Minato's thoughts too;
narration only for three short time cards), blue words for male speakers, pink for female ones, every line acted with
ElevenLabs v3.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "narrator"

MINATO_FACE = ("a 20-year-old Japanese university student, a young man with messy dark brown hair falling over his forehead, gentle "
               "sleepy dark eyes, a slim build and a plain kind face")
RIN_FACE = ("a 20-year-old Japanese woman, tall and slender with a slim model-like figure, with long straight black hair in a high ponytail, sharp "
            "cold silver-gray eyes, a small beauty mark under her left eye and a clean forehead with no bandage")
TSUBAKI_FACE = ("a 20-year-old Japanese woman with long wavy bleached-blonde hair down to her waist, worn loose with a "
                "red hairclip, a clean forehead with no bandage, bright fierce amber eyes, one little fang showing when she grins, and a curvier figure "
                "with a fuller bust than Rin")
NAGISA_FACE = ("a 19-year-old Japanese woman with soft wavy light brown hair in a low side braid, round "
               "glasses, gentle droopy eyes and a sweet smile")
CAST_ARM = "his right arm in a white plaster cast and a sling"
LILY_UNIFORM = "a black zip-up jacket over a black turtleneck and a long black pleated skirt"
FANG_UNIFORM = ("a red bomber jacket over a high-necked fitted white top that fully covers her chest and collarbone, "
                "and dark jeans")
# Fixed character descriptions, repeated in every prompt. The key before "_" names the reference portrait used.
C = {
    "MINATO": f"Minato ({MINATO_FACE}, wearing a navy zip-up jacket over a white T-shirt and jeans)",
    "MINATO_HURT": f"Minato ({MINATO_FACE}, a white bandage around his forehead, {CAST_ARM}, wearing a white T-shirt "
                   "and jeans with a navy jacket draped over his shoulders)",
    "MINATO_CAST": f"Minato ({MINATO_FACE}, {CAST_ARM}, wearing a white T-shirt and jeans with a navy jacket draped "
                   "over his shoulders)",
    "MINATO_PJ": f"Minato ({MINATO_FACE}, a white bandage around his forehead, {CAST_ARM}, wearing a light blue "
                 "hospital gown)",
    "MINATO_HOME": f"Minato ({MINATO_FACE}, a small bandage on his forehead, {CAST_ARM}, wearing a gray hoodie)",
    "MINATO_YUKATA": f"Minato ({MINATO_FACE}, {CAST_ARM}, wearing a dark green summer yukata)",
    "RIN": f"Rin ({RIN_FACE}, wearing a black turtleneck, a long black pleated skirt and a long black coat draped "
                  "over her shoulders like a cape)",
    "RIN_YUKATA": f"Rin ({RIN_FACE}, her hair up with a white lily hairpin, wearing a navy summer yukata with a white "
                  "lily pattern)",
    "RIN_CHILD": ("young Rin (a 12-year-old Japanese girl with a long black ponytail and serious silver-gray eyes, "
                  "wearing a white karate uniform with a belt)"),
    "TSUBAKI": f"Tsubaki ({TSUBAKI_FACE}, wearing {FANG_UNIFORM})",
    "TSUBAKI_YUKATA": f"Tsubaki ({TSUBAKI_FACE}, wearing a red summer yukata with a camellia flower pattern over a white high-necked undershirt that covers her chest and collarbone completely, the yukata collar overlapping tightly at the neck)",
    "TSUBAKI_CHILD": ("young Tsubaki (a 12-year-old Japanese girl with long messy dark brown hair, bright amber eyes "
                      "and a big grin, wearing a white karate uniform with a belt)"),
    "NAGISA": f"Nagisa ({NAGISA_FACE}, wearing {LILY_UNIFORM})",
    "NAGISA_CHILD": ("young Nagisa (an 11-year-old Japanese girl with a light brown side braid and round glasses, "
                     "wearing a white karate uniform)"),
    "GOUDA": ("Gouda (a hulking 22-year-old Japanese gang boss with a shaved head, a scar through his left eyebrow "
              "and a mean grin, wearing a long open white coat over a black T-shirt)"),
    "TAICHI": ("Taichi (a 20-year-old Japanese university student, Minato's best friend, chubby with a buzz cut and a "
               "cheerful round face, wearing an orange hoodie)"),
    "KOHARU": ("Koharu (a 7-year-old Japanese girl with a short black bob, wearing a yellow school hat and a red "
               "school backpack)"),
    "HOTARU": ("Hotaru (a 20-year-old Japanese woman with long straight silver-white hair, ice-blue eyes "
               "and a calm dangerous smile, wearing a long purple coat over a black turtleneck)"),
    "HOST": "Hana (a cute cheerful anime girl, a young woman with long pastel pink hair in twin tails tied with red ribbons, "
            "big sparkling violet eyes and rosy cheeks, wearing a pastel pink hoodie with little cat ears on the hood)",
}
REFS = {k: k.split("_")[0].lower() for k in C}
# Places, used as {ROOF} etc. in the prompts
P = {
    "ROOF": "on a university building rooftop at sunset, a tall chain-link fence, an orange sky, the town below",
    "GATE": ("in front of a Japanese university campus gate in the late afternoon, green trees, students walking home"),
    "RIVER": ("on a wide grassy riverbank under a big concrete bridge at sunset, the river glittering, the town in "
              "the distance"),
    "HOSP": "inside a bright hospital room, one bed, white curtains, afternoon sunlight through the window",
    "APT": "in front of a small old apartment building in the early morning, an outdoor metal staircase",
    "ROOM": ("inside a small cozy one-room apartment, a low table on a tatami floor, shelves full of manga, warm "
             "evening light"),
    "KITCHEN": "in a tiny apartment kitchen, a two-burner stove, pots and pans, warm evening light",
    "STAIRS": "on the outdoor metal staircase of a small old apartment building at night, a single lamp, moths",
    "CLASS": ("inside a Japanese university lecture hall in the morning, rising rows of long desks, a big blackboard, sunlight "
              "through big windows"),
    "DOJO": "inside an old wooden karate dojo, a polished wooden floor, wooden walls, warm sunlight",
    "FESTIVAL": ("at a Japanese summer festival at night, rows of food stalls with glowing paper lanterns, crowds in "
                 "yukata"),
    "HILL": "on a quiet grassy hill above the town at night, big colorful fireworks bursting in the sky",
    "WAREHOUSE": ("inside a dark abandoned warehouse by the harbor at night, rusty steel beams, broken windows, "
                  "moonlight, wooden crates"),
}
STYLE = ("modern Japanese anime illustration, manga dub video style, clean thin black line art, flat cel shading, "
         "soft muted colors, detailed simple background, 2D anime, 16:9 widescreen composition, "
         "no text, no letters, no numbers, no speech bubbles, no watermark")
PORTRAIT = "character reference portrait, waist-up front view of {who}, neutral expression, plain white background, " + STYLE
LILIES = "young women in black jackets and long black skirts"
FANGS = "young women in red bomber jackets and jeans"

CAST = {
    "narrator": "TX3LPaxmHKxFdv7VOQHJ",   # Liam: Minato telling the story (3 time cards)
    "minato": "TX3LPaxmHKxFdv7VOQHJ",     # Liam: young, dry humor
    "rin": "pFZP5JQG7iQjIQuC4Bku",        # Lily: cool, low, elegant
    "tsubaki": "cgSgspJ2msm6clMCkdW9",    # Jessica: loud, fiery, playful
    "nagisa": "EXAVITQu4vr4xnSDxMaL",     # Sarah: soft and sweet (until she isn't)
    "gouda": "N2lVS1w4EtoT3dr4eOWO",      # Callum: the boys' gang leader
    "taichi": "IKne3meq5aSn9XLyUdCD",     # Charlie: Minato's cheerful best friend
    "koharu": "FGY2WhTYpPnrIDTdsKH5",     # Laura: the little girl Minato saves
    "nurse": "XrExE9yKIg1WjnnlVkGX",      # Matilda
    "lily": "XrExE9yKIg1WjnnlVkGX",       # Matilda: a Black Lilies girl
    "fang": "FGY2WhTYpPnrIDTdsKH5",       # Laura: a Red Fangs girl
    "hotaru": "Xb7hH8MSUJpSbSDYk0k2",     # Alice: the transfer student (episode 2 door)
    "teacher": "onwK4e9ZLuTAKqWW03F9",    # Daniel: the professor
    "host": "vGQNBgLaiM3EdZtxIiuY",       # Aerisita (ElevenLabs voice library): the outro host
}
MALE = ["minato", "gouda", "taichi", "teacher"]
FEMALE = ["rin", "tsubaki", "nagisa", "koharu", "nurse", "lily", "fang", "hotaru", "host"]
# Local placeholder voices (Kokoro), used only if ElevenLabs can't voice a line.
KOKORO = {"narrator": "am_michael", "minato": "am_michael", "rin": "bf_emma", "tsubaki": "af_bella",
          "nagisa": "af_nicole", "gouda": "bm_lewis", "taichi": "am_puck", "koharu": "af_sky", "nurse": "bf_isabella",
          "lily": "bf_isabella", "fang": "af_sky", "hotaru": "bf_alice", "teacher": "am_eric", "host": "af_sky"}


def L(who, text, tone=None):
    return [who, text, {"tone": tone}] if tone else [who, text]


def S(image, *lines, pos=None):
    """One panel. pos="rin:l,tsubaki:r" puts those speakers' bubbles on that side (default: bottom centre)."""
    lines = [l if isinstance(l, list) else L(*l) for l in lines]
    sc = {"image": image.format(**C, **P, LILIES=LILIES, FANGS=FANGS) + ", " + STYLE,
          "lines": [list(l) for l in lines],
          "refs": sorted({REFS[k] for k in re.findall(r"\{(\w+)\}", image) if k in REFS})}
    if pos:
        sc["pos"] = dict(p.split(":") for p in pos.split(","))
    return sc


scenes = [
    # ---- Cold open: the rooftop ----
    S("exactly three people: {RIN} and {TSUBAKI} standing face to face and glaring, with {MINATO_CAST} squeezed "
      "between them, his right forearm in a white cast bent across the front of his chest, held in a white sling "
      "hanging from his neck, Rin and Tsubaki not touching him, {ROOF}",
      L("tsubaki", "Back off, Kurosawa. I saw him first.", "fierce, grinning"),
      L("rin", "You saw him first? You knocked him down a riverbank.", "cold, dry")),
    S("only one person: close-up of {TSUBAKI} blushing furiously and pointing, {ROOF}",
      L("tsubaki", "That was YOUR gang's fault!", "flustered, loud")),
    S("only one person: close-up of {MINATO_HURT} with a nervous smile and a comic sweat drop, {ROOF}",
      L("minato", "Um... can I say something?", "nervous")),
    S("{RIN} and {TSUBAKI} both turning to shout at {MINATO_HURT} at the same time, comic anime style, {ROOF}",
      L("rin", "No.", "flat"),
      L("tsubaki", "NO!", "loud")),
    S("{RIN} gently taking the left hand of {MINATO_HURT}, looking him straight in the eyes with a faint blush, {ROOF}",
      L("rin", "Minato. I'm only going to say this once.", "quiet, serious")),
    S("{TSUBAKI} grabbing the sleeve of {MINATO_HURT}, red-faced but determined, {ROOF}",
      L("tsubaki", "Don't you dare say it before me!", "panicked, loud")),
    S("{RIN} and {TSUBAKI} both leaning toward the viewer with flushed faces, the sunset behind them, {ROOF}",
      L("rin", "Choose, Minato.", "soft, intense"),
      L("tsubaki", "Me... or her!", "shouting, shaking")),
    S("only one person: {MINATO_HURT} looking up at the orange sky with a dazed face, {ROOF}",
      L("minato", "Two weeks ago, I was the most ordinary guy in Japan. Then I took a shortcut home.",
        "thinking, under his breath, wry")),

    # ---- The shortcut ----
    S("{MINATO} and {TAICHI} walking out of the campus gate together, {GATE}",
      (N, "Two weeks earlier.", "hushed"),
      L("taichi", "Minato! You're not taking the river path home, right?", "worried")),
    S("only one person: {TAICHI} whispering with wide scared eyes, one hand beside his mouth, {GATE}",
      L("taichi", "Fridays at the river belong to the Black Lilies and the Red Fangs. The two scariest girl gangs "
        "in the city!", "whispering, scared")),
    S("only one person: {MINATO} reading a supermarket flyer with a calm serious face, {GATE}",
      L("minato", "The supermarket sale ends at five. Eggs, ninety-eight yen.", "flat, serious"),
      L("taichi", "You'd die for eggs?!", "shocked")),
    S("only one person: {MINATO} walking alone along the top of the riverbank with his hands in his pockets, {RIVER}",
      L("minato", "I live alone. My parents work overseas. Cheap eggs are a matter of survival.",
        "thinking, under his breath, deadpan")),
    S("wide view of two groups of delinquent young women facing each other on the riverbank under the bridge: "
      "on the left {LILIES}, on the right {FANGS}, {RIVER}",
      L("minato", "...Oh no.", "thinking, under his breath, dread")),
    S("only one person: {RIN} standing in front of her gang, her coat blowing in the wind, cold eyes, {RIVER}",
      L("rin", "Hino. You're late again.", "cold, calm")),
    S("only one person: {TSUBAKI} cracking her knuckles with a fanged grin, {RIVER}",
      L("tsubaki", "Fashionably late, Kurosawa! Something you'd never understand, Miss Perfect.", "cocky, loud")),
    S("{RIN} and {TSUBAKI} face to face with their foreheads almost touching, glaring, sparks between their eyes, "
      "{RIVER}",
      L("rin", "This riverbank is ours.", "icy"),
      L("tsubaki", "Then come and take it!", "fierce")),
    S("a chaotic comic-style anime brawl between {LILIES} and {FANGS} on the riverbank, dust clouds, {RIVER}",
      L("lily", "Lilies, go!", "battle cry"),
      L("fang", "Fangs, don't lose!", "battle cry")),
    S("only one person: {KOHARU} running after a red ball into the middle of the brawl, {RIVER}",
      L("koharu", "My ball!", "innocent, cheerful")),
    S("close-up of a woman's hand in a black jacket sleeve throwing a brick down from a concrete bridge railing, "
      "her face hidden in shadow, sunset",
      L("minato", "Someone on the bridge... threw something!", "thinking, alarmed")),
    S("only one person: {MINATO} sprinting down the grassy riverbank slope with a desperate face, {RIVER}",
      L("minato", "Look out!", "shouting")),
    S("{MINATO} hugging {KOHARU} to shield her as a brick hits the back of his head, both tumbling down the grassy "
      "slope, dramatic, {RIVER}",
      L("minato", "Gh—!", "pained grunt")),
    S("only one person: {MINATO} lying on the grass at the bottom of the slope, eyes half closed, clutching his right "
      "arm in pain, a small cut on his forehead, {RIVER}",
      L("koharu", "Big brother! Big brother!", "crying")),
    S("{RIN} and {TSUBAKI} frozen in the middle of the fight, staring in shock, {RIVER}",
      L("rin", "...A civilian.", "shocked whisper"),
      L("tsubaki", "Hey! HEY! Is he breathing?!", "panicked")),
    S("{RIN} and {TSUBAKI} kneeling on either side of {MINATO}, who lies on the grass, {RIVER}",
      L("rin", "Don't move him. Call an ambulance. Now!", "sharp, commanding"),
      L("tsubaki", "I'm calling! I'm calling!", "frantic")),
    S("only one person: {TSUBAKI} glaring up toward the bridge, furious, {RIVER}",
      L("tsubaki", "That brick came from the bridge. Your people were up there, Kurosawa!", "furious")),
    S("only one person: {RIN} with a cold furious face, {RIVER}",
      L("rin", "My people don't throw bricks at children.", "icy, dangerous")),
    S("blurry first-person view looking up at two girls' faces leaning over the viewer against an orange sunset sky, "
      "one with a long black ponytail and one with long blonde hair, dreamy and out of focus",
      L("minato", "Two angry angels... arguing... about me...", "thinking, fading, weak")),

    # ---- The hospital ----
    S("only one person: {MINATO_PJ} waking up in a hospital bed, dazed, {HOSP}",
      L("minato", "...White ceiling. Hospital?", "weak, groggy")),
    S("{RIN} asleep on a chair on the left of a hospital bed and {TSUBAKI} asleep on a chair on the right, both with "
      "their arms crossed, while {MINATO_PJ} sits up in the bed between them, staring, {HOSP}",
      L("minato", "Why are the two scariest girls in the city asleep next to my bed?!", "thinking, panicking")),
    S("exactly three people: {RIN} on the left of the bed and {TSUBAKI} on the right of the bed, both waking up at the "
      "same moment and leaning toward {MINATO_PJ} in the middle, {HOSP}",
      L("rin", "You're awake.", "relieved, quiet"),
      L("tsubaki", "You're awake!", "loud, relieved")),
    S("only one person: {KOHARU} shyly holding up a crayon drawing of a boy in a superhero cape, {HOSP}",
      L("koharu", "Thank you for saving me, big brother! I drew you as a superhero!", "cheerful, shy")),
    S("only one person: {MINATO_PJ} smiling softly, {HOSP}",
      L("minato", "A superhero with a broken arm and five stitches. Very cool.", "gentle, self-mocking")),
    S("only one person: a kind middle-aged Japanese nurse holding a clipboard, {HOSP}",
      L("nurse", "He'll need help for about a month. Is there family who can look after him?", "professional, kind")),
    S("only one person: {MINATO_PJ} scratching his cheek awkwardly with his left hand, {HOSP}",
      L("minato", "Um, my parents are in Singapore. I'll manage.", "awkward")),
    S("{RIN} and {TSUBAKI} standing up at the same time with determined faces, {HOSP}",
      L("rin", "I'll take responsibility.", "firm"),
      L("tsubaki", "No, I'LL take responsibility!", "loud")),
    S("{RIN} and {TSUBAKI} glaring at each other with sparks between their eyes, comic style, {HOSP}",
      L("rin", "My gang's fight. My responsibility.", "cold"),
      L("tsubaki", "It was my gang's fight too, genius!", "snapping")),
    S("{TSUBAKI} with her hands on her hips and a smug grin, leaning over {RIN}, who glares back, comic style, {HOSP}",
      L("tsubaki", "Besides, a patient needs a soft, cuddly nurse. Sorry, Kurosawa. You're more of an ironing board.",
        "smug, teasing"),
      L("rin", "...I will end you.", "murderous whisper")),
    S("only one person: {MINATO_PJ} with a blank shocked face and a comic sweat drop, {HOSP}",
      L("minato", "Nobody asked me.", "thinking, deadpan")),
    S("{RIN} holding out a plate of apple slices cut into little rabbit shapes, looking away, {HOSP}",
      L("rin", "Apple. Cut into rabbits. Eat.", "curt, a little shy")),
    S("{TSUBAKI} dumping a huge plastic bag of convenience store snacks and comic books onto the hospital bed, "
      "grinning, {HOSP}",
      L("tsubaki", "Forget rabbits! Fried chicken, pudding, and the newest volume of everything!", "excited, proud")),
    S("only one person: {MINATO_PJ} holding an apple rabbit in one hand and a fried chicken stick in the other, "
      "overwhelmed but smiling, {HOSP}",
      L("minato", "...Best hospital stay of my life.", "thinking, happy")),

    # ---- Two nurses ----
    S("only one person: {RIN} standing at the bottom of the stairs with her arms crossed, holding a backpack, {APT}",
      L("rin", "Good morning. I'm carrying your bag. Don't argue.", "flat, firm")),
    S("{TSUBAKI} running around the corner and freezing at the sight of {RIN}, {APT}",
      L("tsubaki", "Kurosawa?! Mornings are MY shift!", "outraged"),
      L("rin", "Since when?", "cold")),
    S("exactly three people: {RIN} and {TSUBAKI} each pulling one strap of the same backpack in a tug of war while {MINATO_HURT} watches "
      "helplessly, {APT}",
      L("minato", "Please don't rip my only bag.", "tired, pleading")),
    S("{MINATO_HURT} walking through the campus gate between {RIN} and {TSUBAKI}, other students backing away in "
      "terror, {GATE}",
      L("taichi", "Minato... why are the Black Lily and the Red Fang walking you to campus?!", "terrified whisper")),
    S("only one person: {TAICHI} fainting backward with blank white eyes, comic style, {GATE}",
      L("taichi", "I'm writing my will.", "faint, comic")),
    S("only one person: {MINATO_HURT} sitting in a lecture hall while all the other students stare at him in fear from a "
      "distance, {CLASS}",
      L("minato", "Overnight, I became the most feared guy on campus. I did nothing.", "thinking, deadpan")),
    S("only one person: {TSUBAKI} in an apron in a tiny kitchen, black smoke billowing from a pot, coughing, {KITCHEN}",
      L("tsubaki", "It's FINE! Curry is supposed to be smoky!", "coughing, defensive")),
    S("only one person: {RIN} in an apron neatly arranging a beautiful lunch box, calm, {KITCHEN}",
      L("rin", "Rice, grilled salmon, rolled omelet. Balanced. Correct.", "calm, smug")),
    S("exactly three people: {MINATO_HOME} sitting at a low table with a plate of very dark curry and a perfect lunch box "
      "in front of him, {RIN} kneeling on the left and {TSUBAKI} kneeling on the right, both watching him intensely, "
      "{ROOM}",
      L("rin", "Choose.", "intense"),
      L("tsubaki", "Eat mine first!", "intense")),
    S("only one person: {MINATO_HOME} tasting a spoonful of dark curry, his eyes widening in surprise, {ROOM}",
      L("minato", "...Wait. This is incredible.", "shocked")),
    S("only one person: {TSUBAKI} blushing and looking away, rubbing her nose, {ROOM}",
      L("tsubaki", "Heh. My little brothers eat it every day. It just... looks bad.", "embarrassed, proud")),
    S("only one person: {MINATO_HOME} biting a piece of rolled omelet with chopsticks in his left hand, a confused "
      "face, {ROOM}",
      L("minato", "And this omelet is... very salty. Like, ocean salty.", "careful, polite")),
    S("only one person: close-up of {RIN} frozen, her cool face cracking into embarrassment, a soft pink blush, a comic sweat drop, clean face, {ROOM}",
      L("rin", "...The jar said sugar.", "quiet, mortified"),
      L("tsubaki", "PFFT! Miss Perfect can't cook!", "laughing loud")),
    S("exactly three people: {RIN} on the left and {TSUBAKI} on the right, each holding out a spoon toward "
      "{MINATO_HOME} in the middle at the same time, {ROOM}",
      L("tsubaki", "Say aah!", "sing-song"),
      L("rin", "He can only use his left hand. Say aah.", "flat, competitive")),
    S("only one person: {MINATO_HOME} red-faced with two spoons in front of his face, a comic sweat drop, {ROOM}",
      L("minato", "The luckiest... and most terrified... man alive.", "thinking, flustered")),
    S("{RIN} teaching {MINATO_HOME} at the low table, pointing at a textbook with a pen, {ROOM}",
      L("rin", "You missed four days of class. Page eighty. Focus.", "strict")),
    S("{TSUBAKI} lying on her stomach on the tatami floor, solving math problems fast, with {RIN} watching, {ROOM}",
      L("tsubaki", "Ugh, you're explaining it wrong. It's x equals seven. Obviously.", "bored, smug"),
      L("rin", "...It is seven.", "annoyed")),
    S("only one person: {MINATO_HOME} looking from one side to the other with a curious face, {ROOM}",
      L("minato", "You two are weirdly in sync for people who hate each other.", "curious")),
    S("{RIN} and {TSUBAKI} turning their faces away from each other with their arms crossed, {ROOM}",
      L("rin", "We are not.", "sharp"),
      L("tsubaki", "Are NOT!", "sharp")),

    # ---- Night talks ----
    S("only one person: {TSUBAKI} sitting alone on the stairs, hugging her knees, a sad guilty face looking down, tears in her eyes, no smile, {STAIRS}",
      L("tsubaki", "It's my fault you got hurt. If I hadn't called that fight...", "shaky, guilty")),
    S("{MINATO_HOME} sitting down next to {TSUBAKI} on the stairs with a soft smile, {STAIRS}",
      L("minato", "Koharu's fine. If I had to choose again, I'd jump again.", "gentle")),
    S("only one person: close-up of {TSUBAKI} looking up at him, cheeks pink, eyes shining, {STAIRS}",
      L("tsubaki", "...You're an idiot, you know that?", "soft, choked"),
      L("tsubaki", "A nice idiot.", "whisper")),
    S("only one person: {RIN} standing on a dark apartment balcony at night, holding up half of a broken metal heart "
      "charm on a string, moonlight",
      L("minato", "Rin? What's that?", "curious, quiet")),
    S("only one person: close-up of {RIN} closing her hand around the half-heart charm, a sad look, moonlight",
      L("rin", "Half of something. The other half belongs to a traitor.", "cold, hurt")),
    S("close-up of half of a metal heart charm hanging from a red handbag on a tatami floor, warm evening light",
      L("minato", "Tsubaki's bag has the other half.", "thinking, stunned")),

    # ---- Eight years ago ----
    S("{RIN_CHILD} and {TSUBAKI_CHILD} bowing to each other and grinning, {DOJO}",
      (N, "Eight years ago.", "soft"),
      L("tsubaki", "Rin-chan! Let's both become champions! Promise!", "childlike, bright")),
    S("{RIN_CHILD} and {TSUBAKI_CHILD} laughing and holding up two halves of a metal heart charm that fit together, "
      "{DOJO}",
      L("rin", "Promise. Best friends forever, Tsubaki.", "childlike, warm")),
    S("only one person: {NAGISA_CHILD} peeking from behind a sliding door of the dojo with an admiring look, {DOJO}",
      L("nagisa", "Rin-senpai is so cool...", "childlike, dreamy")),
    S("only one person: {RIN_CHILD} reading a folded handwritten letter with tears falling, {DOJO}",
      L("rin", "'You were only ever a burden. Don't come to the tournament. Tsubaki.'", "reading, breaking")),
    S("only one person: {TSUBAKI_CHILD} reading a folded handwritten letter in the rain, shocked and crying, outside "
      "an old wooden dojo",
      L("tsubaki", "'I don't need a friend like you anymore. Rin.'", "reading, shaking")),
    S("{RIN_CHILD} and {TSUBAKI_CHILD} walking away from each other in opposite directions in the rain, their backs "
      "turned, an old wooden dojo behind them",
      L("minato", "And after that, they only ever spoke with their fists.", "thinking, sad")),

    # ---- The letters ----
    S("{MINATO_HOME} sitting at the low table with {RIN} on the left and {TSUBAKI} on the right, both refusing to "
      "look at each other, {ROOM}",
      L("minato", "Stupid question. Did either of you actually write those letters?", "careful")),
    S("{RIN} and {TSUBAKI} slowly turning to look at each other, shocked, {ROOM}",
      L("rin", "...No.", "stunned whisper"),
      L("tsubaki", "...No?!", "stunned")),
    S("only one person: close-up of {TSUBAKI} trembling with wide eyes, {ROOM}",
      L("tsubaki", "But it was your handwriting! Neat, with that little curl on the R!", "disbelief")),
    S("only one person: close-up of {RIN} with her hand over her mouth, {ROOM}",
      L("rin", "Anyone could copy that curl. Who gave you that letter?", "quiet, shaking")),
    S("{RIN} and {TSUBAKI} staring at each other with dawning horror, {ROOM}",
      L("tsubaki", "...Little Nagisa from the dojo. She said you asked her to.", "slow realization"),
      L("rin", "She told me the same thing.", "barely a whisper")),
    S("only one person: {RIN} standing up abruptly and grabbing her coat, a tense pale face, {ROOM}",
      L("rin", "Nagisa has been my vice-captain for eight years. She'd never... There has to be a mistake.",
        "denial, tense")),
    S("only one person: {MINATO_HOME} looking down at his cast and frowning, {ROOM}",
      L("minato", "The hand on the bridge had a black sleeve. The Lilies' jackets. And something flashed in the sun... "
        "like glasses.", "thinking, uneasy")),

    # ---- The festival ----
    S("{RIN_YUKATA} and {TSUBAKI_YUKATA} standing side by side, blushing and looking away from each other, {FESTIVAL}",
      L("tsubaki", "Don't get the wrong idea! You need a bodyguard!", "flustered"),
      L("rin", "Two bodyguards. Obviously.", "flustered, cool")),
    S("only one person: {TSUBAKI_YUKATA} posing with a smug wink, {FESTIVAL}",
      L("tsubaki", "Admit it, Kurosawa. Some of us just fill out a yukata better.", "smug, teasing"),
      L("rin", "Yukata are designed for a slim figure. Look it up.", "cold, offended")),
    S("only one person: {MINATO_YUKATA} staring with his mouth open and a red face, {FESTIVAL}",
      L("minato", "...Wow.", "thinking, dazed")),
    S("{RIN_YUKATA} and {TSUBAKI_YUKATA} crouching side by side at a goldfish scooping stall, competing fiercely, "
      "{FESTIVAL}",
      L("tsubaki", "Five goldfish! Beat that!", "competitive"),
      L("rin", "Six.", "calm, smug")),
    S("exactly three people: {MINATO_YUKATA} aiming a cork gun away from them toward a shooting gallery stall on the left with his left hand, while {RIN_YUKATA} and "
      "{TSUBAKI_YUKATA} cheer behind him, {FESTIVAL}",
      L("rin", "Left hand. Steady. Breathe out.", "coaching"),
      L("tsubaki", "Just SHOOT it!", "impatient")),
    S("only one person: {MINATO_YUKATA} holding up two little plush keychains, a white lily and a red camellia, "
      "smiling, {FESTIVAL}",
      L("minato", "One for each of you. Now you match.", "cheerful, teasing")),
    S("{RIN_YUKATA} and {TSUBAKI_YUKATA} each holding a little plush keychain, blushing, not looking at each other, "
      "{FESTIVAL}",
      L("tsubaki", "...Fine. Just this once.", "mumbling"),
      L("rin", "...Thank you, Minato.", "soft")),
    S("only one person: {NAGISA} standing alone far away in the festival crowd, her glasses glinting, a cold blank "
      "face, {FESTIVAL}",
      L("nagisa", "Rin-senpai... smiling at HER again?", "whisper, cold")),
    S("only one person: {NAGISA} talking on her phone in a dark alley behind the festival stalls, a cold face, night",
      L("nagisa", "Gouda-san? Tomorrow night. The old harbor warehouse. Bring everyone.", "sweet voice, cold")),
    S("{MINATO_YUKATA} sitting on the grass between {RIN_YUKATA} and {TSUBAKI_YUKATA}, watching fireworks, {HILL}",
      L("tsubaki", "Hey, Minato... after your arm heals... can I still come over?", "quiet, shy")),
    S("only one person: close-up of {RIN_YUKATA} lit by the fireworks, gazing at the viewer, {HILL}",
      L("rin", "Minato. There's something I want to tell you.", "quiet, nervous")),
    S("{RIN_YUKATA} and {TSUBAKI_YUKATA} both turning toward the viewer at the same moment, blushing, fireworks "
      "reflected in their eyes, {HILL}",
      L("rin", "I...", "nervous"),
      L("tsubaki", "I...!", "nervous")),
    S("a huge firework exploding across the whole night sky above the town, {HILL}",
      L("minato", "WHAT? Sorry, the fireworks! What did you say?!", "shouting over noise")),
    S("{RIN_YUKATA} and {TSUBAKI_YUKATA} both hiding their faces in their hands, red to the ears, comic style, {HILL}",
      L("rin", "...Nothing.", "mortified"),
      L("tsubaki", "NOTHING!", "mortified, loud")),

    # ---- The trap ----
    S("close-up of a smartphone glowing in a hand in a dark room, a new message on the screen",
      L("minato", "A message from Rin. 'Come to the old harbor warehouse. Alone. Seven p.m.'", "reading, puzzled")),
    S("only one person: {MINATO_HOME} frowning at his phone at night, {ROOM}",
      L("minato", "Rin never writes 'seven p.m.' She writes 'nineteen hundred'. Like a general.",
        "thinking, suspicious")),
    S("only one person: {MINATO_HOME} typing on his phone with his left thumb at the front door at night, determined "
      "eyes",
      L("minato", "If it's a trap, whoever threw that brick will be there. Just in case... two messages.",
        "thinking, determined")),
    S("only one person: {MINATO_HOME} stepping cautiously into a dark warehouse, {WAREHOUSE}",
      L("minato", "Hello? Rin?", "cautious")),
    S("{GOUDA} and a crowd of delinquent boys stepping out of the shadows, grinning, {WAREHOUSE}",
      L("gouda", "So this is the famous boy. Doesn't look like much.", "mocking, low")),
    S("only one person: {NAGISA} stepping into the moonlight with a sweet smile, holding up a phone, {WAREHOUSE}",
      L("nagisa", "Sorry, Minato-kun. Rin-senpai's phone is so easy to borrow.", "sweet, eerie")),
    S("only one person: {MINATO_HOME} looking straight ahead calmly, {WAREHOUSE}",
      L("minato", "Round glasses. A black sleeve. It was you on the bridge.", "calm, cold")),
    S("only one person: close-up of {NAGISA} with a cracked smile and wide eyes behind her glasses, {WAREHOUSE}",
      L("nagisa", "That brick was supposed to start a real war. The Lilies and the Fangs destroy each other, and "
        "Gouda-san takes the riverbank. Then YOU got in the way.", "sweet, then cracking")),
    S("only one person: {MINATO_HOME} clenching his left fist, {WAREHOUSE}",
      L("minato", "And the letters eight years ago?", "quiet, angry")),
    S("only one person: {NAGISA} laughing with tears in her eyes, hugging herself, {WAREHOUSE}",
      L("nagisa", "Rin-senpai only ever looked at Tsubaki. So I made Tsubaki go away. Eight years, I was the only one "
        "beside her. And now she looks at YOU!", "laughing, crying, unhinged")),
    S("only one person: {GOUDA} cracking his knuckles and walking toward the viewer, {WAREHOUSE}",
      L("gouda", "Enough talk. Break his other arm and send both of them a photo.", "bored, menacing")),
    S("the big warehouse door bursting open, two young women standing as dark silhouettes in the moonlight: on the left a tall "
      "one with a long high ponytail and a long coat flowing like a cape, on the right one with long wavy hair down to her "
      "waist in a bomber jacket and jeans, {WAREHOUSE}",
      L("rin", "Touch him, and you won't have any arms left to break.", "ice cold")),
    S("{RIN} and {TSUBAKI} standing side by side in the doorway with {LILIES} and {FANGS} behind them, {WAREHOUSE}",
      L("tsubaki", "Nobody messes with our patient!", "fierce, grinning")),
    S("only one person: {NAGISA} pale and shaking, {WAREHOUSE}",
      L("nagisa", "H-how?! I took your phone!", "panicking")),
    S("only one person: {TSUBAKI} holding up her phone with a smirk, {WAREHOUSE}",
      L("tsubaki", "He texted me before he left. 'If I'm not back by eight, bring Rin.' So I called her. First time "
        "in eight years.", "smug, a little shy")),
    S("only one person: {RIN} looking ahead with heartbroken cold eyes, {WAREHOUSE}",
      L("rin", "I heard everything, Nagisa. The brick. The letters. All of it.", "quiet, devastated")),
    S("{RIN} and {TSUBAKI} standing back to back in fighting stances, surrounded by delinquent boys, {WAREHOUSE}",
      L("tsubaki", "Like old times, Rin-chan?", "grinning"),
      L("rin", "Don't slow me down, Tsubaki.", "small smile")),
    S("a dynamic comic-style anime fight, {RIN} and {TSUBAKI} knocking down a crowd of delinquent boys in a big dust "
      "cloud, {WAREHOUSE}",
      L("gouda", "What ARE these two?! Monsters?!", "panicking")),
    S("{GOUDA} grabbing {MINATO_HOME} by the collar from behind, {WAREHOUSE}",
      L("gouda", "Nobody move, or the boy gets it!", "desperate")),
    S("{MINATO_HOME} swinging his white plaster cast backward into the face of {GOUDA}, comic impact stars, "
      "{WAREHOUSE}",
      L("minato", "Sorry. My cast is very hard.", "deadpan")),
    S("police officers with flashlights rushing into the warehouse, {TAICHI} behind them waving his arms, {WAREHOUSE}",
      L("taichi", "He said if he ever texted me 'eggs', call the police! EGGS!", "panicked, proud")),
    S("only one person: {NAGISA} on her knees on the floor, crying, her glasses fallen beside her, {WAREHOUSE}",
      L("nagisa", "I just... wanted Rin-senpai to look at me.", "sobbing")),
    S("only one person: {RIN} kneeling down and looking at the viewer, sad but gentle, {WAREHOUSE}",
      L("rin", "I did look at you, Nagisa. Every day. As my friend. That's why this hurts.", "quiet, sad")),

    # ---- One month later ----
    S("{LILIES} and {FANGS} sitting together on picnic sheets on the riverbank, laughing and sharing food, {RIVER}",
      (N, "One month later.", "warm"),
      L("fang", "So the Lilies and the Fangs are allies now? Weird.", "surprised, cheerful")),
    S("{RIN} and {TSUBAKI} fitting their two halves of a metal heart charm together, smiling, {RIVER}",
      L("tsubaki", "Eight years late. But it still fits.", "soft, teary"),
      L("rin", "It always did.", "warm")),
    S("only one person: {MINATO} flexing his healed right arm with no cast, grinning, {RIVER}",
      L("minato", "And my cast is off! I'm free!", "happy")),
    S("{RIN} and {TSUBAKI} both turning toward the viewer at once with dangerous smiles, {RIVER}",
      L("rin", "Free?", "dangerous, sweet"),
      L("tsubaki", "Oh, you are NOT free.", "dangerous, playful")),

    # ---- The rooftop ----
    S("{RIN} and {TSUBAKI} standing on either side of {MINATO}, each holding one of his hands, {ROOF}",
      L("tsubaki", "No fireworks this time. No excuses.", "determined"),
      L("rin", "We agreed. We say it together.", "nervous, firm")),
    S("{RIN} and {TSUBAKI} both bowing their heads toward the viewer at the same time, blushing hard, {ROOF}",
      L("rin", "I love you, Minato.", "soft, sincere"),
      L("tsubaki", "I love you, you idiot!", "loud, sincere")),
    S("only one person: close-up of {MINATO} red to the ears with wide eyes, {ROOF}",
      L("minato", "...They both actually said it.", "thinking, panicking")),
    S("{RIN} and {TSUBAKI} leaning toward the viewer from both sides, the sunset behind them, {ROOF}",
      L("rin", "So. Choose, Minato.", "soft, intense"),
      L("tsubaki", "Me... or her!", "shaking, shouting")),
    S("only one person: {MINATO} taking a deep breath, about to answer, the sun behind him, {ROOF}",
      L("minato", "I...", "nervous breath")),

    # ---- Episode 2 door ----
    S("a lecture hall door opening, a tall young woman with long straight silver-white hair and a long purple coat standing in the doorway with "
      "bright light behind her, {CLASS}",
      L("teacher", "Everyone, a new transfer student is joining this seminar.", "dull, tired")),
    S("only one person: {HOTARU} smiling calmly at the front of the lecture hall, {CLASS}",
      L("hotaru", "Hotaru Shirasagi. I heard there's a guy here who made the Black Lily and the Red Fang fall in "
        "love.", "calm, amused")),
    S("only one person: {HOTARU} pointing straight at the viewer with a confident smile, {CLASS}",
      L("hotaru", "You. You're mine now.", "confident, playful")),
    S("only one person: {MINATO} with a horrified face and a huge comic sweat drop, {CLASS}",
      L("minato", "...Can I have my cast back?", "deadpan, horrified")),

    # ---- Ending ----
    S("only one person: {MINATO} looking at the viewer with a helpless smile, {ROOF}",
      L("minato", "Rin or Tsubaki? Help me. Tell me in the comments.", "intimate, direct")),

    # ---- Host outro ----
    S("close-up of {HOST} gasping with both hands on her cheeks, soft pink sparkly background",
      L("host", "NAGISA?! The sweet one with the glasses?! And Minato, you can't just say 'I' and stop!",
        "shocked, dramatic")),
    S("{HOST} pointing at the viewer with a cheerful wink, one eye fully closed, soft pink sparkly background",
      L("host", "Team Rin or Team Tsubaki? Tell me below! And for episode two, comment KENKA!", "energetic, playful")),
]

spec = {
    "title": "I Got Hurt in a War Between Two Girl Gang Leaders... Now They Both Want Me | Manga Dub",
    "character": "", "style": "",
    "width": 1920, "height": 1080, "title_card": False,
    "tts": "kokoro", "cast": KOKORO, "speed": 0.95, "scene_pad": 0.7,
    "emotive": {"engine": "eleven_v3", "cast": CAST, "skip": [], "fallback": True,
                "priority": ["narrator", "minato", "rin", "tsubaki", "nagisa", "gouda", "taichi", "koharu", "nurse",
                             "lily", "fang", "hotaru", "teacher"]},
    "caption": {"mode": "boxes", "font": "Comic Neue", "fonts_dir": "assets/fonts",
                # dialogue in oval bubbles: blue words for male speakers, pink for female ones
                "bubbles": {"male": MALE, "female": FEMALE}},
    "caption_speakers": ["narrator"],
    "images": {"provider": "local", "upscale": True},
    # Reference portraits: one per character (the childhood versions use the grown-up portrait).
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
