"""Grandma's Secret: this film's own costumes, props and the talking mouths (hooks called by engine/director.py).

Costumes (always on): Reem's white hijab and rosy cheeks; Sami's headphones; Grandma Huda's plum hijab, long skirt
and pearl buttons; the baker's chef hat, apron and belly. The dog is built here too (char name "dog" is a hidden
stand-in avatar; the dog follows it).
Per-character keys used in shots.py:
    stache=True | [(time, bool), ...]     a fake black mustache on the face (the stakeout)
    talk=False                            switch the talking mouth off for this character in this shot
Talking: while a character's own words are spoken (story.LINE_SPEAKER + words.json), their mouth flaps between their
shot face and the same face with a talking mouth (faces/talk/<face>.png: the eyes and brows don't change), under 4
times a second. The narrator's words never move a mouth.
"""
import json
import math
from pathlib import Path

import story

HERE = Path(__file__).resolve().parent
PROPS = {}                      # (who, kind) -> [objects]
CHAR_OF = {"reem": "reem", "grandma": "huda", "baker": "baker"}   # speaker in story.py -> cast name
SPOKEN = {}                     # cast name -> [(start, end)] of their words
try:
    for w in json.load(open(HERE / "words.json")):
        who = CHAR_OF.get(story.LINE_SPEAKER[w["line"]])
        if who:
            SPOKEN.setdefault(who, []).append((w["start"], w["end"]))
except FileNotFoundError:
    pass


def _in(av_coll, D):
    D.k.use_collection(av_coll)


