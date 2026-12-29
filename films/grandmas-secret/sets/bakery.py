"""Inside Granny Bea's Bakery (x=100), lit warm indoors. Back wall at y=8 with shelves of pink cookie boxes; the glass
counter along y=3.6 (top z=3.4); the baker stands behind it. The kids burst in from the left.
"""


def build(k):
    X = 100.0
    k.add("b_floor", k.box(44, 34, 0.2), k.mat_tex("bk_floor", "checker", "#fdf3e6", "#d7262b", 0.4, plane="xy"), (X, -6, -0.1))
    k.add("b_wall", k.box(44, 0.4, 16), k.mat_tex("bk_wall", "stripes", "#ffe3ea", "#ffd1dc", 1.6, plane="xz"), (X, 8.2, 8))
    k.add("b_wall_l", k.box(0.4, 34, 16), k.mat_tex("bk_wall", "stripes", "#ffe3ea", "#ffd1dc", 1.6, plane="xz"), (X - 18, -6, 8))
    wood = k.mat("bk_wood", "#a26d3e", 0.6)
    pink = k.mat_tex("bk_boxpink", "stripes", "#ffb7c9", "#ffffff", 3.0, plane="xz")
    for row in range(3):
        z = 4.6 + row * 2.4
        k.add("shelf", k.box(18.0, 1.4, 0.25), wood, (X + 1.0, 7.4, z))
        for i in range(7):
            k.add("shopbox", k.box(1.8, 1.2, 1.3), pink, (X - 6.4 + i * 2.5, 7.4, z + 0.78), bevel=0.05)
            k.add("shopbox_label", k.box(0.9, 0.05, 0.6), k.mat("bk_label", "#fffaf0", 0.6), (X - 6.4 + i * 2.5, 6.78, z + 0.78))
    k.add("b_sign", k.box(9.0, 0.2, 1.4), k.mat("bk_signbg", "#7a2f5c", 0.5), (X + 1.0, 8.0, 12.6), bevel=0.08)
    k.text("FRESH TODAY!", 0.8, "#fff3d6", (X + 1.0, 7.85, 12.6), rot=(90, 0, 0), extrude=0.02)
    # the glass counter
    k.add("ct_base", k.box(14.0, 2.6, 2.2), k.mat("bk_ctbase", "#fbf7ee", 0.5), (X + 2.0, 3.6, 1.1), bevel=0.06)
    k.add("ct_glass", k.box(14.0, 2.6, 1.2), k.mat("bk_glass", "#e8f6ff", 0.05), (X + 2.0, 3.6, 2.8))
    k.add("ct_top", k.box(14.2, 2.8, 0.2), wood, (X + 2.0, 3.6, 3.45), bevel=0.04)
    for i in range(6):
        k.add("ct_cookie", k.cyl(0.45, 0.16, 20), k.mat_tex("bk_dough", "noise", "#d9a35a", "#e8b870", 3.0), (X - 3.0 + i * 2.0, 3.4, 2.35), bevel=0.05)
    k.add("register", k.box(1.8, 1.4, 1.2), k.mat("bk_reg", "#3a3d44", 0.4), (X + 7.0, 3.6, 4.15), bevel=0.1)
    k.add("bell", k.ball(0.35, 1, 1, 0.6), k.mat("bk_bell", "#e0b24a", 0.25), (X - 3.8, 3.2, 3.7), smooth=True)
    k.point_light("bk_light", (X, -4.0, 12.0), energy=1700, color="#fff0d6", radius=1.5)
    k.point_light("bk_case", (X + 2.0, 2.0, 2.8), energy=120, color="#ffe0a0", radius=0.5)

    m = {"baker": (X + 3.0, 5.4, -6), "gma": (X - 1.0, 1.2, -60), "reem": (X - 8.6, -0.8, 50), "sami": (X - 6.2, -2.0, 40)}
    views = {
        "inwide": dict(cam=(X - 2.0, -16.0, 6.6), look=(X - 1.5, 2.0, 4.0), lens=30, light="indoor", marks=m),
        "gotcha": dict(cam=(X - 4.6, -8.2, 4.6), look=(X - 7.4, -1.2, 4.0), lens=40, fstop=2.4, light="indoor", marks=m),
        "gma_in": dict(cam=(X + 1.6, -4.6, 5.4), look=(X - 1.0, 1.2, 4.6), lens=44, fstop=2.0, light="indoor", marks=m),
        "kids_in": dict(cam=(X - 4.4, -6.4, 4.6), look=(X - 7.4, -1.4, 4.0), lens=44, fstop=2.0, light="indoor", marks=m),
        "baker_in": dict(cam=(X + 2.4, -3.2, 6.6), look=(X + 3.0, 5.4, 5.8), lens=42, fstop=2.2, light="indoor", marks=m),
    }
    return {"views": views, "props": {}, "anchors": {}}
