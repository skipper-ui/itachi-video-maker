# Manga Fever house style (asked for by the channel owner)

## Thumbnails (from FUTARI on)
A comic page, not a single picture with a headline:
- Three panels with thin black gutters on a dark frame: two stacked panels on the left, one tall panel on the right
  (about 50/50 width), each a key moment of the story.
- Speech bubbles: white ovals with a black outline and NO tail/arrow, short lines in bold italic capitals.
  Male speakers' words in blue, female speakers' words in pink/magenta.
- A small white rectangle caption box with red capital text for a label (e.g. "ACTRESS").
- Hana (the host) as a small square portrait in the bottom-left corner of the bottom-left panel.
- Optional: a small chibi face inset with a sweat drop for a comic reaction.

## Video captions
- Dialogue: white oval bubbles, no tail, blue words for male speakers, pink for female ones
  (make_video.py caption style "bubbles": {"male": [...], "female": [...]}).
- Narration: the white rectangle box at the top, black words.
- **Keep narration to a minimum (channel owner's rule, from FUTAGO on).** Tell the story in speech bubbles: the
  characters say the exposition to each other, and the lead's inner thoughts go in his own bubbles (tone "thinking,
  under his breath"). Use the narration box only for short time cards such as "Three months earlier." (about 3 per
  video).
- **Every video has a male main lead** (channel owner's rule).
- Every panel needs at least one line (make_video can't voice an empty panel); for a silent beat use "..." (a held
  pause with its bubble on screen) or give a short line.

## Writing the story (from TONARI on)
- Tell the story in what the characters say to each other, not in commentary. No inner monologue that explains
  what is happening ("Day three. The balcony yoga war.", "My best friend since we were nine..."): show it in the
  panel and let another character react. A short muttered reaction ("The ceiling is very interesting.") is fine.
  Narration only for the three time cards.
- When backstory has to come out, give it a listener: a confidant who asks (Mrs. Kinu on the balcony), a fight, a
  phone call. Never a voice-over.
- Each scene stays in one place and one time. Start it with a panel that shows who is where, then follow the
  action shot by shot: if one panel hands over a box, the next shows it being taken. Keep outfits and time of day
  the same within a scene.
- Never cut straight from one place or time to another. Every change of place gets a bridge panel the viewer can
  follow: someone leaving with a reason ("She stole my morning. Fine. I'm going shopping."), arriving ("Table for two,
  under Arima."), a phone lighting up, a doorbell, a poster for the party. The line should say where we are going
  or why. (TONARI's first cut jumped from balcony yoga straight to the supermarket and confused viewers.)
- Jealousy and rivalry grow the way they do in real life: small and specific first (a cake that is "his
  favorite", a hand on his collar, chatting over the wall), a private moment where the jealous one shows the hurt
  ("Prettier than me?"), then open fights.
- Speech bubbles sit in the emptiest corner of each panel (make_video.py picks it), away from faces, hands and key
  objects; "pos" only fixes a speaker's side.
