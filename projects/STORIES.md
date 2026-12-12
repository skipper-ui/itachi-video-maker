# Story record (everything made so far, for later episodes)

Each entry gives the premise, how the episode ended, the threads left open for a next episode, the comment keyword
viewers were asked for, and where the cast lives. **A next episode must reuse the same character descriptions
(the `C` dict in build.py), the same reference portraits (`output/.../refs/*.png`) and the same voices (`CAST` in
build.py)**, so the characters look and sound the same. Copy the old build.py as the starting point.

Channel: Manga Fever. Host/outro: Hana, voiced by Aerisita (`vGQNBgLaiM3EdZtxIiuY`). House style: projects/manga/STYLE.md.
Names already used for leads (avoid reusing them for new, unrelated leads): Haruto (twice: FURUSATO, KIZUNA),
Mio (twice: FURUSATO's sister, KIZUNA), Ren, Sota, Saki, Nanami, Hikari, Akari, Ji-ho, Yeon-ah, Mori (twice), Mom/Dad, Yui, Takeshi, Shun, Reiko, Kana, Chiyo, Hitomi, Sora, Natsu, Hina, Daiki, Yuto, Izumi, Shinji, Momo, Shion, Rei, Kaede, Kyoko, Tetsu, Minato, Rin, Tsubaki, Nagisa, Gouda, Taichi, Koharu, Hotaru, Kaito, Ayaka, Kimie, Sayuri, Sho, Kuroda, Tome, Sosuke, Nao, Karen, Junpei, Kinu, Yusei, Aoi, Setsuko, Shuji,
Hattori, Tamaki, Sumire, Takumi, Ruri, Seira, Kuga, Kyosuke, Shige, Fumi, Ryota, Misaki, Gozo, Daigo, Erika (twice: FURUSATO, MUKO),
and reserved by the YAKUSOKU draft: Riku, Ayame, Seiji, Onoda, Genzo.

---

## Up next
- **Rule from the channel owner (December 2026): the main female lead never gets the slicked-back low ponytail.**
  Give her loose hair, waves, a bob or a half-up style.
- **Rule from the channel owner (December 2026): the owner reviews the character portraits too.** After the
  reference portraits are drawn, send the owner a sheet of every character (name and options) and wait for their
  pick or changes BEFORE drawing any panels.
- **Rule from the channel owner (December 2026): check every panel for physical sense.** Nobody stands inside,
  on top of or grows out of a table; bodies sit or stand on the floor. FLUX does this in "close-up of X at the
  long table" boardroom shots, so for a lone standing person drop the table from the prompt (open floor by the
  window), and seat a lone sitting person in the chair at the head of the table, not floating mid-table. Also check one tool per hand (two brooms), exactly two hands per person, and eyes that match.
- **Rule from the channel owner (December 2026): reaction circles are a little bigger** (27% of the frame height
  across, was 21%) **and never cover a character's face.** make_video.py finds the faces first and slides each circle
  along its edge, or to the other edge, until it is clear through the whole camera move.
- **Rule from the channel owner (December 2026): the face inside a reaction circle is the whole face**, hair to chin
  with the mouth showing, never just the eyes. make_video.py crops 84% of the head-and-shoulders face picture from the
  top (it was 62%, which cut off mouths). Check the circles on the faces contact sheet before the render.
- **Rule from the channel owner (December 2026): clean up each episode once its video is approved.** Delete
  `rejected/` (panels and thumbnail drafts), shrink the panels back to 1024x576, and remove render leftovers
  (`*.react.png`, `*.mp4.key`, promo part files). Keep the master, the send video, the promo, the thumbnail and
  the voice files.
