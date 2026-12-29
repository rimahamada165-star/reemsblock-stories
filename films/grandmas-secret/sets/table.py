"""Grandma's Secret inserts: things lying on a wooden table, each shot from above. Spots sit 20 units apart along x so
only one is ever in frame. Text or things that must land on a word are props (shown in shots.py with fx="show").
  box       the shop cookie box from the recycling: GRANNY BEA'S BAKERY
  calendar  the kitchen calendar: SUNDAY, with COOKIE DAY written in (prop cal_cookie) and a red ring (prop ring_sun)
  tray1     batch one: burnt black (smoke puffs are the prop smoke1)
  tray2     batch two: a puddle of soup
  tray4     batch four: lumpy, lopsided cookies
  recipe    SECRET FAMILY RECIPE, and STEP 1: BUY THE BOX. (prop step1) and (JUST IN CASE) (prop justin)
"""
import math

SPOTS = {"box": 0, "calendar": 20, "tray1": 40, "tray2": 60, "tray4": 80, "recipe": 100}
CY = 1.6


def build(k):
    k.add("table", k.box(320, 70, 0.5), k.mat_tex("gt_wood", "planks", "#b98552", "#a8774a", 0.55, plane="xy", c3="#6b4526"), (50, 0, -0.25))
    props = {}
    ink = "#1c1c22"
    red = k.mat("gt_red", "#d7262b", 0.5)

    def grp(name, tilt=0.0):
        return k.group("spot_" + name, (SPOTS[name], CY, 0), rot=(0, 0, tilt))

    def t(g, body, size, color, x, y, z=0.09, font="black", line=0.95, name=None, align="CENTER"):
        return k.text(body, size, color, (x, y, z), rot=(0, 0, 0), parent=g, font=font, align=align, extrude=0.004, line=line, name=name)

    def ring(g, name, x, y, rx, ry, z=0.12):
        c = k.group("ring_" + name, (x, y, z), parent=g)
        n = 28
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            x0, y0, x1, y1 = rx * math.cos(a0), ry * math.sin(a0), rx * math.cos(a1), ry * math.sin(a1)
            L = math.hypot(x1 - x0, y1 - y0)
            k.add("ring_seg", k.box(L * 1.08, 0.16, 0.03), red, ((x0 + x1) / 2, (y0 + y1) / 2, 0),
                  rot=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), parent=c)
        return c

    def cookie(g, x, y, r, col, chips="#3a2416", z=0.0, sq=1.0, rot=0, n=5, seed=0):
        c = k.group("ck", (x, y, z), rot=(0, 0, rot), parent=g)
        k.add("ck_dough", k.cyl(r, 0.22, 28), k.mat_tex("gt_dough_" + col, "noise", col, col, 3.0), (0, 0, 0.11), parent=c, bevel=0.08)
        c.scale = (1.0, sq, 1.0)
        for i in range(n):
            a = (i * 2.4 + seed)
            rr = r * (0.25 + 0.5 * ((i * 37 + seed) % 10) / 10)
            k.add("ck_chip", k.ball(0.09 * r / 0.7), k.mat("gt_chip_" + chips, chips, 0.5), (rr * math.cos(a), rr * math.sin(a), 0.23), parent=c, smooth=True)
        return c

    # --- the shop box (lid open a little, label up)
    g = grp("box", tilt=-4)
    k.add("bx_shadow", k.box(7.6, 5.6, 0.02), k.mat("gt_shadow", "#5a3a20", 0.9), (0.15, -0.2, 0.01), parent=g)
    k.add("bx_body", k.box(7.4, 5.4, 1.6), k.mat_tex("gt_boxpink", "stripes", "#ffb7c9", "#ffffff", 1.6, plane="xy"), (0, 0, 0.8), parent=g, bevel=0.06)
    k.add("bx_label", k.cyl(2.2, 0.05, 48), k.mat("gt_label", "#fffaf0", 0.6), (0, 0.2, 1.63), parent=g)
    k.add("bx_label_rim", k.cyl(2.32, 0.04, 48), k.mat("gt_labelrim", "#d7262b", 0.6), (0, 0.2, 1.62), parent=g)
    t(g, "GRANNY BEA'S", 0.52, "#d7262b", 0, 0.75, z=1.68)
    t(g, "BAKERY", 0.78, "#3a2416", 0, -0.05, z=1.68)
    t(g, "SINCE 1987", 0.26, "#9a6a40", 0, -0.7, z=1.68, font="bold")
    t(g, "HOMEMADE STYLE!", 0.36, "#d7262b", 0, -1.3, z=1.68)
    cookie(g, -2.9, 1.9, 0.5, "#d9a35a", z=1.6, seed=1)

    # --- the kitchen calendar: SUNDAY ringed, COOKIE DAY written in
    g = grp("calendar", tilt=2)
    k.add("cal_shadow", k.box(6.8, 8.6, 0.02), k.mat("gt_shadow", "#5a3a20", 0.9), (0.1, -0.12, 0.01), parent=g)
    k.add("cal_paper", k.box(6.6, 8.4, 0.06), k.mat("gt_cal", "#fbf8ee", 0.75), (0, 0, 0.04), parent=g, bevel=0.015)
    k.add("cal_head", k.box(6.6, 1.5, 0.012), k.mat("gt_calhead", "#3fa0d8", 0.6), (0, 3.45, 0.075), parent=g)
    t(g, "THIS WEEK", 0.5, "#ffffff", 0, 3.45)
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUNDAY"]
    for i, d in enumerate(days):
        y = 2.2 - i * 0.82
        if d == "SUNDAY":
            t(g, d, 0.62, ink, -1.4, y - 0.15)
        else:
            t(g, d, 0.36, "#9a917c", -2.2, y, font="bold")
        k.add("cal_line", k.box(6.0, 0.03, 0.012), k.mat("gt_calline", "#d9d2c2", 0.8), (0, y - 0.42, 0.074), parent=g)
    props["ring_sun"] = ring(g, "sun", -1.4, 2.2 - 6 * 0.82 - 0.15, 1.6, 0.55)
    props["cal_cookie"] = t(g, "COOKIE\nDAY!", 0.5, "#d7262b", 1.75, 2.2 - 6 * 0.82 - 0.15, z=0.11, name="cal_cookie")

    # --- batch one: burnt black, smoking
    def tray(name, tilt):
        g = grp(name, tilt=tilt)
        k.add(name + "_shadow", k.box(8.4, 6.4, 0.02), k.mat("gt_shadow", "#5a3a20", 0.9), (0.15, -0.2, 0.01), parent=g)
        k.add(name + "_tray", k.box(8.2, 6.2, 0.3), k.mat("gt_tray", "#9aa3ad", 0.35), (0, 0, 0.15), parent=g, bevel=0.1)
        k.add(name + "_paper", k.box(7.4, 5.4, 0.04), k.mat("gt_bake", "#f4ead2", 0.85), (0, 0, 0.32), parent=g)
        return g

    g = tray("tray1", -3)
    for i in range(6):
        cookie(g, -2.4 + (i % 3) * 2.4, 1.2 - (i // 3) * 2.4, 0.85, "#1d1714", chips="#0e0b0a", z=0.32, seed=i)
    smoke = k.group("smoke1", (0, 0, 0.5), parent=g)
    sm = k.mat("gt_smoke", "#6e6a66", 0.95)
    for i in range(7):
        k.add("puff", k.ball(0.7 + 0.15 * (i % 3)), sm, (-2.5 + i * 0.85, 0.3 * math.sin(i * 1.7), 1.0 + 0.35 * (i % 2)), parent=smoke, smooth=True)
    props["smoke1"] = smoke

    # --- batch two: soup
    g = tray("tray2", 4)
    k.add("soup", k.ball(3.3, 1.0, 0.75, 0.04), k.mat("gt_soup", "#d9a35a", 0.1), (0, 0, 0.36), parent=g, smooth=True)
    for i in range(9):
        a = i * 2.1
        k.add("chip", k.ball(0.14), k.mat("gt_chip", "#3a2416", 0.4), (2.2 * math.cos(a) * (0.3 + (i % 3) * 0.3), 1.6 * math.sin(a) * (0.3 + (i % 3) * 0.3), 0.42), parent=g, smooth=True)

    # --- batch four: lumpy, lopsided
    g = tray("tray4", -2)
    for i, (x, y, r, sq, rot) in enumerate([(-2.4, 1.3, 1.0, 0.7, 20), (0.2, 1.1, 0.6, 1.3, 0), (2.6, 1.4, 0.8, 0.8, -30),
                                            (-2.0, -1.3, 0.55, 1.0, 0), (0.6, -1.2, 1.1, 0.6, 50), (2.8, -1.2, 0.7, 1.2, 10)]):
        cookie(g, x, y, r, ("#c98a45", "#e8c27a", "#a86a32")[i % 3], z=0.32, sq=sq, rot=rot, n=2 + i, seed=i)

    # --- the recipe card
    g = grp("recipe", tilt=-2)
    k.add("rc_shadow", k.box(7.4, 8.4, 0.02), k.mat("gt_shadow", "#5a3a20", 0.9), (0.1, -0.12, 0.01), parent=g)
    k.add("rc_paper", k.box(7.2, 8.2, 0.06), k.mat("gt_rc", "#fffbea", 0.75), (0, 0, 0.04), parent=g, bevel=0.015)
    for i in range(9):
        k.add("rc_line", k.box(6.6, 0.04, 0.012), k.mat("gt_rcline", "#9fc0ff", 0.8), (0, 2.0 - i * 0.62, 0.074), parent=g)
    k.add("rc_band", k.box(7.2, 1.7, 0.012), k.mat("gt_rcband", "#7a2f5c", 0.6), (0, 3.25, 0.075), parent=g)
    t(g, "SECRET FAMILY\nRECIPE", 0.56, "#fff3d6", 0, 3.25, line=0.9)
    t(g, "HUDA, REEM & SAMI", 0.3, "#7a2f5c", 0, 2.05, font="bold")
    props["step1"] = t(g, "STEP 1:\nBUY THE BOX.", 0.8, ink, 0, 0.45, line=0.95, name="step1")
    props["justin"] = t(g, "(JUST IN CASE)", 0.48, "#d7262b", 0, -1.45, name="justin")
    k.add("rc_heart", k.ball(0.35, 1, 1, 0.05), k.mat("gt_heart", "#ff5d8f", 0.5), (2.6, -3.1, 0.1), parent=g)
    cookie(g, -2.6, -3.0, 0.55, "#c98a45", z=0.06, sq=0.8, seed=3)

    views = {}
    for name, x in SPOTS.items():
        views[name] = dict(cam=(x, -5.2, 18.5), look=(x, 0.0, 0), lens=42, light="indoor", marks={})
    return {"views": views, "props": props, "anchors": {}}
