# How it works

## The idea in one paragraph
A film here is not animated by hand. It is **described in code**: a script, a list of shots, and a few Python files
that say what each place and character looks like. Blender reads that description and renders every frame with no
window open. Because each shot starts on a word of the narration, the film re-times itself whenever the voice changes.

## The pipeline
```
story.py ──► voice take ──► tools/voice.mjs ──► audio/vo.wav ──► tools/words.mjs ──► words.json
   │        (your recording          (pauses cut, sped up,                 (a time for every word)
   │         or a voice tool)         pitch rises, measured)                        │
   ▼                                                                                ▼
shots.py + sets/ + film.py ──► tools/sheet.mjs (stills) ──► tools/render.mjs (frames, in parallel)
                                                                                    │
sound.py ──► music bed + effects on words ─────────────────────────────────────────┤
                                                                                    ▼
                                             tools/finish.mjs ──► captions + mix + MP4 + checks
```

## The pieces
| Piece | What it is | Why |
|---|---|---|
| **Blender 5.2** | free 3D software, run from the command line | renders every frame with real light, shadows, glow and focus blur |
| **The engine** (`engine/`) | about 3,000 lines of Python | builds characters, clothes, sets, sky and camera from short descriptions |
| **A film** (`films/<name>/`) | the script, the shot list, the sets, the sound cues | everything that makes one film, as text you can read and change |
| **ffmpeg** | free video and audio tool | shapes the voice, burns in captions, joins frames and sound |
| **uv** | runs small Python tools | voice shaping, word timing, captions, the sound mix, with nothing to set up |
| **Whisper** | speech recognition, run on your computer | finds the time of every spoken word (about 1.6 GB, downloaded on first use) |
| **Node.js** | runs the commands in `tools/` | one command per step, the same on every system |

## From idea to video
1. **Script.** A rule, a kid, a person they care about, a loophole, a last line (`STORY.md`). About 225 words for a
   minute.
2. **Cast and sets.** Each character is one line of colours and choices. Each place is a Python file that returns its
   camera views and the marks where characters stand.
3. **Shot list.** About one shot per second. Each shot says: start on this word, use this view, these characters in
   these poses with these faces, this camera move, these effects.
4. **Stills.** One picture per shot in about a second each. This is where the film is really made: you look, ask for
   changes, look again.
5. **Voice.** One read of the whole script. The kit cuts the long pauses and speeds the read up so the pitch rises
   with it; that is the bright, quick narrator of the style. It measures pace and pitch and tells you if they are in
   range.
6. **Word times.** Whisper listens to the voice and the kit matches what it heard to your script, so the captions
   always show your words.
7. **Render.** Three copies of Blender each render every third frame. It can be stopped and resumed.
8. **Finish.** One-word captions, a music bed 18 dB under the voice, effects on the words they belong to, and a
   loudness-levelled MP4. Then the frames are reviewed.

## What it costs
- **Money:** nothing for the kit's own parts. A voice tool, if you use one, charges for one read of the script.
- **Time:** stills take seconds. A one-minute film at full quality is about 3,300 frames; on a recent Apple Silicon
  laptop that is 25 to 35 minutes with three processes, longer on older machines. A draft render (half size, half
  frame rate) takes a few minutes and shows the motion and the cuts.
- **AI effort:** writing the sets and the shot list for a one-minute film is a long job with many rounds of stills.
  Helper agents building one set each cut it down.

## What it can't do
- It can't hear. The voice and the mix are judged by measurement; your ears make the final call.
- Characters have no elbows, knees or fingers, by design. Acting is poses and faces.
- No lip sync: the narrator speaks for everyone.
- The fonts cover the Latin alphabet. For other scripts, put your own font in `assets/fonts/`.