def hijab(D, who, cloth_col, band_col):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    cloth = k.mat("hijab_" + who, cloth_col, 0.9)
    band = k.mat("hijab_band_" + who, band_col, 0.9)
    g = k.group("hijab_" + who, (0, 0, 0), parent=av.head)

    def cutter(name, r, depth, y):
        c = k.add(name, k.cyl(r, depth, 64), None, (0, y, -0.03), rot=(90, 0, 0), parent=g)
        c.scale = (0.98, 1.1, 1.0)
        c.hide_render = True
        c.hide_viewport = True
        return c

    def cut(ob, c):
        m = ob.modifiers.new("cut_" + c.name, "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"

    # The dome is roomy enough that the head's bevelled top and bottom edges stay inside it (at 0.76 they
    # touched the surface and showed as skin above the brow and at the jaw), and a neck piece under it closes
    # the gap down to the drape, so no skin or collar shows when the head nods or turns.
    face = cutter("hj_cut_" + who, 0.5, 3.0, -0.8)
    dome = k.add("hj_dome_" + who, k.ball(0.8, 1.0, 1.0, 1.1), cloth, (0, 0.0, -0.02), parent=g, smooth=True)
    cut(dome, face)
    neck = k.add("hj_neck_" + who, k.cyl(0.74, 0.7, 48), cloth, (0, 0.04, -0.93), parent=g, smooth=True)
    neck.scale = (1.0, 0.88, 1.0)
    rim = k.add("hj_rim_" + who, k.cyl(0.54, 0.12, 64), band, (0, -0.68, -0.03), rot=(90, 0, 0), parent=g)
    rim.scale = (0.98, 1.1, 1.0)
    cut(rim, cutter("hj_rimhole_" + who, 0.47, 0.6, -0.68))
    k.add("hj_drape_" + who, k.ball(1.0, 1.12, 0.78, 0.42), cloth, (0, -0.04, 1.72), parent=av.body, smooth=True)
    k.add("hj_fold_" + who, k.ball(0.62, 1.0, 0.5, 0.75), cloth, (-0.35, -0.42, 1.45), rot=(0, 18, 0), parent=av.body, smooth=True)


def cheeks(D, who, col="#f2a0a6"):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    m = k.mat("cheek_" + who, col, 0.7)
    for sx in (-1, 1):
        k.add("cheek_" + who, k.ball(0.11, 1.4, 0.3, 0.8), m, (sx * 0.33, -0.5, -0.12), rot=(0, 0, sx * 34), parent=av.head, smooth=True)


def reem_look(D):
    k = D.k
    av = D.CAST["reem"]
    k.use_collection(av.coll)
    # a little yellow crossbody bag
    strap = k.mat("reem_strap", "#e0a23a", 0.6)
    k.add("reem_strap", k.box(0.16, 1.08, 2.9), strap, (0, 0, 1.0), rot=(0, 42, 0), parent=av.body)
    k.add("reem_bag", k.box(0.75, 0.32, 0.6), k.mat("reem_bag", "#ffc83a", 0.55), (0.82, -0.58, 0.28), parent=av.body)
    k.add("reem_flap", k.box(0.77, 0.34, 0.24), k.mat("reem_flap", "#f0a81f", 0.55), (0.82, -0.6, 0.5), parent=av.body)


def sami_look(D):
    k = D.k
    av = D.CAST["sami"]
    k.use_collection(av.coll)
    dark = k.mat("hp_band", "#23252e", 0.4)
    cup = k.mat("hp_cup", "#2fd0c0", 0.35)
    # headphones resting around the neck
    ring = k.add("hp_ring", k.cyl(0.78, 0.14, 40), dark, (0, -0.02, 2.06), parent=av.body)
    ring.scale = (1.0, 0.72, 1.0)
    for sx in (-1, 1):
        k.add("hp_cup", k.cyl(0.26, 0.2, 24), cup, (sx * 0.62, -0.28, 2.02), rot=(0, 90, 0), parent=av.body)


def huda_look(D):
    k = D.k
    av = D.CAST["huda"]
    k.use_collection(av.coll)
    skirt = k.mat_tex("huda_skirt", "stripes", "#4f6b3a", "#5d7a45", 9.0)
    hem_m = k.mat("huda_hem", "#d7b45a", 0.5)
    stand = [k.add("huda_skirt", k.cone(1.3, 2.55, 40, r2=1.08), skirt, (0, 0, -1.05), parent=av.body),
             k.add("huda_hem", k.cyl(1.32, 0.12, 40), hem_m, (0, 0, -2.3), parent=av.body)]
    # sitting: the straight skirt would go down through the seat, so a lap skirt that turns with the legs
    # (parented to the left hip, wide enough for both legs) takes its place, with a short wrap at the waist
    hip = av.leg["l"]
    sit = [k.add("huda_skirt_lap", k.box(2.36, 1.22, 2.0), skirt, (0.5, 0, -0.42), parent=hip, bevel=0.18),
           k.add("huda_hem_lap", k.box(2.4, 1.26, 0.12), hem_m, (0.5, 0, -1.4), parent=hip, bevel=0.04),
           k.add("huda_skirt_waist", k.cyl(1.16, 0.7, 40), skirt, (0, 0, -0.15), parent=av.body, smooth=True)]
    PROPS[("huda", "skirt_stand")] = stand
    PROPS[("huda", "skirt_sit")] = sit


def baker_look(D):
    k = D.k
    av = D.CAST["baker"]
    k.use_collection(av.coll)
    white = k.mat("chef_white", "#fbfaf6", 0.8)
    k.add("chef_band", k.cyl(0.66, 0.42, 48), white, (0, 0, 0.72), parent=av.head)
    for dx, dy in ((0, 0), (-0.32, 0.05), (0.32, 0.05), (0, 0.3), (0, -0.25)):
        k.add("chef_puff", k.ball(0.5, 1, 1, 0.8), white, (dx, dy, 1.25), parent=av.head, smooth=True)
    k.add("belly", k.ball(0.95, 1.0, 0.42, 0.9), white, (0, -0.25, 0.75), parent=av.body, smooth=True)
    k.add("apron", k.box(1.75, 0.1, 1.6), white, (0, -0.56, -0.35), parent=av.body)
    k.add("apron_bib", k.box(1.2, 0.1, 0.9), white, (0, -0.56, 1.5), parent=av.body)
    k.add("apron_pocket", k.box(0.9, 0.12, 0.42), k.mat("apron_pocket", "#e8e4da", 0.8), (0, -0.62, -0.55), parent=av.body)
    for sx in (-1, 1):
        k.add("apron_strap", k.box(0.14, 0.9, 0.12), white, (sx * 0.55, -0.1, 1.98), parent=av.body)


def stache(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    g = k.group("stache_" + who, (0, -0.63, -0.1), parent=av.head)
    m = k.mat("fake_stache", "#15110f", 0.6)
    for sx in (-1, 1):
        k.add("stache", k.ball(0.2, 1.4, 0.4, 0.6), m, (sx * 0.15, 0, 0), rot=(0, sx * -14, 0), parent=g, smooth=True)
    PROPS[(who, "stache")] = [g]


def dog(D):
    """A ginger block dog, parented to the hidden 'dog' stand-in avatar's root."""
    k = D.k
    av = D.CAST["dog"]
    k.use_collection(av.coll)
    fur = k.mat_tex("dog_fur", "noise", "#d88a3c", "#e9a35a", 2.0)
    cream = k.mat("dog_cream", "#f6e2c2", 0.8)
    dark = k.mat("dog_dark", "#2a1d16", 0.5)
    g = k.group("pup", (0, 0, 0), parent=av.root)
    k.add("pup_body", k.box(1.3, 2.4, 1.1), fur, (0, 0.3, 1.45), parent=g)
    for sx in (-1, 1):
        for sy in (-0.5, 1.1):
            k.add("pup_leg", k.box(0.38, 0.38, 1.0), fur, (sx * 0.42, sy, 0.5), parent=g)
    head = k.group("pup_head", (0, -1.15, 2.25), parent=g)
    k.add("pup_skull", k.box(1.15, 1.0, 1.0), fur, (0, 0, 0), parent=head)
    k.add("pup_snout", k.box(0.62, 0.55, 0.45), cream, (0, -0.68, -0.2), parent=head)
    k.add("pup_nose", k.ball(0.13), dark, (0, -0.97, -0.05), parent=head, smooth=True)
    for sx in (-1, 1):
        k.add("pup_eye", k.ball(0.1), dark, (sx * 0.27, -0.51, 0.18), parent=head, smooth=True)
        k.add("pup_brow", k.box(0.24, 0.05, 0.06), dark, (sx * 0.27, -0.52, 0.36), rot=(0, sx * 22, 0), parent=head)
        k.add("pup_ear", k.box(0.24, 0.42, 0.75), k.mat("dog_ear", "#9c5a26", 0.8), (sx * 0.66, 0.0, -0.15), rot=(0, sx * -12, 0), parent=head)
    k.add("pup_tail", k.box(0.2, 0.2, 0.9), fur, (0, 1.6, 2.1), rot=(-35, 0, 0), parent=g)
    for part in av.coll.objects:
        if not part.name.startswith("pup") and part.type in ("MESH", "CURVE", "FONT"):
            part.hide_render = True
    PROPS[("dog", "body")] = [g]


# ---------------------------------------------------------------- hand props: hold="walkie" | "cookie" | "box" | "bag"
HOLD_FWD = {"walkie": 100, "cookie": 120, "box": 80, "bag": 0}     # the arm's forward angle the prop is levelled for


def hand_props(D, who, kinds):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    for kind in kinds:
        hand = av.hand_l if kind == "bag" else av.hand_r
        g = k.group("hold_%s_%s" % (kind, who), (0, 0, 0), rot=(HOLD_FWD[kind], 0, 0), parent=hand)
        if kind == "walkie":
            k.add("wk_body", k.box(0.42, 0.26, 0.8), k.mat("wk_body", "#ffcf2e", 0.4), (0, -0.35, 0.35), parent=g, bevel=0.08)
            k.add("wk_grill", k.box(0.3, 0.05, 0.3), k.mat("wk_grill", "#2a2a30", 0.5), (0, -0.53, 0.45), parent=g)
            k.add("wk_ant", k.cyl(0.04, 0.55, 8), k.mat("wk_ant", "#2a2a30", 0.4), (0.14, -0.35, 1.0), parent=g)
        elif kind == "cookie":
            k.add("hc_dough", k.cyl(0.42, 0.14, 20), k.mat_tex("hc_dough", "noise", "#c98a45", "#d9a35a", 3.0), (0, -0.45, 0.2), rot=(90, 0, 0), parent=g, bevel=0.05)
            for j in range(3):
                k.add("hc_chip", k.ball(0.07), k.mat("hc_chip", "#3a2416", 0.5), (0.2 * (j - 1), -0.54, 0.2 + 0.1 * (j % 2)), parent=g, smooth=True)
        elif kind == "box":
            k.add("hb_box", k.box(1.6, 1.2, 0.6), k.mat_tex("hb_pink", "stripes", "#ffb7c9", "#ffffff", 3.0, plane="xz"), (0, -0.7, 0.3), parent=g, bevel=0.04)
            k.add("hb_label", k.box(0.8, 0.05, 0.35), k.mat("hb_label", "#fffaf0", 0.6), (0, -1.32, 0.3), parent=g)
        elif kind == "bag":
            k.add("bag_body", k.box(1.1, 0.5, 0.9), k.mat("bag_body", "#5e2246", 0.5), (0, 0, -0.75), parent=g, bevel=0.12)
            k.add("bag_strap", k.box(0.08, 0.1, 0.7), k.mat("bag_strap", "#d7b45a", 0.4), (0, 0, -0.15), parent=g)
        PROPS[(who, "hold_" + kind)] = [g]


def build(D):
    hijab(D, "reem", "#f6f3ec", "#e4ddd0")
    cheeks(D, "reem")
    reem_look(D)
    sami_look(D)
    cheeks(D, "sami", "#e98f86")
    hijab(D, "huda", "#7a2f5c", "#5e2246")
    huda_look(D)
    baker_look(D)
    for who in ("reem", "sami"):
        stache(D, who)
    dog(D)
    hand_props(D, "reem", ["walkie", "box"])
    hand_props(D, "sami", ["walkie", "cookie"])
    hand_props(D, "huda", ["bag", "cookie"])
    hand_props(D, "baker", ["box"])


def begin(D, sh, t):
    for (who, kind), objs in PROPS.items():
        if kind == "stache" or kind.startswith("hold_"):
            for g in objs:
                D.set_visible(g, False)


def _at(spec, t):
    if isinstance(spec, list):
        v = spec[0][1]
        for tt, x in spec:
            if t >= tt:
                v = x
        return v
    return spec


TALK_OPEN, TALK_CYCLE = 0.15, 0.27     # mouth open 0.15 s, closed 0.12 s: under 4 flaps a second
TALK_JOIN = 0.25                        # words closer than this count as one stretch of talking


def _stretches(spans):
    out = []
    for a, b in sorted(spans):
        if out and a - out[-1][1] < TALK_JOIN:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


TALK_STRETCH = {who: _stretches(sp) for who, sp in SPOKEN.items()}


def _talking(who, t):
    # the clock runs from the start of a stretch of talking, not from each word, so short words never
    # make the mouth snap open and shut faster than the cycle
    for a, b in TALK_STRETCH.get(who, ()):
        if a - 0.02 <= t <= b:
            return (t - a) % TALK_CYCLE < TALK_OPEN
    return False


def char(D, sh, who, cs, av, t):
    if who == "huda":
        legs = [abs(math.degrees(av.leg[s].rotation_euler.x)) for s in ("l", "r")]
        seated = min(legs) > 35
        for ob in PROPS[("huda", "skirt_stand")]:
            D.set_visible(ob, not seated)
        for ob in PROPS[("huda", "skirt_sit")]:
            D.set_visible(ob, seated)
    if cs.get("stache") and _at(cs["stache"], t) and (who, "stache") in PROPS:
        D.set_visible(PROPS[(who, "stache")][0], True)
    h = cs.get("hold")
    if h and (who, "hold_" + h) in PROPS:
        D.set_visible(PROPS[(who, "hold_" + h)][0], True)
    if cs.get("talk", True) and _talking(who, t):
        # same eyes and brows as the shot face, only the mouth changes (engine/faces_gen.py → faces/talk/)
        av.set_face("talk/" + _at(cs.get("face", "happy"), t))


FX = {}
