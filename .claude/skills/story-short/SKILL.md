---
name: story-short
description: Make a narrated 3D block-character story short from start to finish — idea and script, cast, sets, the shot list cued to narrated words, stills of every shot, the voice, the render in Blender, captions, sound and the checked MP4. Use for "make a short", "make a film about…", "animate this script", "here's my voice-over", "make my first film", "change shot 12", "re-render", or any notes on a film in films/.
---

# A story short, start to finish

**Step 0.** `node tools/doctor.mjs` must say ready (CLAUDE.md → "First: check the tools").
**Read first:** `STORY.md`, `STYLE.md` (the user's notes at the top win), `engine/README.md`. Look at
`films/one-word/` for how a finished film is written; never copy its shots or story.

## The loop
| # | Step | Command | Done when |
|---|---|---|---|
| 1 | **Idea → script** (the `script-writer` skill) | | the user approves the script word for word |
| 2 | **Scaffold** | `node tools/new-film.mjs <slug>` | `films/<slug>/` exists; write the script into `story.py` as TAKES |
| 3 | **Plan the pictures** | | `PLAN.md` lists every caption line with its picture, set and view |
| 4 | **Cast** | `node tools/cast.mjs <slug>` | every character is told apart at a glance |
| 5 | **Sets** | `node tools/set.mjs <slug> <set>` | every view reads in half a second; the caption band is free |
| 6 | **Shot list** | `node tools/sheet.mjs <slug>` | one still per shot, in order, tells the story without sound |
| 7 | **Show the sheet** | | the user says go (or gives notes: fix, re-still those shots) |
| 8 | **Voice + word times** (the `voice-over` skill) | `tools/voice.mjs`, `tools/words.mjs` | `words.json` exists, differences read |
| 9 | **Stills again** | `node tools/sheet.mjs <slug>` | the cuts moved with the real voice: check every shot still works |
| 10 | **Render** | `node tools/render.mjs <slug>` | all frames on disk |
| 11 | **Sound + video** (the `sound-design` skill) | `node tools/finish.mjs <slug>` | every check ✓ |
| 12 | **Review** (the `render-review` skill) | `node tools/review.mjs <slug>` | must-fix and should-fix items are fixed |
| 13 | **Deliver + log** | | the user has the MP4; `PLAN.md` is updated |

### 3 · Plan the pictures
For every caption line of `story.py`, write in `films/<slug>/PLAN.md`: the line number, what the camera shows, the
set and view, who is in it doing what. Aim for one shot per second and split a long line into two or three shots
(cue the later ones on a word inside the line). Then list what the plan needs:
- **sets** (3 to 5 for a minute), each with its views and the marks characters stand on;
- **text props** (signs, notes, pages: 15 to 30) and which word each appears on;
- **the cast** (2 or 3 who matter, the rest a world);
- **special props or effects** this film needs (they go in `film.py`).

Reuse views: the same character view at a different `dolly` is a new picture for free. A line with no picture means
the line is abstract: propose a rewrite to the user, never invent a picture that isn't in the words.

### 4 · Cast
Write `CAST` in `shots.py` (keys: `engine/README.md`). Silhouette first: no two share hair style AND height; the two
leads differ most. One strong colour each. Then `node tools/cast.mjs <slug>` and look.

### 5 · Sets
One module per location in `films/<slug>/sets/`. Design the **views first** (what must each camera see?), then build
only what those cameras see. Start from `films/_template/sets/town.py` and `engine/pieces.py`.
- For a film with 3 or more sets, brief one helper agent per set, in parallel. Each gets: the script, the views and
  marks its set must return, the text props it holds, `engine/README.md`, and the rule that it checks its own views
  with `node tools/set.mjs` until every view reads.
- Paper inserts (tickets, notes, pages) lie on one long table, 20 units apart, each with a top-down view.
- No two surfaces on the same plane (they flicker). Offset trims by 0.05 or more.

### 6 · Shot list
Write `build_shots()` in `shots.py`. Every shot is cued to `(line, word)`. For each: the view, the characters with a
pose and a face, a camera move, the effects. Then `node tools/sheet.mjs <slug>` and look at the contact sheet:
- Does each still read in half a second? Is the subject big?
- Is anything important under the caption band (60–76 % down)?
- Does a limb or prop pass through a body? Is a floating word cut off by the frame?
- Does the sequence tell the story with the sound off?

Fix and re-still only the changed shots: `node tools/sheet.mjs <slug> 7 9 12`. Use `--times <seconds>` to check a
moment inside a shot (a blink, a word popping, a prop arriving).

Until there is a voice, timing is **estimated** from the script at 250 words per minute. It is good enough to design
every shot.

### 7 · Show it
Send the contact sheet (`out/<slug>/sheet.jpg`) and say what the shots are, in two or three lines. Wait for "go".

### 10 · Render
- `node tools/render.mjs <slug> --draft` (a few minutes) when the motion or the cuts are in doubt; then
  `node tools/finish.mjs <slug> --draft`.
- `node tools/render.mjs <slug>` for the final. Run it in the background; it prints progress and can be resumed.
  Say how long it will take (about 0.5 s per frame on a recent machine with three processes).
- After a fix: `node tools/render.mjs <slug> --shots 7 9`, then `finish.mjs` again. After a voice change:
  `--fresh` (every cut moved).

### 13 · Deliver
Give the MP4's absolute path (and send the file if you can), the review sheets, and: length, loudness, the voice's
pace and pitch, what was checked, what wasn't ("measured, not listened to"), the weakest moment. Log the version in
`PLAN.md`.

## Notes on a film
| The user says | Do |
|---|---|
| a change to a shot, a character, a set | change exactly that; re-still it; show it; re-render those shots |
| a change to the words | it changes the voice: new take → `voice.mjs` → `words.mjs` → sheet → `render --fresh` |
| "always / never / save that" | the `style-note` skill |
| "I don't like X" about one film | fix it there; ask whether it should apply to every film |

## Hard rules
- Stills before frames; the user's go before a final render.
- The script, the captions and the on-screen text match word for word.
- Never play the video or the audio.
- One film per folder. Never edit `films/_template` or `films/one-word` for a new film.

## Cheat sheet
```python
# shots.py
shot((3, 0), "town", "kerb_east", {"sam": dict(mark="a", pose=[(0, "inhale"), (t, "shout")], face=[(0, "gasp"), (t, "yell")])},
     cam=dict(dolly=0.2), fx=[dict(fx="word", obj="sam", who="sam", t=t)], peek=0.9)
shot((7, 4), "office", "book", cam=dict(push=0.16), fx=[dict(fx="show", obj="stamp_mark", slam=True)])
shot((4, 0), "street", "taxi", {"uncle": dict(mark="a", pose="hail")},
     fx=[dict(fx="move", obj="taxi", **{"from": "taxi_from", "to": "taxi_to"}, t0=T(4, 0) - 0.1, t1=T(5, 0) + 0.6)])
```