- **Rule from the channel owner (December 2026): nothing on a thumbnail covers a face: not bubbles, not name tags,
  not captions.** The thumb script saves `thumbnail-N_base.png` (the art before marks); run
  `~/.venvs/imagegen/bin/python tools/thumb_face_check.py BASE FINAL --out sheet.jpg` and fix every COVERED face
  before sending. Name tags say the relation the way the viewer would: SISTER-IN-LAW, FATHER-IN-LAW (not WIFE'S SISTER).
- **Rule from the channel owner (December 2026): description chapters list only the important moments** (about
  8 to 10 key turns: the hook, the twist, the betrayal, the reveal, the climax, the ending), not every section.
- **Rule from the channel owner (December 2026): never skip the review.** Review every panel first, redraw the bad
  ones, then send the owner the final panels (all of them, numbered, with their lines) and wait for their
  confirmation before the render.
- **Rule from the channel owner: every video has a male main lead.** Love stories should be spicy: twists, betrayal,
  jealousy (YouTube-safe, nothing explicit).
- **Rule: every video is about 15 minutes** (about 1,800 words, 220 lines, 150 panels; see STYLE.md "Length").
- **New model from the channel owner (after YOME): the AoHaru rom-com dub in projects/manga/REFERENCE.md.** A story
  with a soul (a moral choice in minute one, one theme, everyday details, cross-cutting, setups that pay off), scenes
  held as a few compositions with reaction circles, and about 15% narration in the lead's own voice (STYLE.md).
- Backups the channel owner picked earlier: PITCHES.md #20-#21 (two office queens, young stepmother vs. fiancée);
  #19 became YOME.
- Kept for later: YAKUSOKU spicy version (draft script in projects/manga/yakusoku/build.py) and SUPAI (PITCHES.md #15).

## YOME, episode 1 (manga dub, rom-com with a betrayal twist, male lead, ~12 min, narration only on 3 time cards)
`projects/manga/yome/`, art and voices in `output/manga/yome/` (refs/ holds the portraits). PITCHES.md #19. The last
video in the old style (one picture per line); the next one follows REFERENCE.md.
Title: "My Mother and My Fiancée Declared War... and Neither of Them Plays Fair"

- **Story:** Cold open at the engagement party: Setsuko and Aoi nose to nose with wine. Three months earlier: Yusei
  Takamine, heir to the Takamine Hotels, proposes to Aoi over her grandmother's beef stew in her tiny back-street
  restaurant. His mother Setsuko, "the Ice Queen of Ginza", is a widowed CEO who calls him at seven every morning.
  First dinner ("Eat mine first."), Setsuko comes to lunch and leaves an envelope "to disappear quietly". Cousin Shuji
  tells Aoi that Setsuko worked Yusei's father to death and gives Setsuko a photo of Aoi hugging "another man"; the
  building is bought with Setsuko's seal. Open war: champagne at the engagement party, the hat war into the villa
  pool, the slap at the dress fitting; Aoi leaves the ring. Hattori tells Yusei the truth (his father was ill two
  years; Shuji stamped the seal); Tamaki tells Setsuko the man is Aoi's brother Kenji. The two women meet at night:
  "Shuji." / "Shuji." At the hotel's fiftieth gala Setsuko names Shuji heir as bait; Aoi records him in the wine
  cellar and Hattori plays it on forty speakers. Police. Wedding day: the two women fight over salt in Aoi's kitchen.
- **Episode 2 door:** Aoi's mother Sumire arrives: Setsuko's old high-school rival ("Thirty years, and you still wear
  too much red.").
- **Keyword:** YOME. Promo: `promo.py`; chapter times: `chapters.py`; description: `description.md`; readable
  script: `SCRIPT.md`; character notes: `CHARACTERS.md`.
- **Cast and voices (ElevenLabs v3):** Yusei and the narration cards: Liam; Aoi: Sarah; Setsuko: Alice; Shuji: Will;
  Hattori: Bill; Tamaki: Laura; Sumire: Lily; guests: Daniel, Matilda; host: Hana (Aerisita).

## TONARI, episode 1 (manga dub, rom-com with a betrayal twist, male lead, ~13.4 min, narration only on 3 time cards)
`projects/manga/tonari/`, art and voices in `output/manga/tonari/` (refs/ holds the portraits). PITCHES.md #18.
Title: "My Ex-Fiancée Moved In Next Door... and My Wife Declared War"

- **Story:** Cold open: "Back off, he's my husband." Three years ago Sosuke Arima (29) waited at the altar until they
  turned off the lights; his bride Karen Shiraishi never came (one text, a plane to Paris). Now he's six months
  married to fiery, cute Nao (27, three-eyed pancakes). The new neighbor on the 30th floor, sharing their balcony wall,
  is Karen, with a strawberry shortcake: "I almost married him." The jealousy grows: the elevator whisper, balcony
  yoga war, the last strawberries, two lunches, sugar at midnight, "Prettier than me?", the anniversary dinner, the
  tower pool party (both women end up in the pool). Mrs. Kinu, the nosy neighbor, gets Karen talking: at 9:02 on the
  wedding morning she got "Don't come. I never loved you." from Sosuke's phone. At 9:02 best friend Junpei was holding
  his phone and deleted it; he's now sending Nao cut photos of Sosuke and Karen (taken with his spare key), because
  Karen turned him down in Paris. Nao, Sosuke and Karen trap him on the roof; he confesses on Nao's phone; Sosuke takes
  back the key. Sosuke chooses Nao; Karen: "One day you'll be mine." The two women end chest to chest: "STAY OUT OF THIS!"
- **Ended on (episode 2 door):** Karen bought Sosuke's design company: "Good morning, Sosuke. Meet your new president."
  "...Nao is going to kill us both."
- **Rules for this one:** adult cast only (27-75). Outfits kept as drawn on the channel owner's call (Nao's
  off-shoulder sweater and shorts, the off-shoulder party dresses with Karen's slit, Karen's sleeveless yoga top, Nao
  on Sosuke's lap in panel 87); don't "fix" them. No kisses; Sosuke stays loyal to Nao. Panel 192 (chest-to-chest
  standoff) is hand-made (a FLUX edit plus a warp) and can't be redrawn from its prompt.
- **Keyword:** TONARI. Promo: `promo.py`; thumbnail options: `thumb_options.py`; description: `description.md`;
  chapter times: `chapters.py`; readable script: `SCRIPT.md`; character notes: `CHARACTERS.md`.
- **Cast and voices (ElevenLabs v3):** Sosuke and the 3 narration cards: Eric; Nao: Jessica; Karen: Lily; Junpei:
  Chris; Mrs. Kinu: Grandma; officiant/party guest: Daniel; party guest/office worker: Laura; host: Hana (Aerisita).

## KAKINE, episode 1 (manga dub, romance with a betrayal twist, male lead, ~13.5 min, narration only on 3 time cards)
`projects/manga/kakine/`, art and voices in `output/manga/kakine/` (refs/ holds the portraits). The channel owner's own
premise. Title: "Our Mothers Are Sworn Enemies... Now My Best Friend Is Engaged to the Girl I Love"

- **Story:** Cold open: Sayuri announces Ayaka's engagement to Sho; Kaito climbs the wall into the party; "Kaito...
  you're late." Kaito Saionji and Ayaka Tojo grew up in mansions side by side; a gap in the camellia hedge (one cookie
  a day toll), a camellia ring. At 17 the mothers caught them; the hedge became a concrete wall and Ayaka went to
  London. Seven years later: sketchbook pages in the windows, the half-burned greenhouse. The mothers' war (cars nose
  to nose for forty minutes, the 50-million-yen camellia painting, the higher wall, floodlights). Sayuri engages
  Ayaka to Sho, Kaito's best friend. Tome shows Kaito a photo: the mothers were best friends at 17. Twenty-five years
  ago Mr. Kuroda, lawyer to both families, brought Kimie photos of her husband with Sayuri at a hotel and Sayuri a
  forged cheque. The banner in the late father's study: "Happy twentieth, Kimie. From your two best friends." Ayaka
  records Kuroda and Sho ("her shares come under our management"; Sho told the mothers about the gap at 17). At the
  party the mothers face off, the banner and recording come out, both splash their drinks on Kuroda; arrested. The
  wall comes down, the mothers plant a new hedge, Kaito proposes at the new gap: "We'll make room."
- **Ended on (episode 2 door):** Kuroda from the police car: "Ask your mothers who burned the old greenhouse."
- **Rules for this one:** adult romance (24-25), children only in the flashback; Sayuri's cleavage kept as drawn (the
  channel owner's call); no kisses. Speech bubbles placed automatically in the emptiest corner (first video with it).
- **Keyword:** KAKINE. Promo: `promo.py`; thumbnail: `thumbnail.py`; description: `description.md`; chapter times:
  `chapters.py`; readable script: `SCRIPT.md`; character notes: `CHARACTERS.md`.
- **Cast and voices (ElevenLabs v3):** Kaito and the 3 narration cards: Will; Ayaka: Sarah; Kimie: Alice; Sayuri:
  Lily; Sho: Chris; Kuroda: George; Tome: Grandma; host: Hana (Aerisita).

## KENKA, episode 1 (manga dub, rom-com with a betrayal twist, male lead, ~11 min, narration only on 3 time cards)
`projects/manga/kenka/`, art and voices in `output/manga/kenka/` (refs/ holds the portraits). The channel owner's own
premise. Title: "I Got Caught in a War Between Two Girl Gang Leaders... Now They Both Want Me"

- **Story:** Cold open on the university rooftop: Rin and Tsubaki face to face, Minato (arm in a cast) between them:
  "Choose, Minato." Earlier: Minato Aizawa (20, lives alone) takes the riverbank shortcut for cheap eggs and walks into
  the Friday fight between Rin Kurosawa's Black Lilies and Tsubaki Hino's Red Fangs. A brick thrown from the bridge;
  he shields little Koharu and breaks his right arm. Both leaders insist on nursing him for a month, arguing the whole
  time (bag tug-of-war, burnt-looking curry that tastes amazing vs. a perfect bento with salt for sugar, two spoons at
  once). Each has half of the same heart charm: best friends at a karate dojo until, eight years ago, each got a
  letter "from the other" ending it. Neither wrote it; both were delivered by little Nagisa, now Rin's sweet
  vice-captain. Summer festival: both almost confess, the fireworks drown it out. Twist: Nagisa forged the letters
  (she wanted Rin to herself), threw the brick for the boys' gang leader Gouda, and lures Minato to a harbor warehouse
  with Rin's phone. Minato saw through it and texted Tsubaki ("bring Rin") and Taichi ("eggs" = call the police).
  Rin and Tsubaki fight back to back for the first time in eight years. One month later the gangs are allies, the
  charm is whole, and on the rooftop both confess at once: "Me... or her!"
- **Ended on (episode 2 door):** transfer student Hotaru, leader of the strongest gang in the next district (silver-white
  hair, purple coat): "You're mine now."
- **Rules for this one:** university setting, adult cast (Minato, Rin, Tsubaki 20; Nagisa 19; Gouda 22; Koharu 7).
  Tsubaki is curvier, used only for light jokes; her tops and yukata are always high-necked and fully covering. No kisses.
- **Keyword:** KENKA. Promo: `promo.py`; thumbnail: `thumbnail.py`; description: `description.md`; chapter times:
  `chapters.py`; readable script: `SCRIPT.md`; character notes: `CHARACTERS.md`.
- **Cast and voices (ElevenLabs v3):** Minato and the 3 narration cards: Liam; Rin: Lily; Tsubaki: Jessica; Nagisa:
  Sarah; Gouda: Callum; Taichi: Charlie; Koharu/Red Fang: Laura; nurse/Black Lily: Matilda; Hotaru: Alice; teacher:
  Daniel; host: Hana (Aerisita). Character keys in build.py: MINATO, MINATO_HURT, MINATO_CAST, MINATO_PJ, MINATO_HOME,
  MINATO_YUKATA, RIN, RIN_YUKATA, TSUBAKI, TSUBAKI_YUKATA, NAGISA, plus the rest in `C`.

## FUTAGO, episode 1 (manga dub, betrayal/revenge, male lead, ~11 min, narration only on 3 time cards)
`projects/manga/futago/`, art and voices in `output/manga/futago/` (refs/ holds the portraits; Rei uses Shion's).
Title: "My Twin Brother Stole My Fiancée and My Name... So I Became Him"

- **Story:** Cold open: Shion Mikami (29) at the altar, wearing his twin Rei's earring and side part, marrying Kaede;
  she whispers "...Or should I call you Shion?" Three months earlier, on their engagement night at the family's
  cliff-top villa in a storm, Kaede poured a sleeping pill into his wine (Rei told her it was only so he could put
  Shion's seal on a share transfer, and showed her fake photos of Shion with other women); Rei pushed him off the
  cliff. Old fisherman Tetsu pulled him from the sea. Shion went back to the villa; Rei attacked him, the old railing
  broke and Rei fell (Tetsu saw it: self-defense). Shion took Rei's phone and became Rei. Stepmother Kyoko (raised the
  twins since they were nine) notices small things (no sugar in his tea). Kaede notices more (he says please to
  waiters, writes left-handed) and confesses to "Rei" in tears. Messages from "K" keep coming. At the wedding Kyoko
  objects ("That man is Shion! He murdered his brother!"); Shion texts K and Kyoko's purple handbag buzzes; Kaede
  plays Rei's voice memo of Kyoko planning the cliff (Rei's "insurance"). Kyoko arrested. Court: self-defense for
  Shion, suspended sentence for Kaede. On the cliff at sunset Shion drops Rei's earring into the sea and proposes
  ("Left hand it is").
- **Ended on (episode 2 door):** a little fishing-town hospital: a man wrapped in bandages, an earring hole in his
  left ear, whispers "...Shion." Rei may be alive.
- **Keyword:** FUTAGO. Promo: `promo.py`; thumbnail: `thumbnail.py`; description: `description.md`; chapter times:
  `chapters.py`; readable script: `SCRIPT.md` (made by tools/script_md.py).
- **Cast and voices (ElevenLabs v3):** Shion, Rei and the 3 narration cards: Chris; Kaede: Lily; Kyoko: Alice;
  Tetsu: Bill; officiant: Daniel; officer: Roger; guest: Will; guest2/nurse: Laura. Character keys in build.py:
  SHION (navy suit), SHION_HURT, SHION_COAT (long black coat), SHION_ASREI / REI (burgundy suit, side part, silver stud
  in left ear), SHION_TUX, SHION_CASUAL, REI_BLACK, REI_RAIN, KAEDE (black dress; blunt bangs, amber eyes),
  KAEDE_CASUAL (cream sweater), KAEDE_BRIDE, KYOKO (lavender kimono, silver-streaked bun, pearls), TETSU, HOST.

## MAWARU, episode 1 (manga dub, love story, male lead, cold open with no challenge intro)
`projects/manga/mawaru/`, art and voices in `output/manga/mawaru/` (refs/ holds the portraits).
Title: "Every Time She Said 'I Love You', the Day Restarted"

- **Story:** Yuto Hoshino (25, shy designer, glasses) lives Christmas Eve over and over: alarm at 7:00, the radio says
  "snow is expected tonight", coffee spilled at 9:05, the station tree changes colour at 8 p.m. Every time coworker
  Izumi Sakurai says "I love you" back, the world shatters and the day restarts. On loop 42 he reads her notebook:
  359 tally marks and "Tomorrow, Yuto dies. Again." She has been looping far longer: on her first December 24th he
  died in a fire at his old wooden building (3:12 a.m., an old heater; the stairs collapse at 3:20). The old shrine
  keeper's red charm: "One 'I love you' restarts the day. But it takes two to remember." Izumi tried to save him over
  three hundred times (fire department, alarm, keeping him away); tomorrow always took him (a car, the ice, the
  stairs), so she chose to live the same day with him forever. Yuto: "A day that never ends isn't a life. It's a
  beautiful cage." They don't say it that night; with her notes they face the fire together: Momo (6, neighbor) under
  her bed, the back window latch sticks ("Hit it twice!"), he jumps. December 25th: he wakes in hospital, she says
  "I love you" and nothing resets. Epilogue: her notebook is now a list of things they haven't done yet; he still
  makes her terrible coffee.
- **Ended on (episode 2 door):** the charm's twin half was taken fifty years ago: somewhere in the city someone has
  been living the same day for fifty years (an old man by a window, a calendar with one date circled).
- **Keyword:** MAWARU. Promo: `promo.py` (the cold open); thumbnail: `thumbnail.py`; description: `description.md`;
  chapter times: `chapters.py`. Text on notebook/clock panels fixed by hand: `fix08.py`, `fix117.py`, `fix87.py`, `fix_text.py`.
- **Cast and voices (ElevenLabs v3):** Yuto/narrator: Liam; Izumi: Sarah; Shinji: Will; Section Chief Kuroki: Callum;
  Momo: Jessica; Mrs. Ota: Laura; shrine keeper: Grandma Oxley; firefighter/radio: Daniel. Character keys in build.py:
  YUTO (beige cardigan), YUTO_COAT (navy duffle coat, gray scarf), YUTO_PJ, YUTO_HOSP, IZUMI (chestnut bob, red ribbon
  clip, cream turtleneck), IZUMI_COAT (camel coat, red scarf), SHINJI, BOSS, MOMO, OTA, GRANNY, FIREMAN. Places in `P`.

## 11:11, episode 1 (manga dub, ~16 min, "Try not to cry" challenge cut, series #3)
`projects/manga/1111/`, art and voices in `output/manga/1111/` (refs/ holds the portraits).
Title: "Try Not to Cry 😭 For a Year I Called My Dead Girlfriend's Phone... Then Someone Answered"

- **Story:** Sora Aoki's girlfriend Natsu Kanzaki died on Tanabata night a year ago: at 11:04 a truck ran a red light
  at the corner of her street while she ran to meet him with sunflowers; he was waiting on the river bridge with a
  ring to propose at 11:11. Her mother (flower shop owner) signed the organ donation papers, as Natsu's donor card asked.
  For a year Sora called her phone every night at 11:11 to hear her voicemail (recorded fourteen times) and paid her
  bill until his card expired. On day 342 Hina Mizuno answered ("...Please stop crying"): she had heard every message.
  She went silent; Sora found her room (302, Minami General Hospital, window facing the river bridge); Nurse Maeda let
  slip that Hina had a heart transplant on Tanabata night a year ago. Friend Daiki (buzz cut, orange bomber) warns him.
  Summer with Hina's list (bicycle, festival, fireworks); "It's eleven-eleven! Make a wish!" in Natsu's words; she
  lets him hear the heartbeat, then: "I'm not her." Mrs. Kanzaki refuses to meet her ("I couldn't blame the truck, so
  I blamed you"). Hina's body rejects the heart; Sora calls Mrs. Kanzaki; at 6 a.m. she comes, hand over Hina's heart:
  "There you are, Natsu." The rejection stops. On the roof Hina explains: a month before she first answered, an
  unmarked package came with Natsu's lost phone, the note "Answer it at eleven-eleven" and a voice memo Natsu
  recorded for "whoever gets my heart" ("make him wish at eleven-eleven"; "Sora... it's okay. Make a new wish").
  Sora breaks; "Sora. It's eleven-eleven." He makes a wish. A year on, they hang wishes at Tanabata; Hina calls him
  every night at 11:11: "Make a wish, Sora."
- **Ended on (episode 2 door):** who sent the phone? Mrs. Kanzaki swears she never found it; the hospital swears they
  never break the rules; the phone vanished the night Natsu died and turned up a year later in Hina's room.
- **Keyword:** ELEVEN. Promo: `promo.py`; challenge cut: `challenge.py`; thumbnail: `thumbnail.py`; description: `description.md`.
- **Cast and voices (ElevenLabs v3):** Sora/narrator: Eric; Natsu: Jessica; Hina: Matilda; Mrs. Kanzaki: Alice;
  Daiki: Charlie; Nurse Maeda: Laura. Character keys in build.py: SORA (26, messy hair, stubble, gray hoodie),
  SORA_PAST (24, white shirt, navy jacket), NATSU (light brown shoulder-length hair, orange flower clip, yellow
  cardigan), HINATA (Hina, long black hair, pale green cardigan over white dress), HINATA_HOSP (light blue gown),
  MOM (52, green flower-shop apron over beige sweater), DAIKI, NURSE. Places in the `P` dict.

## KOE, episode 1 (manga dub, ~17 min, "Try not to cry" challenge cut, series #2)
`projects/manga/koe/`, art and voices in `output/manga/koe/` (refs/ holds the portraits).
Title: "Try Not to Cry 😭 My Deaf Father Never Heard My Voice... But He Wrote Down Every Word I Ever Said"

- **Story:** Yui Sakuma's mother Hitomi left a note ("I'm sorry. I can't do this.") when Yui was one. Her deaf father
  Takeshi (stopped speaking aloud at ten after kids mocked his voice) raised her alone, cleaning offices at night, with
  upstairs neighbor Grandma Chiyo as "his ears"; a baby monitor wired to a lamp; a notebook for every word she said
  (first word "Papa", heard by Chiyo). Yui stopped signing at seven after a boy mocked him. At 16 he became the
  custodian at her high school (to see her while he still can); she told him "pretend you don't know me"; Kana and
  friends called him "Mister Goat"; he wrote "waved with my heart" for three years. He has retinitis pigmentosa,
  known for twenty years. Yui went to university in Tokyo, texted "OK." "Busy."; met Shun Takamiya (learned signs,
  says "potato" by mistake). Shun's mother Reiko looked down on Takeshi. The night before the wedding Yui finds 260
  notebooks and the eye clinic letter; Chiyo tells her he practiced speaking with his hand on her throat for five
  months ("Yu... i" took three weeks). Yui relearns sign overnight. At the wedding Reiko seats him by the kitchen; Yui
  moves him beside her and signs. He gives his first spoken speech in 46 years ("Y... Yui"; "your first word was
  Papa"; "thank you for letting me be your father"). Yui answers in sign and asks him to wave at her in front of
  everyone. Yui now keeps her own notebook.
- **Ended on (episode 2 door):** Reiko cried and walked out; in the corridor she held an old photo of two young women
  in front of a hospital, one holding newborn Yui: "Hitomi... your daughter grew up so beautifully. And I said
  nothing. For twenty-six years." "The young woman in that photo, holding the baby... was my mother. But that's
  another story." Open: how Reiko knew Hitomi, why Hitomi left, where Hitomi is now, why Reiko stayed silent;
  Takeshi's sight keeps fading.
- **Keyword:** KOE. Promo: `promo.py`; challenge cut: `challenge.py`; description: `description.md`.
- **Cast and voices (ElevenLabs v3):** Yui/narrator/teen Yui: Sarah; little Yui and the boy: Jessica; Takeshi signing
  and his notebook: Brian; Takeshi's real spoken voice (`dadvoice`): Bill; Chiyo: Grandma Oxley; Hitomi: Lily;
  Shun: Will; Reiko: Alice; Kana: Laura; MC: Daniel; guest: Roger. Character keys in build.py: DADYOUNG (30), DAD (46,
  gray custodian coverall, pencil behind ear, blue notebook), DAD_OLD / DAD_SUIT (56, glasses), YUICHILD (red cardigan),
  YUITEEN, YUI (cream sweater), YUI_DRESS, CHIYO, HITOMI, SHUN, SHUN_TUX, REIKO, REIKO_KIMONO, KANA.

## KIZUNA, episode 1 (manga dub, ~24 min, "Try not to cry" challenge cut)
`projects/manga/kizuna/`, art and voices in `output/manga/kizuna/` (refs/ holds the portraits).
Title: "Try Not to Cry 😭 My Brother Gave Up Everything to Raise Me... Not One Yen Reached Him"

- **Story:** Mio's parents die on her 6th birthday night; her 18-year-old brother Haruto refuses to send her to a
  facility, quits school two months before graduation and works three jobs (newspapers, warehouse, dishes at
  Gondo's ramen shop). He sells Dad's watch to pay her cram school. She gets a full scholarship, then a job at
  Stellaris. Kaname Saijo (head of overseas expansion) sends her to New York and promises her money reaches Haruto
  through a "family support program". Five years later the apartment is empty; Saijo claims Haruto gambled it all
  away. A child in Central Park reminds Mio who her brother is; she hires PI Kirishima.
- **The truth so far:** the account in Haruto's name was opened by someone else and emptied within a day of every
  transfer; Haruto never gambled; he was hit by a truck saving a child, couldn't afford surgery, now limps with a
  cane; lost his jobs; called Mio from the hospital (she hung up in under a minute); called her company from a pay
  phone and was told she'd asked not to be contacted by family; Gondo closed his shop; Haruto folds flyers, buys
  one strawberry cake every March 14 (her birthday). He left the riverside boarding house 3 days before Mio arrived,
  with a small bag and the rolled-up superhero drawing, leaving a note: "please don't tell my sister".
- **Ended on:** "Where is my brother now? Is he even alive? And where did five years of money go?"
  Mio: "Onii-chan. Wait for me. This time... I'll find you."
- **Open threads for episode 2:** find Haruto (where did he go with the drawing? the shrine charm from the airport?
  the stray cat? the cake on March 14); trace the money to Saijo (now Stellaris VP) and who blocked Haruto's call;
  Saijo must not know Mio is investigating ("I didn't tell Mr. Saijo"); Kirishima is still tracing.
  Promised payoff: Mio finds her brother, and the money thief is exposed.
- **Keyword:** ONII-CHAN. Promo: `promo.py`; challenge cut: `challenge.py`.
- **Cast and voices (ElevenLabs v3):** Mio/narrator: Matilda; little Mio: Jessica; Haruto: Chris; Saijo: Callum;
  Kirishima: Alice; Mrs. Tanaka (landlady): Grandma Oxley; Gondo: Bill; Mr. Mori (teacher): George; Aunt Yoko: Laura.
  Character keys in build.py: HARUTO (+ _SUIT, _HOME, _OLD variants), MIOCHILD, MIOTEEN, MIO (+ _EXEC, _PJ),
  SAIJO, KIRISHIMA, TANAKA, GONDO, MORI, AUNT. Mio always wears the small yellow star hair clip (his 100-yen gift).

## KIZUNA, episode 2 "ONII-CHAN" (manga dub, ~18 min, 145 panels)
`projects/manga/kizuna2/`, art and voices in `output/manga/kizuna2/`.
Title: "My Boss Swore My Brother Gambled Away All the Money I Sent Him! But on My Birthday I Found Him Alone With One Cake…[Manga Dub Part 2]"

- **Story:** cold open on stage (Saijo: "her brother is a gambler"; Haruto walks in). Mio finds the boarding house
  empty three days too late; the landlady saw a man in a suit tell Haruto his sister was ashamed of him and offer him
  money to leave (he refused). Kirishima traces the bank's contact number to Saijo's office. The hospital nurse:
  Haruto saved a girl from a truck, skipped surgery for a cane, asked every morning if anyone called; his late-night
  call to Mio lasted 47 seconds. The money went through Singapore into Saijo's horse-racing accounts (24 million
  yen). Nishino (Saijo's secretary) admits Saijo blocked Haruto's calls and hands over 58 letters she was told to
  shred. The net café (booth 17), the flyer workshop, Ueno station: Mio misses him by one train door. Their old town,
  the pawn shop (Mom's ring, kept for Mio's wedding), the bakery (one strawberry cake every year). March 14 at the
  shrine: the reunion; he finally eats the strawberry. Surgery; at the CEO announcement Mio, Kirishima and Nishino
  expose Saijo, who confesses; founder Amane fires him and returns every yen.
- **Ended on:** Haruto runs Gondo's reopened ramen shop with him, gets his high-school diploma, and comes home to
  Mio with no cane. **Episode 3 door:** a schoolgirl at the door with a letter: the child he saved from the truck
  has been looking for him too.
- **Keyword:** ONII-CHAN. Promo: `promo.py` (58.5 s, scenes 0-2, 4-7). Thumbnail: `thumb_aoharu.py`.
  Chapters: `chapters.py`. Description: `description.md`.
- **New cast:** nurse (Sarah), net café clerk (Liam), flyer foreman (Charlie), pawnbroker (Eric), baker,
  Nishino (secretary), Mr. Amane (founder), the girl at the door.

## HOSHIZORA (manga dub)
`projects/manga/hoshizora/`. Title: "My Bully Booked My Restaurant for Our Class Reunion... He Had No Idea I Was the Chef"
- **Story:** Ryuji bullied Sota ("Bento Boy") for three years; ten years later Ryuji books Hoshizora, Ginza's famous
  restaurant whose star chef is faceless, for the class reunion, to brag and close a deal. The chef is Sota.
- **Ended on:** Sota cooks every Sunday for one special guest, Nanami.
- **Open thread / keyword:** Sota and Nanami's Sunday dinner. **HOSHIZORA**.
- **Cast:** Sota (Eric), Ryuji (Callum), Mika (Jessica), Goro (Charlie), Nanami (Lily), Mr. Fujita (George),
  Chef Kuroda (Bill), Mom (Matilda), plus teen versions of the classmates.

## FUTARI (manga dub, ~17 min)
`projects/manga/futari/`. Title: "My Girlfriend Lied to Me, So I Disappeared... Then TWO of Her Showed Up"
- **Story:** Ren sees his girlfriend at the mall on another man's arm when she said she was at her parents'. He quits
  and hides on Grandma Fumi's orange farm on an island. Six months later she steps off the bus... twice: identical
  twins Hikari (shy) and Akari (bold).
- **Ended on:** "Hikari, or Akari? Who do you think I'll fall for?"
- **Open thread / keyword:** the twins make their move. **FUTARI**.
- **Cast:** Ren/narrator (Liam), Hikari (Sarah), Akari (Jessica), Kaito (Will), Daisuke (Charlie), Grandma Fumi (Grandma Oxley).
  One shared "twin" portrait for both sisters.

## FURUSATO (manga dub)
`projects/manga/furusato/`. Title: "My Best Friend Stole My Project, My Wife and My Job... So I Went Home and Built Something Better"
- **Story:** Haruto (a different Haruto) builds a rice cooker for a year; best friend Daichi presents it as his own,
  takes his wife Erika and frames him for leaking secrets. Fired, Haruto returns to the family workshop in the
  mountains and builds something better.
- **Open thread / keyword:** a Part 2 with Haruto and Saki. **FURUSATO**.
- **Cast:** Haruto/narrator (Liam), Daichi (Chris), Erika (Laura), Saki (Sarah), Okabe (Callum), Mio his sister (Jessica),
  Dad (Bill), Mom (Matilda), President Shiraishi (Brian), engineer (Will), Kitano (Roger), news anchor (Daniel).

## KEYHOLDER (manhwa style, ~16 min)
`projects/manhwa/keyholder/` (voices recorded in Speechma, see SPEECHMA.md). "The F-Rank Sealer Who Can Unlock Anything"
- **Story:** Seoul, ten years after the Gates. F-rank Sealer Yoon Ji-ho closes Gates after hunters clear them; his
  sister Ji-ah is ill. He turns out to be the Keyholder; Director Kwon (Hwarang Guild) manipulated Gates and is arrested.
- **Ended on:** "Four fragments of nine, Keyholder. There are other doors." Ji-ho starts a three-person guild with
  Yeon-ah and Min-gyu. Kwon: "There are still five fragments out there. And others are looking for them."
- **Open thread:** the five remaining fragments; who holds the other keys.

## The Royal Rivalry (Clash of Clans fan comic, 4 of 12 episodes done)
Full plan, secrets and episode outlines: `projects/coc/royal-rivalry-plan.md`. Episodes 1-4 and their promos are done;
next is episode 5, "Two Paths". Fan Kit art may only be scaled, moved or cropped; Supercell Fan Content credit required.

## KAGAMI (manga dub, ~19 min; the owner asked for longer when the story earns it)
`projects/manga/kagami/`. Title: "My Fiancée Framed Me for Stealing 30 Million Yen to Cover Her Affair... the Ice-Cold
Auditor Was the Only One Who Believed Me". Trend: "cheated on and falsely accused" (Jinsei Gyakuten 1.34M, its dub 70x).
- **Story:** bank teller Kaito Mizushima counts the vault in pencil every night. His fiancée Rena borrows his badge;
  she and branch manager Goda (secret lovers) take 30 million yen under his login. Auditor Shion Kurosawa ("the
  Guillotine", her father took the blame for his boss) clears him with his notebook, his train card history,
  Mrs. Tachibana's testimony and the serial numbers he logs for every fresh bundle (traced to Goda's car and the
  matching star bracelet/cufflinks). Goda is arrested at his own promotion ceremony.
- **Ended on:** first date at a ramen shop; Director Okuma: the camera backups were deleted from head office, "Goda had
  help." Kaito: "Then I'll need a new notebook." Keyword **KAGAMI**.
- **Cast:** Kaito/narrator (Liam), Shion (Lily), Rena (Jessica), Goda (Roger), Mrs. Tachibana (Grandma), mother
  (Matilda), Director Okuma (George), Mr. Sato (Bill), detectives/clerks (Daniel), Hana (Aerisita).

## AMAYADORI (manga dub, ~18 min)
`projects/manga/amayadori/`. Title: "My Wife Left Me for My Boss While Pregnant... 10 Years Later, a Soaked Girl
Knocked on My Shop Door Calling Me Dad". Trend: "years later, she came back" (462K, 6.8x).
- **Story:** bento shop owner Ren Aoki takes in Hina (10). The DNA test says she's Kurosaki's daughter; he makes her
  lunch anyway. Mayu and Kurosaki want her back before her 11th birthday for her late grandfather Mr. Hayami's trust.
  Hina's diary (via Ms. Shirakawa), Grandma Tome, Hina herself and Mr. Hayami's sealed letter (kept unopened) win
  the hearing; Mayu breaks and confesses.
- **Ended on:** Grandma Tome has a second sealed envelope from Mr. Hayami: "open it when Hina turns twelve, or if her
  mother comes back." Keyword **AMAYADORI**.
- **Cast:** Ren/narrator (Chris), Hina (Laura), Ms. Shirakawa (Sarah), Mayu (Matilda), Kurosaki (Callum), Grandma Tome
  (Grandma), Mr. Hayami (George), lawyer/social worker/judge (Daniel), Hana (Aerisita).

## OSHI (manga dub, 18 min)
`projects/manga/oshi/`. Title: "I Tried to Quit as Manager of Japan's Brattiest Idol... She Tore Up My Resignation,
Then Someone Leaked a Fake Scandal Photo of Us". Trend: the bratty idol who won't let her manager quit (the fastest
riser, December 2026). OPTIONS.md holds the two options not chosen (SHITSUJI the butler, HIMITSU the secret marriage).
- **Story:** manager Takumi Nonaka (a former dancer with a bad knee) follows bratty idol Ruri Amane one Sunday and finds
  her at her grandmother Fumi's hospital bed; he takes the blame for her. He tries to quit to fight President Kuga's
  sale of her contract to Crown Star Asia (clause nine: a scandal lets the agency transfer her). Leader Seira takes a
  photo of Takumi carrying the fainted Ruri into the hospital at midnight; Kuga posts it, fires Takumi and suspends
  Ruri. Grandpa Shige (211 shows, row one) has the uncropped photos: the red cross over the door, and Seira with her
  phone in the corner. At the Budokan Ruri walks out and tells the truth, the photos go up on the big screen, and Seira
  plays Kuga's voice message. Three months later Ruri signs with Takumi's one-person office.
- **Ended on:** a woman scout at the back of the arena with a photo of Takumi dancing at 21: "Let's see if he can
  still jump." Keyword **OSHI**.
- **Cast:** Takumi/narrator (Will), Ruri (Jessica), Seira (Sarah), Kuga (Brian), Kyosuke (Charlie), Grandpa Shige
  (Bill), Grandma Fumi (Grandma), director/crew (Daniel), anchor/crowd/scout (Laura), Hana (Aerisita).
- **Made:** 119 panels (13 redrawn: doubled people, black wings, newsprint), 8 reaction faces, 18:00 video, 48 s
  promo, dub thumbnail; description in projects/manga/oshi/description.md.

**Voice keys (channel owner's rule, December 2026):** make_video.py spends the free ElevenLabs keys (_5, _6, _7) first and
uses a premium key (_1 to _4) only for a voice-library voice the free keys can't use (Hana's host voice) or after the
free keys run out. The keys live only in the gitignored .env.

## KYOUDAI (manga dub, 14:50)
`projects/manga/kyoudai/`. Title: "A Dying Billionaire Bought My Debt and Made Me Live With His Three Daughters... One
of Them Is Poisoning Him". Trend: "I Got Sold to a Rich Family, and Their 3 Daughters Fell for Me" (307K, 6.3x).
- **Story:** ex-paramedic Takeru saves tycoon Tetsuzo, who buys his debt and makes him live-in caretaker for his three
  daughters (ice-cold Kaori, party-girl Erina who secretly funds a sewing school, sweet Mai). His care log shows the old
  man gets worse after Mai's Sunday tea; the basil plant watered with it dies. Mai never knew: her fiance, family doctor
  Kurosu, gave her the "heart blend" every Saturday and framed Takeru with planted pills. Exposed at the 70th birthday
  (the notebook, the two plants, Fuyu's testimony); Kurosu arrested, Mai stays home.
- **Romance (owner's call):** all three sisters fall for Takeru; he cares for all three and chooses none.
- **Ended on:** a photo of Takeru's mother as a paramedic holding a baby: a fourth daughter. Keyword **KYOUDAI**.
- **Cast:** Takeru/narrator (Chris), Kaori (Lily), Erina (Jessica), Mai (Sarah), Tetsuzo (Bill), Kurosu (Roger), Fuyu
  (Alice), mother (Laura), extras (Daniel), Hana (Aerisita).

## SHACHO (manga dub, 14:50; AoHaru format test #1)
`projects/manga/shacho/`. Title: "Everyone Called Me the Copy Machine Guy & My Boss Stole My GF! But the Woman I Saved
at a Bar...". Format: projects/manga/AOHARU_FORMAT.md (13 s Highlights teaser, ~2% narration, before -> after thumbnail).
- **Story:** office fixer Yuma Asahina refuses to shred a lab report with a red dot (peanut in the "peanut-free" school
  cookies), freezes a retained sample and is sent to the basement by Chief Oshima; girlfriend Yurika dumps him for
  Oshima. At a bar he stops a stranger in a hoodie (Rei) eating the cookie: she is allergic, and on Monday she is the
  new president, Reika Sumeragi. Oshima and Yurika frame him with a copy of his late father's seal; the copy lacks the
  chip Yuma knocked out of the rim as a boy. At the launch, Chief Sawa's strip turns red; Yurika confesses; Oshima ends
  up in the Wakkanai warehouse. Yuma becomes Director of Quality.
- **Ended on:** the Vice Chairman (Reika's uncle) holding an old photo of Yuma's father: "Your father knew my secret."
  Keyword **SHACHO**.
- **Voices:** ElevenLabs v3 (free keys _5 to _7 and keys _1, _2 were empty; it ran on a later premium key). Hana (Aerisita).
- **Thumbnail (v2, owner notes):** no arrow, no labels; story bubbles: boss "YOU WON'T SHRED IT? BASEMENT. STARTING TODAY!", Yuma "BUT THE KIDS' COOKIES HAVE PEANUTS!", Reika "THE GIRL YOU SAVED AT THE BAR? I'M THE NEW CEO."

## NOREN (manga dub, 13:45; AoHaru format test #2)
`projects/manga/noren/`. Title: "My Parents Gave the Family Shop to My Spoiled Little Bro & Told Me to Leave! But His
Biggest Client Only Trusted Me...". Theme: family favoritism (owner's pick). Format: projects/manga/AOHARU_FORMAT.md.
- **Story:** Kaito Mizuno has made sixty-one lunches a day for the Hoshino factory for twelve years (green sticker =
  low salt for Gonda, yellow = no egg for Kenta, miso soup when it rains). On Dad's sixtieth birthday, golden boy Ren
  comes home from Tokyo with influencer fiancee Miyu; Dad gives Ren the shop, Ren offers Kaito "delivery boy", throws
  away his notebook and switches to frozen food. Kaito cooks at Granny Kiyo's six-seat river diner; Gonda's wife
  recognises the miso. Shiori (General Affairs, secretly the president's daughter) finds him, offers him her new
  300-lunch cafeteria; he asks for a blind tasting first. Red box (Kaito) 58, blue box (Ren) 3. Miyu dumps Ren;
  Kaito becomes head chef.
- **Owner's rule for this one:** the parents favor Ren to the very end, no redemption ("It's all Kaito's fault").
- **Ended on:** President Hoshino with Kaito's bento: "The cook who made my daughter cancel her arranged marriage."
  Keyword **NOREN**.
- **Cast:** Kaito (Chris), Shiori, Ren, Miyu, Mom, Dad, Gonda, Kenta, Kiyo (Grandma, voice library), Hoshino, extras,
  Hana (Aerisita); voices in build.py CAST.
- **Voices:** ElevenLabs v3. Keys ran dry at stage 1; a new free key (_8) voiced 69 lines and a paid key saved as a
  network secret (the proxy injects it into every api.elevenlabs.io request) voiced the voice-library lines.
- **Thumbnail:** thumb_aoharu.py: MY DAD "REN, THE SHOP IS YOURS." + SPOILED BRO "DELIVERY BOY. MINIMUM WAGE!" ->
  PRESIDENT'S DAUGHTER "CHEF KAITO MIZUNO. IF HE SAYS YES." / Kaito "...YES."

## MUKO (manga dub, 21:56, 153 panels; AoHaru format)
  `projects/manga/muko/`, art and voices in `output/manga/muko/` (refs/ holds the portraits). Title: "My Wife's Family
  Treated Me Like Their Servant for 3 Years! But When Their Factory Was Sinking…[RomCom Manga Dub]"
  - **Story:** Ryota Kirigaya (31) has been the Tachibana family's live-in "houseboy" for three years: six lunches at
    5 a.m., leftovers at the sink. He is secretly the founder of Aozora Capital, a firm that rescues factories and keeps
    their workers. Erika's fiancé Daigo Kuroki brings a contract whose page eleven hands the factory land to him in 30
    days; Ryota warns them and gets water in his face. Erika plants Gozo's gold watch in his apron and he is thrown out;
    his wife Misaki only says "...Go." Twist: Misaki stayed to gather proof (Granny's room camera, Daigo's call to the
    developer) and has known about Aozora since year one. In the boardroom Gozo begs the president, and the chair turns.
  - **Ending:** Aozora invests on three conditions (all 60 workers stay, Hayashi trains apprentices, Gozo cooks Sunday
    dinner). Gozo finds his father's hand plane, restored by Ryota. Daigo drops Erika; she works in the factory canteen.
    Ryota and Misaki move into their own small house.
  - **Open threads (episode 2):** the developer behind Daigo is Kirigaya Holdings, Ryota's own father's company.
  - **Keyword:** MUKO. Promo: `promo.py` (54.7 s, scenes 0-6 and 8). Thumbnail: `thumb_aoharu.py` (new art for the right
    half in output/manga/muko/thumb/right.png). Chapters: `chapters.py`. Description: `description.md`.
  - **Cast:** Ryota, Misaki, Gozo, Kazuko, Erika, Daigo, Granny Hisae, Shinomiya, Hayashi (C dict and CAST in build.py).
