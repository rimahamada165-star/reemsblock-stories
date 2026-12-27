"""The fishing pier at night: a wooden pier running out to sea along +Y, a warm lamp at the shore end, town lights
far behind, the dark sea with ripples (a prop that can be hidden: the water goes flat) and the stars reflected in
it (props that pop on: a few glints, then millions).

Layout (units): deck top z=0, x in [-4.5, 4.5], y in [-12, 40]. The pier end is y=40. Sea surface z=-2.5.
Kids lie prone at the end, heads over the edge. Grandpa sits on a crate near the end with a rod in a holder.
"""
import math
import random

PX = 4.5
Y0, Y1 = -12.0, 40.0
SEA_Z = -2.5


def build(k):
    rnd = random.Random(3)
    M = dict(
        sea=k.mat_tex("pr_sea", "noise", "#06122a", "#0f2550", 0.05, rough=0.5),
        wave=k.mat("pr_wave", "#3d6db5", 0.3, emit=0.25),
        deck=k.mat_tex("pr_planks", "planks", "#8a6040", "#74502f", 0.9, plane="xy", c3="#3e2716"),
        beam=k.mat("pr_beam", "#4e3220", 0.8),
        post=k.mat_tex("pr_post", "noise", "#4a2f1c", "#5e3d24", 2.0),
        rope=k.mat("pr_rope", "#c9b07a", 0.9),
        iron=k.mat("pr_iron", "#2d3340", 0.45),
        glow=k.mat("pr_glow", "#ffd98a", 0.3, emit=8.0),
        win=k.mat("pr_win", "#ffcf6a", 0.4, emit=3.0),
        house=k.mat("pr_house", "#1d2436", 0.8),
        crate=k.mat_tex("pr_crate", "planks", "#9a6a3c", "#86592f", 2.2, c3="#4e331c"),
        star=k.mat("pr_star", "#fff6d2", 0.3, emit=12.0),
        star_b=k.mat("pr_star_b", "#cfe2ff", 0.3, emit=10.0),
        rod=k.mat("pr_rod", "#2b2b30", 0.4),
        line=k.mat("pr_line", "#e8e8e8", 0.4, emit=0.6),
        bob=k.mat("pr_bob", "#e2302a", 0.4, emit=0.8),
        shore=k.mat_tex("pr_shore", "noise", "#2a2a22", "#3a382c", 0.3),
    )
    # ------------------------------------------------------------ sea and shore
    k.add("sea", k.box(900, 900, 1), M["sea"], (0, 300, SEA_Z - 0.5))
    waves = k.group("waves", (0, 0, 0))
    for i in range(140):
        x, y = rnd.uniform(-60, 60), rnd.uniform(-6, 120)
        if -6 < x < 6 and y < 41:
            continue
        L = rnd.uniform(2, 7)
        k.add("wave", k.box(L, rnd.uniform(0.18, 0.4), 0.08), M["wave"], (x, y, SEA_Z + 0.03), rot=(0, 0, rnd.uniform(-12, 12)), parent=waves)
    k.add("shore", k.box(400, 60, 4), M["shore"], (0, Y0 - 30, -2.0))
    for i in range(14):            # dark houses with warm windows on the shore
        hx = -70 + i * 11 + rnd.uniform(-2, 2)
        h = rnd.uniform(6, 10)
        hy = Y0 - 26 - rnd.uniform(0, 8)
        k.add("shore_house", k.box(8, 7, h), M["house"], (hx, hy, h / 2))
        k.add("shore_roof", k.cone(6.0, 3.0, seg=4), M["house"], (hx, hy, h + 1.5), rot=(0, 0, 45))
        for j in range(2):
            k.add("shore_win", k.box(1.4, 0.2, 1.4), M["win"], (hx - 1.8 + j * 3.6, hy + 3.55, h * 0.55))

    # ------------------------------------------------------------ the pier
    plen, pmid = Y1 - Y0, (Y0 + Y1) / 2
    k.add("deck", k.box(PX * 2, plen, 0.6), M["deck"], (0, pmid, -0.3), bevel=0.04)
    for sx in (-1, 1):
        k.add("edge_beam", k.box(0.5, plen, 0.8), M["beam"], (sx * (PX + 0.1), pmid, -0.62), bevel=0.05)
    k.add("end_beam", k.box(PX * 2 + 0.7, 0.5, 0.8), M["beam"], (0, Y1 + 0.1, -0.62), bevel=0.05)
    for sx in (-1, 1):
        for j in range(8):
            k.add("post", k.cyl(0.38, 7.0, 14), M["post"], (sx * (PX - 0.2), Y0 + 2 + j * 7.0, -2.6), bevel=0.05)
    # lamp at the shore end (warm)
    lx, ly = -PX + 0.6, Y0 + 4
    k.add("lamp_pole", k.cyl(0.16, 7.4, 12), M["iron"], (lx, ly, 3.7))
    k.add("lamp_head", k.box(0.9, 0.9, 1.1), M["iron"], (lx, ly, 7.7), bevel=0.06)
    k.add("lamp_glow", k.box(0.7, 0.92, 0.7), M["glow"], (lx, ly, 7.6))
    k.point_light("lamp_light", (lx + 0.6, ly, 7.0), energy=2500, color="#ffd28a", radius=0.5)
    # a soft moon-ish fill near the end so faces read (no moon in frame: nobody looks up)
    k.point_light("end_fill", (0, 30, 9), energy=5000, color="#9fb8ff", radius=2.0)
    k.point_light("end_fill2", (0, 48, 3), energy=900, color="#8faaf0", radius=2.0)

 # a lantern at the pier end: warm light on faces
    k.add("lantern_base", k.box(0.7, 0.7, 0.2), M["iron"], (-3.6, 38.6, 0.1))
    k.add("lantern_glass", k.box(0.55, 0.55, 0.8), M["glow"], (-3.6, 38.6, 0.6))
    k.add("lantern_cap", k.cone(0.55, 0.35, seg=4), M["iron"], (-3.6, 38.6, 1.18), rot=(0, 0, 45))
    k.point_light("lantern", (-3.6, 38.6, 1.2), energy=600, color="#ffc878", radius=0.4)
    k.point_light("gp_lantern", (4.0, 30.5, 2.4), energy=1400, color="#ffc878", radius=0.4)
    k.add("gp_lamp", k.box(0.55, 0.55, 0.8), M["glow"], (4.0, 30.5, 0.4))
    # Grandpa's crate, bucket, rod in a holder at the east edge near the end
    gx, gy = 2.6, 33.0
    k.add("gp_crate", k.box(1.6, 1.6, 1.4), M["crate"], (gx, gy, 0.7), bevel=0.05)
    k.add("gp_bucket", k.cone(0.6, 1.0, 20, r2=0.48), k.mat("pr_bucket", "#5a8fb4", 0.4), (gx - 1.6, gy + 0.8, 0.5))
    k.add("holder", k.cyl(0.12, 1.4, 10), M["iron"], (PX - 0.4, gy + 1.6, 0.7))
    rod = k.group("rod", (PX - 0.4, gy + 1.6, 1.3), rot=(0, 48, 0))
    k.add("rod_pole", k.cyl(0.06, 7.0, 8), M["rod"], (0, 0, 3.5), parent=rod)
    k.add("rod_reel", k.cyl(0.22, 0.2, 14), M["iron"], (0.25, 0, 0.6), rot=(0, 90, 0), parent=rod)
    tip = (PX - 0.4 + 7.0 * math.sin(math.radians(48)), gy + 1.6, 1.3 + 7.0 * math.cos(math.radians(48)))
    drop = tip[2] - SEA_Z
    k.add("rod_line", k.cyl(0.02, drop, 6), M["line"], (tip[0], tip[1], SEA_Z + drop / 2))
    k.add("bob", k.ball(0.18), M["bob"], (tip[0], tip[1], SEA_Z + 0.05), smooth=True)
    # the blanket at the end (pops on: "Blanket.")
    blanket = k.group("blanket", (0, 36.5, 0.06))
    k.add("blanket_cloth", k.box(5.6, 4.6, 0.1), k.mat_tex("pr_blanket", "stripes", "#c0392b", "#e8c84a", 1.2, plane="xy"), (0, 0, 0), parent=blanket, bevel=0.03)

    # ------------------------------------------------------------ the stars in the water
    def star(name, mat, x, y, s, parent):
        g = k.group(name, (x, y, SEA_Z + 0.06), rot=(0, 0, rnd.uniform(0, 90)), parent=parent)
        k.add(name + "_c", k.ball(s, 1, 1, 0.25), mat, (0, 0, 0), parent=g)
        if s > 0.16:      # bright ones get four little rays
            for a in (0, 90):
                k.add(name + "_r", k.box(s * 5.0, s * 0.35, 0.02), mat, (0, 0, 0), rot=(0, 0, a), parent=g)
        return g

    few = k.group("stars_few", (0, 0, 0))
    for i in range(9):
        star("sfew%d" % i, M["star"], rnd.uniform(-9, 9), rnd.uniform(42, 52), rnd.uniform(0.12, 0.22), few)
    many = k.group("stars", (0, 46, 0))
    for i in range(900):
        x, y = rnd.uniform(-34, 34), rnd.uniform(-5.5, 70)
        if abs(x) < PX + 0.4 and y < -5.5:
            continue
        s = rnd.uniform(0.035, 0.11) if rnd.random() < 0.9 else rnd.uniform(0.16, 0.28)
        star("st%d" % i, M["star"] if i % 4 else M["star_b"], x, y - 46, s, many)
    # a faint milky band across the water
    for i in range(260):
        t = rnd.uniform(-1, 1)
        x = t * 30 + rnd.gauss(0, 1.6)
        y = 16 - t * 9 + rnd.gauss(0, 1.6)
        star("mw%d" % i, M["star_b"], x, y, rnd.uniform(0.025, 0.06), many)

    # ------------------------------------------------------------ views (light: night)
    PRONE_A, PRONE_B = (-1.3, 37.2, 180), (1.4, 37.6, 180)
    views = {
        "grandpa": dict(cam=(9.5, 44.0, 3.4), look=(2.4, 33.0, 2.8), lens=38, fstop=2.6, light="night",
                        marks={"gp": (gx, gy, 140, 0.1)}, poses={"gp": "sit"}),
        "sparkle": dict(cam=(4.0, 41.5, 9.0), look=(4.0, 47.0, SEA_Z), lens=35, light="night", marks={}),
        "walk": dict(cam=(0.0, -20.0, 5.0), look=(0.0, 14.0, 2.0), lens=32, light="night",
                     marks={"kid": (-1.2, 2.0, 180), "mia": (1.2, 1.0, 180)}),
        "blanket": dict(cam=(0.0, 31.5, 13.0), look=(0.0, 36.8, 0.0), lens=35, light="night", marks={}),
        "torch": dict(cam=(1.8, 28.8, 3.3), look=(-0.6, 36.0, 3.3), lens=42, fstop=2.4, light="night",
                      marks={"kid": (-0.6, 36.0, -15)}),
        "bellies": dict(cam=(-13.0, 33.5, 2.8), look=(0.0, 38.0, 0.3), lens=40, light="night",
                        marks={"kid": PRONE_A, "mia": PRONE_B}),
        "chins": dict(cam=(0.3, 47.0, -0.4), look=(0.0, 40.0, 0.5), lens=42, fstop=2.4, light="night",
                      marks={"kid": PRONE_A, "mia": PRONE_B}),
        "water": dict(cam=(0.0, 44.5, 15.0), look=(0.0, 46.5, SEA_Z), lens=32, light="night", marks={}),
        "above": dict(cam=(0.0, 31.0, 9.5), look=(0.0, 49.0, SEA_Z), lens=26, light="night",
                      marks={"kid": PRONE_A, "mia": PRONE_B}),
        "mia": dict(cam=(2.6, 44.5, -0.3), look=(1.4, 40.2, 0.4), lens=50, fstop=2.0, light="night",
                    marks={"kid": PRONE_A, "mia": PRONE_B}),
        "crowd": dict(cam=(0.0, 52.0, 7.5), look=(0.0, 18.0, 0.0), lens=30, light="night",
                      marks={"c%d" % i: ((-1) ** i * (PX - 0.4), 8.0 + (i // 2) * 6.0, 90 * (-1) ** i, -1.3) for i in range(8)}),
    }
    return {"views": views, "props": {"waves": waves, "stars": many, "stars_few": few, "blanket": blanket},
            "anchors": {}}
