"""The street and the bakery front, by day. The sidewalk runs along X; the camera looks +Y at the houses.
  a round bush at (-12, 0.6), a big blue post box at (-2, 0.4), the dog's spot at (6, 0), Granny Bea's Bakery at
  x 18..34 (door at x=23), its bench at (30, -0.6).
A character walking with yaw 90 travels toward +X (to the bakery).
"""
import pieces as P


def build(k):
    k.add("ground", k.box(240, 120, 0.2), k.mat_tex("st_grass", "noise", "#4f9f3c", "#7cc94e", 0.35), (10, 20, -0.1))
    k.add("road", k.box(240, 14, 0.1), k.mat_tex("st_asphalt", "noise", "#3a3d44", "#4b4f57", 1.5, rough=0.9), (10, -14, -0.03))
    k.add("kerb", k.box(240, 0.5, 0.32), k.mat("st_kerb", "#d8d4cc", 0.8), (10, -6.8, 0.12), bevel=0.06)
    k.add("walk", k.box(240, 9.0, 0.3), k.mat_tex("st_walk", "checker", "#c9c3b8", "#ddd7cc", 0.28, plane="xy", rough=0.85), (10, -2.0, 0.12))
    houses = [(-40, ("planks", "#7fd38a", "#6cc47a"), "#c0392b", "hip"), (-24, ("brick", "#f2e2b8", "#e8d4a2"), "#5b4bb5", "gable"),
              (-8, ("planks", "#c49be8", "#b78bdd"), "#2f4f8f", "gable"), (6, ("brick", "#9fd7ef", "#8ccbe6"), "#c0392b", "hip"),
              (48, ("planks", "#ffe07a", "#f5d266"), "#2f7d4f", "gable"), (64, ("brick", "#e88fb0", "#dc7fa2"), "#3a3a48", "hip")]
    for i, (x, (kind, c1, c2), roofc, roof) in enumerate(houses):
        wm = k.mat_tex("st_wall%d" % i, kind, c1, c2, 1.4 if kind == "brick" else 1.0, plane="xz", c3="#f2ece2" if kind == "brick" else "#8a8a8a")
        rm = k.mat_tex("st_roof%d" % i, "brick", roofc, roofc, 1.6, plane="xz", c3="#222222")
        P.house(k, "house%d" % i, x, 13.0, 0, 12, 9, 7, wm, rm, roof)
        k.add("hedge%d" % i, k.box(10, 1.2, 1.4), k.mat_tex("st_hedge", "noise", "#2f8a2f", "#4fae3a", 1.0), (x, 5.8, 0.7), bevel=0.3)
    for i, x in enumerate((-32, -16, 40, 56)):
        P.tree(k, "tree%d" % i, x, 6.0, 1.0, "ball" if i % 2 else "pine")
    P.lamp_post(k, "lamp0", -20.0, -5.8, 1)
    # the round bush
    leaf = k.mat_tex("st_bush", "noise", "#2f8a2f", "#5cc23e", 1.1)
    for dx, dz, r in ((0, 1.6, 1.9), (-1.6, 1.3, 1.5), (1.6, 1.3, 1.5), (0.0, 2.6, 1.3)):
        k.add("bush", k.ball(r, 1.1, 0.9, 1.0), leaf, (-12 + dx, 0.6, dz), smooth=True)
    # the big blue post box
    k.add("pbox_body", k.box(1.8, 1.6, 3.0), k.mat("st_pbox", "#2f5fd8", 0.4), (-2.0, 0.4, 1.9), bevel=0.1)
    k.add("pbox_top", k.cyl(0.9, 1.8, 24), k.mat("st_pbox", "#2f5fd8", 0.4), (-2.0, 0.4, 3.4), rot=(0, 90, 0))
    k.add("pbox_slot", k.box(1.0, 0.1, 0.18), k.mat("st_slot", "#111111", 0.5), (-2.0, -0.42, 3.2))
    k.add("pbox_leg", k.box(1.6, 1.4, 0.4), k.mat("st_pboxleg", "#1b3a8a", 0.5), (-2.0, 0.4, 0.4))
    k.text("MAIL", 0.38, "#ffffff", (-2.0, -0.42, 2.4), rot=(90, 0, 0), extrude=0.01)
    # Granny Bea's Bakery
    bw = k.mat_tex("st_bakerywall", "brick", "#ffb7c9", "#f7a6ba", 1.4, plane="xz", c3="#fff4f0")
    k.add("bk_body", k.box(16, 10, 9), bw, (26, 12.0, 4.5), bevel=0.06)
    k.add("bk_cornice", k.box(16.6, 10.6, 0.6), k.mat("st_trim", "#fbf7ee", 0.5), (26, 12.0, 9.3))
    k.add("bk_door", k.box(2.6, 0.3, 5.4), k.mat("st_bkdoor", "#7a2f5c", 0.5), (23.0, 6.9, 2.9), bevel=0.05)
    k.add("bk_doorwin", k.box(1.6, 0.1, 2.4), k.mat("st_bkglass", "#ffe6a3", 0.1, emit=1.2), (23.0, 6.72, 3.8))
    k.add("bk_window", k.box(7.0, 0.3, 3.8), k.mat("st_bkglass", "#ffe6a3", 0.1, emit=1.2), (29.5, 6.9, 3.6))
    k.add("bk_sill", k.box(7.6, 0.8, 0.3), k.mat("st_trim", "#fbf7ee", 0.5), (29.5, 6.6, 1.6))
    for i in range(5):
        c = ("#ffb7c9", "#ffffff")[i % 2]
        k.add("bk_cake", k.cyl(0.55, 0.7, 16), k.mat("st_wcake%d" % (i % 2), c, 0.5), (27.0 + i * 1.3, 7.2, 2.2))
    # striped awning and the sign
    k.add("bk_awning", k.box(16.4, 3.0, 0.3), k.mat_tex("st_awning", "stripes", "#d7262b", "#ffffff", 1.8, plane="yz"), (26, 5.6, 6.9), rot=(-22, 0, 0))
    k.add("bk_signboard", k.box(12.0, 0.4, 1.7), k.mat("st_signboard", "#fffaf0", 0.5), (26, 6.85, 8.3), bevel=0.1)
    k.text("GRANNY BEA'S BAKERY", 0.9, "#d7262b", (26, 6.6, 8.3), rot=(90, 0, 0), extrude=0.04)
    # the bench outside
    wood = k.mat("st_bench", "#a26d3e", 0.6)
    k.add("bench_seat", k.box(5.0, 1.4, 0.3), wood, (30.0, -0.4, 1.9), bevel=0.05)
    k.add("bench_back", k.box(5.0, 0.3, 1.6), wood, (30.0, 0.35, 3.0), bevel=0.05)
    for sx in (-1, 1):
        k.add("bench_leg", k.box(0.3, 1.2, 1.8), k.mat("st_benchleg", "#2d3a4a", 0.4), (30.0 + sx * 2.1, -0.4, 0.9))

    views = {
        "swide": dict(cam=(-6.0, -24.0, 5.6), look=(-4.0, 1.0, 3.4), lens=30, light="day",
                      marks={"gma": (-4.0, -1.6, 90), "reem": (-11.0, -2.2, 90), "sami": (-14.0, -2.8, 90)}),
        "bush": dict(cam=(-12.0, -8.5, 3.6), look=(-12.0, 1.2, 2.9), lens=42, fstop=2.6, light="day",
                     marks={"reem": (-13.0, 2.2, 0), "sami": (-10.8, 2.3, 0)}),
        "pbox": dict(cam=(-2.0, -7.8, 3.6), look=(-2.0, 0.8, 2.9), lens=42, fstop=2.6, light="day",
                     marks={"reem": (-2.9, 1.9, -8), "sami": (-1.1, 2.0, 8)}),
        "dog": dict(cam=(6.0, -7.4, 2.8), look=(6.0, 0.6, 2.4), lens=40, fstop=2.6, light="day",
                    marks={"dog": (6.0, -0.4, 0), "reem": (4.6, 2.4, 0), "sami": (7.6, 2.4, 0)}),
        "front": dict(cam=(19.0, -17.0, 6.0), look=(24.5, 4.0, 4.8), lens=30, light="day",
                      marks={"gma": (17.0, 1.6, 90), "door": (23.0, 6.2, 180)}),
        "bench": dict(cam=(30.0, -11.0, 4.8), look=(30.0, 0.0, 3.4), lens=36, fstop=3.0, light="day",
                      marks={"gma": (30.0, -0.35, 0, 0.55), "reem": (26.8, -1.6, 22), "sami": (33.2, -1.8, -22)}),
        "bench_gma": dict(cam=(30.0, -5.0, 4.4), look=(30.0, -0.2, 4.0), lens=44, fstop=2.0, light="day",
                          marks={"gma": (30.0, -0.35, 0, 0.55), "reem": (26.8, -1.6, 22), "sami": (33.2, -1.8, -22)}),
        "bench_reem": dict(cam=(28.2, -5.8, 5.0), look=(26.8, -1.6, 4.6), lens=44, fstop=2.0, light="day",
                           marks={"gma": (30.0, -0.35, 0, 0.55), "reem": (26.8, -1.6, 22), "sami": (33.2, -1.8, -22)}),
        "bench_kids": dict(cam=(30.0, -7.0, 4.4), look=(30.0, -1.7, 4.0), lens=36, fstop=2.4, light="day",
                           marks={"reem": (28.0, -1.6, 10), "sami": (32.0, -1.8, -10)}),
    }
    return {"views": views, "props": {}, "anchors": {}}
