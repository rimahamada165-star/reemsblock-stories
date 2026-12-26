"""Small-town harbour on a bright morning: wooden pier, the ferry THE FAR AWAY, sea to the horizon.

Layout (units): pier deck top at z=0, x in [-7, 7], y in [-18, 76] (runs out to sea along +Y).
Shore strip at y < -18. Ferry moored along the +X side of the pier (hull x 11..23, y 8..56).
Sea surface at z=-2.5.
"""
import random

PIER_X = 7.0          # half width of the pier
PIER_Y0, PIER_Y1 = -18.0, 76.0
SEA_Z = -2.5


def build(k):
    rnd = random.Random(7)
    M = {
        "sea_far": k.mat_tex("dk_sea_far", "noise", "#00409e", "#7fd0ff", 0.01, rough=0.7),
        "sea": k.mat_tex("dk_sea", "noise", "#00349a", "#8fdcff", 0.06, rough=0.7),
        "wave": k.mat("dk_wave", "#7cc8f2", 0.3),
        "foam": k.mat("dk_foam", "#eaf7ff", 0.5),
        "deep": k.mat("dk_deep", "#1a5fae", 0.3),
        "deck": k.mat_tex("dk_planks", "planks", "#c48a52", "#a87244", 0.9, plane="xy", c3="#5e3d22"),
        "beam": k.mat("dk_beam", "#7a4e2c", 0.8),
        "post": k.mat_tex("dk_post", "noise", "#6b4326", "#8a5a34", 2.0),
        "rope": k.mat("dk_rope", "#e9cf8f", 0.9),
        "sand": k.mat_tex("dk_sand", "noise", "#e9cf8a", "#f5e0a6", 0.25),
        "quay": k.mat_tex("dk_quay", "brick", "#a9a9b4", "#93939f", 0.5, plane="xy", c3="#6f6f7a"),
        "grass": k.mat_tex("dk_grass", "noise", "#4f9a3c", "#79bd52", 0.15),
        "crate": k.mat_tex("dk_crate", "planks", "#d39a55", "#b98042", 2.2, c3="#6e4a2a"),
        "barrel": k.mat("dk_barrel", "#9c5a2c", 0.7),
        "band": k.mat("dk_band", "#3b3b44", 0.4),
        "iron": k.mat("dk_iron", "#2d3340", 0.45),
        "glow": k.mat("dk_glow", "#fff1b8", 0.3, emit=5.0),
        "hull_red": k.mat("dk_hull_red", "#d23a2c", 0.5),
        "hull_white": k.mat("dk_hull_white", "#f6f4ee", 0.5),
        "hull_navy": k.mat("dk_hull_navy", "#1f3e7a", 0.5),
        "window": k.mat("dk_window", "#2a4d78", 0.15),
        "funnel": k.mat("dk_funnel", "#f2c230", 0.45),
        "black": k.mat("dk_black", "#1c1c22", 0.5),
        "board": k.mat("dk_board", "#f6efda", 0.6),
        "banner": k.mat("dk_banner", "#e8462f", 0.6),
        "pole_white": k.mat("dk_pole_white", "#f0f0f0", 0.5),
        "gull": k.mat("dk_gull", "#fbfbfb", 0.5),
        "gull_wing": k.mat("dk_gull_wing", "#b9c2cc", 0.5),
        "beak": k.mat("dk_beak", "#f5a623", 0.5),
        "roofs": [k.mat("dk_roof_a", "#c93b3b", 0.6), k.mat("dk_roof_b", "#2f6fb5", 0.6), k.mat("dk_roof_c", "#3c9a5a", 0.6)],
        "walls": [k.mat("dk_wall_a", "#f5e3b5", 0.7), k.mat("dk_wall_b", "#f8f3ea", 0.7), k.mat("dk_wall_c", "#f1c7a8", 0.7)],
        "lifering": k.mat("dk_lifering", "#ff6a2a", 0.5),
    }

    # ------------------------------------------------------------ sea
    k.add("sea_far", k.box(1700, 1700, 1), M["sea_far"], (0, 300, SEA_Z - 0.55))
    k.add("sea", k.box(700, 700, 1), M["sea"], (0, 200, SEA_Z - 0.5))
    # wave strips and foam flecks so the water is never a flat colour
    for i in range(66):
        if i < 36:   # close to the pier, where the low cameras look down at the water
            x, y = rnd.uniform(-60, 60), rnd.uniform(-16, 80)
        else:
            x, y = rnd.uniform(-140, 160), rnd.uniform(-10, 280)
        if -9 < x < 24.5 and -20 < y < 58:
            continue  # keep the area under the pier / ferry clear
        L = rnd.uniform(4, 10) if i < 36 else rnd.uniform(6, 22)
        mat = M["foam"] if i % 3 == 0 else M["wave"]
        k.add(f"wave{i}", k.box(L, rnd.uniform(0.35, 0.8), 0.12), mat, (x, y, SEA_Z + 0.03),
              rot=(0, 0, rnd.uniform(-12, 12)), bevel=0.05)
    # close-in ripples around the pier end (seen behind the medium shots)
    for i in range(12):
        x = rnd.uniform(-40, 40)
        y = rnd.uniform(80, 140)
        L = rnd.uniform(3, 9)
        k.add(f"ripple{i}", k.box(L, 0.3, 0.1), M["foam"] if i % 2 else M["wave"], (x, y, SEA_Z + 0.03),
              rot=(0, 0, rnd.uniform(-10, 10)), bevel=0.04)

    # ------------------------------------------------------------ shore
    k.add("shore", k.box(320, 60, 4), M["sand"], (0, PIER_Y0 - 30, -2.0))
    k.add("quay", k.box(60, 10, 0.3), M["quay"], (0, PIER_Y0 - 5, 0.0))
    k.add("quay_edge", k.box(60, 0.8, 0.5), M["beam"], (0, PIER_Y0 - 0.2, -0.04), bevel=0.05)
    k.add("lawn", k.box(320, 24, 0.3), M["grass"], (0, PIER_Y0 - 48, 0.05))
    # quay dressing: ticket booth, benches, flower boxes
    k.add("booth", k.box(4, 3.4, 4.4), M["walls"][1], (14, PIER_Y0 - 6, 2.2), bevel=0.06)
    k.add("booth_roof", k.box(4.8, 4.2, 0.5), M["banner"], (14, PIER_Y0 - 6, 4.65), bevel=0.08)
    k.add("booth_window", k.box(2.6, 0.1, 1.4), M["window"], (14, PIER_Y0 - 4.27, 2.8))
    k.add("booth_sign", k.box(3.6, 0.2, 0.9), M["board"], (14, PIER_Y0 - 4.1, 5.4), bevel=0.04)
    k.text("TICKETS", 0.55, "#c22b2b", (14, PIER_Y0 - 3.98, 5.4), rot=(90, 0, 180))
    for i, bx in enumerate((-20.0, 22.0)):
        k.add(f"bench_seat{i}", k.box(4, 1.2, 0.25), M["beam"], (bx, PIER_Y0 - 4, 1.1), bevel=0.04)
        k.add(f"bench_back{i}", k.box(4, 0.2, 1.0), M["beam"], (bx, PIER_Y0 - 4.6, 1.8), bevel=0.04)
        for sx in (-1, 1):
            k.add(f"bench_leg{i}{sx}", k.box(0.25, 1.0, 1.0), M["iron"], (bx + sx * 1.7, PIER_Y0 - 4, 0.5))
    flowers = [k.mat("dk_flower_a", "#ff4f7a", 0.6), k.mat("dk_flower_b", "#ffd23f", 0.6)]
    for i, fxx in enumerate((-26.0, -16.0, 9.0, 27.0)):
        k.add(f"planter{i}", k.box(3, 1.2, 1.0), M["crate"], (fxx, PIER_Y0 - 8.5, 0.5), bevel=0.05)
        k.add(f"bloom{i}", k.box(2.6, 0.9, 0.5), flowers[i % 2], (fxx, PIER_Y0 - 8.5, 1.15), bevel=0.2)
    # little town houses
    for i, (hx, hy, w, d, h) in enumerate([(-34, -44, 10, 8, 7), (-20, -46, 8, 8, 9), (-6, -50, 9, 7, 6),
                                          (18, -46, 10, 8, 8), (32, -44, 8, 7, 6), (46, -46, 9, 8, 7)]):
        k.add(f"house{i}", k.box(w, d, h), M["walls"][i % 3], (hx, hy, h / 2), bevel=0.06)
        k.add(f"roof{i}", k.cone(w * 0.78, 3.4, seg=4), M["roofs"][i % 3], (hx, hy, h + 1.7), rot=(0, 0, 45))
        k.add(f"door{i}", k.box(1.6, 0.2, 2.6), M["hull_navy"], (hx, hy + d / 2 + 0.05, 1.3))
    # DOCK sign
    for sx in (-1, 1):
        k.add(f"dock_sign_leg{sx}", k.box(0.4, 0.4, 5), M["beam"], (-12 + sx * 2.4, PIER_Y0 - 3, 2.5), bevel=0.05)
    k.add("dock_sign", k.box(6.4, 0.4, 2.4), M["board"], (-12, PIER_Y0 - 3, 4.2), bevel=0.08)
    k.text("DOCK", 1.6, "#1f3e7a", (-12, PIER_Y0 - 3.25, 4.2))
    # ALL ABOARD banner arch at the pier entrance
    for sx in (-1, 1):
        k.add(f"arch_post{sx}", k.box(0.7, 0.7, 10), M["pole_white"], (sx * (PIER_X - 0.4), PIER_Y0 + 1.5, 5), bevel=0.06)
    k.add("banner", k.box(13.6, 0.3, 2.2), M["banner"], (0, PIER_Y0 + 1.5, 8.6), bevel=0.06)
    k.text("ALL ABOARD", 1.5, "#fff6d6", (0, PIER_Y0 + 1.3, 8.6))
    k.text("ALL ABOARD", 1.5, "#fff6d6", (0, PIER_Y0 + 1.7, 8.6), rot=(90, 0, 180))

    # ------------------------------------------------------------ pier
    plen = PIER_Y1 - PIER_Y0
    pmid = (PIER_Y0 + PIER_Y1) / 2
    k.add("deck", k.box(PIER_X * 2, plen, 0.6), M["deck"], (0, pmid, -0.3), bevel=0.04)
    for sx in (-1, 1):
        k.add(f"edge_beam{sx}", k.box(0.6, plen, 0.9), M["beam"], (sx * (PIER_X + 0.1), pmid, -0.55), bevel=0.05)
    k.add("end_beam", k.box(PIER_X * 2 + 0.8, 0.6, 0.9), M["beam"], (0, PIER_Y1 + 0.1, -0.55), bevel=0.05)
    gang_y = 30.0
    post_ys = [PIER_Y0 + 2 + 8 * i for i in range(12)]
    for sx in (-1, 1):
        for j, py in enumerate(post_ys):
            k.add(f"post{sx}_{j}", k.cyl(0.42, 8.6, 16), M["post"], (sx * (PIER_X - 0.3), py, -3.0), bevel=0.05)
    for sx in (-1, 1):
        k.add(f"endpost{sx}", k.cyl(0.42, 8.6, 16), M["post"], (sx * (PIER_X - 0.3), PIER_Y1 - 0.4, -3.0), bevel=0.05)
    # rope rails (gap on the ferry side for the gangway)
    ys = post_ys + [PIER_Y1 - 0.4]
    for sx in (-1, 1):
        segs = [(ys[0], ys[-1])] if sx < 0 else [(ys[0], gang_y - 4), (gang_y + 4, ys[-1])]
        for a, b in segs:
            for z in (1.05, 0.45):
                k.add(f"rope{sx}_{a}_{z}", k.cyl(0.09, b - a, 8), M["rope"], (sx * (PIER_X - 0.3), (a + b) / 2, z), rot=(90, 0, 0))
    k.add("rope_end", k.cyl(0.09, PIER_X * 2 - 0.6, 8), M["rope"], (0, PIER_Y1 - 0.4, 1.05), rot=(0, 90, 0))
    # ------------------------------------------------------------ pier props
    # lamp posts
    for i, (lx, ly) in enumerate([(-PIER_X + 0.9, 14.0), (-PIER_X + 0.9, 46.0), (PIER_X - 0.9, -6.0)]):
        k.add(f"lamp_pole{i}", k.cyl(0.16, 7.4, 12), M["iron"], (lx, ly, 3.7))
        k.add(f"lamp_base{i}", k.cyl(0.4, 0.6, 12), M["iron"], (lx, ly, 0.3), bevel=0.04)
        k.add(f"lamp_head{i}", k.box(0.9, 0.9, 1.1), M["iron"], (lx, ly, 7.7), bevel=0.06)
        k.add(f"lamp_glow{i}", k.box(0.7, 0.92, 0.7), M["glow"], (lx, ly, 7.6))
        k.add(f"lamp_cap{i}", k.cone(0.8, 0.5, seg=4), M["iron"], (lx, ly, 8.5), rot=(0, 0, 45))
    # mooring bollards along the ferry side
    for i, by in enumerate([12.0, 22.0, 38.0, 50.0]):
        bx = PIER_X - 1.2
        k.add(f"bollard{i}", k.cyl(0.45, 1.0, 16), M["iron"], (bx, by, 0.5), bevel=0.05)
        k.add(f"bollard_top{i}", k.ball(0.55, 1, 1, 0.5), M["iron"], (bx, by, 1.05), smooth=True)
    # mooring ropes from bollards to the ferry rail
    for i, by in enumerate([12.0, 50.0]):
        k.add(f"moor_rope{i}", k.cyl(0.08, 5.2, 8), M["rope"], (PIER_X + 1.5, by, 1.8), rot=(0, 62, 0))
    # crates and barrels
    for i, (cx, cy, s, h, r) in enumerate([(-5.2, 4, 1.8, 0, 8), (-5.0, 6.1, 1.6, 0, -12), (-5.1, 5.0, 1.4, 1.8, 20),
                                           (5.0, 58, 1.8, 0, 5), (-5.0, 34, 1.6, 0, 14), (-4.8, 55, 1.7, 0, -6)]):
        k.add(f"crate{i}", k.box(s, s, s), M["crate"], (cx, cy, h + s / 2), rot=(0, 0, r), bevel=0.05)
    for i, (bx, by) in enumerate([(-5.4, 8.6), (-4.2, 9.4), (5.2, 61.0), (-5.3, 36.6), (4.8, -10.0)]):
        k.add(f"barrel{i}", k.cyl(0.65, 1.6, 20), M["barrel"], (bx, by, 0.8), bevel=0.06)
        k.add(f"barrel_band{i}", k.cyl(0.68, 0.14, 20), M["band"], (bx, by, 1.15))
    # life ring on the left rope rail
    k.add("lifering_board", k.box(0.2, 1.8, 1.8), M["board"], (-PIER_X + 0.1, 26, 1.5), bevel=0.04)
    k.add("lifering", k.cyl(0.7, 0.25, 24), M["lifering"], (-PIER_X - 0.05, 26, 1.5), rot=(0, 90, 0), bevel=0.08)

    # ------------------------------------------------------------ ferry
    fx, fy = 17.0, 31.0
    ferry = k.group("ferry", (fx, fy, 0))
    F = dict(parent=ferry)
    HL, HW = 44.0, 12.0
    k.add("hull_low", k.box(HW, HL, 2.6), M["hull_red"], (0, 0, SEA_Z + 0.3), bevel=0.15, **F)
    k.add("hull_up", k.box(HW, HL, 3.2), M["hull_white"], (0, 0, 0.9), bevel=0.15, **F)
    k.add("hull_stripe", k.box(HW + 0.06, HL + 0.06, 0.5), M["hull_navy"], (0, 0, -0.5), **F)
    bs = HW / 2 ** 0.5
    k.add("bow_low", k.box(bs, bs, 2.6), M["hull_red"], (0, HL / 2, SEA_Z + 0.3), rot=(0, 0, 45), bevel=0.15, **F)
    k.add("bow_up", k.box(bs, bs, 3.2), M["hull_white"], (0, HL / 2, 0.9), rot=(0, 0, 45), bevel=0.15, **F)
    k.add("bow_stripe", k.box(bs + 0.06, bs + 0.06, 0.5), M["hull_navy"], (0, HL / 2, -0.5), rot=(0, 0, 45), **F)
    k.add("ferry_deck", k.box(HW - 0.6, HL, 0.2), M["deck"], (0, 0, 2.55), **F)
    k.add("deck_rail_l", k.box(0.2, HL - 6, 0.2), M["pole_white"], (-HW / 2 + 0.2, 1, 3.7), **F)
    k.add("deck_rail_r", k.box(0.2, HL, 0.2), M["pole_white"], (HW / 2 - 0.2, 0, 3.7), **F)
    for j in range(9):
        yy = -HL / 2 + 1 + j * 5.3
        if abs(yy - (gang_y - fy)) < 2.5:
            continue
        k.add(f"rail_post{j}", k.box(0.2, 0.2, 1.2), M["pole_white"], (-HW / 2 + 0.2, yy, 3.1), **F)
    # cabin
    k.add("cabin", k.box(9, 26, 5), M["hull_white"], (0, -2, 5.15), bevel=0.12, **F)
    k.add("cabin_band", k.box(9.06, 26.06, 0.5), M["hull_navy"], (0, -2, 7.3), **F)
    k.add("cabin_roof", k.box(9.8, 27, 0.4), M["hull_navy"], (0, -2, 7.85), bevel=0.08, **F)
    for side in (-1, 1):
        k.add(f"cabin_windows{side}", k.box(0.1, 22, 1.6), M["window"], (side * 4.52, -2, 5.6), **F)
        for j in range(4):
            k.add(f"mullion{side}_{j}", k.box(0.14, 0.4, 1.7), M["hull_white"], (side * 4.55, -10.0 + j * 5.5, 5.6), **F)
    k.add("cabin_door", k.box(0.12, 2.0, 3.2), M["hull_navy"], (-4.55, gang_y - fy, 4.25), **F)
    k.add("cabin_front_win", k.box(7, 0.1, 1.6), M["window"], (0, 11.02, 5.6), **F)
    k.add("cabin_back_win", k.box(7, 0.1, 1.6), M["window"], (0, -15.02, 5.6), **F)
    # bridge
    k.add("bridge", k.box(7, 7, 3.2), M["hull_white"], (0, 5, 9.65), bevel=0.1, **F)
    k.add("bridge_win_f", k.box(6.2, 0.1, 1.3), M["window"], (0, 8.53, 10.1), **F)
    for side in (-1, 1):
        k.add(f"bridge_win{side}", k.box(0.1, 5.8, 1.3), M["window"], (side * 3.52, 5, 10.1), **F)
    k.add("bridge_roof", k.box(7.8, 7.8, 0.4), M["hull_red"], (0, 5, 11.45), bevel=0.08, **F)
    k.add("mast", k.cyl(0.14, 5, 8), M["pole_white"], (0, 6.5, 14.1), **F)
    k.add("mast_light", k.ball(0.3), M["glow"], (0, 6.5, 16.7), smooth=True, **F)
    # funnel
    k.add("funnel", k.cyl(1.7, 5.5, 32), M["funnel"], (0, -7, 10.8), bevel=0.06, **F)
    k.add("funnel_band", k.cyl(1.74, 1.0, 32), M["hull_red"], (0, -7, 12.2), **F)
    k.add("funnel_top", k.cyl(1.76, 0.7, 32), M["black"], (0, -7, 13.6), **F)
    # name
    k.text("THE FAR AWAY", 2.0, "#1f3e7a", (-HW / 2 - 0.08, 6, 0.9), rot=(90, 0, -90), parent=ferry, name="ferry_name")
    k.text("THE FAR AWAY", 1.15, "#1f3e7a", (0, -HL / 2 - 0.08, 1.0), parent=ferry, name="ferry_name_stern")
    k.text("THE FAR AWAY", 2.0, "#1f3e7a", (HW / 2 + 0.08, 6, 0.9), rot=(90, 0, 90), parent=ferry, name="ferry_name_r")
    # life rings on the cabin
    for j, yy in enumerate((-9.0, 7.0)):
        k.add(f"ferry_ring{j}", k.cyl(0.7, 0.25, 24), M["lifering"], (-4.7, yy, 4.0), rot=(0, 90, 0), bevel=0.08, **F)
    # gangway from pier edge (x=7, z=0) to ferry deck (x=11.3, z=2.6)
    gx0, gx1, gz1 = PIER_X - 0.6, fx - HW / 2 + 0.6, 2.65
    import math
    glen = math.hypot(gx1 - gx0, gz1)
    gang = math.degrees(math.atan2(gz1, gx1 - gx0))
    k.add("gangway", k.box(glen, 2.6, 0.18), M["deck"], ((gx0 + gx1) / 2, gang_y, gz1 / 2 + 0.1), rot=(0, -gang, 0))
    for sy in (-1, 1):
        k.add(f"gang_rail{sy}", k.box(glen, 0.12, 0.12), M["pole_white"], ((gx0 + gx1) / 2, gang_y + sy * 1.3, gz1 / 2 + 1.3),
              rot=(0, -gang, 0))
        for t in (0.1, 0.9):
            k.add(f"gang_post{sy}_{t}", k.box(0.12, 0.12, 1.2), M["pole_white"],
                  (gx0 + (gx1 - gx0) * t, gang_y + sy * 1.3, gz1 * t + 0.7))

    # ------------------------------------------------------------ seagulls
    for i, (gx, gy, gz, yaw) in enumerate([(-20, 40, 10, 30), (28, 20, 18, -20), (-30, 90, 8, 60),
                                           (36, 62, 13, 10), (14, -6, 12, -40)]):
        g = k.group(f"gull{i}", (gx, gy, gz), (0, 0, yaw))
        k.add(f"gull_body{i}", k.ball(0.5, 1, 1.9, 0.75), M["gull"], (0, 0, 0), parent=g, smooth=True)
        k.add(f"gull_head{i}", k.ball(0.34), M["gull"], (0, -0.95, 0.25), parent=g, smooth=True)
        k.add(f"gull_beak{i}", k.cone(0.12, 0.4, 8), M["beak"], (0, -1.35, 0.22), rot=(90, 0, 0), parent=g)
        for sx in (-1, 1):
            k.add(f"gull_wing{i}_{sx}", k.box(2.2, 0.8, 0.1), M["gull_wing"], (sx * 1.15, 0.05, 0.3), rot=(0, sx * -18, 0),
                  parent=g, bevel=0.04)

    # ------------------------------------------------------------ views
    run_from = (-5.0, 72.0, 0.0, 7.0)
    run_to = (1.5, 24.0, 0.0, 5.0)
    views = {
        "wide": dict(cam=(-13, -40, 12), look=(4, 12, 1), lens=26, light="morning",
                     marks={"c1": (-1.5, -11, -25), "c2": (5.5, -9, -30), "c3": (2.3, -12.5, -20),
                            "c4": (-3.0, 3, -30), "c5": (-5.0, 11, -25), "c6": (-5.6, -14.5, -20)}),
        "crowd": dict(cam=(0, 33, 9), look=(0, 62, -2.3), lens=32,
                      marks={f"c{i + 1}": (-6.0 + i * 3.0, 62 + (-1.5 if i % 2 else 0), 0) for i in range(5)}),
        "juno": dict(cam=(-1.5, 59.2, 5.4), look=(0, 66, 3.37), lens=50, fstop=2.0,
                     marks={"juno": (0, 66, -40)}),
        "bea": dict(cam=(-3.2, 31.8, 4.0), look=(3.5, 30, 3.37), lens=50, fstop=2.0,
                    marks={"bea": (3.5, 30, -50)}),
        "two": dict(cam=(0, 38, 3.4), look=(0, 68, 5.0), lens=42,
                    marks={"bea": (-4.75, 68, 90), "juno": (4.75, 68, -90)}),
        "clerk_run": dict(cam=(3.0, 15.5, 6.5), look=(1.5, 24, 3.2), lens=35,
                          marks={"from": run_from[:3], "to": run_to[:3]}, poses={"from": "run", "to": "run"}),
        "bea_light": dict(cam=(1.2, 41.5, 2.5), look=(0.6, 50, 3.1), lens=50,
                          marks={"bea2": (0, 50, 0)}, poses={"bea2": "torch"}),
        "final": dict(cam=(4, -43, 30), look=(4, 40, 30), lens=24, light="golden",
                      marks={"juno": (-1.2, 22, 20), "bea": (1.2, 22, -20)}),
    }
    return {
        "views": views,
        "props": {"ferry": ferry},
        "anchors": {"run_from": run_from, "run_to": run_to,
                    "word_line": ((-16, 26, 47.3), (24, 26, 47.3))},
    }
