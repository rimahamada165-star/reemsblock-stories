"""THE WORD OFFICE: open-topped interior (back wall at +Y, open to -Y), counter, Big Book, signs."""
import random

INK = "#1f2a4a"
RED = "#d3202c"
BOOK_COLS = ["#d63a3a", "#2f7bd6", "#f2b630", "#3fa65a", "#8a4fc2", "#f07a2a", "#1fa7a7", "#e85a9a", "#3a4fa8"]


def _shelf(k, name, cx, wood, rnd):
    """Bookshelf against the back wall, centred at x=cx."""
    y, w, h, d = 8.5, 4.6, 8.6, 1.0
    for sx in (-1, 1):
        k.add(f"{name}_side", k.box(0.26, d, h), wood, (cx + sx * (w / 2 - 0.13), y, h / 2), bevel=0.04)
    k.add(f"{name}_top", k.box(w + 0.3, d + 0.15, 0.3), wood, (cx, y - 0.05, h + 0.15), bevel=0.05)
    k.add(f"{name}_back", k.box(w, 0.1, h), k.mat("of_shelfback", "#6b3f22"), (cx, y + 0.45, h / 2))
    mats = [k.mat(f"of_book{i}", c, 0.55) for i, c in enumerate(BOOK_COLS)]
    for row, z0 in enumerate((0.3, 2.4, 4.5, 6.6)):
        k.add(f"{name}_board", k.box(w - 0.4, d - 0.1, 0.16), wood, (cx, y, z0 - 0.08), bevel=0.02)
        x = cx - w / 2 + 0.4
        end = cx + w / 2 - 0.35
        while True:
            bw = rnd.uniform(0.28, 0.46)
            if x + bw > end:
                break
            bh = rnd.uniform(1.05, 1.65)
            lean = 0
            if rnd.random() < 0.08 and x + bw + 0.4 < end:
                lean = 14
            k.add(f"{name}_book", k.box(bw, rnd.uniform(0.6, 0.8), bh), rnd.choice(mats),
                  (x + bw / 2 + (bh * 0.12 if lean else 0), y - 0.05, z0 + bh / 2), rot=(0, lean, 0), bevel=0.03)
            x += bw + (0.3 if lean else 0.03)


def _sign(k, name, loc, w, h, face, rim, lines, size, color, line=0.95):
    k.add(name + "_rim", k.box(w + 0.3, 0.2, h + 0.3), rim, (loc[0], loc[1] + 0.05, loc[2]), bevel=0.06)
    k.add(name, k.box(w, 0.2, h), face, (loc[0], loc[1] - 0.05, loc[2]), bevel=0.04)
    return k.text(lines, size, color, (loc[0], loc[1] - 0.17, loc[2]), font="black", line=line, extrude=0.02,
                  name=name + "_txt")


