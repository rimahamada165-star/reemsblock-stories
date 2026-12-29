# The style: how these shorts look, move and sound

## The user's notes (newest first; these outrank everything below)
<!-- the style-note skill adds dated rules here, e.g. "2026-12-01 · Always end on a wide shot." -->
- 2026-12-28 · **Always deliver a fully animated video** (a real motion render with walking, gestures and camera moves), never a stills animatic. Stills are only for checking shots before the render.
- 2026-12-29 · **Reem is the white-hijab girl** from the user's own avatar (called Noor in the first films). Keep her look (white hijab, rosy cheeks, happy squeezed-eye smile); her clothes colours may change.
- 2026-12-29 · **Characters talk.** Tell the story through dialogue as well as narration: each speaking character has their own voice, their mouth moves, and they act while they talk.
- 2026-12-29 · **New, varied character looks**: different faces, hairstyles, outfits, accessories and heights. Don't reuse the first films' cast designs.
- 2026-12-29 · **Higher quality** and more lively animation is wanted; render as sharp as the machine allows.
- 2026-12-29 · **The narrator is a guy's voice** (Kokoro "am_eric", as in Don't Look Up and The Quiet Hour). Characters who talk get their own voices.

## Format
- **9:16, 1080×1920, 60 frames per second**, H.264, levelled to −14 LUFS with peaks under −1.5 dBFS.
- Under a minute by default (about 55 s). Two minutes when asked.
- Every transition is a hard cut. No fades, wipes, title cards or end cards.

## Characters
- Block bodies: a round-edged head, a torso, two arms, two legs. No elbows, knees or fingers.
- Faces are flat drawings that swap whole to change expression, sometimes inside a shot. There is no lip sync: the
  narrator speaks for everyone.
- Tell characters apart by silhouette first (hair, hat, height), then by one strong colour each. The two leads are
  the most different pair in the cast. Kids are 0.86 scale; a small child 0.6.
- Real cloth: knit, denim, plaid and twill are textured, so a close-up never looks like plain plastic.
- 8 to 14 characters in a one-minute short: two or three who matter, the rest a world.

## Acting
- **Held poses with a short eased move between them.** A character does one clear thing per shot: waves, points,
  slumps, gasps, shouts, holds something up.
- Most of the energy comes from the cutting, the camera and the voice. Don't animate what a cut can say.
- A few walks and runs per film. Everyone breathes a little, always.

## Camera
- **Almost every shot creeps in** (the default push). A locked shot is a choice.
- A shot mix that works: about 45 % a character from the knees or waist up, 25 % inserts of props and paper,
  20 % close-ups, 10–15 % wides.
- Low angles on anyone powerful or proud; straight down on paper, tables and crowds; a small tilt on paper inserts.
- Soft background blur on close-ups and inserts. Shake only on an impact (a stamp, a slam).
- **Median shot about one second.** A new picture on nearly every noun. 80–95 % of sentence starts land on a cut.

## Sets
- Built from boxes, cylinders and balls with small bevels, in familiar materials: brick, wood planks, tiles, grass,
  water. Bright, clean, sunny by default.
- **Text is the main joke-delivery device.** Signs, notes, pages, tickets, name tags, price boards. A one-minute short
  has 15–30 of them, and each appears on the exact word that is spoken.
- A one-minute short needs 3 to 5 sets with 3 to 10 camera views each. Paper inserts lie on one long table and each
  gets its own view.

## Light and colour
- Soft shadows, strong glow on lamps, windows and the sun, distance haze.
- The light follows the story: `day` for the world, `morning` or `golden` for arrivals and endings, `night` with warm
  windows for the quiet scenes, `indoor` for offices and rooms.
- A mood can tint a memory or a fear (`flashback_warm`, `sad_cool`, `dream`, `tense`). Use one, briefly.
- The same set in two lights (day, then night) is worth more than a new set.

## Captions
- **One word at a time**, white, heavy rounded letters (Nunito Black) with a dark outline and a soft shadow, centred,
  about 68 % down the frame. Hard swaps, no animation, no colour, no emoji.
- Lower case without punctuation, except "I" and names.
- The text comes from the script, never from the speech recogniser, so there are no misheard words.
- Keep faces, signs and paper text out of the caption band (60–76 % down) in every view.

## Voice
- One narrator, first person, a kid's point of view. In this style it is usually a bright, quick male voice.
- **About 250 words per minute, median pitch about 180–215 Hz.** That sound is made by taking a normal adult read,
  cutting the pauses, and speeding it up so the pitch rises with the speed (`tools/voice.mjs` does both and measures).
- The whole script is read or generated in one go, so the tone holds from the first line to the last.

## Sound
- **Music sits 18 dB under the voice**, all the way through, with no silence anywhere. (13 dB was too loud.)
- **Effects only on what the picture shows,** about one every 3 to 6 seconds: a stamp, a boom under the rule, a pass-by,
  a click. A sound that doesn't match its picture is worse than none: when in doubt, leave it out.
- Never repeat one effect through a whole sequence (three clicks for three blinks is the limit).

## Delivery
One MP4, with its contact sheets, the measured numbers (length, loudness, pace and pitch of the voice), what was
checked and what was not ("measured, not listened to"), and the weakest moment named.
