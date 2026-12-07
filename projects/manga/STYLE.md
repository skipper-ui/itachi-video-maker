# Manga Fever house style (asked for by the channel owner)

## Thumbnails (researched December 2026, from SHIKI on: tools/dub_thumb.py)
The channel owner's click rate fell with both our old comic page (dark frame, wide crowd shots, red caption boxes,
host portrait) and our poster (one picture and a huge headline, the style of manga RECAP channels). The biggest manga
DUB channels (Kanon's RomCom Mangas 642K subscribers and 1-3M views a video, Manga Sarubedo, RomCom Manga Lab, Manga
Bear) all use one layout:
- Three panels on a white page with thin white gutters: two stacked on the left (setup), one tall on the right
  (twist or payoff). No dark frame, no headline, no caption boxes, no host portrait.
- Every panel a close-up: one or two characters whose faces fill it, with a strong emotion (blush, sweat drops,
  tears, shock, a smug grin). Never a wide shot with a crowd.
- Four to seven short spoken lines in white ovals with a thin black outline, red/pink words for women and blue for
  men. Read in order they tell the hook in three seconds; end on the twist ("I'M JUST THE PLANNER!?").
- Bright saturated colours and glossy anime shading (the thumbnail art drops the video's "soft muted colors").
Build it with tools/dub_thumb.py (see projects/manga/shiki/thumb_dub.py).

## Promo (channel owner's rule, from SHIKI on)
- The promo is the START of the story, played straight through: the cold open and the first scene in order, with no
  jumping between highlights (a montage of best lines from all over the video confused viewers). Cut it at a
  cliffhanger close to a minute in, then an end card whose question is that cliffhanger ("WILL HE TAKE THE MONEY?!")
  and "WATCH THE FULL VIDEO ON THE CHANNEL". The viewer should feel they are already watching the story.

## Video captions
- Dialogue: white oval bubbles, no tail, blue words for male speakers, pink for female ones
  (make_video.py caption style "bubbles": {"male": [...], "female": [...]}).
- Narration: the white rectangle box at the top, black words.
- **Narration about 15%, dialogue about 85% (channel owner's rule from YOME on, like the reference).** The box
  carries short lines in the lead's own first-person voice to introduce himself and bridge ("My name is Keiichi
  Sato. I used to work in app development.", "A few days later, my replacement had been decided."), "Meanwhile,
  over at..." cross-cuts, time cards, and a quick epilogue of what became of the villains. Everything else is
  dialogue: never use the box to explain what a panel already shows. (FUTAGO to YOME used only 3 time cards.)
- **Every video has a male main lead** (channel owner's rule).
- Every panel needs at least one line (make_video can't voice an empty panel); for a silent beat use "..." (a held
  pause with its bubble on screen) or give a short line.

## Story with a soul (channel owner's model from YOME on: see REFERENCE.md)
- Open on a quiet twist line, not a fight ("This must be awkward for you." / "I know you did.").
- In the first minute the lead makes a moral choice that costs him (takes the blame to protect his team). The viewer
  must know who he is and be on his side before anything else happens.
- One theme the whole story answers (what real talent is, what family means). The lead doubts himself on it; the
  ending proves him wrong in one line someone says to him.
- The lead acts: his choices and his work move the plot. Things don't just happen to him.
- Grounded, everyday problems and small specific details (a missing line in a spec sheet, his comfort pancakes) over
  spectacle (wine throws, slaps, pool fights).
- Cross-cut the two sides with "Meanwhile, over at..." boxes: the lead's rise against the other side's fall, where
  the people left behind praise him while he is gone.
- Every setup pays off; the truth comes out through honest work, not eavesdropping or a lucky recording.
- Villains are human and flawed, and get a fair, quick downfall in the epilogue.
- Romance grows small and slow (a whispered "Yes!", a blush); the confession comes at the end.

## Length (channel owner's rule, from SHIKI on)
- **Every video is about 15 minutes.** Our videos run about 137 spoken words a minute with the pauses (HOTARU: 1,808
  words came out at 13:14), so a script needs about **2,050 words in about 240 lines**, drawn as about 150 panels (held pictures carry 1.4 lines each).
  HISHO (1,159 words, 9.5 min) and SHIKI (1,099 words, 8.6 min) were too short. Get the length from more story, not
  slower lines: more scenes and beats (a second complication, a scene from the villain's side, a longer climax with
  everyone reacting, a fuller ending), never padding. Run build.py and check the word count before drawing.

## Panels (from YOME on)
- A scene is one conversation in one place. Draw it as two to four compositions (a two-shot of the people talking,
  close-ups for the big lines) and hold each one for several lines; change the picture when the faces change, not
  for every line. Keep the room the same for the whole scene.
- **A conversation is one picture with everyone in it (channel owner's rule, from SHIKI on).** Never give each
  speaker their own panel just to hold their line: draw the people talking together in one frame (a two-shot or
  three-shot) and let their bubbles alternate on it. A single-person close-up is the exception, kept for a reveal,
  a confession or a reaction that has to land. Leave empty space in the frame (sky, wall, ceiling, the far side of
  the room) where the bubbles can go, and say so in the prompt.
- **Draw every panel with room for its bubbles (channel owner's rule).** Every prompt with people asks for plain
  empty wall, sky or ceiling on one side and above the heads; build.py adds it to every panel that has no {SPACE}.
  **Never write "speech bubble" or "bubble" in a panel prompt:** FLUX then draws empty bubbles and blank white
  blocks into the picture (HOTARU's first 113 panels had to be redrawn). Describe the empty space as plain wall, sky
  or ceiling instead. Never use negatives either ("no face in a corner"): FLUX reads the words and draws a stray face
  in the corner. Say only what should be there. Don't write "manga" style or leave "the other side" of a close-up empty either: FLUX fills it
  with a strip of little manga panels full of text (HOTARU round 2). Ask for "one single continuous illustration" and
  "the same place continuing across the whole frame", and say "only two people" whenever two are meant, or FLUX
  doubles one of them.
- **Writing is never real text (channel owner's rule, from HOTARU on).** A letter, receipt, contract, screen or
  sign shows its writing only as neat rows of short gray dashes and lines, never Japanese or any other language;
  say so in the prompt ("its writing drawn only as neat rows of short gray dashes and lines") and don't name the
  shop on a sign.
  AMAYADORI lesson: even with the dashes wording, FLUX wrote kana or kanji on about half the close-ups of paper
  (a rice-ball band, a letter, a register, a court letter, wax seals, a wall sign). For a close-up of paper, ask for
  "the paper completely blank, only faint thin gray ruled lines, nothing written anywhere", a plain wax seal, a plain
  red circle for a stamp, and "a plain empty wall with no signs or posters" where a sign would appear.
- **Night windows:** dark rainy glass grows ghost people. Say "the empty dark street behind it" and, for a close-up,
  "only one person in the whole picture, nobody else in the room".
- **Bubbles never cover a face or the key object (channel owner's rule; HOTARU's first cut broke it about 30 times).**
  make_video.py finds every face and hand with two anime face detectors (tools/face_boxes.py, sceneNN.faces.json) and
  never puts a bubble on a face, the hair above it or a reaction circle, through the whole Ken Burns move; hands and
  the middle of an object close-up cost a lot. A line that fits nowhere is listed in bubble_warnings.txt: redraw that
  panel with more empty space. **Before every final assembly, audit every bubble:** run make_video.py with
  `--captions-only`, then `python3 tools/bubble_audit.py output/manga/<p>` and look at every sheet (each bubble on the
  frame it is shown over). Fix a stray one with the speaker's "pos" ("tl", "bc", ...) and audit again. Never send a
  video whose bubbles weren't all checked.
- Show listeners and people being talked about as reaction circles in the corners (blue ring for men, pink for
  women).
- **How panels hand off (the reference's craft; copy the craft, never its plot):** wide, then two-shot, then
  close-up; look, then see (the next panel shows what she looks at); line, then reaction (the listener's face, often
  silent); hold a picture while the talk flows and change it when the emotion changes; fixed sides (each rival always
  on the same side of the frame); end each scene on a question the next scene's first panel answers; objects
  introduced early (a jar, a lipstick) come back to pay off. Storyboard every scene panel by panel like this before
  drawing (projects/manga/hisho/SCRIPT.md is the model).

## Writing the story (from TONARI on)
- Tell the story in what the characters say to each other, not in commentary. No inner monologue that explains
  what is happening ("Day three. The balcony yoga war.", "My best friend since we were nine..."): show it in the
  panel and let another character react. A short muttered reaction ("The ceiling is very interesting.") is fine.
  The lead's narration bridges and introduces; it doesn't describe the picture.
- When backstory has to come out, give it a listener: a confidant who asks (Mrs. Kinu on the balcony), a fight, a
  phone call. A line or two of the lead's narration can set it up, but the scene itself is dialogue.
- Each scene stays in one place and one time. Start it with a panel that shows who is where, then follow the
  action shot by shot: if one panel hands over a box, the next shows it being taken. Keep outfits and time of day
  the same within a scene.
- **Every change of place is bridged, and a tool checks it (channel owner's rule, repeated after HOTARU, whose cuts
  still jumped from the office to the apartment with nothing between).** Each panel carries a "place" (build.py takes
  it from the {PLACE} in the prompt, or a TRANSITIONS entry names it), and every panel where the place changes is
  listed in build.py's TRANSITIONS table with how it bridges: a narration line that says where and when ("That night,
  at eleven, Rena knocked on my door."), a departure or arrival, a phone call, a "Meanwhile" box, a time card.
  `python3 tools/transitions.py projects/manga/<p>/script.json` must report 0 changes without a bridge before any
  drawing starts (projects/manga/kagami/build.py is the model).
- Never cut straight from one place or time to another. Every change of place gets a bridge panel the viewer can
  follow: someone leaving with a reason ("She stole my morning. Fine. I'm going shopping."), arriving ("Table for two,
  under Arima."), a phone lighting up, a doorbell, a poster for the party. The line should say where we are going
  or why. (TONARI's first cut jumped from balcony yoga straight to the supermarket and confused viewers.)
- Jealousy and rivalry grow the way they do in real life: small and specific first (a cake that is "his
  favorite", a hand on his collar, chatting over the wall), a private moment where the jealous one shows the hurt
  ("Prettier than me?"), then open fights.
- Speech bubbles sit in the emptiest corner of each panel (make_video.py picks it), away from faces, hands and key
  objects; "pos" only fixes a speaker's side.
