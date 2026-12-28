"""Home: two rooms side by side, both lit indoors.
  x=0    the girls' bedroom: a bed, a desk, a wish-list drawing on the wall. Lina, Noor and Reem (the narrator).
  x=120  Grandma's kitchen, the party room: a low round party table in the middle with Grandma's cupcake (one candle)
         and Lina's borrowed cake, whose seven candles are props (cake_c1 .. cake_c7) that pop on one by one.
Characters face the camera at yaw 0.
"""
import math


def build(k):
    M = dict(
        floor=k.mat_tex("hm_floor", "planks", "#c48a52", "#b07a48", 1.0, plane="xy", c3="#6e4a2a"),
        wall=k.mat_tex("hm_wall", "stripes", "#f6dfe6", "#efd0da", 1.4, plane="xz"),
        trim=k.mat("hm_trim", "#fbf7ee", 0.6),
        bedframe=k.mat("hm_bedframe", "#f0e6d2", 0.6),
        sheet=k.mat("hm_sheet", "#fdf8ee", 0.8),
        quilt=k.mat_tex("hm_quilt", "checker", "#ffb3c7", "#ffd8e3", 0.8, plane="xy"),
        pillow=k.mat("hm_pillow", "#ffffff", 0.8),
        paper=k.mat("hm_paper", "#fffdf6", 0.8),
        wood=k.mat("hm_wood", "#a26d3e", 0.6),
        ktile=k.mat_tex("hm_ktile", "checker", "#f6f3ea", "#2a2a30", 0.5, plane="xy"),
        kwall=k.mat_tex("hm_kwall", "stripes", "#fff1c9", "#f7e4b0", 1.4, plane="xz"),
        cloth=k.mat_tex("hm_cloth", "checker", "#ff8fb1", "#ffffff", 0.45, plane="xy"),
        sponge=k.mat("hm_sponge", "#f7d9a0", 0.6),
        icing=k.mat("hm_icing", "#fff6fb", 0.45),
        pink=k.mat("hm_pinkice", "#ff8fb1", 0.45),
        wax=k.mat_tex("hm_wax", "stripes", "#ffffff", "#ff5d8f", 3.0, plane="xz"),
        flame=k.mat("hm_flame", "#ffc04d", 0.3, emit=12.0),
    )
    props, anchors = {}, {}

    # ---------------------------------------------------------------- the girls' bedroom (x=0)
    k.add("floor", k.box(40, 30, 0.2), M["floor"], (0, -6, -0.1))
    k.add("back_wall", k.box(40, 0.4, 16), M["wall"], (0, 6.2, 8))
    k.add("side_wall", k.box(0.4, 30, 16), M["wall"], (-12.2, -6, 8))
    k.add("skirting", k.box(40, 0.3, 0.6), M["trim"], (0, 5.85, 0.3))
    bx, by = -5.5, 2.6
    k.add("bed_frame", k.box(8.0, 5.0, 1.2), M["bedframe"], (bx, by, 0.6), bevel=0.1)
    k.add("mattress", k.box(7.6, 4.6, 0.8), M["sheet"], (bx, by, 1.6), bevel=0.15)
    k.add("quilt", k.box(5.0, 4.8, 0.3), M["quilt"], (bx + 1.3, by, 2.05), bevel=0.12)
    k.add("pillow", k.box(2.0, 3.2, 0.7), M["pillow"], (bx - 3.0, by, 2.3), bevel=0.3)
    # a drawing of a birthday cake on the wall
    g = k.group("poster", (-1.2, 5.95, 8.4), rot=(90, -3, 0))
    k.add("ps_paper", k.box(3.6, 4.4, 0.04), M["paper"], (0, 0, 0), parent=g)
    k.add("ps_cake", k.box(2.2, 1.1, 0.03), k.mat("hm_pcake", "#ff8fb1", 0.6), (0, -0.6, 0.04), parent=g)
    k.add("ps_top", k.box(2.2, 0.25, 0.035), M["icing"], (0, 0.0, 0.045), parent=g)
    for i in range(6):
        k.add("ps_candle", k.box(0.12, 0.6, 0.035), k.mat("hm_pcan", "#3fa0d8", 0.6), (-0.9 + i * 0.36, 0.45, 0.045), parent=g)
        k.add("ps_flame", k.box(0.14, 0.2, 0.035), k.mat("hm_pflame", "#ffb000", 0.6), (-0.9 + i * 0.36, 0.86, 0.045), parent=g)
    k.text("LINA 6!", 0.42, "#c93a2f", (0, 1.55, 0.06), rot=(0, 0, 0), parent=g, extrude=0.004)
    k.add("pin", k.ball(0.09), k.mat("hm_pin", "#d7262b", 0.4), (0, 2.0, 0.06), parent=g)
    # the desk
    k.add("desk", k.box(5.0, 2.6, 0.3), M["wood"], (5.0, 4.4, 3.0), bevel=0.05)
    for sx in (-1, 1):
        k.add("desk_leg", k.box(0.3, 2.4, 2.9), M["wood"], (5.0 + sx * 2.2, 4.4, 1.45))
    for i in range(3):
        k.add("crayon", k.box(0.9, 0.14, 0.14), k.mat("hm_cray%d" % i, ("#d7262b", "#3fa0d8", "#ffd400")[i], 0.5),
              (4.0 + i * 0.3, 3.8, 3.23), rot=(0, 0, 20 + i * 25))
    k.add("lamp_shade", k.cone(0.8, 1.0, 20, r2=0.45), k.mat("hm_lamp", "#ffe9b0", 0.4, emit=3.0), (6.8, 4.8, 4.6))
    k.add("lamp_base", k.cyl(0.25, 1.4, 12), M["trim"], (6.8, 4.8, 3.8))
    k.point_light("hm_lamp_light", (6.4, 3.8, 4.4), energy=500, color="#ffd9a0", radius=0.6)

    # ---------------------------------------------------------------- Grandma's kitchen, the party room (x=120)
    X = 120.0
    k.add("k_floor", k.box(40, 34, 0.2), M["ktile"], (X, -6, -0.1))
    k.add("k_wall", k.box(40, 0.4, 16), M["kwall"], (X, 7.2, 8))
    k.add("k_skirt", k.box(40, 0.3, 0.6), M["trim"], (X, 6.85, 0.3))
    k.add("k_fridge", k.box(3.6, 3.0, 8.0), k.mat("hm_fridge", "#9fd7ef", 0.35), (X - 12.0, 5.2, 4.0), bevel=0.3)
    k.add("k_counter", k.box(8.0, 2.6, 3.4), k.mat("hm_kcab", "#7fd38a", 0.5), (X + 11.0, 5.5, 1.7), bevel=0.06)
    k.add("k_top", k.box(8.2, 2.8, 0.3), M["trim"], (X + 11.0, 5.5, 3.55), bevel=0.04)
    k.add("k_kettle", k.ball(0.8, 1, 1, 0.9), k.mat("hm_kettle", "#d7262b", 0.3), (X + 10.0, 5.4, 4.4), smooth=True)
    k.add("k_window", k.box(6.0, 0.2, 4.0), k.mat("hm_kwin", "#bfe6ff", 0.1, emit=1.2), (X + 1.0, 7.0, 9.0))
    k.add("k_window_fr", k.box(6.6, 0.15, 4.6), M["trim"], (X + 1.0, 7.05, 9.0))
    # bunting across the back wall
    cols = ("#ff5d8f", "#ffd400", "#3fa0d8", "#7fd38a", "#c49be8")
    for i in range(13):
        k.add("k_flag", k.cone(0.55, 0.9, 3), k.mat("hm_flag%d" % (i % 5), cols[i % 5], 0.6),
              (X - 12 + i * 2.0, 6.8, 12.2 - 0.5 * abs(math.sin(i * 0.7))), rot=(90, 0, 180))
    # the low round party table
    TX, TY, TZ = X, 0.0, 1.9
    k.add("pt_top", k.cyl(2.6, 0.2, 40), M["cloth"], (TX, TY, TZ - 0.1))
    k.add("pt_leg", k.cyl(0.3, TZ - 0.2, 16), M["wood"], (TX, TY, (TZ - 0.2) / 2))
    k.add("pt_foot", k.cyl(1.0, 0.15, 24), M["wood"], (TX, TY, 0.08))
    # Grandma's cupcake with its one candle (a prop)
    cup = k.group("cupcake", (TX + 1.4, TY - 0.8, TZ))
    k.add("cc_case", k.cone(0.45, 0.5, 20, r2=0.33), k.mat("hm_case", "#7fd38a", 0.5), (0, 0, 0.25), rot=(180, 0, 0), parent=cup)
    k.add("cc_icing", k.ball(0.45, 1, 1, 0.8), M["icing"], (0, 0, 0.6), parent=cup, smooth=True)
    k.add("cc_candle", k.cyl(0.06, 0.55, 10), M["wax"], (0, 0, 1.12), parent=cup)
    k.add("cc_flame", k.ball(0.08, 1, 1, 1.8), M["flame"], (0, 0, 1.5), parent=cup, smooth=True)
    props["cupcake"] = cup
    # Lina's cake (a prop) with seven candles, each its own prop
    cake = k.group("cake", (TX, TY + 0.2, TZ))
    k.add("ck_plate", k.cyl(1.55, 0.08, 32), k.mat("hm_plate", "#ffffff", 0.3), (0, 0, 0.04), parent=cake)
    k.add("ck_low", k.cyl(1.25, 0.8, 40), M["pink"], (0, 0, 0.48), parent=cake, bevel=0.06)
    k.add("ck_top", k.cyl(1.3, 0.16, 40), M["icing"], (0, 0, 0.92), parent=cake, bevel=0.06)
    for i in range(16):
        a = i * math.tau / 16
        k.add("ck_drip", k.ball(0.16, 1, 1, 1.6), M["icing"], (1.26 * math.cos(a), 1.26 * math.sin(a), 0.74), parent=cake, smooth=True)
    for i in range(10):
        a = i * math.tau / 10 + 0.2
        k.add("ck_sprinkle", k.box(0.18, 0.05, 0.05), k.mat("hm_spr%d" % (i % 5), cols[i % 5], 0.5),
              (0.7 * math.cos(a), 0.7 * math.sin(a), 1.01), rot=(0, 0, i * 37), parent=cake)
    k.add("ck_six", k.box(0.01, 0.01, 0.01), M["icing"], (0, 0, 1.0), parent=cake)
    props["cake"] = cake
    pos = [(-0.75, -0.35), (-0.25, -0.55), (0.25, -0.55), (0.75, -0.35), (-0.5, 0.35), (0.5, 0.35), (0.0, 0.05)]
    for i, (cx, cy) in enumerate(pos):
        c = k.group("cake_c%d" % (i + 1), (TX + cx, TY + 0.2 + cy, TZ + 1.0))
        tall = 0.75 if i == 6 else 0.6
        k.add("cdl", k.cyl(0.07, tall, 10), k.mat_tex("hm_wax%d" % (i % 5), "stripes", "#ffffff", cols[i % 5], 3.0, plane="xz"),
              (0, 0, tall / 2), parent=c)
        k.add("cdl_flame", k.ball(0.09, 1, 1, 1.8), M["flame"], (0, 0, tall + 0.14), parent=c, smooth=True)
        props["cake_c%d" % (i + 1)] = c
    k.point_light("pt_glow", (TX, TY - 0.6, TZ + 2.4), energy=120, color="#ffbe6a", radius=0.4)
    k.point_light("k_light", (X, -4.0, 11.0), energy=1500, color="#fff1d6", radius=1.5)

    # marks around the party table (all facing the camera)
    k.add("lina_stool", k.cyl(0.9, 1.2, 24), k.mat("hm_stool", "#3fa0d8", 0.5), (TX, TY + 2.4, 0.6), bevel=0.05)
    party = {"lina": (TX, TY + 2.4, 0, 1.2), "dad": (TX - 5.6, TY + 2.6, 22), "gma": (TX + 5.4, TY + 2.4, -22),
             "noor": (TX - 3.4, TY - 2.2, 25), "kid": (TX + 3.3, TY - 2.3, -25),
             "guard": (TX - 3.4, TY + 4.8, 12), "guard2": (TX + 3.4, TY + 4.9, -12), "mayor": (TX + 9.0, TY - 1.0, -40)}
    LINA_BED = (-3.8, 2.4, 0, 0.85)
    views = {
        # bedroom
        "lina": dict(cam=(0.4, -6.6, 3.2), look=(0.3, 1.6, 2.6), lens=34, fstop=2.6, light="indoor",
                     marks={"lina": (0.3, 1.6, -8), "noor": (-3.4, 2.2, 20), "kid": (4.0, 1.0, -30)}),
        "linaclose": dict(cam=(0.4, -4.6, 3.0), look=(0.3, 1.6, 2.7), lens=40, fstop=2.0, light="indoor",
                          marks={"lina": (0.3, 1.6, -8)}),
        "bed": dict(cam=(-2.0, -6.6, 3.4), look=(-3.6, 2.4, 2.9), lens=40, fstop=2.4, light="indoor",
                    marks={"lina": LINA_BED}, poses={"lina": "sit"}),
        "desk": dict(cam=(3.4, -4.8, 3.8), look=(4.6, 2.4, 2.7), lens=34, fstop=2.4, light="indoor",
                     marks={"lina": (4.6, 1.8, 0)}),
        "sisters": dict(cam=(0.2, -9.5, 4.8), look=(0.2, 1.6, 4.0), lens=34, light="indoor",
                        marks={"noor": (-1.6, 1.6, 12), "kid": (1.6, 1.4, -12)}),
        "noorread": dict(cam=(-0.8, -6.0, 5.2), look=(-1.4, 1.6, 4.6), lens=38, fstop=2.4, light="indoor",
                         marks={"noor": (-1.4, 1.6, 0)}),
        # kitchen party
        "party": dict(cam=(X, -15.5, 6.8), look=(X, 1.5, 3.6), lens=30, light="indoor", marks=party),
        "cake": dict(cam=(X, -3.6, 4.4), look=(X, 0.2, 2.7), lens=40, fstop=2.2, light="indoor", marks=party),
        "linaparty": dict(cam=(X, -4.0, 5.4), look=(X, 2.4, 4.3), lens=38, fstop=2.2, light="indoor", marks=party),
        "cup": dict(cam=(X + 1.4, -3.4, 3.4), look=(X + 1.4, -0.8, 2.6), lens=45, fstop=1.8, light="indoor", marks={}),
        "gma": dict(cam=(X + 3.6, -5.0, 5.0), look=(X + 5.2, 2.4, 4.6), lens=40, fstop=2.2, light="indoor", marks=party),
        "dad": dict(cam=(X - 3.8, -5.0, 5.2), look=(X - 5.4, 2.6, 4.7), lens=40, fstop=2.2, light="indoor", marks=party),
        "noor": dict(cam=(X - 2.4, -8.6, 4.6), look=(X - 3.4, -2.2, 4.2), lens=40, fstop=2.2, light="indoor", marks=party),
        "reem": dict(cam=(X + 2.4, -8.4, 3.8), look=(X + 3.3, -2.3, 3.4), lens=40, fstop=2.2, light="indoor", marks=party),
        "guards": dict(cam=(X, -6.0, 6.4), look=(X, 4.8, 4.8), lens=36, fstop=2.4, light="indoor", marks=party),
        "mayor": dict(cam=(X + 6.0, -7.4, 5.6), look=(X + 9.0, -1.0, 5.0), lens=40, fstop=2.2, light="indoor", marks=party),
        "gmamayor": dict(cam=(X + 3.0, -11.0, 5.4), look=(X + 5.0, 0.8, 3.8), lens=34, light="indoor",
                         marks={"gma": (TX + 2.6, TY + 1.8, -10), "mayor": (TX + 6.4, TY + 0.4, -40)}),
    }
    anchors["mayor_door"] = (X + 18.0, -1.0, 0, 0)
    return {"views": views, "props": props, "anchors": anchors}