def build(k):
    rnd = random.Random(7)
    # ---------------------------------------------------------------- materials
    floor_m = k.mat_tex("of_floor", "checker", "#1f6f8b", "#f3e7cc", 0.5, plane="xy", rough=0.6)
    brick = k.mat_tex("of_brick", "brick", "#c4573e", "#a94530", 1.1, c3="#ecdcc4")
    side_m = k.mat_tex("of_side", "brick", "#e9b04a", "#dca03c", 1.1, plane="yz", c3="#f6e7c8")
    wood = k.mat_tex("of_wood", "planks", "#b97a45", "#a66a3a", 1.4, c3="#6e4527")
    wood_top = k.mat_tex("of_woodtop", "planks", "#8e5a32", "#7d4e2b", 1.4, plane="xy", c3="#4f3018")
    wain = k.mat_tex("of_wain", "planks", "#2f8f6f", "#2a8063", 1.0, c3="#1d5c47")
    teal = k.mat("of_teal", "#2aa198", 0.5)
    cream = k.mat("of_cream", "#fbf3dc", 0.8)
    brass = k.mat("of_brass", "#e3b341", 0.3)
    dark = k.mat("of_dark", "#2a2430", 0.5)
    red = k.mat("of_red", RED, 0.5)

    # ---------------------------------------------------------------- shell
    H = 19.0
    k.add("floor", k.box(23, 24, 0.2), floor_m, (0, -3, -0.1))
    k.add("wall_back", k.box(23.2, 0.6, H), brick, (0, 9.3, H / 2), bevel=0.04)
    k.add("wall_cap", k.box(23.8, 1.0, 0.4), wood, (0, 9.2, H + 0.2), bevel=0.05)
    k.add("wainscot", k.box(22.4, 0.15, 2.4), wain, (0, 8.95, 1.2), bevel=0.03)
    k.add("wain_cap", k.box(22.4, 0.3, 0.2), wood, (0, 8.9, 2.45), bevel=0.04)
    for sx in (-1, 1):
        k.add("wall_side", k.box(0.6, 18.6, H), side_m, (sx * 11.6, 0.0, H / 2), bevel=0.04)
        k.add("side_cap", k.box(1.0, 19.0, 0.4), wood, (sx * 11.6, 0.0, H + 0.2), bevel=0.05)
        k.add("skirt", k.box(0.15, 18, 0.6), wood, (sx * 11.25, 0.0, 0.3))
    k.add("beam", k.box(23.2, 0.6, 0.6), wood, (0, 2.5, 14.6), bevel=0.05)
    # high windows
    frame_m = k.mat("of_winframe", "#f6efe0", 0.5)
    glass = k.mat("of_glass", "#9fd8ff", 0.2, emit=0.8)
    for x in (-7.2, 0, 7.2):
        k.add("win_frame", k.box(3.4, 0.3, 2.9), frame_m, (x, 8.95, 14.4), bevel=0.06)
        k.add("win_glass", k.box(2.9, 0.3, 2.4), glass, (x, 8.9, 14.4))
        k.add("win_mull", k.box(0.16, 0.36, 2.4), frame_m, (x, 8.86, 14.4))
        k.add("win_tran", k.box(2.9, 0.36, 0.16), frame_m, (x, 8.86, 14.4))
    k.add("banner", k.box(5.6, 0.12, 1.0), red, (0, 8.6, 12.65), bevel=0.03)
    k.text("EVERY WORD COUNTS", 0.42, "#fff6d8", (0, 8.5, 12.65), font="black")

    # ---------------------------------------------------------------- back wall dressing
    _shelf(k, "shelfL", -8.4, wood, rnd)
    _shelf(k, "shelfR", 8.4, wood, rnd)
    _sign(k, "sign_office", (0, 8.85, 10.7), 11.5, 2.3, k.mat("of_signface", "#1d3f8a", 0.4), brass,
          "WORD OFFICE", 1.55, "#ffd54a")
    _sign(k, "sign_fee", (-3.9, 8.85, 6.0), 3.0, 2.9, k.mat("of_chalk", "#24443a", 0.9), wood,
          "ADD A\nWORD\n$2", 0.66, "#fff6d8", line=0.92)
    _sign(k, "sign_notake", (3.9, 8.85, 6.0), 3.3, 2.9, k.mat("of_warn", "#ffd23a", 0.5), red,
          "NO\nTAKE-\nBACKS", 0.68, "#c0141f", line=0.92)
    # now-serving display
    k.add("serving_box", k.box(2.4, 0.3, 1.3), dark, (0, 8.85, 8.35), bevel=0.06)
    k.text("NOW SERVING", 0.22, "#ffd54a", (0, 8.68, 8.75), font="bold")
    k.text("07", 0.62, "#ff4a3a", (0, 8.68, 8.15), emit=3.0)

    # ---------------------------------------------------------------- clerk platform + counter
    k.add("platform", k.box(13.2, 4.0, 0.6), wood_top, (0, 6.3, 0.3), bevel=0.04)
    k.add("counter_body", k.box(13.2, 4.8, 2.9), wood, (0, 1.9, 1.45), bevel=0.05)
    k.add("counter_top", k.box(13.8, 5.4, 0.3), wood_top, (0, 1.8, 3.05), bevel=0.06)
    k.add("counter_kick", k.box(13.3, 4.9, 0.35), dark, (0, 1.9, 0.175))
    for x in (-4.4, 0, 4.4):
        k.add("counter_panel", k.box(3.6, 0.14, 1.9), teal, (x, -0.54, 1.5), bevel=0.06)
        k.add("counter_inset", k.box(2.9, 0.08, 1.3), k.mat("of_teal2", "#1f7f78", 0.5), (x, -0.62, 1.5), bevel=0.03)
    k.text("WORDS RECORDED HERE", 0.26, "#ffd54a", (0, -0.54, 2.72), font="black")

    # ---------------------------------------------------------------- THE BIG BOOK
    bk = k.group("big_book", (0, 2.5, 3.2), rot=(0, 0, 5))
    k.add("bb_cover", k.box(9.1, 3.95, 0.2), k.mat("of_leather", "#7a1f2b", 0.5), (0, 0, 0.1), parent=bk, bevel=0.06)
    pages = {}
    for side, sx in (("L", -1), ("R", 1)):
        k.add(f"bb_stack{side}", k.box(4.35, 3.7, 0.3), k.mat("of_pageedge", "#e9dcbc", 0.9),
              (sx * 2.22, 0, 0.33), rot=(0, -sx * 2, 0), parent=bk, bevel=0.04)
        pages[side] = k.add(f"bb_page{side}", k.box(4.3, 3.65, 0.06), cream, (sx * 2.22, 0, 0.52),
                            rot=(0, -sx * 2, 0), parent=bk)
    k.add("bb_gutter", k.box(0.12, 3.65, 0.06), k.mat("of_gutter", "#c9b48a", 0.9), (0, 0, 0.47), parent=bk)
    zt = 0.035
    head_m = k.mat("of_ruleink", "#9b1c26")
    line_m = k.mat("of_lineblue", "#7fa6d6")
    # left page: older entries in faded ink
    pl = pages["L"]
    k.text("NAME", 0.3, "#b0606a", (-1.9, 1.3, zt), rot=(0, 0, 0), parent=pl, align="LEFT", name="bb_headL")
    k.text("WORD", 0.3, "#b0606a", (0.75, 1.3, zt), rot=(0, 0, 0), parent=pl, align="LEFT", name="bb_headL2")
    k.add("bb_rule", k.box(3.9, 0.04, 0.01), head_m, (0, 1.02, zt), parent=pl)
    k.text("GRAN OOK  \u2014  HMM\nDR. FINN  \u2014  FINE\nBEA  \u2014  BEE\nMAYOR TUFT  \u2014  VOTE\nBABY LU  \u2014  NO",
           0.24, "#6f7a96", (-1.9, 0.72, zt), rot=(0, 0, 0), parent=pl, align="LEFT", valign="TOP", line=1.55,
           font="bold", name="bb_old")
    # right page: the live entries
    pr = pages["R"]
    k.text("NAME", 0.34, "#9b1c26", (-1.95, 1.22, zt), rot=(0, 0, 0), parent=pr, align="LEFT", name="bb_head")
    k.text("WORD", 0.34, "#9b1c26", (0.72, 1.22, zt), rot=(0, 0, 0), parent=pr, align="LEFT", name="bb_head2")
    k.add("bb_rule", k.box(3.95, 0.04, 0.01), head_m, (0, 0.92, zt), parent=pr)
    rows_y = (0.5, -0.12, -0.74)
    for y, name, word in zip(rows_y, ("UNCLE RAY", "MR. PELL", "TOBY (AGE 4)"), ("TAXI", "OUCH", "ACHOO")):
        k.text(name, 0.25, INK, (-1.95, y, zt), rot=(0, 0, 0), parent=pr, align="LEFT", name="bb_name")
        k.text("\u2014", 0.25, INK, (0.5, y, zt), rot=(0, 0, 0), parent=pr, name="bb_dash")
        k.text(word, 0.3, INK, (0.72, y, zt), rot=(0, 0, 0), parent=pr, align="LEFT", name="bb_word")
    for page in (pl, pr):
        for y in (0.2, -0.42, -1.04, -1.6):
            k.add("bb_line", k.box(3.95, 0.025, 0.008), line_m, (0, y, zt), parent=page)
    stamp_mark = k.text("COUNTS", 0.4, RED, (1.15, -1.27, zt + 0.004), rot=(0, 0, 9), parent=pr,
                        name="stamp_mark")

    # rubber stamp (origin at the handle knob) + ink pad
    st = k.group("stamp", (3.3, -0.15, 3.2 + 1.23), rot=(0, 0, -15))
    k.add("stamp_knob", k.ball(0.3, 1, 1, 0.85), red, (0, 0, 0), parent=st, smooth=True)
    k.add("stamp_stem", k.cyl(0.11, 0.62, 16), wood, (0, 0, -0.55), parent=st)
    k.add("stamp_block", k.box(1.0, 0.65, 0.3), wood, (0, 0, -1.0), parent=st, bevel=0.04)
    k.add("stamp_rubber", k.box(0.92, 0.58, 0.08), k.mat("of_rubber", "#b0151f", 0.7), (0, 0, -1.19), parent=st)
    k.add("inkpad", k.box(1.3, 0.95, 0.16), dark, (4.9, -0.2, 3.28), rot=(0, 0, 8), bevel=0.04)
    k.add("inkpad_ink", k.box(1.1, 0.75, 0.02), k.mat("of_ink", "#b0151f", 0.3), (4.9, -0.2, 3.37), rot=(0, 0, 8))
    # in-tray + pencil cup (left end); counter_top anchor stays free in front of them
    k.add("tray", k.box(1.5, 1.2, 0.3), k.mat("of_tray", "#3a6fd0", 0.4), (-5.8, 3.4, 3.35), bevel=0.05)
    k.add("tray_papers", k.box(1.3, 1.0, 0.12), cream, (-5.8, 3.4, 3.5))
    k.add("cup", k.cyl(0.3, 0.7, 20), k.mat("of_cup", "#f07a2a", 0.4), (-6.3, 2.1, 3.55), bevel=0.03)
    for i, c in enumerate(("#ffd54a", "#3fa65a", "#e85a9a")):
        k.add("pencil", k.cyl(0.05, 1.0, 8), k.mat(f"of_pencil{i}", c, 0.4),
              (-6.3 + (i - 1) * 0.1, 2.1, 4.0), rot=((i - 1) * 10, 8, 0))

    # ---------------------------------------------------------------- hanging lamps
    glow = k.mat("of_glow", "#ffe2a0", 0.3, emit=7.0)
    shade = k.mat("of_shade", "#2fa36b", 0.4)
    for i, x in enumerate((-4.5, 4.5)):
        k.add("lamp_cord", k.cyl(0.04, 4.4, 8), dark, (x, 2.5, 12.2))
        k.add("lamp_shade", k.cone(0.9, 0.6, 20, 0.22), shade, (x, 2.5, 9.95), smooth=True)
        k.add("lamp_bulb", k.ball(0.42), glow, (x, 2.5, 9.55), smooth=True)
        k.point_light(f"lamp_light{i}", (x, 2.5, 9.2), energy=450, radius=0.4)
    k.point_light("fill_front", (0, -6, 9), energy=500, color="#fff1dc", radius=2.0)

    # ---------------------------------------------------------------- queue rope + ticket dispenser
    for x in (5.0, 8.6):
        k.add("q_base", k.cyl(0.45, 0.15, 20), brass, (x, -1.6, 0.075), bevel=0.03)
        k.add("q_post", k.cyl(0.12, 2.6, 16), brass, (x, -1.6, 1.4))
        k.add("q_knob", k.ball(0.2), brass, (x, -1.6, 2.75), smooth=True)
    k.add("q_rope", k.cyl(0.09, 3.6, 12), red, (6.8, -1.6, 2.4), rot=(0, 90, 0), smooth=True)
    k.add("tk_pole", k.cyl(0.1, 3.2, 12), dark, (9.8, 0.2, 1.6))
    k.add("tk_box", k.box(1.1, 0.8, 1.2), red, (9.8, 0.2, 3.6), bevel=0.08)
    k.add("tk_ticket", k.box(0.45, 0.02, 0.5), cream, (9.8, -0.21, 3.15), rot=(12, 0, 0))
    k.text("TAKE A\nNUMBER", 0.18, "#ffffff", (9.8, -0.21, 3.8), font="black")

    # ---------------------------------------------------------------- reading table + THE RULES
    tx, ty = -7.4, -3.8
    k.add("table_top", k.box(4.4, 2.8, 0.25), wood_top, (tx, ty, 2.3), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add("table_leg", k.box(0.3, 0.3, 2.2), wood, (tx + sx * 1.9, ty + sy * 1.1, 1.1), bevel=0.03)
    rb = k.group("rules_book", (tx + 0.2, ty - 0.2, 2.425))
    purple = k.mat("of_rulescover", "#5b2a8c", 0.45)
    k.add("rb_pages", k.box(2.5, 1.85, 1.0), k.mat("of_pageedge", "#e9dcbc"), (0.04, 0.0, 0.6), parent=rb)
    k.add("rb_back", k.box(2.7, 2.05, 0.12), purple, (0, 0, 0.06), parent=rb, bevel=0.03)
    k.add("rb_front", k.box(2.7, 2.05, 0.12), purple, (0, 0, 1.16), parent=rb, bevel=0.03)
    k.add("rb_spine", k.box(2.7, 0.14, 1.22), purple, (0, -1.0, 0.61), parent=rb, bevel=0.05)
    for z in (0.3, 0.92):
        k.add("rb_band", k.box(2.72, 0.16, 0.08), brass, (0, -1.01, z), parent=rb)
    k.text("THE\nRULES", 0.5, "#ffd54a", (0, 0.05, 1.23), rot=(0, 0, 0), parent=rb, line=0.9, name="rb_title")
    k.text("THE RULES", 0.3, "#ffd54a", (0, -1.08, 0.61), parent=rb, name="rb_spine_title")
    k.add("tbl_pencil", k.cyl(0.05, 1.2, 8), k.mat("of_pencil0", "#ffd54a"), (tx - 1.5, ty - 0.6, 2.48), rot=(0, 90, 25))
    k.add("tbl_paper", k.box(1.0, 1.3, 0.02), cream, (tx + 1.6, ty - 0.3, 2.44), rot=(0, 0, -12))

    # plant in the corner
    k.add("pot", k.cone(0.7, 1.2, 16, 0.9), k.mat("of_pot", "#d0613a", 0.6), (-10.2, 6.6, 0.6))
    for i in range(5):
        k.add("leaf", k.ball(0.55, 0.6, 0.6, 1.6), k.mat("of_leaf", "#3fa65a", 0.6),
              (-10.2 + (i - 2) * 0.25, 6.6, 2.1 + (i % 2) * 0.3), rot=(0, (i - 2) * 22, 0), smooth=True)

    # side-wall clock
    k.add("clock", k.cyl(1.0, 0.2, 32), cream, (11.25, 3.0, 8.5), rot=(0, 90, 0), bevel=0.05)
    k.add("clock_rim", k.cyl(1.12, 0.15, 32), red, (11.32, 3.0, 8.5), rot=(0, 90, 0))
    k.add("clock_h", k.box(0.04, 0.1, 0.6), dark, (11.12, 3.0, 8.75))
    k.add("clock_m", k.box(0.04, 0.8, 0.08), dark, (11.12, 2.65, 8.5))

    clerk = (0, 5.6, 0, 0.6)
    return {
        "views": {
            "wide": dict(cam=(0, -16, 8.4), look=(0, 4, 5.6), lens=26, light="indoor",
                         marks={"clerk": clerk, "cust": (2.2, -1.6, 160)}),
            "clerk": dict(cam=(0, -1.4, 7.4), look=(0, 6.0, 1.6), lens=20, light="indoor",
                          marks={"clerk": clerk}),
            "book": dict(cam=(2.5, -2.9, 10.8), look=(2.3, 0.2, 3.7), lens=30, light="indoor"),
            "rules": dict(cam=(-7.2, -11.5, 6.0), look=(-7.2, -2.5, 2.4), lens=40, light="indoor",
                          marks={"juno": (-7.2, -1.6, 0)}),
            "fee": dict(cam=(-3.9, 0.5, 5.1), look=(-3.9, 8.8, 5.1), lens=45, light="indoor"),
            "notake": dict(cam=(3.9, 0.5, 5.1), look=(3.9, 8.8, 5.1), lens=45, light="indoor"),
        },
        "props": {"stamp": st, "stamp_mark": stamp_mark, "rules_book": rb},
        "anchors": {"counter_top": (-1.6, -0.2, 3.2)},
    }
