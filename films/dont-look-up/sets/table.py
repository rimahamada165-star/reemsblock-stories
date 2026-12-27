"""Insert set: paper props lying on a wooden table, each shot from above. Cards sit 20 units apart along x so only one
is ever in frame. Text that must land on a word is a prop (shown in shots.py with fx="show").
"""
from shapes import star5

SPOTS = {"rules": 0, "deed": 20, "birds": 40, "ticket": 60, "calendar": 80, "note": 100, "price": 120, "news": 140}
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

    # --- the town rule book: "NO LOOKING UP." (UP gets a red ring; a pencil "DOWN?" appears below)
    g = card("rules", 6.6, 9.0, "#fbf8ee", tilt=2)
    t(g, "TOWN RULES", 0.32, "#9a917c", -1.75, 3.95, font="bold")
    t(g, "PAGE 1", 0.46, "#c93a2f", 1.9, 3.9)
    k.add("rule", k.box(5.8, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 3.5, 0.078), parent=g)
    t(g, "RULE 1.", 0.5, "#c93a2f", 0, 2.75)
    t(g, "NO\nLOOKING\nUP.", 0.95, ink, 0, 0.75, line=0.95)
    props["ring_up"] = ring(g, "up", 0.15, -0.3, 1.55, 0.72)
    small_print(g, -1.7, 3, 5.6)
    t(g, "(that's all.)", 0.34, "#6a6a72", 0, -2.65, font="bold")
    props["down_note"] = t(g, "DOWN?", 0.62, "#2f6fd8", 1.5, -3.45, font="round", name="down_note")

    # --- the deed: the sky belongs to the mayor
    g = card("deed", 7.0, 8.8, "#f6ecd2", tilt=-2)
    k.add("deed_border", k.box(6.5, 8.3, 0.012), k.mat("tb_gold", "#c8961a", 0.4), (0, 0, 0.074), parent=g)
    k.add("deed_inner", k.box(6.1, 7.9, 0.012), k.mat("tb_deed_in", "#f6ecd2", 0.75), (0, 0, 0.077), parent=g)
    t(g, "CERTIFICATE\nOF OWNERSHIP", 0.42, "#7a5a1a", 0, 3.1, font="bold", line=1.05)
    t(g, "THE SKY", 1.05, ink, 0, 1.15)
    t(g, "(ALL OF IT)", 0.36, "#6a6a72", 0, 0.2, font="bold")
    t(g, "OWNER:", 0.36, "#7a5a1a", 0, -0.9, font="bold")
    t(g, "THE MAYOR", 0.72, "#c93a2f", 0, -1.7)
    seal = k.group("seal", (1.9, -3.1, 0.1), parent=g)
    k.add("seal_disc", k.cyl(0.9, 0.06, 32), k.mat("tb_seal", "#f2c230", 0.3), (0, 0, 0), parent=seal, bevel=0.02)
    k.add("seal_star", star5(0.55, 0.05), k.mat("tb_seal_star", "#c8961a", 0.3), (0, 0, 0.04), parent=seal)

    # --- the uncle's bird notebook: SEEN 0, HEARD 400 (the 400 pops on)
    g = card("birds", 6.4, 8.6, "#fdf9e8", tilt=-3)
    for i in range(12):
        k.add("ruled", k.box(6.0, 0.04, 0.012), k.mat("tb_ruled", "#9fc3e8", 0.8), (0, 3.0 - i * 0.62, 0.078), parent=g)
    k.add("margin", k.box(0.05, 8.4, 0.012), k.mat("tb_margin", "#e88f8f", 0.8), (-2.4, 0, 0.079), parent=g)
    t(g, "BIRDS", 0.8, "#2f4f8f", 0.3, 3.35)
    t(g, "SEEN:", 0.6, ink, -0.6, 1.5)
    t(g, "0", 0.95, "#c93a2f", 1.9, 1.5)
    t(g, "HEARD:", 0.6, ink, -0.4, -0.5)
    for j in range(4):      # tally marks
        tx = -1.9 + j * 1.25
        for m in range(4):
            k.add("tally", k.box(0.07, 0.75, 0.012), k.mat("tb_pencil", "#4a4a55", 0.8), (tx + m * 0.17, -1.7, 0.08), parent=g)
        k.add("tally_x", k.box(0.07, 0.95, 0.012), k.mat("tb_pencil", "#4a4a55", 0.8), (tx + 0.26, -1.7, 0.081), rot=(0, 0, -62), parent=g)
    props["heard"] = t(g, "400", 1.25, "#c93a2f", 0.2, -3.1, name="heard_400")

    # --- the chin fine ticket
    g = card("ticket", 6.0, 8.4, "#fff3b0", tilt=4)
    k.add("tk_head", k.box(6.0, 1.7, 0.02), k.mat("tb_tk_head", "#2b2b33", 0.7), (0, 3.35, 0.075), parent=g)
    t(g, "CHIN FINE", 0.66, "#ffd400", 0, 3.35)
    t(g, "CHIN:", 0.5, ink, -1.3, 1.85, font="bold")
    t(g, "12\u00b0 UP", 0.82, "#c93a2f", 1.05, 1.85)
    t(g, "12 x $5", 0.78, ink, 0, 0.45)
    k.add("tk_line", k.box(4.4, 0.07, 0.012), k.mat("tb_ink", ink), (0, -0.4, 0.078), parent=g)
    props["fine_total"] = t(g, "$60", 1.6, "#c93a2f", 0, -1.6, name="fine_total")
    t(g, "PAY AT TOWN HALL", 0.3, "#6a6a72", 0, -3.4, font="bold")

    # --- the calendar: FRIDAY circled
    g = card("calendar", 7.2, 8.0, "#ffffff", tilt=-1.5)
    k.add("cal_head", k.box(7.2, 1.5, 0.02), k.mat("tb_cal_head", "#2f6fd8", 0.6), (0, 3.25, 0.075), parent=g)
    t(g, "THIS WEEK", 0.6, "#ffffff", 0, 3.25)
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for i, d in enumerate(days):
        y = 2.1 - i * 0.82
        t(g, d, 0.42, ink if d != "FRI" else "#c93a2f", -2.5, y, font="bold")
        k.add("cal_row", k.box(6.8, 0.03, 0.012), k.mat("tb_calline", "#c9d3e0", 0.8), (0, y - 0.42, 0.078), parent=g)
    t(g, "HOSPITAL", 0.52, "#c93a2f", 0.9, 2.1 - 4 * 0.82)
    t(g, "PIER?", 0.42, "#2f6fd8", 0.6, 2.1 - 3 * 0.82, font="round")
    props["ring_fri"] = ring(g, "fri", 0.3, 2.1 - 4 * 0.82, 3.2, 0.5)

    # --- Mia's crayon note: WISH FIRST! with a star
    g = card("note", 6.4, 6.4, "#ffe066", tilt=-5)
    t(g, "WISH\nFIRST!", 1.25, "#7a3fb4", -0.6, 0.6, font="round", line=0.95)
    k.add("note_star", star5(1.0, 0.04), k.mat("tb_crayon", "#f28a1a", 0.7), (1.9, -1.9, 0.09), parent=g)
    t(g, "- MIA", 0.5, "#7a3fb4", -1.6, -2.4, font="round")

    # --- the price of a look: 90 degrees x $5
    g = card("price", 6.8, 8.6, "#fbf8ee", tilt=2.5)
    t(g, "ONE LOOK\nAT A STAR", 0.66, ink, 0, 3.0, line=1.0)
    # the angle drawn: a floor line and a straight-up line
    k.add("ang_floor", k.box(3.0, 0.1, 0.012), k.mat("tb_ink", ink), (-0.6, 0.25, 0.08), parent=g)
    k.add("ang_up", k.box(0.1, 2.0, 0.012), k.mat("tb_ink", ink), (-2.05, 1.2, 0.08), parent=g)
    t(g, "90\u00b0", 0.6, "#c93a2f", -1.2, 1.0)
    t(g, "90 x $5 =", 0.62, ink, 0, -0.75, font="bold")
    props["price_total"] = t(g, "$450", 1.5, "#c93a2f", 0, -2.2, name="price_total")
    t(g, "our house: $400", 0.36, "#2f6fd8", 0, -3.6, font="round")

    # --- the newspaper: everyone fishes, nobody catches
    g = card("news", 7.4, 9.0, "#eeeae0", tilt=-2)
    t(g, "THE TOWN NEWS", 0.62, ink, 0, 3.7)
    k.add("news_rule", k.box(6.8, 0.08, 0.012), k.mat("tb_ink", ink), (0, 3.15, 0.078), parent=g)
    t(g, "EVERYONE\nFISHING\nAT NIGHT", 0.86, ink, 0, 1.55, line=0.95)
    props["fish_zero"] = t(g, "FISH CAUGHT: 0", 0.6, "#c93a2f", 0, -0.75, name="fish_zero")
    small_print(g, -1.6, 9, 6.6, "#a9a49a")

    views = {}
    for name, x in SPOTS.items():
        views[name] = dict(cam=(x, -5.2, 18.5), look=(x, 0.0, 0), lens=42, light="indoor", marks={})
    return {"views": views, "props": props, "anchors": {}}
