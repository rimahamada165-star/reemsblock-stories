---
name: kit-setup
description: Check, finish, repair or update the Block Story Kit installation — run the doctor and ask the user to install what's missing (Node.js, ffmpeg, uv, Blender 5.2 LTS), finish an interrupted setup (npm install, fonts, faces, sounds, kit.config.json), fix render problems (sandbox, GPU, black stills, slow renders, a Blender error), connect or switch a voice or music tool, or update the kit from a newer kit file. Use for "set this up", "finish the setup", "run the doctor", "the doctor shows ✗", "the stills are black", "rendering is slow", "what can this kit do?".
---

# Kit setup and repair

## Finish the setup (when `kit.config.json` is missing)
1. `node tools/doctor.mjs`. System software missing → ask the user to install it with the printed command; never run
   an installer that needs their password.
2. After a yes: `npm install` (three small font packages).
3. `node tools/fonts.mjs` · `node tools/faces.mjs` · `node tools/sounds.mjs` (all made on this computer, seconds each).
4. Copy `kit.config.example.json` to `kit.config.json`; set `version` (from `package.json`), `setupDate` (today), and
   `blender` only if it isn't in a standard place.
5. `node tools/doctor.mjs` → **ready**. Then `node tools/sheet.mjs _template` and look at `out/_template/sheet.jpg`:
   seven stills of a small town (a street, a yellow sign, a red car passing a kid, the kid shouting "SAM!", an old man
   in a green cardigan).

## The doctor's lines
| Line | Who fixes it | How |
|---|---|---|
| Node.js, ffmpeg, uv, Blender | the user | the exact command is printed, per system. Windows: a new terminal after winget |
| npm packages (fonts) | you, after a yes | `npm install` |
| fonts, faces, sound effects | you | `node tools/fonts.mjs`, `faces.mjs`, `sounds.mjs` |
| kit.config.json | you | step 4 above |

Blender in an unusual place: set `kit.config.json → "blender"` to the full path of the program (or the `BLENDER`
environment variable). Blender 5.2 LTS is the tested version; 4.2 and newer should work, so check the stills.

## Renders and stills
- **A still fails or is black inside a sandbox:** Blender needs the GPU. Run the tool with the sandbox disabled, or
  ask the user to run the same command in a normal terminal.
- **"Blender stopped with an error":** the tool prints the end of the log and the log's path (`out/<film>/logs/`).
  A Python traceback names the file and line: usually a typo in `shots.py` or a set, a mark or view name that
  doesn't exist, or a face / pose name not in the lists of `engine/README.md`.
- **Slow renders:** `kit.config.json → render.processes` (default 3). Use 2 on a machine with 16 GB of memory or less,
  4 on a large desktop. `--draft` renders at a quarter of the pixels and half the frames. Close other heavy apps.
- **A render was interrupted:** run the same `render.mjs` command again; it renders only the missing frames.
- **The text looks different from the examples:** the fonts are missing (`node tools/fonts.mjs`); the engine falls
  back to a system font.
- **Captions don't appear:** ffmpeg was built without `libass`. The doctor's "ffmpeg: filters" line shows it; install
  the full build it names.

## Voice and music tools
- Look at your own tools for a text-to-speech or music generator. Propose it; never assume.
- The first use: read the tool's options, show the cost, ask, generate one script, shape and measure it
  (`voice-over` skill), and record what worked in `kit.config.json → voice` (or `music`).
- Never ask for or handle API keys. If a tool needs connecting, the user does it in their app.

## "What can this kit do?"
Narrated 3D story shorts with block characters, 9:16, under a minute or longer: its own characters (13 hair and hat
styles, 8 tops, real cloth, 16 faces, 20 poses), any set built from simple shapes, signs and paper props that appear
on the spoken word, floating 3D words, five lighting presets and four moods, one-word captions, a voice shaped to the
style, 18 code-made sounds and 4 music moods. Offer two example requests from `README.md`.

## Update from a newer kit file
1. Back up `STYLE.md` and `STORY.md` (the user's notes), `kit.config.json`, and anything the user changed in
   `engine/` or `tools/`.
2. `node tools/unpack.mjs "<new kit file>" --force`. The user's films (`films/<their slugs>`), `assets/` and `out/`
   are never in the kit file and stay untouched.
3. Merge the notes back. Run `npm install` if `package.json` changed, then `fonts.mjs`, `faces.mjs`, `sounds.mjs`,
   set `version` in `kit.config.json`, then the doctor and one starter sheet.
