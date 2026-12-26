# The engine: reference

Python that runs inside Blender (no window) and builds every frame from code. Nothing is keyframed: for any time `t`
the whole scene is computed from the film's shot list, so any frame renders alone, in any order, on any number of
processes.

| File | What it holds |
|---|---|
| `kit.py` | shapes, materials, text, lights, camera, render (imported as `k` everywhere) |
| `avatar.py` | the block character: body, clothes, hair, accessories, poses, faces |
| `look.py` | sky, sun, haze, colour grade, bloom, depth of field, the procedural textures |
| `pieces.py` | ready-made set pieces: house, tree, lamp post, fence, mailbox, car |
| `director.py` | builds a film and renders it from its shot list (the tools call it) |
| `preview.py` | set and cast previews (the tools call it) |
| `timing.py` | word times from the narration, or an estimate from the script |
| `faces_gen.py` | draws the face expressions (run by `tools/faces.mjs`) |

**Units.** A character is 5.2 units tall and 4 wide with arms, feet at z = 0. `yaw 0` faces −Y; `yaw 90` faces +X.
All angles are degrees. Colours are `"#rrggbb"`.

## A film folder (`films/<slug>/`)
```
story.py    TAKES (the script), SAY, KEEP, WPM, optional caption(w, text)
shots.py    SETS, CAST, WORDS3D (optional), build_shots()
sets/       one module per location: build(k) -> {"views", "props", "anchors"}
sound.py    MUSIC, MUSIC_UNDER, cues(T)
film.py     optional hooks: build(D), begin(D, sh, t), char(D, sh, who, cs, av, t), FX = {...}
words.json  word times (written by tools/words.mjs from the narration)
audio/      vo_raw.*, vo.wav, mix.wav, music.mp3 (your own), sfx/ (your own)
```

## Timing: `T(line, word)`
`story.TAKES` is a list of takes; a take is a list of caption lines. Lines are numbered from 0 across all takes; words
from 0 inside a line. `T(12, 3)` is the start time (seconds) of the 4th word of line 12. Shots, effects and sounds are
all placed with `T(...) ± an offset`, so when the voice changes, everything follows.

## A shot
```python
shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.7)
```
| Argument | Meaning |
|---|---|
| `cue` | `(line, word)`: the shot starts 0.05 s before that word. It ends where the next shot starts |
| `set_`, `view` | a module in `sets/` and one of its camera views |
| `chars` | `{name: {...}}`, the characters in the shot (keys below) |
| `cam` | camera moves on top of the view (keys below) |
| `fx` | a list of effects (below) |
| `light` | overrides the view's light: `day`, `morning`, `golden`, `night`, `indoor` |
| `peek` | where in the shot (0–1) the contact-sheet still is taken |

