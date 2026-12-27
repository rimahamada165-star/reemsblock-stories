"""The town square on a sunny day: the town hall with the mayor's gold balcony (north side, facing -Y), a fountain
in the middle, the rule sign, a bench under a tree with a bird on it, a lamp post, the chin-check board and a bucket.

Layout (units): square paving x in [-40, 40], y in [-50, 30]. Town hall front wall at y=30, balcony floor z=9.
Everything faces south (-Y), toward the cameras.
"""
import random

import pieces as P

HALL_Y = 30.0
BAL_Z = 9.0           # balcony floor height
BAL_Y = 27.6          # balcony centre (sticks out 2.4 from the wall)
FOUNT = (0.0, -2.0)


def build(k):
    rnd = random.Random(5)
    M = dict(
        grass=k.mat_tex("tw_grass", "noise", "#3f8f34", "#6fc24a", 0.35),
        pave=k.mat_tex("tw_pave", "checker", "#d9cdb6", "#c9bca2", 0.22, plane="xy", rough=0.85),
        hall=k.mat_tex("tw_hall", "brick", "#efe3c6", "#e4d5b2", 1.2, plane="xz", c3="#f7f0e0"),
        trim=k.mat("tw_trim", "#fbf7ee", 0.6),
        roof=k.mat("tw_roof", "#2f4f8f", 0.6),
        gold=k.mat("tw_gold", "#f2c230", 0.22),
        gold_dark=k.mat("tw_gold_dark", "#c8961a", 0.3),
        door=k.mat("tw_door", "#7a3f2a", 0.6),
        glass=k.mat("tw_glass", "#2a4d78", 0.15),
        stone=k.mat("tw_stone", "#b9b4ac", 0.8),
        water=k.mat("tw_water", "#3f8fd8", 0.12),
        wood=k.mat_tex("tw_wood", "planks", "#b07a48", "#a26d3e", 1.2, plane="xz", c3="#6b4526"),
        iron=k.mat("tw_iron", "#2d3340", 0.45),
        sign=k.mat("tw_sign", "#ffd400", 0.45),
        signback=k.mat("tw_signback", "#20242b", 0.5),
        board=k.mat("tw_board", "#f6efda", 0.6),
        red=k.mat("tw_red", "#d7262b", 0.5),
        star=k.mat("tw_star", "#fff3c4", 0.3, emit=9.0),
    )
    k.add("ground", k.box(400, 400, 0.2), M["grass"], (0, 0, -0.1))
    k.add("square", k.box(80, 80, 0.1), M["pave"], (0, -10, 0.02))

    # ------------------------------------------------------------ the town hall
    hw, hd, hh = 34.0, 14.0, 16.0
    k.add("hall", k.box(hw, hd, hh), M["hall"], (0, HALL_Y + hd / 2, hh / 2), bevel=0.1)
    k.add("hall_base", k.box(hw + 0.6, hd + 0.6, 1.2), M["stone"], (0, HALL_Y + hd / 2, 0.6), bevel=0.06)
    k.add("hall_cornice", k.box(hw + 1.2, hd + 1.2, 0.8), M["trim"], (0, HALL_Y + hd / 2, hh + 0.4), bevel=0.08)
    k.add("hall_roof", k.cone(hw * 0.62, 5.0, seg=4), M["roof"], (0, HALL_Y + hd / 2, hh + 3.3), rot=(0, 0, 45))
    # pediment + clock
    k.add("clock_face", k.cyl(2.0, 0.3, 40), M["trim"], (0, HALL_Y - 0.2, 13.2), rot=(90, 0, 0), bevel=0.05)
    k.add("clock_ring", k.cyl(2.25, 0.2, 40), M["gold"], (0, HALL_Y - 0.08, 13.2), rot=(90, 0, 0))
    for a, L in ((0, 1.3), (70, 1.0)):
        k.add("clock_hand", k.box(0.16, 0.06, L), M["iron"], (0, HALL_Y - 0.42, 13.2 + L / 2), rot=(0, a, 0))
    k.text("TOWN HALL", 1.1, "#2f4f8f", (0, HALL_Y - 0.12, 4.9))
    # columns, steps, doors, windows
    for i in range(6):
        x = -12.5 + i * 5.0
        k.add("column", k.cyl(0.6, 8.0, 20), M["trim"], (x, HALL_Y - 1.6, 4.4), bevel=0.04)
    k.add("portico", k.box(28, 3.6, 0.6), M["trim"], (0, HALL_Y - 1.5, 8.5), bevel=0.06)
    for i in range(3):
        k.add("step", k.box(22 - i * 2, 1.4, 0.4), M["stone"], (0, HALL_Y - 4.4 + i * 1.2, 0.2 + i * 0.4), bevel=0.04)
    k.add("door_main", k.box(3.6, 0.2, 5.6), M["door"], (0, HALL_Y - 0.08, 3.6))
    for x in (-14, -8, 8, 14):
        for z in (3.8, 12.0):
            k.add("win", k.box(2.6, 0.2, 3.2), M["glass"], (x, HALL_Y - 0.08, z))
            k.add("win_sill", k.box(3.2, 0.5, 0.25), M["trim"], (x, HALL_Y - 0.25, z - 1.75))
    # the gold balcony (portico roof doubles as its floor, z = BAL_Z)
    k.add("bal_floor", k.box(8.0, 4.0, 0.5), M["gold_dark"], (0, BAL_Y - 0.1, BAL_Z - 0.25), bevel=0.06)
    k.add("bal_rail", k.box(8.0, 0.3, 0.3), M["gold"], (0, BAL_Y - 2.0, BAL_Z + 2.0), bevel=0.06)
    for sx in (-1, 1):
        k.add("bal_side", k.box(0.3, 4.0, 0.3), M["gold"], (sx * 3.95, BAL_Y - 0.1, BAL_Z + 2.0), bevel=0.06)
    for i in range(9):
        x = -3.8 + i * 0.95
        k.add("baluster", k.cyl(0.14, 2.0, 10), M["gold"], (x, BAL_Y - 2.0, BAL_Z + 1.0))
    k.add("bal_door", k.box(3.0, 0.2, 4.6), M["glass"], (0, HALL_Y - 0.1, BAL_Z + 2.3))
    k.add("bal_door_frame", k.box(3.6, 0.15, 5.0), M["gold"], (0, HALL_Y - 0.02, BAL_Z + 2.4))
    # little gold telescope? no: he looks with his own eyes. A gold crest on the rail.
    k.add("crest", k.cyl(0.55, 0.2, 24), M["gold"], (0, BAL_Y - 2.2, BAL_Z + 0.55), rot=(90, 0, 0), bevel=0.04)

    # ------------------------------------------------------------ houses around the square
    walls = [("planks", "#7fd38a", "#6cc47a"), ("brick", "#f2e2b8", "#e8d4a2"), ("planks", "#c49be8", "#b78bdd"),
             ("brick", "#e8a34f", "#dc9542"), ("planks", "#ff9f6b", "#f39060"), ("brick", "#9fd7ef", "#8ccbe6")]
    roofs = ["#c0392b", "#5b4bb5", "#2f4f8f", "#3a3a48", "#2f7d4f", "#7a3f2a"]
    hi = 0
    for sx in (-1, 1):
        for y in (18.0, 4.0, -10.0, -24.0):
            kind, c1, c2 = walls[hi % 6]
            wm = k.mat_tex("tw_wall%d" % hi, kind, c1, c2, 1.4 if kind == "brick" else 1.0, plane="xz", c3="#f2ece2" if kind == "brick" else "#8a8a8a")
            rm = k.mat_tex("tw_roofh%d" % hi, "brick", roofs[hi % 6], roofs[hi % 6], 1.6, plane="xz", c3="#222222")
            P.house(k, "house%d" % hi, sx * 36.0, y, -90 * sx, 11, 9, 7 + (hi % 3) * 0.6, wm, rm, "gable" if hi % 2 else "hip")
            hi += 1

    # ------------------------------------------------------------ fountain (water at z=1.25)
    fx, fy = FOUNT
    k.add("fount_rim", k.cyl(5.0, 1.4, 48), M["stone"], (fx, fy, 0.7), bevel=0.08)
    k.add("fount_water", k.cyl(4.5, 0.2, 48), M["water"], (fx, fy, 1.32))
    k.add("fount_pillar", k.cyl(0.6, 3.6, 20), M["stone"], (fx, fy, 2.6), bevel=0.05)
    k.add("fount_bowl", k.cyl(1.6, 0.5, 32), M["stone"], (fx, fy, 4.5), bevel=0.08)
    # stars in the fountain (the last shot, at night)
    fst = k.group("fount_stars", (fx, fy, 1.45))
    for i in range(70):
        r, a = 4.2 * rnd.random() ** 0.5, rnd.uniform(0, 6.283)
        import math
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x) < 0.8 and abs(y) < 0.8:
            continue
        s = rnd.uniform(0.05, 0.14) * (2.0 if i % 9 == 0 else 1.0)
        k.add("fstar", k.ball(s, 1, 1, 0.3), M["star"], (x, y, 0), parent=fst)

    # ------------------------------------------------------------ the rule sign (west of the fountain)
    sx_, sy_ = -11.0, -14.0
    k.add("sign_post", k.cyl(0.18, 7.0, 12), k.mat("tw_signpost", "#8f969e", 0.3), (sx_, sy_, 3.5))
    k.add("sign_back", k.box(6.4, 0.25, 3.8), M["signback"], (sx_, sy_ + 0.02, 6.0), bevel=0.15)
    k.add("sign_plate", k.box(6.0, 0.2, 3.4), M["sign"], (sx_, sy_ - 0.1, 6.0), bevel=0.12)
    rule = k.text("NO LOOKING\nUP", 1.0, "#111111", (sx_, sy_ - 0.24, 6.1), extrude=0.04, line=0.9, name="sign_rule")
    k.text("BY ORDER OF THE MAYOR", 0.26, "#111111", (sx_, sy_ - 0.24, 4.65), font="bold", extrude=0.02)

    # ------------------------------------------------------------ the chin-check board (east of the steps)
    bx, by = 12.0, 18.0
    for sx in (-1, 1):
        k.add("cb_leg", k.box(0.35, 0.35, 6.0), M["wood"], (bx + sx * 2.6, by, 3.0), bevel=0.04)
    k.add("cb_board", k.box(6.4, 0.3, 4.6), M["board"], (bx, by - 0.05, 5.4), bevel=0.08)
    k.add("cb_head", k.box(6.4, 0.32, 1.1), M["red"], (bx, by - 0.08, 7.15), bevel=0.06)
    k.text("CHIN CHECK", 0.62, "#fff6e0", (bx, by - 0.28, 7.15), extrude=0.02)
    fine = k.text("FINE:\n$5 A\nDEGREE", 0.78, "#1c1c22", (bx, by - 0.24, 5.0), extrude=0.02, line=0.95, name="cb_fine")
    # the chin gauge drawn on the board

    # ------------------------------------------------------------ the bench, a tree and the bird (west, under the tree)
    bnx, bny = -20.0, 6.0
    k.add("bench_seat", k.box(5.0, 1.4, 0.3), M["wood"], (bnx, bny, 1.15), bevel=0.04)
    k.add("bench_back", k.box(5.0, 0.25, 1.4), M["wood"], (bnx, bny + 0.75, 2.1), bevel=0.04)
    for sx in (-1, 1):
        k.add("bench_leg", k.box(0.3, 1.2, 1.0), M["iron"], (bnx + sx * 2.1, bny, 0.5))
    P.tree(k, "bench_tree", bnx + 1.5, bny + 3.5, 1.25, "ball")
    bird = k.group("bird", (bnx + 0.6, bny + 1.2, 10.4), rot=(0, 0, 200))
    bm = k.mat("tw_bird", "#3f7fd8", 0.5)
    k.add("bird_body", k.ball(0.45, 1, 1.5, 0.85), bm, (0, 0, 0), parent=bird, smooth=True)
    k.add("bird_head", k.ball(0.32), bm, (0, -0.65, 0.35), parent=bird, smooth=True)
    k.add("bird_belly", k.ball(0.36, 1, 1.2, 0.7), k.mat("tw_bird_belly", "#ffe9b8", 0.6), (0, -0.2, -0.12), parent=bird, smooth=True)
    k.add("bird_beak", k.cone(0.1, 0.32, 8), k.mat("tw_beak", "#f5a623", 0.5), (0, -0.98, 0.33), rot=(90, 0, 0), parent=bird)
    k.add("bird_tail", k.box(0.4, 0.7, 0.08), bm, (0, 0.75, 0.15), rot=(25, 0, 0), parent=bird)
    for sx in (-1, 1):
        k.add("bird_eye", k.ball(0.06), k.mat("tw_eye", "#111111", 0.3), (sx * 0.2, -0.85, 0.45), parent=bird)
    k.add("branch", k.cyl(0.14, 4.0, 8), k.mat("tw_branch", "#6b4326", 0.8), (bnx + 0.6, bny + 1.2, 9.85), rot=(0, 90, 0))

    # ------------------------------------------------------------ the lamp post (east), with a dent
    lpx, lpy = 20.0, -6.0
    P.lamp_post(k, "lamp", lpx, lpy, -1)

    # ------------------------------------------------------------ a bucket on the ground (rain check insert)
    bkx, bky = 24.0, 16.0
    k.add("bucket", k.cone(0.95, 1.5, 28, r2=0.75), k.mat("tw_bucket", "#3fa0d8", 0.35), (bkx, bky, 0.75), bevel=0.03)
    k.add("bucket_rim", k.cyl(0.98, 0.12, 28), k.mat("tw_bucket_rim", "#2b7fb4", 0.35), (bkx, bky, 1.5))
    k.add("bucket_water", k.cyl(0.86, 0.06, 28), M["water"], (bkx, bky, 1.25))
    drops = k.group("drops", (bkx, bky, 1.3))
    ring = k.mat("tw_ring", "#cfeaff", 0.3)
    for i, (x, y, r) in enumerate(((0.28, 0.18, 0.3), (-0.32, -0.16, 0.22), (0.12, -0.42, 0.16))):
        k.add("ring", k.cyl(r, 0.03, 24), ring, (x, y, 0), parent=drops)
        k.add("ring_in", k.cyl(r - 0.08, 0.04, 24), M["water"], (x, y, 0.005), parent=drops)
        k.add("drop", k.ball(0.07, 1, 1, 1.6), ring, (x, y, 0.35 + i * 0.25), parent=drops)
    k.text("GRANDMA", 0.18, "#fff6e0", (bkx, bky - 0.88, 1.0), rot=(90, 0, 0), font="bold", extrude=0.01)

    # walkers' paving tufts at the edge
    tuft = k.mat("tw_tuft", "#4fae3a", 0.8)
    for i in range(20):
        k.add("tuft", k.cone(0.28, 0.75, 5), tuft, (rnd.choice((-1, 1)) * rnd.uniform(41, 46), rnd.uniform(-48, 25), 0.37))

    BAL = (0.0, BAL_Y - 0.4, 0, BAL_Z)
    views = {
        "wide": dict(cam=(0, -52, 9.5), look=(0, 10, 6.0), lens=30, light="day",
                     marks={"p1": (-6.0, -24, 10), "p2": (7.0, -30, -15), "p3": (14.0, -16, 160), "p4": (-15.0, -8, 200)}),
        "sign": dict(cam=(-7.5, -26.0, 4.6), look=(-11.0, -14.0, 5.6), lens=38, light="day", marks={}),
        "hall": dict(cam=(0, 4.0, 1.6), look=(0, 27, 13.0), lens=28, light="day", marks={"mayor": BAL}),
        "mayor": dict(cam=(3.0, 18.0, 10.6), look=(0, 27.2, 13.4), lens=40, fstop=2.4, light="day", marks={"mayor": BAL}),
        "bench": dict(cam=(-16.5, -6.5, 4.2), look=(-20.0, 6.0, 6.2), lens=32, light="day",
                      marks={"uncle": (-20.0, 5.9, 0, 0.0)}, poses={"uncle": "sit"}),
        "lamp": dict(cam=(30.0, -10.0, 4.4), look=(20.0, -5.0, 4.2), lens=40, light="day",
                     marks={"a": (20.0, -4.9, 0)}),
        "grandma": dict(cam=(4.0, -3.0, 4.6), look=(6.5, 9.0, 4.6), lens=42, fstop=2.4, light="day",
                        marks={"gma": (6.5, 9.5, 0)}),
        "bucket": dict(cam=(24.0, 12.2, 5.2), look=(24.0, 16.2, 1.0), lens=35, light="day", marks={}),
        "guards": dict(cam=(-2.0, 2.5, 4.0), look=(-5.0, 14.0, 4.0), lens=40, fstop=2.6, light="day",
                       marks={"guard": (-7.4, 14.0, 90), "kid": (-3.4, 14.0, -90), "guard2": (-9.2, 17.5, 60)}),
        "board": dict(cam=(10.0, 8.0, 5.0), look=(12.0, 18.0, 5.6), lens=40, light="day", marks={}),
        "night": dict(cam=(1.5, -12.0, 3.4), look=(0, 22, 10.0), lens=28, light="night", marks={"mayor": BAL}),
    }
    return {"views": views, "props": {"rule": rule, "fount_stars": fst, "drops": drops, "bird": bird, "fine": fine}, "anchors": {}}
