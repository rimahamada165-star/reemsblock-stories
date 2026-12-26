---
name: render-review
description: The review every finished story short gets before delivery — contact sheets of the final MP4 (tools/review.mjs) read by a separate reviewer agent with fresh eyes, plus the measured checks from tools/finish.mjs (size, frame rate, length, loudness, flicker per shot); the reviewer lists every defect with its time and severity; fix the must-fix and should-fix items by re-rendering only those shots. Use after every finish, or when the user says "review it", "check the frames", "something flickers", "something looks off at 0:12".
---

# Review before delivery

You built the film, so you see what you meant. A separate agent looks at the frames cold.

1. **Sheets:** `node tools/review.mjs <slug>` → `out/<slug>/review/sheet_NN.jpg` (a frame every 0.5 s, captions in).
2. **Brief a reviewer agent** (read-only) with the sheets, `films/<slug>/story.py`, the shot table
   (`node tools/sheet.mjs <slug> --info`) and `STYLE.md`. Ask it to check, and to give a time for every finding:
   - **Story:** the picture shows what the caption says at that moment; nothing arrives before its word.
   - **Bodies:** an arm, a hand or a prop passing through a body or a head; a character facing the wrong way; feet
     off the ground.
   - **Text:** a sign or page cut off by the frame, covered by the caption, unreadable, or misspelled against the
     script.
   - **Captions:** over a face or over the key text of a shot.
   - **Framing:** a subject too small; an empty or dark frame; two shots in a row that look the same.
   - **Flicker and pops:** an area that changes for one frame and returns; a prop appearing for a single frame.
   - **Continuity:** an expression or prop that jumps between two shots that should match.
   It writes `out/<slug>/REVIEW.md`: each defect with its time, shot number and severity (must-fix, should-fix, nit),
   and the weakest moment.
3. **The measurements.** `finish.mjs` printed the flicker count per shot. A **static** shot (no walking, no blinking
   light, no shake) with a count above 0 is a real flicker: look at it with
   `node tools/sheet.mjs <slug> --times <t> <t+0.02> <t+0.04>`. The cause is almost always two surfaces on the same
   plane in a set: offset one by 0.05.
4. **Fix** every must-fix and should-fix: change the set or the shot, re-still, then
   `node tools/render.mjs <slug> --shots <numbers>` and `node tools/finish.mjs <slug>`. Review again when a must-fix
   was found.
5. Name what is left (the nits) in the delivery.
