"""One Word: this film's own props and effects (hooks called by engine/director.py).

Props:   a flashlight for each of the two friends, the clerk's dictionary and stamp.
Per-character keys used in shots.py:   torch=True | [(on, off), ...] (+ glow=scale)   and   book=True
Effects: mega  (the long word typed out letter by letter in front of the speaker)
         block (the same word as a three-line block above him, shaking)
         sky   (the three lines stretched across the sky in the last shot)
"""
import math
from math import sin

import shots as SH

TORCH = {}
DICTBOOK = None
BLOCK = BLOCK_BACK = None
SKY_WIDTH = BLOCK_WIDTH = 1.0


def build(D):
    global DICTBOOK, BLOCK, BLOCK_BACK, SKY_WIDTH, BLOCK_WIDTH
    import bpy
    k, CAST = D.k, D.CAST
    # flashlights for the two friends
    for who in ("milo", "finn"):
        av = CAST[who]
        k.use_collection(av.coll)
        g = k.group(who + "_torch", (0, 0, 0.3), parent=av.hand_r)
        k.add(who + "_torch_body", k.cyl(0.17, 0.75, 16), k.mat("torch_body", "#d7392f", 0.4), (0, 0, -0.1), parent=g, bevel=0.03)
        k.add(who + "_torch_head", k.cone(0.2, 0.3, 16, r2=0.3), k.mat("torch_head", "#c8ccd4", 0.3), (0, 0, -0.6), rot=(180, 0, 0), parent=g)
        k.add(who + "_torch_lens", k.cyl(0.25, 0.04, 24), k.mat("torch_lens", "#33405a", 0.2), (0, 0, -0.755), parent=g)
        glow = k.group(who + "_torch_glow", (0, 0, -0.78), parent=g)
        gm = k.mat("torch_glow", "#fff3b0", 0.3, emit=14.0)
        k.add(who + "_beam", k.cyl(0.36, 0.05, 24), gm, (0, 0, 0), parent=glow)
        for a in (0, 60, 120):
            k.add(who + "_ray", k.box(2.3, 0.07, 0.03), gm, (0, 0, -0.02), rot=(0, 0, a), parent=glow)
        lamp = k.point_light(who + "_torch_light", (0, 0, -0.5), energy=900, color="#ffe9a8", radius=0.3, parent=glow)
        TORCH[who] = dict(group=g, glow=glow, lamp=lamp)

    # the clerk's dictionary (only shown when asked) and his stamp
    k.use_collection(CAST["clerk"].coll)
    DICTBOOK = k.group("dictbook", (0.5, -0.75, -0.2), parent=CAST["clerk"].hand_l)
    k.add("dictbook_cover", k.box(2.2, 0.7, 2.8), k.mat("dict_cover", "#2f6f4f", 0.6), (0, 0, 0), parent=DICTBOOK, bevel=0.05)
    k.add("dictbook_pages", k.box(2.0, 0.5, 2.82), k.mat("dict_pages", "#f6f1e2", 0.8), (0, -0.02, 0), parent=DICTBOOK)
    k.text("TOWN\nDICTIONARY", 0.27, "#f2c230", (0, -0.37, 0.3), parent=DICTBOOK)
    stamp = D.SETS["office"]["props"].get("stamp")
    if stamp is not None:
        CAST["clerk"].attach(stamp, "r")
        stamp.rotation_euler = (0, 0, 0)

    # the long word, three ways
    D.make_word("mega", "", 0.78, "#ffd84a", align="RIGHT")
    D.make_word("sky", SH.MEGA_LINES, 1.0, "#ffe066")
    k.use_collection(D._fx)
    BLOCK = k.text(SH.MEGA_LINES, 1.0, "#ffd84a", rot=(0, 0, 0), extrude=0.09, emit=0.9, name="word_block", align="LEFT", line=1.15)
    BLOCK_BACK = k.text(SH.MEGA_LINES, 1.0, "#2a1f4a", (0.07, -0.07, -0.12), rot=(0, 0, 0), extrude=0.05, name="wordshadow_block",
                        parent=BLOCK, align="LEFT", line=1.15)
    bpy.context.view_layer.update()
    SKY_WIDTH = D.WORDS["sky"][0].dimensions.x
    BLOCK_WIDTH = BLOCK.dimensions.x


def begin(D, sh, t):
    for tc in TORCH.values():
        D.set_visible(tc["group"], False)
    D.set_visible(DICTBOOK, False)
    D.set_visible(BLOCK, False)


def char(D, sh, who, cs, av, t):
    if "torch" in cs:
        tc = TORCH[who]
        D.set_visible(tc["group"], True)
        on = cs["torch"] is True or (isinstance(cs["torch"], list) and any(a <= t < b for a, b in cs["torch"]))
        D.set_visible(tc["glow"], on, cs.get("glow", 1.0))
        tc["lamp"].data.energy = 900 if on else 0
    if cs.get("book"):
        D.set_visible(DICTBOOK, True)


def fx_mega(D, sh, fx, t):
    front, back = D.WORDS["mega"]
    if t < fx["t0"]:
        return
    g = D.clamp((t - fx["t0"]) / (fx["t1"] - fx["t0"]))
    n = max(1, int(round(len(SH.MEGA) * g)))
    front.data.body = back.data.body = SH.MEGA[:n]
    front.location = D.mouth(fx["who"]) - D.cam_fwd * 1.2 + D.V((0, 0, fx.get("up", 0.75)))
    front.rotation_euler = D.cam_rot
    front.rotation_euler.rotate_axis("Z", math.radians(fx.get("roll", -5)))
    D.set_visible(front, True, fx.get("size", 1.0))


def fx_block(D, sh, fx, t):
    if t < fx["t0"]:
        return
    g = D.clamp((t - fx["t0"]) / (fx["t1"] - fx["t0"]))
    n = max(1, int(round(len(SH.MEGA) * g)))
    body, seen = "", 0
    for ch in SH.MEGA_LINES:
        if ch != "\n":
            if seen >= n:
                break
            seen += 1
        body += ch
    BLOCK.data.body = BLOCK_BACK.data.body = body
    size = fx.get("size", 0.4)
    BLOCK.location = D.mouth(fx["who"]) - D.cam_fwd * 1.0 - D.cam_right * (BLOCK_WIDTH * size / 2) + D.V((0, 0, fx.get("up", 2.6)))
    BLOCK.rotation_euler = D.cam_rot
    D.set_visible(BLOCK, True, size * (1 + 0.035 * sin(t * 40)))


def fx_sky(D, sh, fx, t):
    front, back = D.WORDS["sky"]
    a, b = (D.V(p) for p in D.S["anchors"]["word_line"])
    front.location = D.O + (a + b) / 2 + D.V((0, 0, 0.6 * sin(t * 1.3)))
    front.rotation_euler = D.cam_rot
    front.rotation_euler.rotate_axis("Z", math.radians(fx.get("roll", 5)))
    g = D.pop((t - sh["t0"]) / 0.5)
    D.set_visible(front, True, g * fx.get("fit", 1.0) * (a - b).length / SKY_WIDTH)


FX = {"mega": fx_mega, "block": fx_block, "sky": fx_sky}
