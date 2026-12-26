---
name: voice-over
description: Get the narration for a story short and time every word — the user's own recording or one take from a connected text-to-speech tool (cost shown and approved first), shaped into the fast bright voice of the style (pauses cut, sped up so the pitch rises) with tools/voice.mjs, measured against the target pace and pitch, then timed word by word with tools/words.mjs. Use when the user drops an MP3/WAV/M4A, says "here's my voice-over", "voice it", "generate the voice", "the voice is too low / slow / fast", "try another voice", or right after a script is approved.
---

# The voice

Every cut, caption and sound sits on a spoken word, so the voice decides the film's timing. The script in
`films/<slug>/story.py` is the yardstick: the voice must say exactly those words.

**The target** (measured on popular shorts in this style): about **240–265 words per minute**, median pitch about
**180–215 Hz** for the usual male narrator, no pause longer than a breath. Nobody reads like that naturally. It is
made by cutting the pauses of a normal read and speeding it up the "tape" way, so the pitch rises with the speed.
`tools/voice.mjs` does both.

## Which route
| The user… | Route |
|---|---|
| drops a recording, or will record | **A · their take** |
| has a text-to-speech tool connected (`kit.config.json → voice`, or one among your tools) and wants it | **B · the voice tool** |

## A · Their own take
Tell them before they record: read the script **word for word, in one take**, at a normal lively pace, in a quiet
room with no music. WAV is best; MP3 and M4A work. They don't need to rush or raise their voice: the kit does that.

## B · The voice tool
1. **The first time:** look at the tool's voices and pick 3 or 4 natural, clear voices of the kind the user wants
   (for this style usually a young adult male). Show the cost and ask before generating.
2. Generate the **whole script in one generation** for each candidate (one take keeps the tone even). Spell tricky
   words the way `story.SAY` says.
3. Run step "Then" on each and compare the printed lines: the right voice is the one that lands **inside the target
   range after shaping**. A voice near 145–150 Hz raw lands near 195 Hz at ×1.30. One near 165 Hz raw ends too high;
   one near 125 Hz stays too low.
4. Record what worked in `kit.config.json → voice` (provider, tool, model, the voice's name and id, the speed factor),
   so later films skip the comparison.
5. Text-to-speech can drop or repeat a word. `words.mjs` shows it: generate again rather than cutting inside speech.

## Then, for A and B
```bash
node tools/voice.mjs <slug> <take.mp3>      # → films/<slug>/audio/vo.wav, prints pace and pitch before and after
node tools/words.mjs <slug>                 # → films/<slug>/words.json, prints every difference from the script
```
- `voice.mjs` picks the speed that lands on 250 words per minute (never above ×1.35). `--speed 1.30` sets it by hand;
  `--speed 1` keeps a take that is already quick and bright. `--polish` adds a low cut and light compression for a
  boomy or uneven take.
- Read its last lines. "VOICE in range" is the goal. If the pitch is out of range, try another voice before changing
  the speed: speed also changes the pace.
- `words.mjs`: a number heard as digits or a made-up name spelled differently is harmless. A missing or extra phrase
  means the take doesn't match the script.
- After ANY change to the voice: `words.mjs` again, `node tools/sheet.mjs <slug>` (the cuts moved), then
  `node tools/render.mjs <slug> --fresh`.

You can't hear the voice. Say so, give the numbers, and ask the user to listen to `films/<slug>/audio/vo.wav` before
the final render. If they prefer another candidate, theirs wins.
