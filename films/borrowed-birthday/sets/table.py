"""Borrowed Birthday inserts: paper props lying on a wooden table, each shot from above. Cards sit 20 units apart along x so only one
is ever in frame. Text that must land on a word is a prop (shown in shots.py with fx="show").
"""

SPOTS = {"id": 0, "sing": 20, "balloon": 40, "calendar": 60, "wish": 80, "rules": 100}
CY = 1.6        # card centre sits above the frame centre, clear of the caption band


def build(k):
    k.add("table", k.box(320, 70, 0.5), k.mat_tex("tb_wood", "planks", "#b07a48", "#a26d3e", 0.55, plane="xy", c3="#6b4526"), (70, 0, -0.25))
    props = {}
    ink = "#1c1c22"
    red = k.mat("tb_red", "#d7262b", 0.5)

    def card(name, w, h, color, tilt=0.0):
        g = k.group("card_" + name, (SPOTS[name], CY, 0), rot=(0, 0, tilt))
        k.add(name + "_shadow", k.box(w + 0.16, h + 0.16, 0.02), k.mat("tb_shadow", "#5a3a20", 0.9), (0.08, -0.1, 0.012), parent=g)
        k.add(name + "_paper", k.box(w, h, 0.06), k.mat("tb_" + name, color, 0.75), (0, 0, 0.04), parent=g, bevel=0.015)
        return g

    def t(g, body, size, color, x, y, font="black", align="CENTER", line=0.95, z=0.085, name=None):
        return k.text(body, size, color, (x, y, z), rot=(0, 0, 0), parent=g, font=font, align=align, extrude=0.004, line=line, name=name)

    def small_print(g, y0, rows, w, color="#b9b3a6"):
        for i in range(rows):
            ww = w * (0.96 if i % 3 else 0.7)
            k.add("print", k.box(ww, 0.09, 0.012), k.mat("tb_print_" + color, color, 0.8), (-(w - ww) / 2, y0 - i * 0.26, 0.078), parent=g)

    def ring(g, name, x, y, rx, ry):
        """a hand-drawn red ellipse (prop)"""
        import math
        c = k.group("ring_" + name, (x, y, 0.1), parent=g)
        n = 28
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            x0, y0, x1, y1 = rx * math.cos(a0), ry * math.sin(a0), rx * math.cos(a1), ry * math.sin(a1)
            L = math.hypot(x1 - x0, y1 - y0)
            k.add("ring_seg", k.box(L * 1.08, 0.16, 0.03), red, ((x0 + x1) / 2, (y0 + y1) / 2, 0),
                  rot=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), parent=c)
        return c

    def stamp(g, name, text, x, y, w, h, size, tilt, bg):
        st = k.group(name, (x, y, 0.09), rot=(0, 0, tilt), parent=g)
        k.add(name + "_box", k.box(w, h, 0.012), red, (0, 0, 0), parent=st)
        k.add(name + "_in", k.box(w - 0.3, h - 0.3, 0.014), k.mat("tb_" + name + "_bg", bg, 0.75), (0, 0, 0.002), parent=st)
        k.text(text, size, "#d7262b", (0, 0, 0.02), rot=(0, 0, 0), parent=st, extrude=0.004, line=0.9)
        props[name] = st
        return st

    # --- Dad's town card: AGE 40, then stamped OFFICIALLY: 10
    g = card("id", 7.4, 6.6, "#eaf3ff", tilt=-3)
    k.add("id_band", k.box(7.4, 1.0, 0.012), k.mat("tb_idband", "#2f4f8f", 0.6), (0, 2.8, 0.074), parent=g)
    t(g, "TOWN BIRTHDAY CARD", 0.42, "#fff6e0", 0, 2.8)
    k.add("id_photo", k.box(2.0, 2.4, 0.014), k.mat("tb_idphoto", "#cfd8e6", 0.8), (-2.3, 0.6, 0.078), parent=g)
    k.add("id_face", k.box(1.1, 1.2, 0.016), k.mat("tb_idface", "#d29a70", 0.8), (-2.3, 0.8, 0.082), parent=g)
    k.add("id_hair", k.box(1.2, 0.35, 0.018), k.mat("tb_idhair", "#1a1414", 0.8), (-2.3, 1.45, 0.084), parent=g)
    k.add("id_stache", k.box(0.7, 0.18, 0.018), k.mat("tb_idhair", "#1a1414", 0.8), (-2.3, 0.6, 0.086), parent=g)
    t(g, "NAME: DAD", 0.42, ink, -0.8, 1.6, font="bold", align="LEFT")
    t(g, "AGE: 40", 0.75, ink, -0.8, 0.6, align="LEFT")
    small_print(g, -0.4, 1, 3.4)
    stamp(g, "stamp_ten", "OFFICIALLY:\n10", 0.6, -1.9, 4.6, 2.2, 0.66, 5, "#eaf3ff")

    # --- the singing permit
    g = card("sing", 6.4, 8.0, "#fbf8ee", tilt=2)
    t(g, "PERMIT", 1.0, "#2f4f8f", 0, 2.9)
    t(g, "TO SING\n\"HAPPY\nBIRTHDAY\"", 0.78, ink, 0, 0.6, line=0.95)
    small_print(g, -1.6, 3, 5.4)
    stamp(g, "stamp_sing", "APPROVED", 0.3, -2.9, 4.0, 1.3, 0.62, -6, "#fbf8ee")

    # --- the balloon permits: two of them, overlapping
    for i, (dx, dy, tl) in enumerate(((-1.2, 0.6, -6), (1.2, -0.5, 5))):
        g = k.group("card_balloon%d" % i, (SPOTS["balloon"] + dx, CY + dy, 0.08 * i), rot=(0, 0, tl))
        k.add("bp_shadow", k.box(5.2, 6.6, 0.02), k.mat("tb_shadow", "#5a3a20", 0.9), (0.08, -0.1, 0.012), parent=g)
        k.add("bp_paper", k.box(5.0, 6.4, 0.06), k.mat("tb_bp%d" % i, ("#fff0f5", "#f0fbff")[i], 0.75), (0, 0, 0.04), parent=g, bevel=0.015)
        t(g, "BALLOON\nPERMIT", 0.72, "#c93a2f", 0, 2.0, line=0.95)
        k.add("bp_bal", k.ball(0.7, 1, 1.2, 0.05), k.mat("tb_bpbal%d" % i, ("#ff5d8f", "#3fa0d8")[i], 0.4), (0, 0.0, 0.08), parent=g)
        t(g, "%d OF 2" % (i + 1), 0.6, ink, 0, -1.8)
        small_print(g, -2.5, 2, 4.2)

    # --- Lina's birthday calendar: 6 crossed out, NOT THIS YEAR
    g = card("calendar", 6.6, 8.4, "#fbf8ee", tilt=-2)
    k.add("cl_head", k.box(6.6, 1.4, 0.012), k.mat("tb_clhead", "#ff8fb1", 0.6), (0, 3.5, 0.074), parent=g)
    t(g, "LINA'S BIRTHDAYS", 0.46, "#ffffff", 0, 3.5)
    for i, (age, ok) in enumerate((("AGE 4", True), ("AGE 6", False), ("AGE 8", True))):
        y = 1.9 - i * 1.5
        t(g, age, 0.7, ink if ok else "#9a917c", 0, y, font="black")
    k.add("cl_x1", k.box(3.2, 0.14, 0.014), red, (0, 0.4, 0.09), rot=(0, 0, 14), parent=g)
    stamp(g, "stamp_notyear", "NOT THIS\nYEAR", 0.4, -2.6, 4.2, 1.9, 0.6, -7, "#fbf8ee")

    # --- Lina's wish list: one line, A PARTY. (a prop, appears on the word)
    g = card("wish", 6.2, 8.6, "#fffbea", tilt=3)
    for i in range(10):
        k.add("wl_line", k.box(5.6, 0.04, 0.012), k.mat("tb_wline", "#9fc0ff", 0.8), (0, 2.6 - i * 0.72, 0.074), parent=g)
    k.add("wl_margin", k.box(0.05, 8.4, 0.012), k.mat("tb_wmargin", "#ff8fb1", 0.8), (-2.2, 0, 0.075), parent=g)
    t(g, "MY WISH LIST", 0.6, "#3fa0d8", 0.2, 3.4, font="black")
    t(g, "1.", 0.75, ink, -2.7, 2.1, font="black")
    props["wish_party"] = t(g, "A PARTY.", 0.95, "#d7262b", 0.4, 2.15, font="black", name="wish_party")

    # --- the rule book: YOU GET ONE BIRTHDAY EVERY 4 YEARS (GET gets a red ring)
    g = card("rules", 6.6, 9.0, "#fbf8ee", tilt=2)
    t(g, "TOWN RULES", 0.32, "#9a917c", -1.75, 3.95, font="bold")
    t(g, "PAGE 6", 0.46, "#c93a2f", 1.9, 3.9)
    k.add("rule", k.box(5.8, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 3.5, 0.078), parent=g)
    t(g, "BIRTHDAYS", 0.66, "#c93a2f", 0, 2.75)
    t(g, "YOU\nGET\nONE\nEVERY\n4 YEARS.", 0.7, ink, 0, 0.1, line=0.92)
    props["ring_get"] = ring(g, "get", 0.0, 0.74, 1.25, 0.5)
    small_print(g, -3.0, 2, 5.6)

    views = {}
    for name, x in SPOTS.items():
        views[name] = dict(cam=(x, -5.2, 18.5), look=(x, 0.0, 0), lens=42, light="indoor", marks={})
    return {"views": views, "props": props, "anchors": {}}
