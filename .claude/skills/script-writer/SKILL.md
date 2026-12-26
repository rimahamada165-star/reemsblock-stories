---
name: script-writer
description: Ideas and scripts for block-character story shorts — pitch premises (one impossible rule, a kid narrator, one person they care about, a loophole, a button), write the script in the house pattern at the right word count, fix or tighten a script, write titles and descriptions. Use for "give me ideas", "write the script", "write a story about…", "make it shorter / funnier / sadder", "title ideas", or before any film that has no approved script.
---

# Ideas and scripts

Read `STORY.md` first: it is the pattern (rule → "You see," → world tour → the narrator and one person → the problem
and the loophole → the doing → the world after → the button) and the line rules.

## Ideas
Pitch 5, each in three lines: **the rule** (as line 1 of the script), **who and the deadline**, **the loophole and
the last line**. Vary the feeling (funny, warm, a little sad, eerie). Mark your favourite and say why in one line.
Each must be the user's own: a rule you have seen in another creator's video is not an idea, even reworded.

## The script
1. Answer first: Who is the kid? Who do they care about? What is the deadline? What does the rule's exact wording
   allow that nobody tried? What detail from the first third does the last line turn around?
2. Write it as caption lines grouped in takes (`STORY.md` → "Write it in takes"). Under a minute: **210–240 words**.
   Two minutes: 500–590.
3. Check it:
   - line 1 states the rule; line 2 begins "You see,";
   - every line has a picture (say it in your head: what does the camera show?);
   - sentences of 4–10 words, fragments welcome, no adjective doing the feeling;
   - the thing the ending needs is planted early;
   - count the pictures: about one per second of film.
4. Show the script as plain text with its word count and estimated length, and ask for approval. Change only what the
   user names. The approved script goes into `films/<slug>/story.py` unchanged.

## Words the voice might trip on
Put a spoken spelling in `story.SAY` (`{"achoo": "ah-choo"}`); the caption keeps the script's spelling. Names that
must keep a capital in captions go in `story.KEEP`.

## Titles and descriptions
A title is one or two words naming the rule or the object ("One Word", "The Last Umbrella"). Offer 5. A description
is one plain sentence about the premise. No hashtags unless asked.
