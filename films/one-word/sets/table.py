"""Insert set: paper props lying on a wooden table, each shot from above.

Cards sit 20 units apart along x so only one is ever in frame.
"""
WORD_LINES = ["FINNYOUREMYBESTFRIEND", "ILLBLINKEVERYNIGHT", "PLEASEDONTFORGETME"]
SPOTS = {"ticket": 0, "bye": 20, "stay": 40, "p212": 60, "p213": 80, "coins": 100, "dict": 120}
CY = 1.6        # card centre sits above the frame centre, clear of the caption band


def build(k):
    k.add("table", k.box(220, 70, 0.5), k.mat_tex("tb_wood", "planks", "#b07a48", "#a26d3e", 0.55, plane="xy", c3="#6b4526"), (60, 0, -0.25))
    props = {}

    def card(name, w, h, color, tilt=0.0):
        g = k.group("card_" + name, (SPOTS[name], CY, 0), rot=(0, 0, tilt))
        k.add(name + "_shadow", k.box(w + 0.16, h + 0.16, 0.02), k.mat("tb_shadow", "#5a3a20", 0.9), (0.08, -0.1, 0.012), parent=g)
        k.add(name + "_paper", k.box(w, h, 0.06), k.mat("tb_" + name, color, 0.75), (0, 0, 0.04), parent=g, bevel=0.015)
        return g

    def t(g, body, size, color, x, y, font="black", align="CENTER", line=0.95):
        return k.text(body, size, color, (x, y, 0.085), rot=(0, 0, 0), parent=g, font=font, align=align, extrude=0.004, line=line)

    def small_print(g, y0, rows, w, color="#b9b3a6"):
        for i in range(rows):
            ww = w * (0.96 if i % 3 else 0.7)
            k.add("print", k.box(ww, 0.09, 0.012), k.mat("tb_print_" + color, color, 0.8), (-(w - ww) / 2, y0 - i * 0.26, 0.078), parent=g)

    def cross(g, name, size):
        c = k.group("cross_" + name, (0, 0, 0.11), parent=g)
        red = k.mat("tb_red", "#d7262b", 0.5)
        for a in (38, -38):
            k.add("crossbar", k.box(size, 0.42, 0.05), red, (0, 0, 0), rot=(0, 0, a), parent=c, bevel=0.03)
        return c

    # --- boat ticket
    g = card("ticket", 6.2, 8.6, "#f7ecd0", tilt=-4)
    k.add("ticket_head", k.box(6.2, 1.9, 0.02), k.mat("tb_tickethead", "#c93a2f", 0.7), (0, 3.35, 0.075), parent=g)
    t(g, "BOAT TICKET", 0.62, "#fff6e0", 0, 3.35)
    t(g, "ONE WAY", 1.02, "#1f2d4f", 0, 1.55)
    t(g, "ACROSS\nTHE OCEAN", 0.74, "#1f2d4f", 0, -0.05, line=0.9)
    k.add("ticket_rule", k.box(5.2, 0.06, 0.012), k.mat("tb_ink", "#1f2d4f"), (0, -1.55, 0.078), parent=g)
    t(g, "LEAVES:", 0.4, "#7a6f5a", -1.5, -2.15, font="bold")
    t(g, "TOMORROW", 0.62, "#c93a2f", 0.95, -2.15)
    t(g, "PASSENGER: FINN + FAMILY", 0.3, "#7a6f5a", 0, -3.2, font="bold")
    for i in range(9):
        k.add("perf", k.cyl(0.11, 0.03, 12), k.mat("tb_perf", "#8a6a48"), (-2.6 + i * 0.65, 2.25, 0.08), parent=g)

    # --- sticky notes with words that will not do
    for name, word, color, tilt in (("bye", "BYE", "#ffe066", 5), ("stay", "STAY", "#ff9fc0", -6)):
        g = card(name, 6.0, 6.0, color, tilt=tilt)
        t(g, word, 1.9 if name == "bye" else 1.55, "#22222a", 0, 0.1)
        t(g, "my word?", 0.4, "#6a5a3a", -1.4, 2.3, font="bold")
        props["cross_" + name] = cross(g, name, 5.6)

    # --- rule book pages
    for name, num, lines in (("p212", "212", "A WORD IS\nANYTHING PRINTED\nIN THE TOWN\nDICTIONARY."),
                             ("p213", "213", "ANYONE\nCAN ADD\nA WORD.\nFEE: $2.")):
        g = card(name, 6.6, 9.0, "#fbf8ee", tilt=2 if name == "p212" else -2)
        t(g, "THE RULES", 0.3, "#9a917c", -1.9, 3.95, font="bold")
        t(g, "PAGE " + num, 0.46, "#c93a2f", 1.75, 3.9)
        k.add("rule", k.box(5.8, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 3.5, 0.078), parent=g)
        small_print(g, 3.1, 3, 5.6)
        n = lines.count("\n") + 1
        k.add("hilite", k.box(6.0, 0.72 * n + 0.35, 0.012), k.mat("tb_hilite", "#ffe24a", 0.6), (0, 0.55, 0.076), parent=g)
        t(g, lines, 0.58, "#1c1c22", 0, 0.55, line=0.98)
        small_print(g, -1.55, 9, 5.6)

    # --- two dollars
    g = k.group("card_coins", (SPOTS["coins"], CY, 0))
    gold, rim = k.mat("tb_gold", "#f2c230", 0.3), k.mat("tb_goldrim", "#c8961a", 0.35)
    for i, (x, y) in enumerate(((-1.5, 0.9), (1.4, -0.2))):
        k.add("coin_rim", k.cyl(1.35, 0.22, 48), rim, (x, y, 0.11), parent=g, smooth=False, bevel=0.03)
        k.add("coin", k.cyl(1.15, 0.26, 48), gold, (x, y, 0.13), parent=g, bevel=0.03)
        t(g, "$1", 0.9, "#8a6410", x, y).location.z = 0.275
    note = k.add("coins_note", k.box(4.4, 1.5, 0.05), k.mat("tb_note", "#bfe3ff", 0.75), (0, -2.9, 0.03), rot=(0, 0, -4), parent=g)
    t(g, "ALL MY MONEY", 0.42, "#1f2d4f", 0, -2.9).rotation_euler.z = -0.07

    # --- the dictionary page
    g = card("dict", 6.8, 9.2, "#fbf8ee", tilt=-1.5)
    t(g, "TOWN DICTIONARY", 0.34, "#9a917c", -1.2, 4.05, font="bold")
    t(g, "F", 0.6, "#c93a2f", 2.8, 4.0)
    k.add("rule", k.box(6.0, 0.05, 0.012), k.mat("tb_ink2", "#3a3a44"), (0, 3.6, 0.078), parent=g)
    t(g, "finish", 0.5, "#1c1c22", -3.0, 2.95, align="LEFT")
    small_print(g, 2.4, 2, 5.8)
    k.add("hilite", k.box(6.4, 2.05, 0.012), k.mat("tb_hilite", "#ffe24a", 0.6), (0, 0.55, 0.076), parent=g)
    t(g, "\n".join(WORD_LINES), 0.36, "#c2261e", 0, 0.55, line=1.35)
    t(g, "one word. everything i wanted to say.", 0.2, "#6a6a72", 0, -0.75, font="bold")
    t(g, "fire", 0.5, "#1c1c22", -3.0, -1.55, align="LEFT")
    small_print(g, -2.1, 7, 5.8)
    stamp = k.group("approved", (1.2, -1.2, 0.12), rot=(0, 0, 14), parent=g)
    red = k.mat("tb_red", "#d7262b", 0.5)
    for (w, h, x, y) in ((4.6, 0.14, 0, 0.72), (4.6, 0.14, 0, -0.72), (0.14, 1.58, -2.3, 0), (0.14, 1.58, 2.3, 0)):
        k.add("stampframe", k.box(w, h, 0.03), red, (x, y, 0), parent=stamp)
    k.text("IT COUNTS", 0.62, "#d7262b", (0, 0, 0), rot=(0, 0, 0), parent=stamp, extrude=0.01)
    props["approved"] = stamp

    views = {}
    for name, x in SPOTS.items():
        views[name] = dict(cam=(x, -5.2, 18.5), look=(x, 0.0, 0), lens=42, light="indoor", marks={})
    return {"views": views, "props": props, "anchors": {"spots": SPOTS, "cy": CY}}
