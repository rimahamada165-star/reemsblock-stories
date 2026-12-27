"""Home: three rooms side by side, 60 units apart, all lit indoors.
  x=0    Noor's bedroom: a bed, a desk with a stack of blank cards, a BEST IDEA PRIZE drawing of a trophy on the wall.
  x=60   the bathroom: tiles, a sink, a towel, a rubber duck. Noor practises here, facing the camera (the mirror).
  x=120  Grandma's kitchen: a black-and-white tile floor the cat walks across in its socks, a table, a fridge.
"""
from shapes import star5


def build(k):
    M = dict(
        floor=k.mat_tex("hm_floor", "planks", "#c48a52", "#b07a48", 1.0, plane="xy", c3="#6e4a2a"),
        wall=k.mat_tex("hm_wall", "stripes", "#f6dfe6", "#efd0da", 1.4, plane="xz"),
        trim=k.mat("hm_trim", "#fbf7ee", 0.6),
        bedframe=k.mat("hm_bedframe", "#f0e6d2", 0.6),
        sheet=k.mat("hm_sheet", "#fdf8ee", 0.8),
        quilt=k.mat_tex("hm_quilt", "checker", "#3fa58f", "#6cc4ad", 0.8, plane="xy"),
        pillow=k.mat("hm_pillow", "#ffffff", 0.8),
        paper=k.mat("hm_paper", "#fffdf6", 0.8),
        wood=k.mat("hm_wood", "#a26d3e", 0.6),
        gold=k.mat("hm_gold", "#f2b81a", 0.5),
        tile=k.mat_tex("hm_tile", "checker", "#e8f4f6", "#cfe7ec", 0.7, plane="xz"),
        btile=k.mat_tex("hm_btile", "checker", "#f4f4f2", "#cfe7ec", 0.6, plane="xy"),
        ktile=k.mat_tex("hm_ktile", "checker", "#f6f3ea", "#2a2a30", 0.5, plane="xy"),
        kwall=k.mat_tex("hm_kwall", "stripes", "#fff1c9", "#f7e4b0", 1.4, plane="xz"),
        porcelain=k.mat("hm_porc", "#fbfbfb", 0.25),
        chrome=k.mat("hm_chrome", "#c8ccd4", 0.2),
    )
    props, anchors = {}, {}

    # ---------------------------------------------------------------- Noor's bedroom (x=0)
    k.add("floor", k.box(40, 30, 0.2), M["floor"], (0, -6, -0.1))
    k.add("back_wall", k.box(40, 0.4, 16), M["wall"], (0, 6.2, 8))
    k.add("side_wall", k.box(0.4, 30, 16), M["wall"], (-12.2, -6, 8))
    k.add("skirting", k.box(40, 0.3, 0.6), M["trim"], (0, 5.85, 0.3))
    bx, by = -5.5, 2.6
    k.add("bed_frame", k.box(8.0, 5.0, 1.2), M["bedframe"], (bx, by, 0.6), bevel=0.1)
    k.add("mattress", k.box(7.6, 4.6, 0.8), M["sheet"], (bx, by, 1.6), bevel=0.15)
    k.add("quilt", k.box(5.0, 4.8, 0.3), M["quilt"], (bx + 1.3, by, 2.05), bevel=0.12)
    k.add("pillow", k.box(2.0, 3.2, 0.7), M["pillow"], (bx - 3.0, by, 2.3), bevel=0.3)
    # the trophy drawing: BEST IDEA PRIZE
    g = k.group("poster", (-1.2, 5.95, 8.4), rot=(90, -3, 0))
    k.add("ps_paper", k.box(3.6, 4.4, 0.04), M["paper"], (0, 0, 0), parent=g)
    k.add("ps_cup", k.box(1.4, 1.2, 0.03), M["gold"], (0, 0.0, 0.04), parent=g)
    k.add("ps_stem", k.box(0.3, 0.6, 0.03), M["gold"], (0, -0.85, 0.04), parent=g)
    k.add("ps_base", k.box(1.1, 0.3, 0.03), M["gold"], (0, -1.25, 0.04), parent=g)
    for sx in (-1, 1):
        k.add("ps_handle", k.box(0.25, 0.7, 0.03), M["gold"], (sx * 0.85, 0.15, 0.04), parent=g)
    k.text("BEST IDEA\nPRIZE", 0.36, "#c93a2f", (0, 1.45, 0.06), rot=(0, 0, 0), parent=g, extrude=0.004, line=0.95)
    k.add("pin", k.ball(0.09), k.mat("hm_pin", "#d7262b", 0.4), (0, 2.0, 0.06), parent=g)
    # the desk with blank cards
    k.add("desk", k.box(5.0, 2.6, 0.3), M["wood"], (5.0, 4.4, 3.0), bevel=0.05)
    for sx in (-1, 1):
        k.add("desk_leg", k.box(0.3, 2.4, 2.9), M["wood"], (5.0 + sx * 2.2, 4.4, 1.45))
    for i in range(5):
        k.add("blank_card", k.box(2.0, 1.4, 0.05), M["paper"], (4.6 + i * 0.05, 4.0, 3.2 + i * 0.06), rot=(0, 0, -8 + i * 3))
    k.add("lamp_shade", k.cone(0.8, 1.0, 20, r2=0.45), k.mat("hm_lamp", "#ffe9b0", 0.4, emit=3.0), (6.8, 4.8, 4.6))
    k.add("lamp_base", k.cyl(0.25, 1.4, 12), M["trim"], (6.8, 4.8, 3.8))
    k.point_light("hm_lamp_light", (6.4, 3.8, 4.4), energy=500, color="#ffd9a0", radius=0.6)

    # ---------------------------------------------------------------- the bathroom (x=60)
    X = 60.0
    k.add("b_floor", k.box(30, 30, 0.2), M["btile"], (X, -6, -0.1))
    k.add("b_wall", k.box(30, 0.4, 16), M["tile"], (X, 4.2, 8))
    k.add("b_counter", k.box(6.0, 2.4, 0.5), M["trim"], (X, -1.6, 3.4), bevel=0.06)
    k.add("b_cabinet", k.box(5.8, 2.2, 3.15), k.mat("hm_cab", "#8fc9d9", 0.5), (X, -1.6, 1.58), bevel=0.05)
    k.add("b_sink", k.cyl(1.2, 0.3, 28), M["porcelain"], (X, -1.6, 3.72))
    k.add("b_tap", k.box(0.25, 0.9, 0.25), M["chrome"], (X, -0.6, 4.1))
    k.add("b_cup", k.cyl(0.32, 0.8, 16), k.mat("hm_cup", "#ffd400", 0.4), (X + 2.0, -1.4, 4.05))
    for i, c in enumerate(("#3fa0d8", "#ff7aa8")):
        k.add("b_brush", k.box(0.1, 0.1, 1.2), k.mat("hm_brush%d" % i, c, 0.4), (X + 1.9 + i * 0.2, -1.4, 4.6), rot=(0, 10 - i * 20, 0))
    duck = k.group("duck", (X - 2.1, -1.5, 3.9))
    k.add("duck_body", k.ball(0.45, 1.2, 1, 0.8), k.mat("hm_duck", "#ffd400", 0.4), (0, 0, 0), parent=duck, smooth=True)
    k.add("duck_head", k.ball(0.28), k.mat("hm_duck", "#ffd400", 0.4), (0.3, 0, 0.42), parent=duck, smooth=True)
    k.add("duck_beak", k.box(0.25, 0.18, 0.1), k.mat("hm_beak", "#f5862b", 0.4), (0.6, 0, 0.4), parent=duck)
    k.add("b_towel_bar", k.cyl(0.08, 3.4, 10), M["chrome"], (X - 6.0, 3.9, 6.5), rot=(0, 90, 0))
    k.add("b_towel", k.box(2.6, 0.3, 3.4), k.mat_tex("hm_towel", "stripes", "#ff8fb1", "#ffffff", 1.4, plane="xz"), (X - 6.0, 3.85, 4.9), bevel=0.1)
    k.add("b_mirror", k.box(6.0, 0.2, 4.2), k.mat("hm_mirror", "#bcd7e0", 0.05), (X + 0.0, 3.95, 9.8), bevel=0.1)
    k.add("b_mirror_frame", k.box(6.5, 0.15, 4.7), M["trim"], (X + 0.0, 4.02, 9.8), bevel=0.1)
    k.point_light("b_light", (X, -4.0, 9.0), energy=900, color="#fff4e0", radius=1.0)

    # ---------------------------------------------------------------- Grandma's kitchen (x=120)
    X = 120.0
    k.add("k_floor", k.box(36, 30, 0.2), M["ktile"], (X, -6, -0.1))
    k.add("k_wall", k.box(36, 0.4, 16), M["kwall"], (X, 6.2, 8))
    k.add("k_skirt", k.box(36, 0.3, 0.6), M["trim"], (X, 5.85, 0.3))
    k.add("k_fridge", k.box(3.6, 3.0, 8.0), k.mat("hm_fridge", "#9fd7ef", 0.35), (X - 9.0, 4.2, 4.0), bevel=0.3)
    k.add("k_counter", k.box(10.0, 2.6, 3.4), k.mat("hm_kcab", "#7fd38a", 0.5), (X + 7.0, 4.5, 1.7), bevel=0.06)
    k.add("k_top", k.box(10.2, 2.8, 0.3), M["trim"], (X + 7.0, 4.5, 3.55), bevel=0.04)
    k.add("k_kettle", k.ball(0.8, 1, 1, 0.9), k.mat("hm_kettle", "#d7262b", 0.3), (X + 5.0, 4.4, 4.4), smooth=True)
    k.add("k_table", k.box(6.0, 3.4, 0.3), M["wood"], (X - 3.5, 1.5, 3.0), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add("k_tleg", k.box(0.3, 0.3, 2.9), M["wood"], (X - 3.5 + sx * 2.6, 1.5 + sy * 1.4, 1.45))
    k.add("k_bowl", k.cyl(0.5, 0.25, 16), k.mat("hm_bowl", "#ff8fb1", 0.4), (X + 4.0, -1.0, 0.13))
    k.text("KITTY", 0.16, "#ffffff", (X + 4.0, -1.52, 0.13), rot=(90, 0, 0), font="bold", extrude=0.01)

    # the cat (built along -Y, walks +X at yaw 90): grey, with four striped socks
    cat = k.group("cat", (0, 0, 0))
    fur = k.mat("hm_fur", "#9a9aa6", 0.8)
    furl = k.mat("hm_furl", "#d8d8e0", 0.8)
    k.add("cat_body", k.box(1.3, 2.6, 1.2), fur, (0, 0, 1.45), parent=cat, bevel=0.3)
    k.add("cat_belly", k.box(1.1, 2.0, 0.3), furl, (0, 0, 0.92), parent=cat, bevel=0.1)
    k.add("cat_head", k.box(1.3, 1.1, 1.1), fur, (0, -1.75, 2.15), parent=cat, bevel=0.3)
    k.add("cat_muzzle", k.box(0.7, 0.3, 0.45), furl, (0, -2.32, 1.95), parent=cat, bevel=0.1)
    k.add("cat_nose", k.box(0.2, 0.1, 0.14), k.mat("hm_catnose", "#ff8fb1", 0.4), (0, -2.48, 2.12), parent=cat)
    for sx in (-1, 1):
        k.add("cat_ear", k.cone(0.32, 0.6, 4), fur, (sx * 0.42, -1.65, 2.95), rot=(0, 0, 45), parent=cat)
        k.add("cat_eye", k.box(0.22, 0.06, 0.22), k.mat("hm_cateye", "#1c1c22", 0.3), (sx * 0.32, -2.31, 2.35), parent=cat)
    k.add("cat_tail", k.box(0.25, 0.25, 1.9), fur, (0, 1.6, 2.3), rot=(-35, 0, 0), parent=cat, bevel=0.1)
    socks = (("#d7262b", "#ffffff"), ("#3fa0d8", "#ffffff"), ("#f2c230", "#7a5fc4"), ("#7fd38a", "#ffffff"))
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        c1, c2 = socks[i]
        k.add("cat_leg", k.box(0.36, 0.36, 0.5), fur, (sx * 0.38, sy * 0.85, 0.75), parent=cat, bevel=0.06)
        k.add("cat_sock", k.box(0.42, 0.5, 0.55), k.mat_tex("hm_sock%d" % i, "stripes", c1, c2, 3.0, plane="xz"),
              (sx * 0.38, sy * 0.85 - 0.05, 0.28), parent=cat, bevel=0.08)
    props["cat"] = cat
    anchors.update(cat_far=(X, 4.0, 0, 0), cat_near=(X, -1.0, 0, 0), cat_paws=(X, -1.5, 0, 0),
                   cat_k1=(X - 6.5, -0.9, 0, 90), cat_k2=(X - 1.5, -0.9, 0, 90))
    k.point_light("k_light", (X, -3.0, 10.0), energy=1200, color="#fff1d6", radius=1.5)

    NOOR_BED = (-4.6, 2.4, 0, 0.85)
    views = {
        "noor": dict(cam=(1.4, -8.5, 4.8), look=(0.3, 1.6, 4.5), lens=36, fstop=2.6, light="indoor",
                     marks={"noor": (0.3, 1.6, -10), "kid": (4.2, 0.2, -35)}),
        "two": dict(cam=(0.0, -10.5, 4.6), look=(-1.0, 1.8, 3.8), lens=32, light="indoor",
                    marks={"noor": NOOR_BED, "kid": (1.6, 0.4, -30)}, poses={"noor": "sit"}),
        "bed": dict(cam=(-2.6, -7.0, 4.2), look=(-4.4, 2.4, 3.6), lens=40, fstop=2.4, light="indoor",
                    marks={"noor": NOOR_BED}, poses={"noor": "sit"}),
        "bath": dict(cam=(60.4, -5.6, 5.6), look=(60.0, 1.8, 5.2), lens=34, fstop=2.6, light="indoor",
                     marks={"noor": (60.0, 1.8, 0)}),
        "kitchen": dict(cam=(118.0, -11.0, 5.2), look=(117.0, 1.0, 4.4), lens=32, light="indoor",
                        marks={"dad": (117.0, -0.6, 0), "gma": (114.6, 3.0, -25), "kid": (122.0, 0.6, 30)}),
        "cat": dict(cam=(120.4, -8.5, 2.2), look=(120.0, 1.0, 1.6), lens=32, fstop=2.0, light="indoor", marks={}),
        "socks": dict(cam=(120.9, -5.6, 0.7), look=(120.0, -2.2, 0.5), lens=30, fstop=2.0, light="indoor", marks={}),
    }
    return {"views": views, "props": props, "anchors": anchors}
