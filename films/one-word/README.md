# One Word: the worked example

55 seconds, 51 shots, 4 sets, 11 characters, 227 words. A world where everybody gets one spoken word in their whole
life, and a boy who finds a way to say everything to his best friend before the boat leaves.

| File | What to study |
|---|---|
| `story.py` | the script in takes: the rule, "You see,", three wasted words, the friend, the deadline, the loophole on page 212, the button |
| `shots.py` | the cast (one line each) and the 51 shots, every one cued to a word. Note how often a view is reused at another `dolly` |
| `sets/street.py` | two houses facing each other, with lit rooms behind the windows for the night shots |
| `sets/office.py` | an indoor set: a counter, a ledger, a stamp that a character holds |
| `sets/dock.py` | a pier, a ferry that can be taken away for the last shot, water, a crowd |
| `sets/table.py` | every paper insert on one long table (ticket, sticky notes, rule pages, coins, the dictionary page), each with its own top-down view |
| `film.py` | this film's own props and effects: flashlights that blink, a book in a hand, the long word typed letter by letter, as a shaking block, and across the sky |
| `sound.py` | the bed and seven effects, each on a word |
| `words.json` | the word times of the author's narration, so the film renders with the right cuts before you make a voice |

**To see it:** `node tools/sheet.mjs one-word` (a still of every shot, about a minute).
**To render it with a voice:** generate or record `story.py`'s script (the `voice-over` skill), then
`node tools/voice.mjs one-word <take>`, `node tools/words.mjs one-word`, `node tools/render.mjs one-word --fresh`,
`node tools/finish.mjs one-word`. Without a voice it renders with music and effects only.

What the author's review rounds changed, kept here so you don't repeat them:
- The first cut had plain coloured clothes and flat light: it looked like a test. Cloth textures, the grade, glow and
  focus blur made the difference.
- A waving arm passed through the body: the arm rig now keeps every pose outside the torso.
- Four night shots flickered above a window: two surfaces on the same plane. Offsetting one fixed all of them.
- The narrator's first voice was too deep and slow for the style: pauses cut, ×1.30 with the pitch rising, and a
  voice chosen by measuring four candidates after that edit.
- The music was lowered from 13 to 18 dB under the voice, and clicks were removed from the closing blink sequence
  because they didn't match the picture.

Study how it is built. A new film gets its own rule, people, sets and shots: never rebuild these for another story.
