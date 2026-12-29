"""Grandma's kitchen (x=0), lit indoors. Back wall at y=7. Characters face the camera at yaw 0.
  the kitchen table at (0, 2) with a plate of cookies; the blue recycling bin at (-4.4, 5.4) with the shop box
  sticking out of it; the front door at x=-9; the oven and counter at x 4..14; a smoke alarm high on the back wall.
Props: alarm_on (red light + smoke in the room), mixbowl (a mixing bowl on the table).
"""
import math


def build(k):
    M = dict(
        tile=k.mat_tex("kh_tile", "checker", "#fbf3e2", "#e9a87c", 0.5, plane="xy"),
        wall=k.mat_tex("kh_wall", "stripes", "#dff2e7", "#cfeadb", 1.4, plane="xz"),
        trim=k.mat("kh_trim", "#fbf7ee", 0.6),
        wood=k.mat_tex("kh_wood", "planks", "#c48a52", "#b07a48", 0.8, plane="xy", c3="#6e4a2a"),
        cab=k.mat("kh_cab", "#ef8f6a", 0.5),
        steel=k.mat("kh_steel", "#c9ced6", 0.3),
        dark=k.mat("kh_dark", "#2a2a30", 0.4),
        dough=k.mat_tex("kh_dough", "noise", "#d9a35a", "#e8b870", 3.0),
        chip=k.mat("kh_chip", "#3a2416", 0.5),
    )
    props, anchors = {}, {}
    k.add("floor", k.box(60, 40, 0.2), M["tile"], (0, -6, -0.1))
    k.add("back_wall", k.box(60, 0.4, 18), M["wall"], (0, 7.2, 9))
    k.add("side_wall_l", k.box(0.4, 40, 18), M["wall"], (-17, -6, 9))
    k.add("side_wall_r", k.box(0.4, 40, 18), M["wall"], (19, -6, 9))
    k.add("skirting", k.box(60, 0.3, 0.6), M["trim"], (0, 6.85, 0.3))
    # front door
    k.add("door", k.box(3.4, 0.3, 7.2), k.mat("kh_door", "#2f6f8f", 0.5), (-9.0, 6.95, 3.6), bevel=0.06)
    k.add("door_fr", k.box(4.0, 0.2, 7.6), M["trim"], (-9.0, 7.05, 3.8))
    k.add("door_knob", k.ball(0.22), k.mat("kh_brass", "#e0b24a", 0.3), (-7.8, 6.7, 3.6), smooth=True)
    k.add("door_win", k.box(1.6, 0.1, 1.6), k.mat("kh_dwin", "#cfeeff", 0.1, emit=1.0), (-9.0, 6.78, 5.6))
    k.add("coat_hook", k.box(1.6, 0.3, 0.2), M["wood"], (-12.4, 6.9, 6.2))
    k.add("coat", k.box(1.4, 0.5, 2.6), k.mat("kh_coat", "#7a2f5c", 0.8), (-12.4, 6.75, 4.8), bevel=0.2)
    # fridge with drawings
    k.add("fridge", k.box(3.8, 3.0, 8.6), k.mat("kh_fridge", "#fbfbf6", 0.35), (-14.2, 5.2, 4.3), bevel=0.3)
    for i, (c, x, z) in enumerate((("#ffd400", -15.0, 6.2), ("#9fd7ef", -13.4, 5.2), ("#ff8fb1", -14.4, 4.0))):
        k.add("fr_draw", k.box(1.1, 0.05, 1.3), k.mat("kh_draw%d" % i, c, 0.7), (x, 3.66, z), rot=(0, 6 * (i - 1), 0))
    # window over the counter
    k.add("window", k.box(6.0, 0.2, 4.2), k.mat("kh_win", "#bfe6ff", 0.1, emit=1.3), (4.0, 7.0, 9.4))
    k.add("window_fr", k.box(6.6, 0.15, 4.8), M["trim"], (4.0, 7.05, 9.4))
    k.add("curtain_l", k.box(1.4, 0.3, 4.8), k.mat_tex("kh_curtain", "checker", "#ff8fb1", "#ffffff", 0.4, plane="xz"), (0.6, 6.8, 9.6))
    k.add("curtain_r", k.box(1.4, 0.3, 4.8), k.mat_tex("kh_curtain", "checker", "#ff8fb1", "#ffffff", 0.4, plane="xz"), (7.4, 6.8, 9.6))
    # counter and oven along the back wall
    k.add("counter", k.box(14.0, 2.8, 3.4), M["cab"], (8.0, 5.6, 1.7), bevel=0.05)
    k.add("counter_top", k.box(14.2, 3.0, 0.3), M["trim"], (8.0, 5.6, 3.55), bevel=0.04)
    k.add("oven", k.box(3.6, 0.2, 2.6), M["steel"], (11.0, 4.1, 1.8), bevel=0.05)
    k.add("oven_win", k.box(2.4, 0.1, 1.4), k.mat("kh_ovenwin", "#3a1d10", 0.2, emit=0.6), (11.0, 3.98, 1.9))
    k.add("oven_handle", k.box(2.6, 0.25, 0.2), M["dark"], (11.0, 3.9, 3.0))
    for i in range(4):
        k.add("knob", k.cyl(0.16, 0.2, 12), M["dark"], (9.8 + i * 0.8, 4.05, 3.35), rot=(90, 0, 0))
    k.add("mixer", k.box(1.2, 1.4, 1.8), k.mat("kh_mixer", "#e8323c", 0.35), (5.0, 5.8, 4.6), bevel=0.25)
    k.add("flour", k.box(1.2, 1.0, 1.6), k.mat("kh_flour", "#f2ead8", 0.8), (2.6, 5.9, 4.5), bevel=0.1)
    k.text("FLOUR", 0.3, "#7a2f5c", (2.6, 5.38, 4.6), rot=(90, 0, 0), extrude=0.01)
    k.add("cookie_jar", k.cyl(0.9, 1.8, 24), k.mat("kh_jar", "#bfe6ff", 0.05), (7.2, 5.6, 4.6), bevel=0.2)
    k.add("jar_lid", k.cyl(0.95, 0.3, 24), k.mat("kh_jarlid", "#7a2f5c", 0.4), (7.2, 5.6, 5.6), bevel=0.1)
    k.text("COOKIES", 0.26, "#7a2f5c", (7.2, 4.68, 4.7), rot=(90, 0, 0), extrude=0.01)
    # the smoke alarm, high on the back wall
    k.add("alarm", k.cyl(0.9, 0.35, 32), k.mat("kh_alarm", "#f4f4f0", 0.4), (-1.0, 7.0, 14.2), rot=(90, 0, 0), bevel=0.1)
    k.add("alarm_dot", k.ball(0.16), k.mat("kh_alarmdot", "#5a1010", 0.4), (-1.0, 6.78, 14.2), smooth=True)
    on = k.group("alarm_on", (0, 0, 0))
    k.add("alarm_led", k.ball(0.26), k.mat("kh_led", "#ff2020", 0.3, emit=40.0), (-1.0, 6.72, 14.2), parent=on, smooth=True)
    k.point_light("alarm_glow", (-1.0, 5.5, 13.6), energy=900, color="#ff3030", radius=0.5, parent=on)
    sm = k.mat("kh_smoke", "#8d8a86", 0.95)
    for i in range(16):
        x = -8 + i * 1.6
        k.add("smoke", k.ball(1.4 + 0.5 * (i % 3), 1.3, 1, 0.8), sm, (x, 4.0 - (i % 4), 11.5 + 1.2 * math.sin(i * 1.3)), parent=on, smooth=True)
    props["alarm_on"] = on
    # the recycling bin with the shop box poking out
    k.add("bin", k.box(2.6, 2.0, 3.2), k.mat("kh_bin", "#2f7fd8", 0.5), (-4.4, 5.4, 1.6), bevel=0.15)
    k.add("bin_rim", k.box(2.8, 2.2, 0.25), k.mat("kh_binrim", "#2569b8", 0.5), (-4.4, 5.4, 3.2), bevel=0.08)
    k.add("bin_logo", k.box(1.0, 0.05, 1.0), k.mat("kh_binlogo", "#ffffff", 0.6), (-4.4, 4.38, 1.8), rot=(0, 45, 0))
    bx = k.group("binbox", (-4.6, 5.1, 3.2), rot=(18, -22, 8))
    k.add("bb_body", k.box(1.9, 1.4, 0.55), k.mat_tex("kh_boxpink", "stripes", "#ffb7c9", "#ffffff", 3.0, plane="xz"), (0, 0, 0.6), parent=bx, bevel=0.04)
    k.add("bb_label", k.box(1.0, 0.05, 0.4), k.mat("kh_bblabel", "#fffaf0", 0.6), (0, -0.72, 0.6), parent=bx)
    k.text("BEA'S", 0.2, "#d7262b", (0, -0.76, 0.6), rot=(90, 0, 0), parent=bx, extrude=0.005)
    for i in range(3):
        k.add("bin_paper", k.box(1.6, 0.05, 1.2), k.mat("kh_paper%d" % i, ("#f2efe6", "#c9e6ff", "#e8d6b0")[i], 0.8),
              (-5.0 + i * 0.6, 5.6 - i * 0.3, 3.6), rot=(70 - i * 20, 10 * i, 15 * i))
    # the kitchen table with a plate of cookies
    TX, TY, TZ = 0.0, 2.0, 2.7
    k.add("table_top", k.box(7.0, 4.0, 0.3), M["wood"], (TX, TY, TZ - 0.15), bevel=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add("table_leg", k.box(0.35, 0.35, TZ - 0.3), M["wood"], (TX + sx * 3.1, TY + sy * 1.6, (TZ - 0.3) / 2))
    k.add("tablecloth", k.box(4.0, 4.1, 0.04), k.mat_tex("kh_cloth", "checker", "#7a2f5c", "#f6e9ee", 0.45, plane="xy"), (TX, TY, TZ + 0.02))
    k.add("plate", k.cyl(1.1, 0.1, 32), k.mat("kh_plate", "#ffffff", 0.3), (TX + 0.6, TY - 0.8, TZ + 0.08), bevel=0.04)
    for i in range(7):
        a = i * 0.9
        r = 0.5 if i else 0.0
        c = k.group("tk", (TX + 0.6 + r * math.cos(a), TY - 0.8 + r * math.sin(a), TZ + 0.15 + 0.12 * (i % 2)), rot=(6 * (i % 3), 0, i * 40))
        k.add("tk_dough", k.cyl(0.42, 0.14, 20), M["dough"], (0, 0, 0.07), parent=c, bevel=0.05)
        for j in range(3):
            k.add("tk_chip", k.ball(0.07), M["chip"], (0.2 * math.cos(j * 2.1), 0.2 * math.sin(j * 2.1), 0.15), parent=c, smooth=True)
    bowl = k.group("mixbowl", (TX - 1.6, TY - 0.6, TZ))
    k.add("mb_bowl", k.ball(1.0, 1, 1, 0.6), k.mat("kh_bowl", "#9fd7ef", 0.3), (0, 0, 0.45), parent=bowl, smooth=True)
    k.add("mb_dough", k.cyl(0.85, 0.1, 24), M["dough"], (0, 0, 0.95), parent=bowl)
    k.add("mb_spoon", k.box(0.12, 0.12, 1.8), M["wood"], (0.3, 0, 1.6), rot=(0, 20, 0), parent=bowl)
    props["mixbowl"] = bowl
    k.point_light("k_light", (0, -4.0, 13.0), energy=1600, color="#fff1d6", radius=1.5)
    k.point_light("k_fill", (8, -2.0, 8.0), energy=500, color="#ffe2c0", radius=1.0)

    # marks: everyone faces the camera (yaw 0) unless noted
    table = {"gma": (TX + 1.2, TY + 2.6, -8), "reem": (TX - 4.6, TY - 0.8, 22), "sami": (TX + 4.6, TY - 1.2, -22)}
    duo = {"reem": (-1.9, -1.4, 14), "sami": (1.9, -1.6, -14)}
    bake = {"gma": (6.0, 2.6, 0), "reem": (2.8, 1.6, 12), "sami": (9.4, 1.4, -14)}
    views = {
        "kwide": dict(cam=(0.0, -19.0, 7.2), look=(0.0, 2.0, 3.8), lens=30, light="indoor", marks=table),
        "gma": dict(cam=(0.8, -3.6, 5.6), look=(1.2, 4.6, 4.6), lens=42, fstop=2.2, light="indoor", marks=table),
        "reem": dict(cam=(-3.4, -6.6, 5.0), look=(-4.6, 1.2, 4.5), lens=44, fstop=2.2, light="indoor", marks=table),
        "sami": dict(cam=(3.6, -5.6, 3.9), look=(4.6, 0.8, 3.6), lens=44, fstop=2.2, light="indoor", marks=table),
        "duo": dict(cam=(0.0, -10.5, 4.8), look=(0.0, -1.4, 3.9), lens=38, fstop=2.6, light="indoor", marks=duo),
        "duo_reem": dict(cam=(-1.2, -6.0, 5.0), look=(-1.9, -1.4, 4.5), lens=46, fstop=2.0, light="indoor", marks=duo),
        "duo_sami": dict(cam=(1.3, -5.2, 3.9), look=(1.9, -1.6, 3.6), lens=46, fstop=2.0, light="indoor", marks=duo),
        "bin": dict(cam=(-3.0, -1.6, 4.8), look=(-4.5, 5.3, 2.9), lens=42, fstop=2.0, light="indoor", marks={}),
        "door": dict(cam=(-6.2, -6.6, 5.0), look=(-8.6, 4.8, 3.9), lens=36, fstop=2.6, light="indoor",
                     marks={"gma": (-8.4, 4.6, 0), "reem": (-4.6, 1.6, -30), "sami": (-3.0, 0.6, -30)}),
        "bake": dict(cam=(6.0, -13.0, 6.4), look=(6.0, 2.6, 3.8), lens=32, light="indoor", marks=bake),
        "bake_sami": dict(cam=(8.9, -3.6, 3.8), look=(9.4, 1.4, 3.6), lens=46, fstop=2.0, light="indoor", marks=bake),
        "bake_gma": dict(cam=(5.6, -3.8, 5.3), look=(6.0, 2.6, 4.6), lens=46, fstop=2.0, light="indoor", marks=bake),
        "alarm": dict(cam=(-0.2, -1.5, 7.0), look=(-1.0, 7.0, 13.4), lens=32, light="indoor", marks=bake),
    }
    return {"views": views, "props": props, "anchors": anchors}
