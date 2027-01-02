"""A ruined city street at the end of a battle: cracked road along Y, broken concrete buildings on both sides and
across the far end, craters, rubble, sandbag walls, barbed wire, a burnt-out car, a tank, fires and smoke columns,
under a dark, smoky sky with an orange glow on the horizon.

The kids stand at the south end (y about -10, facing +Y = yaw 180); the soldiers stand at the north end (y about
+14, facing -Y = yaw 0). The no-man's land between them is the middle of the road.
"""
import math
import random

import pieces as P

# a gloomy light of its own: dim, smoky, backlit by fires on the horizon
WARZONE = dict(
    sky_mid="#5a4038",
    sun=(1.7, "#ffb070", 9, 172, 6.0),
    sky=("#1c1b20", "#b0603a", "#2a2420", 1.0), amb=0.5, amb_top="#6a6470", amb_ground="#5a4030",
    clouds=(0.92, "#4a4448", "#1d1a1e"), glow=("#ff8a40", 1.2),
    haze=("#6e5246", 0.7, 75.0, 10.0),
    grade=dict(temp=120, tint=2, sat=0.78, look=("Standard", "Medium High Contrast"), gain=1.0,
               lift="#06040a", vignette=0.52, bloom=(1.2, 0.75, 0.9)),
)

FIRES = [(-11.5, 22.0, 1.2), (12.0, 4.0, 1.0), (-8.0, -22.0, 0.9), (9.0, 34.0, 1.4), (-3.0, 48.0, 1.6), (5.5, -30.0, 0.8),
         (-13.0, -4.0, 0.8)]
SMOKE = [(-11.5, 22.0, 1.3), (9.0, 34.0, 1.6), (-3.0, 48.0, 2.0), (16.0, 12.0, 1.2), (-17.0, -14.0, 1.1), (6.0, -34.0, 1.0)]


