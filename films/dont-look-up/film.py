"""Don't Look Up: this film's own hand props (hooks called by engine/director.py).

Per-character keys used in shots.py:
    torch=True | [(on, off), ...]     the narrator's flashlight (glow on during those times)
    bucket=True                       Grandma's bucket, hanging from her right hand (pose "hold")
    gauge=True                        the guard's chin gauge, held out (pose "point")
    drawing=True                      Mia's star drawing, held up in front (pose "hold")
Each hand prop is turned back upright by the arm's forward angle of the pose it is made for.
"""
import math

import shots as SH
from shapes import star5

TORCH = {}
PROPS = {}


def _upright(D, name, who, fwd, hand="r"):
    av = D.CAST[who]
    D.k.use_collection(av.coll)
    return D.k.group(name, (0, 0, 0), rot=(fwd, 0, 0), parent=av.hand_r if hand == "r" else av.hand_l)


def build(D):
    k, CAST = D.k, D.CAST
    # the narrator's flashlight (arm forward 92 in pose "torch")
    av = CAST["kid"]
    k.use_collection(av.coll)
    g = k.group("kid_torch", (0, 0, 0.3), parent=av.hand_r)
    k.add("kid_torch_body", k.cyl(0.17, 0.75, 16), k.mat("torch_body", "#d7392f", 0.4), (0, 0, -0.1), parent=g, bevel=0.03)
    k.add("kid_torch_head", k.cone(0.2, 0.3, 16, r2=0.3), k.mat("torch_head", "#c8ccd4", 0.3), (0, 0, -0.6), rot=(180, 0, 0), parent=g)
    k.add("kid_torch_lens", k.cyl(0.25, 0.04, 24), k.mat("torch_lens", "#33405a", 0.2), (0, 0, -0.755), parent=g)
    glow = k.group("kid_torch_glow", (0, 0, -0.78), parent=g)
    gm = k.mat("torch_glow", "#fff3b0", 0.3, emit=14.0)
    k.add("kid_beam", k.cyl(0.36, 0.05, 24), gm, (0, 0, 0), parent=glow)
    for a in (0, 60, 120):
        k.add("kid_ray", k.box(2.3, 0.07, 0.03), gm, (0, 0, -0.02), rot=(0, 0, a), parent=glow)
    lamp = k.point_light("kid_torch_light", (0, 0, -0.5), energy=900, color="#ffe9a8", radius=0.3, parent=glow)
    TORCH["kid"] = dict(group=g, glow=glow, lamp=lamp)

    # Grandma's bucket (pose "hold": arm forward 66)
    g = _upright(D, "gma_bucket", "gma", 66)
    k.add("gb_pail", k.cone(0.75, 1.2, 24, r2=0.6), k.mat("gb_pail", "#3fa0d8", 0.35), (0, 0, -0.95), parent=g, bevel=0.03)
    k.add("gb_rim", k.cyl(0.78, 0.1, 24), k.mat("gb_rim", "#2b7fb4", 0.35), (0, 0, -0.35), parent=g)
    k.add("gb_handle", k.box(0.08, 0.08, 0.5), k.mat("gb_handle", "#8f969e", 0.3), (0, 0, -0.1), parent=g)
    PROPS["bucket"] = ("gma", g)

    # the guard's chin gauge (pose "point": arm forward 86): a yellow half dial with a red needle
    g = _upright(D, "guard_gauge", "guard", 86)
    dial = k.group("gauge_dial", (0, -0.55, 0.15), rot=(0, 90, 0), parent=g)
    k.add("gg_disc", k.cyl(0.75, 0.08, 32), k.mat("gg_disc", "#ffd400", 0.4), (0, 0, 0), parent=dial, bevel=0.02)
    k.add("gg_needle", k.box(0.07, 0.7, 0.04), k.mat("gg_needle", "#d7262b", 0.4), (0, -0.3, 0.06), rot=(0, 0, 25), parent=dial)
    for a in range(-60, 61, 20):
        r = math.radians(a)
        k.add("gg_tick", k.box(0.04, 0.2, 0.03), k.mat("gg_tick", "#1c1c22", 0.5), (0.6 * math.sin(r), -0.6 * math.cos(r), 0.05),
              rot=(0, 0, a), parent=dial)
    PROPS["gauge"] = ("guard", g)

    # Mia's star drawing (pose "hold": arm forward 66), held in front of her chest
    g = _upright(D, "mia_drawing", "mia", 66)
    paper = k.group("md_paper", (-0.75, -0.35, -0.55), rot=(90, 0, 0), parent=g)
    k.add("md_sheet", k.box(1.9, 2.4, 0.04), k.mat("md_sheet", "#fffdf6", 0.8), (0, 0, 0), parent=paper)
    k.add("md_star", star5(0.75, 0.05), k.mat("md_star", "#f2b81a", 0.7), (0, 0, 0.05), parent=paper)
    PROPS["drawing"] = ("mia", g)


def begin(D, sh, t):
    for tc in TORCH.values():
        D.set_visible(tc["group"], False)
    for who, g in PROPS.values():
        D.set_visible(g, False)


def char(D, sh, who, cs, av, t):
    if "torch" in cs and who in TORCH:
        tc = TORCH[who]
        D.set_visible(tc["group"], True)
        on = cs["torch"] is True or (isinstance(cs["torch"], list) and any(a <= t < b for a, b in cs["torch"]))
        D.set_visible(tc["glow"], on, 1.0)
        tc["lamp"].data.energy = 900 if on else 0
    for key, (owner, g) in PROPS.items():
        if cs.get(key) and who == owner:
            D.set_visible(g, True)


FX = {}
