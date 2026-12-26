"""A small town street: road along Y with a zebra crossing at y=-41, sidewalks, a row of houses on both sides, trees,
lamp posts, a rule sign (a prop that can pop on) and a car (a prop that can drive past).

A set module has one function, build(k), and returns:
  views    {name: dict(cam=(x, y, z), look=(x, y, z), lens=35, fstop=2.0 (optional blur), light="day",
                       marks={"a": (x, y, yaw[, z])})}      marks are where characters stand, yaw 0 faces -Y
  props    {name: object}     things shots can show / move / hide by name
  anchors  {name: (x, y, z, yaw)}   points a prop moves between (fx="move")
Units: a character is 5.2 tall. Keep important things out of the caption band (60-76% down the frame).
"""
import random

import pieces as P

ROAD_HW = 6.0                       # road half width
WALK_IN, WALK_OUT = 6.5, 10.0       # sidewalk |x| range
CROSS_Y = -41.0                     # the zebra crossing


def build(k):
    rnd = random.Random(11)
    # ground, road, kerbs, sidewalks
    k.add("ground", k.box(220, 220, 0.2), k.mat_tex("tn_grass", "noise", "#3f8f34", "#6fc24a", 0.35), (0, 0, -0.1))
    k.add("road", k.box(ROAD_HW * 2, 220, 0.1), k.mat_tex("tn_asphalt", "noise", "#3a3d44", "#4b4f57", 1.5, rough=0.9), (0, 0, -0.03))
    for i in range(16):
        y = -105 + i * 14
        if abs(y - CROSS_Y) < 6:
            continue
        k.add("dash", k.box(0.4, 4.0, 0.06), k.mat("tn_line", "#ffd23f", 0.5), (0, y, 0.02))
    for sx in (-1, 1):
        k.add("kerb", k.box(0.5, 220, 0.32), k.mat("tn_kerb", "#d8d4cc", 0.8), (sx * (ROAD_HW + 0.25), 0, 0.12), bevel=0.06)
        k.add("walk", k.box(WALK_OUT - WALK_IN, 220, 0.3), k.mat_tex("tn_walk", "checker", "#b9b4ac", "#cfcac2", 0.28, plane="xy", rough=0.85),
              (sx * (WALK_IN + WALK_OUT) / 2, 0, 0.12))
    zebra = k.mat("tn_zebra", "#f4f1e8", 0.7)
    for i in range(6):
        k.add("zebra", k.box(1.2, 4.6, 0.05), zebra, (-5.0 + i * 2.0, CROSS_Y, 0.02))

    # houses on both sides, facing the road
    houses = [
        (-1, -22, 11, 9, 7, ("planks", "#7fd38a", "#6cc47a"), "#c0392b", "hip"),
        (-1, -41, 12, 10, 7.5, ("brick", "#f2e2b8", "#e8d4a2"), "#5b4bb5", "gable"),
        (-1, -60, 11, 9, 7, ("planks", "#c49be8", "#b78bdd"), "#2f4f8f", "gable"),
        (-1, -3, 12, 10, 7.5, ("brick", "#e8a34f", "#dc9542"), "#3a3a48", "hip"),
        (-1, 16, 11, 9, 7, ("planks", "#ff9f6b", "#f39060"), "#2f4f8f", "gable"),
        (1, -22, 11, 9, 7, ("planks", "#ffe07a", "#f5d266"), "#2f7d4f", "gable"),
        (1, -41, 12, 10, 7, ("brick", "#9fd7ef", "#8ccbe6"), "#c0392b", "flat"),
        (1, -60, 11, 9, 7, ("brick", "#e88fb0", "#dc7fa2"), "#3a3a48", "hip"),
        (1, -3, 12, 10, 7.5, ("planks", "#f7f2e6", "#ebe4d2"), "#2f6fb5", "gable"),
        (1, 16, 11, 9, 7, ("planks", "#a8e06b", "#98d45c"), "#7a3f2a", "hip"),
    ]
    for i, (sx, y, w, d, h, (kind, c1, c2), roofc, roof) in enumerate(houses):
        wm = k.mat_tex("tn_wall%d" % i, kind, c1, c2, 1.4 if kind == "brick" else 1.0, plane="xz", c3="#f2ece2" if kind == "brick" else "#8a8a8a")
        rm = k.mat_tex("tn_roof%d" % i, "brick", roofc, roofc, 1.6, plane="xz", c3="#222222")
        P.house(k, "house%d" % i, sx * (15 + d / 2), y, -90 * sx, w, d, h, wm, rm, roof)
        P.fence(k, "fence%d" % i, sx * (WALK_OUT + 0.6), y - 5.0, y + 5.0)

    # trees, lamp posts, a mailbox, a hydrant
    for i, (x, y, s, kind) in enumerate([(-12.5, -31, 1.0, "ball"), (12.8, -31, 1.05, "pine"), (-12.5, -51, 0.95, "pine"), (12.5, -51, 1.0, "ball"),
                                          (-12.5, -12, 1.1, "ball"), (12.5, -12, 1.0, "ball"), (-13, -70, 1.1, "ball"), (13, -70, 1.0, "pine"),
                                          (-13, 7, 1.0, "pine"), (13, 7, 1.0, "ball")]):
        P.tree(k, "tree%d" % i, x, y, s, kind)
    for i, (x, y) in enumerate([(-9.6, -30), (9.6, -52), (9.6, -8), (-9.6, 12)]):
        P.lamp_post(k, "lamp%d" % i, x, y, 1 if x < 0 else -1)
    P.mailbox(k, "mbox", 9.4, -47.5, 0, "#3f6fd8")
    k.add("hydrant", k.cyl(0.4, 1.4, 12), k.mat("tn_hydrant", "#e2302a", 0.4), (-8.6, -36, 0.95), bevel=0.08)
    tuft = k.mat("tn_tuft", "#4fae3a", 0.8)
    for i in range(24):
        sx = rnd.choice((-1, 1))
        k.add("tuft", k.cone(0.28, 0.75, 5), tuft, (sx * rnd.uniform(WALK_OUT + 1.2, 14.0), rnd.uniform(-75, 20), 0.37),
              rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(0, 90)))

    # the rule sign on the east sidewalk, facing the road (-X). The lettering is a prop, so a shot can pop it on.
    sx_, sy_ = 9.2, -34.0
    k.add("sign_post", k.cyl(0.18, 7.0, 12), k.mat("tn_signpost", "#8f969e", 0.3), (sx_, sy_, 3.5))
    k.add("sign_back", k.box(0.25, 6.4, 3.8), k.mat("tn_signback", "#20242b", 0.5), (sx_ - 0.02, sy_, 6.0), bevel=0.15)
    k.add("sign_plate", k.box(0.2, 6.0, 3.4), k.mat("tn_signplate", "#ffd400", 0.45), (sx_ - 0.12, sy_, 6.0), bevel=0.12)
    rule = k.text("SHOUT\nYOUR NAME", 1.05, "#111111", (sx_ - 0.24, sy_, 6.05), rot=(90, 0, -90), extrude=0.04, line=0.9, name="sign_rule")

    car = P.car(k, "car", body="#e2463c", at=(-3.0, -200.0, 0))

    views = {
        "wide": dict(cam=(3.0, -86, 8.5), look=(1.5, -40, 3.0), lens=30, light="day",
                     marks={"p1": (7.4, -66, -10), "p2": (-6.9, -54, 15), "p3": (7.4, -47, 200)}),
        "sign": dict(cam=(-5.0, -38.5, 4.2), look=(9.0, -34.0, 5.7), lens=35, light="day", marks={}),
        "road": dict(cam=(-6.5, -57, 3.6), look=(-6.2, -38, 3.0), lens=32, light="day",
                     marks={"a": (-7.9, -43, 10)}),
        "kerb_east": dict(cam=(-3.4, CROSS_Y, 4.0), look=(8.4, CROSS_Y, 4.9), lens=50, fstop=2.0, light="day",
                          marks={"a": (8.4, CROSS_Y, -90)}),
        "kerb_west": dict(cam=(3.4, CROSS_Y, 4.0), look=(-8.4, CROSS_Y, 4.9), lens=50, fstop=2.0, light="day",
                          marks={"b": (-8.4, CROSS_Y, 90)}),
    }
    return {
        "views": views,
        "props": {"rule": rule, "car": car},
        "anchors": {"car_from": (-3.0, 15.0, 0.0, 0.0), "car_to": (-3.0, -75.0, 0.0, 0.0)},
    }