def build(k):
    k.LIGHTS["warzone"] = WARZONE
    rnd = random.Random(7)
    dirt = k.mat_tex("wz_dirt", "noise", "#3a332c", "#5a4c3e", 0.6, rough=0.95)
    asphalt = k.mat_tex("wz_asphalt", "noise", "#2a2a2e", "#3e3d40", 1.4, rough=0.92)
    concrete = k.mat_tex("wz_concrete", "noise", "#6d6a66", "#8a8680", 0.8, rough=0.9)
    concrete2 = k.mat_tex("wz_concrete2", "noise", "#5a5652", "#76716b", 0.9, rough=0.9)
    brick = k.mat_tex("wz_brick", "brick", "#7a4a3a", "#6a3e30", 1.4, plane="xz", c3="#4a4440")
    soot = k.mat("wz_soot", "#1a1816", 0.95)
    rebar = k.mat("wz_rebar", "#3a2a22", 0.6)
    sand = k.mat_tex("wz_sandbag", "noise", "#8a7a58", "#a8966c", 3.0, rough=0.95)
    metal = k.mat("wz_metal", "#2b2e2a", 0.55)
    olive = k.mat_tex("wz_olive", "noise", "#3d4630", "#4c5639", 1.2, rough=0.7)
    fire_core = k.mat("wz_fire_core", "#ffd27a", 0.5, emit=14.0)
    fire_out = k.mat("wz_fire_out", "#ff6a1a", 0.5, emit=8.0)
    smoke_m = k.mat("wz_smoke", "#3a3838", 1.0)
    smoke_m2 = k.mat("wz_smoke2", "#4e4a48", 1.0)
    window_glow = k.mat("wz_winglow", "#ff7a30", 0.5, emit=1.6)

    # ground and road
    k.add("ground", k.box(260, 260, 0.2), dirt, (0, 0, -0.1))
    k.add("road", k.box(16, 200, 0.1), asphalt, (0, 0, -0.03))
    for i in range(10):
        y = -60 + i * 14 + rnd.uniform(-2, 2)
        k.add("dash", k.box(0.4, 3.2, 0.05), k.mat("wz_line", "#8a7a40", 0.7), (rnd.uniform(-0.2, 0.2), y, 0.03), rot=(0, 0, rnd.uniform(-4, 4)))
    for sx in (-1, 1):
        k.add("kerb", k.box(0.6, 200, 0.3), concrete2, (sx * 8.3, 0, 0.1), bevel=0.05)

    # craters: a dark dish with a raised ring of dirt
    for i, (x, y, r) in enumerate([(3.5, 3.0, 2.4), (-4.5, 9.0, 1.8), (-2.5, 26.0, 2.6), (6.0, 18.0, 1.4)]):
        k.add("crater", k.cyl(r, 0.08, 24), soot, (x, y, 0.035))
        for j in range(10):
            a = j / 10 * math.tau + rnd.uniform(-0.2, 0.2)
            k.add("crater_lip", k.ball(r * 0.32, 1.4, 1.0, 0.45), dirt, (x + math.cos(a) * r, y + math.sin(a) * r, 0.05), rot=(0, 0, math.degrees(a)), smooth=True)

    # ruined buildings: shells with broken tops, holes for windows, some glowing from fires inside
    def ruin(name, cx, cy, w, d, h, mat, yaw=0, glow=False):
        g = k.group(name, (cx, cy, 0), (0, 0, yaw))
        t = 0.7
        holes = []
        for fz in range(int(h // 5)):
            for wx in range(int(w // 4)):
                x0 = -w / 2 + 1.2 + wx * 4
                holes.append((x0, x0 + 2.0, 1.8 + fz * 5, 3.9 + fz * 5))
        P.wall_holes(k, name + "_front", mat, g, w, 0, h, -d / 2, t, holes)
        k.add(name + "_back", P.obox(k, w, t, h * 0.8, 0, d / 2, h * 0.4), mat, (0, 0, 0), parent=g)
        k.add(name + "_side", P.obox(k, t, d, h * 0.7, -w / 2, 0, h * 0.35), mat, (0, 0, 0), parent=g)
        k.add(name + "_inside", P.obox(k, w - 1.6, d - 1.6, 0.4, 0, 0, 0.2), soot, (0, 0, 0), parent=g)
        if glow:
            k.add(name + "_glow", P.obox(k, w - 2.0, 0.2, min(h * 0.6, 9.0), 0, d / 2 - 0.6, min(h * 0.6, 9.0) / 2), window_glow, (0, 0, 0), parent=g)
        # broken top edge: jagged blocks along the front wall's top, some missing
        x = -w / 2
        while x < w / 2 - 0.5:
            bw = rnd.uniform(0.8, 2.2)
            bh = rnd.uniform(-1.6, 1.4)
            if bh > -1.0:
                k.add(name + "_jag", P.obox(k, bw, t + 0.02, max(0.3, bh + 1.0), x + bw / 2, -d / 2, h + bh / 2 - 0.5), mat, (0, 0, 0), parent=g)
            x += bw
        # soot streaks above the window holes
        for (x0, x1, za, zb) in holes[: max(1, len(holes) // 2)]:
            if rnd.random() < 0.6:
                k.add(name + "_sootmark", P.obox(k, x1 - x0, 0.05, 1.4, (x0 + x1) / 2, -d / 2 - t / 2 - 0.06, zb + 0.6), soot, (0, 0, 0), parent=g)
        # bent rebar poking out of the top
        for _ in range(4):
            rx = rnd.uniform(-w / 2 + 0.5, w / 2 - 0.5)
            k.add(name + "_rebar", P.obox(k, 0.1, 0.1, rnd.uniform(1.0, 2.2), rx, -d / 2, h + 0.6), rebar, (0, 0, 0), rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0), parent=g)
        return g

    mats = [concrete, brick, concrete2]
    for i, (cx, cy, w, d, h, yaw, glow) in enumerate([
        (-17, -26, 14, 10, 14, -90, True), (-18, -8, 12, 10, 10, -90, False), (-17, 10, 14, 10, 17, -90, True),
        (-18, 30, 12, 10, 12, -90, False), (17, -24, 12, 10, 11, 90, False), (18, -6, 14, 10, 16, 90, True),
        (17, 14, 12, 10, 9, 90, False), (18, 32, 14, 10, 15, 90, True),
        (-8, 62, 16, 10, 18, 180, True), (10, 60, 14, 10, 13, 180, False), (2, -62, 18, 10, 15, 0, True),
        (-16, -48, 12, 10, 13, -90, False), (16, -46, 12, 10, 12, 90, True)]):
        ruin("ruin%d" % i, cx, cy, w, d, h, mats[i % 3], yaw, glow)

    # rubble: tumbled concrete blocks along the kerbs and around the craters
    for i in range(70):
        sx = rnd.choice((-1, 1))
        x = sx * rnd.uniform(6.5, 11.5) if i < 50 else rnd.uniform(-6, 6)
        y = rnd.uniform(-40, 44)
        if i >= 50 and abs(y - 2) < 14:
            continue
        s = rnd.uniform(0.35, 1.2)
        k.add("rubble", k.box(s * rnd.uniform(0.8, 1.6), s, s * rnd.uniform(0.5, 1.0)), rnd.choice(mats), (x, y, s * 0.3),
              rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90)), bevel=0.05)

    # sandbag walls: one in front of the soldiers, one the kids hide behind
    def sandbags(name, cx, cy, n, rows=3, yaw=0):
        g = k.group(name, (cx, cy, 0), (0, 0, yaw))
        for r in range(rows):
            for i in range(n - (r % 2)):
                x = (i - (n - 1) / 2) * 1.5 + (0.75 if r % 2 else 0)
                k.add(name + "_bag", k.ball(0.78, 1.0, 0.55, 0.42), sand, (x, 0, 0.3 + r * 0.6), parent=g, smooth=True)
        return g
    sandbags("bags_n", -6.5, 19.0, 4)
    sandbags("bags_n2", 7.0, 20.0, 4)
    sandbags("bags_s", -7.0, -15.0, 3, yaw=8)

    # barbed wire on crossed posts across the north side
    wire = k.mat("wz_wire", "#4a4a48", 0.4)
    for i in range(6):
        x = -10 + i * 4
        for a in (35, -35):
            k.add("xpost", k.box(0.18, 0.18, 2.4), olive, (x, 22.5, 1.0), rot=(0, a, 0))
    for z in (0.7, 1.2, 1.7):
        for i in range(44):
            x = -11 + i * 0.5
            k.add("wire", k.box(0.52, 0.05, 0.05), wire, (x, 22.5 + 0.12 * math.sin(i * 1.7), z + 0.08 * math.cos(i * 2.3)), rot=(0, 0, 14 * math.sin(i * 1.3)))

    # a burnt-out car on its side by the east kerb
    burnt = P.car(k, "burntcar", body="#2a2420", at=(10.5, -2.0, 0))
    burnt.rotation_euler = (0, math.radians(8), math.radians(20))

    # a blocky tank behind the soldiers, turret turned toward the camera side
    tank = k.group("tank", (-2.0, 31.0, 0), (0, 0, 8))
    k.add("tank_hull", k.box(8.0, 12.0, 2.6), olive, (0, 0, 2.2), parent=tank, bevel=0.3)
    k.add("tank_skirt", k.box(8.6, 11.0, 0.8), metal, (0, 0, 2.6), parent=tank, bevel=0.1)
    for sx in (-1, 1):
        k.add("tank_track", k.box(1.8, 12.6, 1.8), k.mat("wz_track", "#1c1c1c", 0.8), (sx * 3.9, 0, 1.0), parent=tank, bevel=0.5)
        for j in range(6):
            k.add("tank_wheel", k.cyl(0.65, 0.4, 16), metal, (sx * 4.85, -5.0 + j * 2.0, 0.95), rot=(0, 90, 0), parent=tank)
    k.add("tank_turret", k.box(5.0, 6.0, 1.9), olive, (0, 0.5, 4.4), parent=tank, bevel=0.35)
    k.add("tank_hatch", k.cyl(0.9, 0.35, 20), metal, (1.2, 1.5, 5.5), parent=tank, bevel=0.08)
    k.add("tank_barrel", k.cyl(0.32, 8.0, 16), metal, (0, -6.5, 4.5), rot=(90, 0, 0), parent=tank)
    k.add("tank_muzzle", k.cyl(0.48, 1.0, 16), metal, (0, -10.4, 4.5), rot=(90, 0, 0), parent=tank)
    k.text("07", 1.1, "#d9d4b8", (4.03, 0, 2.2), rot=(90, 0, 90), parent=tank, font="black")

    # fires: a glowing core, flame tongues and a warm light that lights the smoke and the walls
    for i, (x, y, s) in enumerate(FIRES):
        k.add("fire_base", k.cyl(1.1 * s, 0.3, 10), soot, (x, y, 0.15), bevel=0.05)
        for j in range(6):
            a = j / 6 * math.tau
            r = rnd.uniform(0.2, 0.8) * s
            hgt = rnd.uniform(1.4, 2.6) * s
            k.add("flame", k.cone(0.5 * s, hgt, 6), fire_out, (x + math.cos(a) * r, y + math.sin(a) * r, hgt / 2 + 0.2), rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 60)))
        k.add("flame_core", k.cone(0.6 * s, 1.6 * s, 6), fire_core, (x, y, 0.95 * s))
        k.point_light("fire_light%d" % i, (x, y, 2.2 * s), energy=2600 * s, color="#ff7a2a", radius=1.2)

    # smoke columns: many overlapping soft puffs that widen and lean with the wind, in three greys
    smokes = [k.mat("wz_smoke_a", "#2c2a2a", 1.0), k.mat("wz_smoke_b", "#423e3c", 1.0), k.mat("wz_smoke_c", "#5a5350", 1.0)]
    for i, (x, y, s) in enumerate(SMOKE):
        for j in range(16):
            z = 1.6 * s + j * 1.7 * s
            r = (1.3 + j * 0.3) * s * rnd.uniform(0.8, 1.2)
            for q in range(2):
                k.add("smoke", k.ball(r * rnd.uniform(0.75, 1.0), 1.0, rnd.uniform(0.8, 1.1), 0.72), smokes[(j + q + i) % 3],
                      (x + j * 0.75 * s + rnd.uniform(-1.0, 1.0) * s, y + rnd.uniform(-1.0, 1.0) * s, z + rnd.uniform(-0.5, 0.5)),
                      rot=(0, 0, rnd.uniform(0, 90)), smooth=True)

    # a low warm fill from the burning street in front of the squad, so their faces read against the bright sky
    k.point_light("squad_fill", (0.0, 7.0, 3.2), energy=4200, color="#ff9a52", radius=3.0)

    # floating embers (moved every frame by film.py)
    ember = k.mat("wz_ember", "#ffb45a", 0.5, emit=30.0)
    embers = k.group("embers", (0, 0, 0))
    for i in range(90):
        e = k.add("ember%d" % i, k.box(0.09, 0.09, 0.09), ember, (0, 0, 0), parent=embers)
        e["seed"] = rnd.random()

    LIGHT = "warzone"
    views = {
        # behind the kids, low: their backs in front, the soldiers and the tank ahead through the smoke
        "standoff": dict(cam=(0.6, -31.0, 9.6), look=(0.0, 9.0, 2.0), lens=32, fstop=6.0, light=LIGHT,
                         marks={"k1": (-1.3, -13.0, 175), "k2": (1.5, -12.4, 182), "k3": (4.0, -13.6, 188), "k4": (-3.8, -13.2, 170),
                                "s1": (-6.0, 15.0, 0), "s2": (-3.0, 14.2, 0), "s3": (0.0, 13.6, 0), "s4": (3.0, 14.2, 0),
                                "s5": (6.0, 15.0, 0), "s6": (-1.5, 17.0, 0), "s7": (1.5, 17.0, 0)}),
        # low angle up at the squad marching forward
        "squad": dict(cam=(0.8, 2.0, 1.4), look=(0.0, 14.0, 5.4), lens=22, fstop=3.2, light=LIGHT,
                      marks={"s1": (-6.0, 15.0, 0), "s2": (-3.0, 14.2, 0), "s3": (0.0, 13.6, 0), "s4": (3.0, 14.2, 0),
                             "s5": (6.0, 15.0, 0), "s6": (-1.5, 17.0, 0), "s7": (1.5, 17.0, 0)}),
        # the commander close
        "boss": dict(cam=(0.6, 7.6, 5.3), look=(0.0, 13.6, 5.05), lens=40, fstop=1.8, light=LIGHT,
                     marks={"s3": (0.0, 13.6, 0), "s2": (-3.0, 14.2, 0), "s4": (3.0, 14.2, 0)}),
        # the kid leader close, the ruins and fires behind him to the south
        "leader": dict(cam=(-1.1, -6.6, 3.9), look=(-2.2, -13.0, 3.5), lens=36, fstop=1.8, light=LIGHT,
                       marks={"k1": (-2.2, -13.0, 175), "k2": (0.6, -12.2, 180), "k4": (-4.4, -13.8, 170)}),
        # the whole crew from the front
        "crew": dict(cam=(0.5, -0.8, 3.0), look=(0.4, -13.0, 2.4), lens=22, fstop=2.8, light=LIGHT,
                     marks={"k1": (-1.2, -13.0, 178), "k2": (1.1, -12.6, 182), "k3": (3.2, -13.6, 190), "k4": (-3.2, -12.4, 170)}),
        # ground level in no-man's land: the kids charge at the lens
        "charge": dict(cam=(0.4, -0.6, 1.5), look=(-0.2, -11.0, 3.2), lens=22, fstop=2.8, light=LIGHT,
                       marks={"k1": (-1.6, -9.6, 180), "k2": (1.0, -8.8, 180), "k3": (3.2, -10.2, 182), "k4": (-3.6, -10.6, 178)}),
        # an insert: the SCHOOL riot shield of s2, close
        "shield": dict(cam=(-3.6, 8.4, 2.9), look=(-3.8, 13.2, 2.6), lens=36, fstop=2.0, light=LIGHT,
                       marks={"s2": (-3.0, 14.2, 0), "s1": (-6.0, 15.0, 0), "s3": (0.0, 13.6, 0)}),
        # the last picture: the kids jump for joy, seen from the ground
        "victory": dict(cam=(0.5, -3.0, 0.9), look=(0.3, -13.0, 4.0), lens=21, fstop=2.8, light=LIGHT,
                        marks={"k1": (-1.2, -13.0, 178), "k2": (1.1, -12.6, 182), "k3": (3.2, -13.6, 190), "k4": (-3.2, -12.4, 170)}),
    }
    return {"views": views, "props": {"embers": embers}, "anchors": {}}
