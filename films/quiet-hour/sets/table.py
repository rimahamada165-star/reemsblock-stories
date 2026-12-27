"""The Quiet Hour inserts: paper props lying on a wooden table, each shot from above. Cards sit 20 units apart along x so only one
is ever in frame. Text that must land on a word is a prop (shown in shots.py with fx="show").
"""

SPOTS = {"voice": 0, "calendar": 20, "flyer": 40, "schedule": 60, "rules": 80}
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

    # --- the voice ticket: one peep, and your voice is gone for a week
    g = card("voice", 6.4, 7.4, "#fff6d8", tilt=-3)
    k.add("v_band", k.box(6.4, 1.3, 0.012), k.mat("tb_vband", "#2f4f8f", 0.6), (0, 3.0, 0.074), parent=g)
    t(g, "TOWN CLOCK", 0.5, "#fff6e0", 0, 3.0)
    t(g, "YOUR VOICE:", 0.55, "#6a6a72", 0, 1.6, font="bold")
    t(g, "GONE", 1.5, ink, 0, 0.2)
    small_print(g, -1.2, 2, 5.4)
    st = k.group("stamp_week", (0.3, -2.3, 0.09), rot=(0, 0, 6), parent=g)
    k.add("sw_box", k.box(4.6, 1.5, 0.012), red, (0, 0, 0), parent=st)
    k.add("sw_in", k.box(4.3, 1.2, 0.014), k.mat("tb_vcard", "#fff6d8", 0.75), (0, 0, 0.002), parent=st)
    k.text("1 WEEK", 0.85, "#d7262b", (0, 0, 0.02), rot=(0, 0, 0), parent=st, extrude=0.004)
    props["stamp_week"] = st

    # --- Dad's calendar: TUESDAY circled
    g = card("calendar", 6.2, 8.2, "#fbf8ee", tilt=2)
    k.add("c_head", k.box(6.2, 1.4, 0.012), k.mat("tb_chead", "#3f7fd8", 0.6), (0, 3.4, 0.074), parent=g)
    t(g, "THIS WEEK", 0.55, "#ffffff", 0, 3.4)
    days = ["WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY", "MONDAY", "TUESDAY"]
    for i, d in enumerate(days):
        y = 2.2 - i * 0.82
        t(g, d, 0.42, ink if d == "TUESDAY" else "#9a917c", -2.6, y, font="bold", align="LEFT")
        if d != "TUESDAY":
            k.add("c_x", k.box(1.2, 0.08, 0.012), k.mat("tb_pencil", "#6a6a72", 0.8), (2.1, y, 0.078), rot=(0, 0, 18), parent=g)
    props["ring_tue"] = ring(g, "tue", -1.1, 2.2 - 6 * 0.82, 2.1, 0.5)

    # --- the prize flyer
    g = card("flyer", 6.6, 8.6, "#2f4f8f", tilt=-2)
    t(g, "THE TOWN'S", 0.5, "#9fc0ff", 0, 3.3, font="bold")
    t(g, "BEST\nIDEA\nPRIZE", 1.15, "#ffd400", 0, 1.3, line=0.92)
    k.add("f_cup", k.cone(0.7, 1.0, 20, r2=0.35), k.mat("tb_fcup", "#f2c230", 0.4), (0, -1.0, 0.3), rot=(-90, 0, 0), parent=g)
    props["judge"] = t(g, "JUDGE: THE MAYOR", 0.5, "#ffffff", 0, -2.6, font="bold", name="judge")

    # --- the speech schedule: 3:30, then SHARP. stamped
    g = card("schedule", 6.4, 8.0, "#fbf8ee", tilt=3)
    t(g, "PRIZE DAY", 0.6, "#c93a2f", 0, 3.1)
    k.add("s_rule", k.box(5.6, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 2.6, 0.078), parent=g)
    t(g, "SPEECHES", 0.75, ink, 0, 1.5, font="bold")
    t(g, "3:30", 1.6, ink, 0, -0.1)
    props["ring_330"] = ring(g, "330", 0, -0.1, 2.0, 0.95)
    st = k.group("stamp_sharp", (0.2, -2.4, 0.09), rot=(0, 0, -5), parent=g)
    k.add("ss_box", k.box(4.0, 1.4, 0.012), red, (0, 0, 0), parent=st)
    k.add("ss_in", k.box(3.7, 1.1, 0.014), k.mat("tb_scard", "#fbf8ee", 0.75), (0, 0, 0.002), parent=st)
    k.text("SHARP.", 0.8, "#d7262b", (0, 0, 0.02), rot=(0, 0, 0), parent=st, extrude=0.004)
    props["stamp_sharp"] = st

    # --- the rule page: QUIET HOUR, NO SOUND (SOUND gets a red ring)
    g = card("rules", 6.6, 9.0, "#fbf8ee", tilt=2)
    t(g, "TOWN RULES", 0.32, "#9a917c", -1.75, 3.95, font="bold")
    t(g, "PAGE 2", 0.46, "#c93a2f", 1.9, 3.9)
    k.add("rule", k.box(5.8, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 3.5, 0.078), parent=g)
    t(g, "QUIET HOUR", 0.62, "#c93a2f", 0, 2.75)
    t(g, "3 TO 4:\nNO\nSOUND.", 0.92, ink, 0, 0.55, line=0.95)
    props["ring_sound"] = ring(g, "sound", 0.05, -0.3, 1.95, 0.62)
    small_print(g, -1.9, 3, 5.6)

    views = {}
    for name, x in SPOTS.items():
        views[name] = dict(cam=(x, -5.2, 18.5), look=(x, 0.0, 0), lens=42, light="indoor", marks={})
    return {"views": views, "props": props, "anchors": {}}
