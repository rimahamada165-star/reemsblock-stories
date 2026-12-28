"""Borrowed Birthday (was The Quiet Hour): the same town square as Don't Look Up. The town hall clock (hands for 3:00, 3:15, 3:30 and 4:01,
and a gold ear that pops on), the QUIET HOUR sign, the prize board, a stage with a banner in front of the hall, the
crowd's marks, and the ice cream truck that crosses the south end of the square.

Layout (units): square paving x in [-40, 40], y in [-50, 30]. Town hall front wall at y=30, balcony floor z=9.
Everything faces south (-Y), toward the cameras.
"""
import math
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
    clock_hands = {}
    for key, (hh_, mm_) in {"300": (3, 0), "315": (3, 15), "330": (3, 30), "401": (4, 1)}.items():
        g = k.group("hands_" + key, (0, HALL_Y - 0.42, 13.2))
        for L, ang, w in ((1.0, (hh_ % 12 + mm_ / 60) * 30, 0.2), (1.5, mm_ * 6, 0.13)):
            arm = k.group("hand_arm", (0, 0, 0), rot=(0, ang, 0), parent=g)
            k.add("clock_hand", k.box(w, 0.06, L), M["iron"], (0, 0, L / 2 - 0.1), parent=arm)
        k.add("clock_pin", k.cyl(0.14, 0.12, 12), M["gold"], (0, -0.05, 0), rot=(90, 0, 0), parent=g)
        clock_hands["hands_" + key] = g
    for i in range(12):
        a = math.radians(i * 30)
        k.add("clock_tick", k.box(0.12 if i % 3 else 0.2, 0.05, 0.36 if i % 3 else 0.5), M["iron"],
              (1.65 * math.sin(a), HALL_Y - 0.4, 13.2 + 1.65 * math.cos(a)), rot=(0, i * 30, 0))
    # the gold ear the clock listens with (pops on at "listens")
    ear = k.group("ear", (2.75, HALL_Y - 0.5, 13.2))
    k.add("ear_outer", k.ball(0.95, 0.55, 0.35, 1.0), M["gold"], (0, 0, 0), parent=ear, smooth=True)
    k.add("ear_inner", k.ball(0.55, 0.45, 0.3, 0.75), k.mat("tw_ear_in", "#c8961a", 0.3), (-0.05, -0.18, 0.05), parent=ear, smooth=True)
    k.add("ear_lobe", k.ball(0.32), M["gold"], (-0.1, 0, -0.82), parent=ear, smooth=True)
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
    # ------------------------------------------------------------ the rule sign (west of the fountain)
    sx_, sy_ = -11.0, -14.0
    k.add("sign_post", k.cyl(0.18, 7.0, 12), k.mat("tw_signpost", "#8f969e", 0.3), (sx_, sy_, 3.5))
    k.add("sign_back", k.box(6.4, 0.25, 3.8), M["signback"], (sx_, sy_ + 0.02, 6.0), bevel=0.15)
    k.add("sign_plate", k.box(6.0, 0.2, 3.4), M["sign"], (sx_, sy_ - 0.1, 6.0), bevel=0.12)
    rule = k.text("BIRTHDAYS:\nEVERY 4 YEARS", 0.74, "#111111", (sx_, sy_ - 0.24, 6.15), extrude=0.04, line=0.9, name="sign_rule")
    k.text("BY ORDER OF THE MAYOR", 0.26, "#111111", (sx_, sy_ - 0.24, 4.65), font="bold", extrude=0.02)

    # ------------------------------------------------------------ the chin-check board (east of the steps)
    bx, by = 12.0, 18.0
    for sx in (-1, 1):
        k.add("cb_leg", k.box(0.35, 0.35, 6.0), M["wood"], (bx + sx * 2.6, by, 3.0), bevel=0.04)
    k.add("cb_board", k.box(6.4, 0.3, 4.6), M["board"], (bx, by - 0.05, 5.4), bevel=0.08)
    k.add("cb_head", k.box(6.4, 0.32, 1.1), M["red"], (bx, by - 0.08, 7.15), bevel=0.06)
    k.text("TODAY", 0.62, "#fff6e0", (bx, by - 0.28, 7.15), extrude=0.02)
    fine = k.text("NO\nBIRTHDAYS\nTODAY", 0.62, "#1c1c22", (bx, by - 0.24, 5.0), extrude=0.02, line=0.95, name="cb_fine")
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

    # walkers' paving tufts at the edge
    tuft = k.mat("tw_tuft", "#4fae3a", 0.8)
    for i in range(20):
        k.add("tuft", k.cone(0.28, 0.75, 5), tuft, (rnd.choice((-1, 1)) * rnd.uniform(41, 46), rnd.uniform(-48, 25), 0.37))

    BAL = (0.0, BAL_Y - 0.4, 0, BAL_Z)

    # ------------------------------------------------------------ the prize stage (a prop: only on prize day)
    stage = k.group("stage", (0, 0, 0))
    SZ = 1.6                                   # stage top
    k.add("stg_deck", k.box(15.0, 6.0, SZ), k.mat_tex("tw_stage", "planks", "#b07a48", "#a26d3e", 1.0, plane="xy", c3="#6b4526"),
          (0, 15.0, SZ / 2), parent=stage, bevel=0.08)
    k.add("stg_skirt", k.box(15.2, 0.2, SZ - 0.2), k.mat("tw_skirt", "#c0392b", 0.7), (0, 11.95, (SZ - 0.2) / 2), parent=stage)
    for sx in (-1, 1):
        k.add("stg_pole", k.cyl(0.18, 8.0, 12), M["iron"], (sx * 6.8, 17.6, SZ + 4.0), parent=stage)
    k.add("stg_banner", k.box(13.0, 0.2, 2.0), k.mat("tw_banner", "#2f4f8f", 0.6), (0, 17.6, SZ + 6.6), parent=stage, bevel=0.06)
    k.text("BEST IDEA PRIZE", 1.0, "#ffd400", (0, 17.47, SZ + 6.55), parent=stage, extrude=0.03)
    for i in range(7):                       # bunting
        x = -6.0 + i * 2.0
        k.add("stg_flag", k.cone(0.55, 0.9, 3), k.mat("tw_flag%d" % (i % 3), ("#ffd400", "#ff8fb1", "#7fd38a")[i % 3], 0.6),
              (x, 17.45, SZ + 5.0), rot=(90, 0, 180), parent=stage)

    # ------------------------------------------------------------ the ice cream truck (built along -Y; yaw 90 drives +X)
    truck = k.group("truck", (0, -28.0, 0), rot=(0, 0, 90))
    pink = k.mat("tk_pink", "#ff8fb1", 0.35)
    cream = k.mat("tk_cream", "#fff3e0", 0.5)
    glass = k.mat("tk_glass", "#2c3e55", 0.15)
    blk = k.mat("tk_black", "#1b1b1f", 0.5)
    k.add("tk_low", k.box(5.6, 12.0, 3.0), pink, (0, 0, 2.3), parent=truck, bevel=0.3)
    k.add("tk_box", k.box(5.6, 8.0, 3.4), cream, (0, 1.8, 5.4), parent=truck, bevel=0.25)
    k.add("tk_cab", k.box(5.2, 3.6, 2.6), pink, (0, -3.9, 4.9), parent=truck, bevel=0.25)
    k.add("tk_wind", k.box(4.6, 0.2, 1.6), glass, (0, -5.72, 5.0), parent=truck)
    k.add("tk_side_win", k.box(0.2, 2.4, 1.5), glass, (-2.65, -3.9, 5.1), parent=truck)
    k.add("tk_serve", k.box(0.2, 4.2, 2.0), k.mat("tk_serve", "#3a2a3a", 0.4), (-2.82, 2.0, 5.6), parent=truck)
    k.add("tk_awning", k.box(1.2, 4.8, 0.2), k.mat_tex("tk_awn", "stripes", "#ff8fb1", "#ffffff", 2.0, plane="xy"),
          (-3.3, 2.0, 6.9), rot=(0, -18, 0), parent=truck)
    k.text("ICE CREAM", 0.85, "#d7266b", (-2.82, 1.4, 3.0), rot=(90, 0, -90), parent=truck, extrude=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add("tk_wheel", k.cyl(1.05, 0.9, 20), blk, (sx * 2.6, sy * 3.8 - 0.4, 1.05), rot=(0, 90, 0), parent=truck, bevel=0.15)
    # the giant cone on the roof
    k.add("tk_cone", k.cone(1.0, 2.6, 20), k.mat("tk_waffle", "#d9a35a", 0.7), (0, 2.2, 8.4), rot=(180, 0, 0), parent=truck)
    k.add("tk_scoop", k.ball(1.25), k.mat("tk_scoop", "#ffd0e0", 0.6), (0, 2.2, 10.1), parent=truck, smooth=True)
    k.add("tk_cherry", k.ball(0.35), k.mat("tk_cherry", "#d7262b", 0.3), (0, 2.2, 11.4), parent=truck, smooth=True)
    # the speaker horn (opens forward)
    k.add("tk_horn", k.cone(0.3, 1.4, 16, r2=0.85), k.mat("tk_horn", "#c8ccd4", 0.3), (0, -1.4, 7.9), rot=(90, 0, 0), parent=truck)
    mute = k.group("mute", (-1.0, -1.6, 7.9), parent=truck)
    red = k.mat("tk_red", "#e0262b", 0.4)
    for a in (45, -45):
        k.add("tk_x", k.box(0.16, 2.2, 0.34), red, (0, 0, 0), rot=(a, 0, 0), parent=mute)
    notes = k.group("notes", (-1.6, -0.6, 9.0), parent=truck)
    nm = k.mat("tk_note", "#2b2b7a", 0.4)
    for i, (y, z, s) in enumerate(((0.0, 0.0, 1.0), (-1.2, 0.9, 0.8), (-2.3, 0.2, 1.1), (1.2, 1.1, 0.9))):
        n = k.group("note", (0, y, z), parent=notes)
        k.add("note_head", k.ball(0.32 * s, 1, 1.3, 0.9), nm, (0, 0, 0), rot=(25, 0, 0), parent=n, smooth=True)
        k.add("note_stem", k.box(0.08, 0.08, 1.2 * s), nm, (0, 0.28 * s, 0.6 * s), parent=n)
        k.add("note_flag", k.box(0.08, 0.45 * s, 0.14), nm, (0, 0.5 * s, 1.15 * s), rot=(-30, 0, 0), parent=n)

    # ------------------------------------------------------------ the town's one (very small) cake oven, on a plinth east of the fountain
    ox, oy = 9.0, -12.0
    k.add("ov_plinth", k.box(3.2, 3.2, 3.0), M["stone"], (ox, oy, 1.5), bevel=0.1)
    k.add("ov_cloth", k.box(3.4, 3.4, 0.12), k.mat_tex("tw_cloth", "checker", "#d7262b", "#ffffff", 0.5, plane="xy"), (ox, oy, 3.06))
    ov = k.group("oven", (ox, oy, 3.12))
    k.add("ov_body", k.box(1.3, 1.0, 0.9), k.mat("tw_oven", "#ff8fb1", 0.35), (0, 0, 0.45), parent=ov, bevel=0.12)
    k.add("ov_door", k.box(0.9, 0.06, 0.55), k.mat("tw_ovglass", "#3a2a2a", 0.15), (0, -0.52, 0.4), parent=ov, bevel=0.04)
    k.add("ov_glow", k.box(0.7, 0.04, 0.35), k.mat("tw_ovglow", "#ffb347", 0.4, emit=4.0), (0, -0.5, 0.4), parent=ov)
    k.add("ov_handle", k.box(0.7, 0.08, 0.08), M["gold"], (0, -0.6, 0.75), parent=ov)
    for sx in (-1, 1):
        k.add("ov_knob", k.cyl(0.08, 0.08, 12), M["iron"], (sx * 0.45, -0.52, 0.8), rot=(90, 0, 0), parent=ov)
        k.add("ov_foot", k.box(0.15, 0.15, 0.1), M["iron"], (sx * 0.5, 0, -0.02), parent=ov)
    k.add("ov_chimney", k.cyl(0.1, 0.4, 12), M["iron"], (0.4, 0.25, 1.05), parent=ov)
    # a single cupcake on top, the size of a thumb
    k.add("ov_cup", k.cone(0.16, 0.18, 16, r2=0.12), k.mat("tw_cupcase", "#7fd38a", 0.5), (-0.25, 0.1, 0.99), rot=(180, 0, 0), parent=ov)
    k.add("ov_icing", k.ball(0.16, 1, 1, 0.8), k.mat("tw_icing", "#fff3f8", 0.5), (-0.25, 0.1, 1.12), parent=ov, smooth=True)
    k.add("ov_sign_board", k.box(3.0, 0.15, 0.9), M["board"], (ox, oy - 1.68, 2.2), bevel=0.04)
    k.text("TOWN CAKE OVEN", 0.3, "#c93a2f", (ox, oy - 1.78, 2.25), font="black", extrude=0.02)
    k.text("(THE ONLY ONE)", 0.18, "#6a6a72", (ox, oy - 1.78, 1.92), font="bold", extrude=0.02)

    # ------------------------------------------------------------ the party: balloons and bunting all over the square (a prop)
    party = k.group("party", (0, 0, 0))
    cols = ("#ff5d8f", "#ffd400", "#3fa0d8", "#7fd38a", "#c49be8", "#ff9f40")
    for i in range(22):
        bx_ = rnd.uniform(-26, 26)
        by_ = rnd.uniform(-34, 18)
        if abs(bx_) < 6 and -8 < by_ < 4:
            bx_ += 12
        if abs(bx_) < 10 and by_ < -22:
            by_ += 14
        h = rnd.uniform(6.0, 10.0)
        c = cols[i % len(cols)]
        k.add("pt_balloon", k.ball(0.9, 1, 1, 1.18), k.mat("pt_bal%d" % (i % 6), c, 0.25), (bx_, by_, h), parent=party, smooth=True)
        k.add("pt_string", k.box(0.04, 0.04, h - 1.0), k.mat("pt_string", "#f2f2f2", 0.6), (bx_, by_, (h - 1.0) / 2), parent=party)
    for row, y in enumerate((-20.0, -4.0, 10.0)):
        for i in range(14):
            x = -26 + i * 4.0
            k.add("pt_flag", k.cone(0.7, 1.1, 3), k.mat("pt_flag%d" % (i % 6), cols[(i + row) % 6], 0.6), (x, y, 9.0 - 0.6 * abs(math.sin(i * 0.8))),
                  rot=(90, 0, 180), parent=party)
        k.add("pt_line", k.box(56, 0.06, 0.06), k.mat("pt_string", "#f2f2f2", 0.6), (0, y, 9.5), parent=party)

    STAGE = lambda x, y, yaw: (x, y, yaw, SZ)
    crowd = {"c1": (-4.5, 7.6, 180), "c2": (-1.5, 7.6, 180), "dad": (1.5, 7.6, 180), "c4": (4.5, 7.6, 180),
             "c5": (-3.0, 5.0, 180), "kid": (0.0, 5.2, 180), "c7": (3.0, 5.0, 180)}
    views = {
        "wide": dict(cam=(0, -52, 9.5), look=(0, 10, 6.0), lens=30, light="day",
                     marks={"p1": (-6.0, -24, 10), "p2": (7.0, -30, -15), "p3": (14.0, -16, 160), "p4": (-15.0, -8, 200),
                            "dad": (3.0, -20, 0)}),
        "sign": dict(cam=(-7.5, -26.0, 4.6), look=(-11.0, -14.0, 5.6), lens=38, light="day", marks={}),
        "clock": dict(cam=(0.6, 16.0, 12.4), look=(0.6, 30, 12.4), lens=38, light="day", marks={}),
        "hall": dict(cam=(0, 4.0, 1.6), look=(0, 27, 13.0), lens=28, light="day", marks={"mayor": BAL}),
        "dad": dict(cam=(6.5, -19.5, 4.6), look=(5.0, -9.0, 4.4), lens=40, fstop=2.4, light="day",
                    marks={"dad": (5.0, -9.5, -10), "e1": (11.0, -3.0, 160), "e3": (-1.0, -1.0, 200)}),
        "guards": dict(cam=(-2.0, 2.5, 4.0), look=(-5.0, 14.0, 4.0), lens=40, fstop=2.6, light="day",
                       marks={"guard": (-7.0, 13.0, 20), "guard2": (-4.0, 15.0, -20)}),
        "slippers": dict(cam=(-5.0, 5.6, 1.3), look=(-5.6, 13.6, 0.9), lens=30, fstop=2.0, light="day",
                         marks={"guard": (-7.0, 13.0, 20), "guard2": (-4.0, 15.0, -20)}),
        "street": dict(cam=(0, -48, 4.0), look=(0, -28, 4.5), lens=30, light="day",
                       marks={"k1": (-3.2, -36.5, 15), "kid": (0.0, -35.8, 0), "k2": (3.2, -36.5, -15)}),
        "truck": dict(cam=(-4.0, -40.0, 6.5), look=(0, -28, 7.4), lens=40, light="day", marks={}),
        "board": dict(cam=(10.0, 8.0, 5.0), look=(12.0, 18.0, 5.6), lens=40, light="day", marks={}),
        "stage": dict(cam=(0, -8.0, 7.2), look=(0, 14.0, 5.0), lens=32, light="day",
                      marks=dict(crowd, noor=STAGE(0, 14.4, 0), mayor=STAGE(4.8, 15.6, -25))),
        "noor": dict(cam=(0.6, 6.6, 5.4), look=(0, 14.4, 4.4), lens=32, fstop=2.4, light="day",
                     marks=dict(noor=STAGE(0, 14.4, 0), mayor=STAGE(4.8, 15.6, -25))),
        "mayor": dict(cam=(2.0, 7.2, 5.8), look=(4.2, 15.6, 4.6), lens=32, fstop=2.4, light="day",
                      marks=dict(noor=STAGE(0, 14.4, 0), mayor=STAGE(4.8, 15.6, -25))),
        "oven": dict(cam=(5.0, -24.0, 4.6), look=(8.6, -12.0, 3.4), lens=40, fstop=2.6, light="day",
                     marks={"e1": (5.2, -13.4, 30), "e2": (12.6, -13.0, -30)}),
        "ovenclose": dict(cam=(8.3, -16.6, 5.2), look=(9.0, -12.0, 3.7), lens=40, fstop=2.0, light="day", marks={}),
        "square": dict(cam=(0, -46.0, 7.5), look=(0, -12.0, 5.0), lens=30, light="day",
                       marks={"p1": (-6.0, -24, 10), "p2": (6.0, -26, -15), "p3": (12.0, -18, 160), "p4": (-12.0, -16, 200),
                              "kid": (-2.0, -30.5, 0), "noor": (1.2, -30.0, 0), "lina": (-0.4, -32.0, 0)}),
        "crowd": dict(cam=(0, 13.0, 6.2), look=(0, 5.0, 3.4), lens=30, light="day", marks=crowd),
        "dadclose": dict(cam=(1.9, 11.4, 4.6), look=(1.5, 7.6, 4.3), lens=42, fstop=2.2, light="day", marks=crowd),
    }
    anchors = {"truck_a": (-52.0, -28.0, 0.0, 90), "truck_b": (52.0, -28.0, 0.0, 90), "truck_park": (0.0, -28.0, 0.0, 90),
               "truck_mid": (-1.0, -28.0, 0.0, 90)}
    props = {"rule": rule, "fine": fine, "party": party, "stage": stage, "truck": truck, "mute": mute, "notes": notes, "ear": ear}
    props.update(clock_hands)
    return {"views": views, "props": props, "anchors": anchors}