### Character keys
| Key | Meaning |
|---|---|
| `mark="a"` | stand on a mark of the view (`"otherview:mark"` borrows another view's mark). Or `at=(x, y, yaw[, z])` |
| `yaw=`, `off=(dx, dy)` | turn / nudge from the mark |
| `pose=` | a pose name, a pose dict, or `[(time, pose), ...]`: holds each pose and eases into the next over 0.15 s |
| `face=` | an expression name, or `[(time, face), ...]` (hard swaps, like the style) |
| `anim=` | `walk`, `run` (travel along the yaw), `wave`, `wave2` (both arms), `hop`, `tremble` |
| `to_mark=` / `to=(x, y)` | travel there during the shot; `go=`, `arrive=` are times (default: the whole shot) |

Every character also breathes and sways a little by itself.

**Poses** (`avatar.POSES`): `stand`, `wave`, `arms_up`, `shock`, `panic`, `point`, `hail`, `hold`, `hold_up`, `torch`,
`slump`, `inhale`, `shout`, `pant`, `stamp_up`, `stamp_down`, `sit`, `write`, `proud`, `run`. A pose dict uses:
`arm_l` / `arm_r` = `(forward, sideways lift)`, `leg_l` / `leg_r` = forward swing, `head` = `(nod, tilt, turn)`,
`lean`, `roll`, `dz`. Forward 180 is an arm straight up; lift is clamped to 0–90. The rig is built so an arm never
passes through the torso or the head at any angle: keep new poses inside these ranges.

**Faces** (`assets/faces/`): `happy`, `grin`, `shock`, `sad`, `angry`, `smirk`, `scared`, `laugh`, `gasp`, `flat`,
`set` (determined), `frown`, `touched` (teary smile), `talk`, `sleepy`, `yell`. Add one in
`engine/faces_gen.py → EXPRESSIONS` (eyes, brows, mouth), then `node tools/faces.mjs`.

### Camera keys (`cam=dict(...)`)
| Key | Meaning |
|---|---|
| `dolly=0.2` | start 20 % closer along the view axis (negative = further) |
| `push=0.07` | how far it creeps in during the shot (default 0.07: every shot moves a little). `0` locks it |
| `d=(x, y, z)`, `look_d=` | shift the camera / its target (e.g. lower both by 0.6 for a small character) |
| `move=`, `look_move=` | travel during the shot |
| `zoom=`, `zoom_to=` | lens multiplier at the start / end |
| `fstop=2.0` | background blur, as on a real lens at human scale |
| `shake=(time, amount)` | a decaying shake from that moment (impacts only) |

### Effects (`fx=[dict(fx="…", ...)]`)
| `fx` | Keys | What it does |
|---|---|---|
| `show` | `obj`, `t`, `slam=True` | a prop of the set pops on at `t` (or slams on, for a stamp). Hidden before |
| `move` | `obj`, `from`, `to`, `t0`, `t1` | a prop travels between two anchors of the set (a car passing). Off-screen in every shot without it |
| `hide` | `obj` | the prop is gone for this shot |
| `word` | `obj`, `who`, `t`, `rise`, `base`, `side`, `size`, `roll`, `drop=`, `shrink=` | a 3D word from `WORDS3D` floats up from a character's mouth; it can then drop or shrink away |

A film adds its own kinds in `film.py → FX`. `films/one-word/film.py` shows three (a word typed letter by letter, a
shaking block of text, a line across the sky), plus hand props that switch on and off.

## The cast: `CAST = {name: look}`
| Key | Values |
|---|---|
| `skin`, `shirt`, `pants`, `shoes`, `hair` | colours (`shirt` = the top's colour, `pants` = the bottom's) |
| `style` | hair: `short`, `messy`, `quiff`, `spiky`, `curly`, `side`, `bob`, `bun`, `hood`, `cap`, `ballcap`, `bald`, `none` |
| `top` | `hoodie`, `sweater`, `cardigan`, `tee`, `shirt`, `jacket`, `uniform`, `raincoat` |
| `bottom` | `jeans`, `trousers`, `shorts` |
| `fabric` | override the top's cloth: `knit`, `cotton`, `plaid`, `denim`, `twill`, `rain` |
| `stripes`, `sleeves`, `inner`, `accent`, `sole`, `hat`, `hood`, `belt` | extra colours |
| `acc` | a list from `glasses`, `mustache` |
| `scale` | 1 = adult; 0.86 a kid; 0.6 a small child |

The fabrics are procedural (knit ribs, denim weave and stitching, plaid, twill), so clothes have real texture in
close-ups. Look at a cast with `node tools/cast.mjs <film>`.

A non-human character is the same body with a costume: build boxes, cylinders or balls in `film.py → build(D)` and
parent them to `D.CAST[name].body`, `.head`, `.hand_r` or `.hand_l`.

## A set module: `sets/<name>.py`
```python
def build(k):
    k.add("ground", k.box(220, 220, 0.2), k.mat_tex("grass", "noise", "#3f8f34", "#6fc24a", 0.35), (0, 0, -0.1))
    ...
    return {"views": {...}, "props": {...}, "anchors": {...}}
```
- **views**: `name: dict(cam=(x, y, z), look=(x, y, z), lens=35, fstop=2.0, light="day", marks={"a": (x, y, yaw[, z])})`.
  Design the views first: a set is only what its cameras see.
- **props**: objects a shot can `show`, `move` or `hide` by name.
- **anchors**: `(x, y, z, yaw)` points for `move`.
- Look at it with `node tools/set.mjs <film> <set>` (stand-in characters appear on the marks).

### The kit (`k`)
| Call | Makes |
|---|---|
| `k.box(w, d, h)`, `k.cyl(r, h, seg)`, `k.cone(r, h, seg, r2)`, `k.ball(r, sx, sy, sz)` | shapes |
| `k.add(name, shape, material, loc, rot, parent, smooth, bevel)` | an object from a shape. A small `bevel` (0.03–0.15) is the look |
| `k.group(name, loc, rot, parent)` | an empty parent, to move several objects as one prop |
| `k.mat(name, color, rough, emit)` | a plain colour; `emit > 0` glows and blooms |
| `k.mat_tex(name, kind, c1, c2, scale, plane, c3, rough)` | `brick`, `planks`, `checker`, `noise` (grass, sand, water, leaves), `stripes`. `plane`: `xz` / `yz` walls, `xy` floors |
| `k.text(body, size, color, loc, rot, parent, font, align, extrude, line, emit)` | 3D text. `rot=(90, 0, 0)` stands facing −Y; `(0, 0, 0)` lies flat. `font`: `black`, `bold`, `round`, or a path |
| `k.point_light(name, loc, energy, color, radius, parent)` | a lamp |
| `k.light(name, mood)`, `k.grade(mood)` | lighting preset and mood: `flashback_warm`, `sad_cool`, `dream`, `tense`, or a dict of grade keys |
| `k.camera(pos, look, lens, fstop)`, `k.render(path)` | used by the director |

`pieces.py` has `house`, `tree`, `lamp_post`, `fence`, `mailbox`, `car` and the mesh helpers (`obox`, `gable`, `hip`,
`wall_holes`).

## What we learned (don't relearn it)
- **Two faces on the same plane flicker.** Never let two surfaces share a plane (a trim strip flush with a wall, a
  ceiling at the wall's top edge): offset one by at least 0.05, or shrink it. Every flicker found in the first film
  was this, never the lighting.
- **Hands pass through bodies when a pose is invented by eye.** Use the named poses, or keep lift within 0–90 and
  check a still.
- **A floating word needs headroom.** Give the view room above the head, or lower `rise` / `base` and `size`.
- **Text is a prop.** Signs, notes, pages and labels carry most of the jokes: build them in the set and `show` them
  on the exact word.
- **The caption band** (about 60–76 % down the frame) must stay free of faces and signs in every view.
- **Kids need a lower camera.** For a 0.86-scale character use `cam=dict(d=(0, 0, -0.6), look_d=(0, 0, -0.6))`.
- **A set renders only when a shot uses it**, and each set sits 500 units apart, so sets never light each other.
