# break-the-rules

Started 2026-12-31. A music video to the user's own song (audio/music.mp3, not in the repo yet).

## Idea
Four block kids face a squad of soldiers in a ruined, burning city; the kids don't back down and charge. The soldiers'
riot shields say SCHOOL (the song: not wanting to go to school, wanting to break the rules). Cartoon standoff: smoke,
embers, anime faces, no blood.

## Cast and sets
- Kids: Jay (red hoodie, spiky hair, red bandana, backpack, amber eyes), Mira (teal hijab, yellow jacket, violet
  eyes), Tobi (tall, blue ballcap, glasses, green tee, backpack, green eyes), Pip (small, curly ginger, orange
  raincoat, teal eyes).
- Squad: s1..s7 in camo (new `camo` fabric) with helmets + goggles, vests, rifles slung on the back, two SCHOOL
  shields; s3 is the commander (red beret, sunglasses, mustache, badge).
- Set `warzone`: views standoff, squad, boss, leader, crew, charge. Light preset `warzone` (dim, smoky, backlit).
- Faces: the new anime set, `anime/<iris>/<expr>` (engine/faces_gen.py → ANIME).

## Log
- 2026-12-31: 4-second test (6 shots). Rendered as a draft (540×960, 30 fps) in the cloud: full quality there is
  about 5 min a frame on the CPU.
- 2026-12-31: draft finished: 540×960, 30 fps, 4.00 s, −14.3 LUFS (tense placeholder bed + effects). Blender ran out of memory twice on 2 processes in the cloud; finished on 1.
- 2027-01-02: the user's song arrived. audio/music.mp3 = 0:55.0–1:02.8 of it (the line sung twice, 7.8 s; not in git).
  words.json = the sung words' times (faster-whisper on the clip). 10 shots cut on sung words: standoff, squad stomp,
  SCHOOL shield on "school", Jay glare, Jay anger mark on "break", the crew, the commander's shock on "school",
  the charge, the squad panics on "break", the kids jump on "the rules". A warm fill light added in front of the squad.

- 2027-01-02 · song preview draft (540×960, 30 fps, 7.80 s, 234 frames) rendered in the cloud on CPU; -14.1 LUFS, true peak -5 dBFS, no captions. Flicker high points are embers passing the lens (shot 1, 0.8 s) and the charge/panic action (shots 8–9). Measured and frame-checked, not listened to.
