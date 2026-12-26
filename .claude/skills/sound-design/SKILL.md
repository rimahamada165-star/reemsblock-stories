---
name: sound-design
description: The sound of a story short — the music bed under the voice (a mood made in code, or the user's own track), sound effects placed on narrated words in films/<slug>/sound.py, the mix and its level (music 18 dB under the voice), built by tools/finish.mjs. Use for "add sound", "the music is too loud / quiet", "change the music", "remove that sound", "add a sound when…", "no music", "use my track".
---

# Sound

`films/<slug>/sound.py` is the whole sound design. `node tools/finish.mjs <slug>` mixes it and builds the video.

```python
MUSIC = "warm"            # playful | warm | tense | sad (made in code), or None
MUSIC_UNDER = 18          # dB under the voice

def cues(T):              # (sound, time in seconds, peak level in dBFS)
    return [("boom", T(1, 0) - 0.03, -7), ("stamp", T(7, 3) + 0.1, -6)]
```

## Music
- **A bed under the whole film, 18 dB below the voice.** It never competes: no melody on top of the narrator. The
  author found 13 dB "a bit too loud"; raise `MUSIC_UNDER` to make it quieter.
- Pick the mood from the story's ending, not its first joke: `warm` for a friendship, `playful` for a caper, `tense`
  for a countdown, `sad` sparingly.
- **The user's own track** goes in `films/<slug>/audio/music.mp3` (or `.wav`) and replaces the code-made bed.
- **A music tool** connected to the AI can make a track: only when the user asks, after showing the cost. Ask for an
  instrumental bed with no vocals and no big drops, at least as long as the film. Save it as `audio/music.mp3` and
  note the tool in `kit.config.json → music`.

## Effects
`node tools/sounds.mjs list` prints the 18 sounds; `assets/sfx/INDEX.md` says what each is for.
- **Only on what the picture shows:** the boom under the rule's reveal, a stamp, a pass-by, a click, a splash. About
  one every 3 to 6 seconds. Plain cuts, captions and talking get none.
- Place each on a word: `T(line, word) ± a small offset`. A hit lands 0.03–0.1 s after the word starts; a pass-by
  starts about 0.3 s before it.
- Levels: impacts −6 to −8, pass-bys −9, small sounds (click, tick, pop) −10 to −13.
- **A sound that doesn't match its picture is worse than none.** The author removed clicks from a closing sequence
  for exactly that. When unsure, leave it out, and never repeat one effect more than three times in a row.
- The user's own sounds go in `films/<slug>/audio/sfx/<name>.wav` and win over the kit's sound of the same name.
- A new code-made sound: add a builder to `tools/py/sounds.py`, then `node tools/sounds.mjs`.

## Notes
| The user says | Do |
|---|---|
| "the music is too loud" | `MUSIC_UNDER` + 3, `finish.mjs` again |
| "remove that sound" | delete exactly that cue |
| "no music" / "no sound effects" | `MUSIC = None` / `return []` |

`finish.mjs` levels the whole mix to −14 LUFS and prints the measurement. You can't hear it: say so.
