"""Mia's bedroom: back wall (y=6) with a window whose curtains are always shut (nobody looks up), star drawings
pinned to the wall, a bed along the back wall, a rug, a lamp. Indoor light.

Mia (0.6 scale) sits on the bed (mark z = mattress top). The narrator stands beside it.
"""
from shapes import star5


def build(k):
    M = dict(
        floor=k.mat_tex("hm_floor", "planks", "#c48a52", "#b07a48", 1.0, plane="xy", c3="#6e4a2a"),
        wall=k.mat_tex("hm_wall", "stripes", "#bfe0f0", "#aed4e8", 1.4, plane="xz"),
        wall_side=k.mat("hm_wall_side", "#b6dbee", 0.8),
        trim=k.mat("hm_trim", "#fbf7ee", 0.6),
        curtain=k.mat_tex("hm_curtain", "stripes", "#e8738f", "#f29bb0", 2.0, plane="xz"),
        bedframe=k.mat("hm_bedframe", "#f0e6d2", 0.6),
        sheet=k.mat("hm_sheet", "#fdf8ee", 0.8),
        quilt=k.mat_tex("hm_quilt", "checker", "#7a5fc4", "#9f86e0", 0.8, plane="xy"),
        pillow=k.mat("hm_pillow", "#ffffff", 0.8),
        rug=k.mat("hm_rug", "#f2c230", 0.9),
        paper=k.mat("hm_paper", "#fffdf6", 0.8),
        lamp=k.mat("hm_lamp", "#ffe9b0", 0.4, emit=3.0),
        wood=k.mat("hm_wood", "#a26d3e", 0.6),
    )
    k.add("floor", k.box(40, 30, 0.2), M["floor"], (0, -6, -0.1))
    k.add("back_wall", k.box(40, 0.4, 16), M["wall"], (0, 6.2, 8))
    k.add("side_wall", k.box(0.4, 30, 16), M["wall_side"], (-12.2, -6, 8))
    k.add("skirting", k.box(40, 0.3, 0.6), M["trim"], (0, 5.85, 0.3))
    # window with shut curtains
    k.add("win_frame", k.box(6.4, 0.3, 5.0), M["trim"], (5.5, 5.9, 8.0), bevel=0.05)
    for sx in (-1, 1):
        k.add("curtain", k.box(3.2, 0.3, 6.0), M["curtain"], (5.5 + sx * 1.6, 5.6, 7.6), bevel=0.1)
    k.add("curtain_rod", k.cyl(0.1, 8.0, 10), M["wood"], (5.5, 5.5, 10.7), rot=(0, 90, 0))
    # star drawings pinned on the wall above the bed
    for i, (x, z, tilt) in enumerate(((-6.5, 8.6, -6), (-3.4, 9.4, 5), (-0.6, 8.4, -3))):
        g = k.group("drawing%d" % i, (x, 5.95, z), rot=(90, tilt, 0))
        k.add("dr_paper", k.box(2.2, 2.8, 0.04), M["paper"], (0, 0, 0), parent=g)
        k.add("dr_star", star5(0.85, 0.05), k.mat("hm_crayon", "#f2b81a", 0.7), (0, -0.1, 0.05), parent=g)
        k.add("pin", k.ball(0.09), k.mat("hm_pin", "#d7262b", 0.4), (0, 1.2, 0.06), parent=g)
    # bed along the back wall (mattress top z=2.2)
    bx, by = -3.5, 2.6
    k.add("bed_frame", k.box(9.0, 5.0, 1.2), M["bedframe"], (bx, by, 0.6), bevel=0.1)
    k.add("mattress", k.box(8.6, 4.6, 0.8), M["sheet"], (bx, by, 1.6), bevel=0.15)
    k.add("quilt", k.box(5.6, 4.8, 0.3), M["quilt"], (bx + 1.4, by, 2.05), bevel=0.12)
    k.add("pillow", k.box(2.2, 3.2, 0.7), M["pillow"], (bx - 3.4, by, 2.3), bevel=0.3)
    k.add("headboard", k.box(0.5, 5.0, 3.6), M["bedframe"], (bx - 4.6, by, 1.8), bevel=0.1)
    # rug, nightstand, lamp
    k.add("rug", k.cyl(3.0, 0.06, 40), M["rug"], (3.0, 0.5, 0.03))
    k.add("stand", k.box(2.0, 2.0, 2.2), M["wood"], (3.0, 4.2, 1.1), bevel=0.06)
    k.add("lamp_base", k.cyl(0.35, 1.0, 16), M["trim"], (3.0, 4.2, 2.7))
    k.add("lamp_shade", k.cone(0.9, 1.0, 20, r2=0.55), M["lamp"], (3.0, 4.2, 3.6))
    k.point_light("hm_lamp_light", (3.0, 3.6, 3.6), energy=500, color="#ffd9a0", radius=0.6)

    MIA = (-2.2, 2.2, 0, 1.35)
    views = {
        "mia": dict(cam=(0.2, -7.0, 3.6), look=(-2.2, 2.2, 3.2), lens=42, fstop=2.4, light="indoor",
                    marks={"mia": MIA}, poses={"mia": "sit"}),
        "two": dict(cam=(0.2, -9.0, 4.0), look=(-0.6, 2.0, 3.2), lens=35, light="indoor",
                    marks={"mia": MIA, "kid": (1.4, 0.6, -25)}, poses={"mia": "sit"}),
        "bed": dict(cam=(-1.0, -9.0, 4.4), look=(-2.6, 2.2, 4.0), lens=35, fstop=2.6, light="indoor",
                    marks={"mia": (-2.6, 2.2, 0, 2.2)}, poses={"mia": "arms_up"}),
    }
    return {"views": views, "props": {}, "anchors": {}}
