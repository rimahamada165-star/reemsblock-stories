"""Small-town residential street: road along Y, JUNO's house (west, faces +X) and
BEA's house (east, faces -X) facing each other at y~0, filler houses, trees, lamps,
a "YOU GET ONE." sign and a movable yellow taxi (one group)."""
import math
import random

# ---- layout constants (units)
ROAD_HW = 6.0          # road half width (x in -6..6)
WALK_IN, WALK_OUT = 6.5, 10.0   # sidewalk |x| range (kerb 6..6.5)
HOUSE_CX = 20.0        # main house centre |x|
HD = 10.0              # main house depth  -> front wall at |x| = 15
HW = 12.0              # main house width (along the street)
FZ = 0.6               # foundation / floor height
ROOM_Z = 0.66          # top of the room floor (mark z for the window views)


# ------------------------------------------------------------------ mesh helpers
def xf(shape, fn):
    """Wrap a kit shape and remap every vertex with fn(x, y, z) -> (x, y, z)."""
    def b(bm):
        shape(bm)
        for v in bm.verts:
            v.co = fn(v.co.x, v.co.y, v.co.z)
    return b


def obox(k, w, d, h, ox, oy, oz):
    """Box whose mesh is offset from the object origin (keeps procedural textures continuous)."""
    return xf(k.box(w, d, h), lambda x, y, z: (x + ox, y + oy, z + oz))


def gable(k, length, width, height):
    """Triangular prism, ridge along local X, base on z=0, apex at z=height."""
    s3 = math.sqrt(3)
    return xf(k.cyl(1.0, length, 3), lambda x, y, z: (z, -y * width / s3, (x + 0.5) * height / 1.5))


def hip(k, w, d, h):
    """4-sided pyramid roof, base w x d on z=0."""
    c = math.cos(math.radians(45))
    def fn(x, y, z):
        rx, ry = x * c - y * c, x * c + y * c
        return (rx * w / math.sqrt(2), ry * d / math.sqrt(2), z + h / 2)
    return xf(k.cone(1.0, h, 4), fn)


def wall_holes(k, name, mat, parent, W, z0, z1, y, t, holes):
    """Wall along local X (x in -W/2..W/2) from z0 to z1 at depth y, with rectangular
    holes (x0, x1, za, zb). One object per solid piece, all sharing the same origin."""
    xs = sorted({-W / 2, W / 2} | {h[0] for h in holes} | {h[1] for h in holes})
    for a, b in zip(xs, xs[1:]):
        cut = sorted((h[2], h[3]) for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6)
        z = z0
        for za, zb in cut + [(z1, z1)]:
            if za - z > 0.01:
                k.add(name, obox(k, b - a, t, za - z, (a + b) / 2, y, (z + za) / 2), mat, (0, 0, 0), parent=parent)
            z = max(z, zb)


# ------------------------------------------------------------------ pieces
def main_house(k, name, cx, cy, yaw, wall_mat, roof_mat, trim_mat, door_col, room_mats, lamp_col):
    """House facing local -Y (yaw rotates it). Door left (local x<0), big window right with a
    lit room behind it. Returns (group, lamp, window centre local x)."""
    g = k.group(name, (cx, cy, 0), (0, 0, yaw))
    W, D, H = HW, HD, 8.0
    fy = -D / 2
    door = (-4.4, -2.0, FZ, FZ + 4.2)
    win = (0.0, 5.0, 3.2, 6.6)
    k.add(name + "_found", k.box(W + 0.4, D + 0.4, FZ), k.mat("st_found", "#9a9590", 0.9), (0, 0, FZ / 2), parent=g, bevel=0.05)
    wall_holes(k, name + "_front", wall_mat, g, W, FZ, H, fy + 0.2, 0.4, [door, win])
    k.add(name + "_back", obox(k, W, 0.4, H - FZ, 0, D / 2 - 0.2, (H + FZ) / 2), wall_mat, parent=g)
    for sx in (-1, 1):
        k.add(name + "_side", k.box(0.4, D - 0.8, H - FZ), k.mat_tex(wall_mat.name + "_yz", *room_mats["side"]),
              (sx * (W / 2 - 0.2), 0, (H + FZ) / 2), parent=g)
    k.add(name + "_ceil", k.box(W - 0.2, D - 0.2, 0.3), room_mats["ceil"], (0, 0, H - 0.15), parent=g)
    # trim band under the roof + corner posts
    k.add(name + "_eave", k.box(W + 0.6, D + 0.6, 0.4), trim_mat, (0, 0, H + 0.1), parent=g, bevel=0.06)
    # door: frame + panel + knob + step + small canopy
    dx = (door[0] + door[1]) / 2
    dw = door[1] - door[0]
    k.add(name + "_doorframe", k.box(dw + 0.6, 0.5, 0.35), trim_mat, (dx, fy - 0.05, door[3] + 0.1), parent=g, bevel=0.05)
    for sx in (-1, 1):
        k.add(name + "_doorjamb", k.box(0.3, 0.5, door[3] - FZ), trim_mat, (dx + sx * (dw / 2 + 0.09), fy - 0.05, (door[3] + FZ) / 2), parent=g, bevel=0.04)
    k.add(name + "_door", k.box(dw, 0.2, door[3] - FZ), k.mat_tex(name + "_doorwood", "planks", door_col[0], door_col[1], 1.0, plane="xz", c3=door_col[2]),
          (dx, fy + 0.25, (door[3] + FZ) / 2), parent=g, bevel=0.04)
    k.add(name + "_knob", k.ball(0.16), k.mat("st_gold", "#f2c230", 0.3), (dx + dw / 2 - 0.4, fy + 0.05, FZ + 2.0), parent=g, smooth=True)
    k.add(name + "_doorwin", k.box(1.0, 0.1, 0.8), k.mat("st_glass_door", "#bfe4ff", 0.1, emit=0.6), (dx, fy + 0.12, door[3] - 0.9), parent=g, bevel=0.03)
    k.add(name + "_step", k.box(dw + 1.6, 1.6, FZ - 0.25), k.mat("st_step", "#c9c2b8", 0.85), (dx, fy - 0.8, (FZ - 0.25) / 2), parent=g, bevel=0.05)
    k.add(name + "_canopy", k.box(dw + 1.4, 1.4, 0.25), trim_mat, (dx, fy - 0.7, door[3] + 0.6), parent=g, bevel=0.05)
    # window trim (no glass), sill, flower box
    wx = (win[0] + win[1]) / 2
    ww = win[1] - win[0]
    k.add(name + "_wtop", k.box(ww + 0.8, 0.5, 0.35), trim_mat, (wx, fy - 0.05, win[3] + 0.1), parent=g, bevel=0.05)
    k.add(name + "_sill", k.box(ww + 1.0, 0.9, 0.3), trim_mat, (wx, fy - 0.15, win[2] - 0.09), parent=g, bevel=0.05)
    for sx in (-1, 1):
        k.add(name + "_wjamb", k.box(0.3, 0.5, win[3] - win[2]), trim_mat, (wx + sx * (ww / 2 + 0.09), fy - 0.05, (win[2] + win[3]) / 2), parent=g, bevel=0.04)
    k.add(name + "_planter", k.box(ww, 0.8, 0.6), k.mat("st_planter", "#8a5a3a", 0.8), (wx, fy - 0.75, win[2] - 0.75), parent=g, bevel=0.05)
    rnd = random.Random(name)
    for i in range(0, 5, 2):
        k.add(name + "_wflower", k.ball(0.32), k.mat("st_fl_%d" % (i % 3), ["#ff4f7a", "#ffd23f", "#ff8a2a"][i % 3], 0.6),
              (win[0] + 0.5 + i * (ww - 1) / 4, fy - 0.75, win[2] - 0.3 + rnd.uniform(-0.05, 0.1)), parent=g, smooth=True)
    # the lit room behind the window
    rx0, rx1, ry1 = win[0] - 0.9, W / 2 - 0.4, fy + 6.0
    wallm, floorm = room_mats["wall"], room_mats["floor"]
    k.add(name + "_rfloor", k.box(rx1 - rx0, ry1 - fy - 0.4, 0.06), floorm, ((rx0 + rx1) / 2, (fy + 0.4 + ry1) / 2, ROOM_Z - 0.03), parent=g)
    k.add(name + "_rpart", k.box(0.3, ry1 - fy - 0.4, H - FZ), wallm, (rx0 - 0.15, (fy + 0.4 + ry1) / 2, (H + FZ) / 2), parent=g)
    k.add(name + "_rback", k.box(rx1 - rx0 + 0.3, 0.3, H - FZ), wallm, ((rx0 + rx1) / 2, ry1 + 0.15, (H + FZ) / 2), parent=g)
    k.add(name + "_rside", k.box(0.1, ry1 - fy - 0.4, H - FZ - 0.3), wallm, (rx1 - 0.05, (fy + 0.4 + ry1) / 2, (H + FZ) / 2 - 0.15), parent=g)
    # room dressing: picture, shelf, wall lamp, curtains
    k.add(name + "_pic", k.box(1.8, 0.1, 1.3), k.mat("st_picframe", "#5a3a22", 0.6), (wx - 1.0, ry1 - 0.05, 5.4), parent=g, bevel=0.03)
    k.add(name + "_picin", k.box(1.4, 0.1, 0.9), room_mats["pic"], (wx - 1.0, ry1 - 0.1, 5.4), parent=g)
    k.add(name + "_shelf", k.box(2.4, 0.6, 0.15), k.mat("st_shelf", "#7a4f2e", 0.6), (wx + 1.6, ry1 - 0.3, 4.4), parent=g, bevel=0.03)
    for i, c in enumerate(("#d84a4a",)):
        k.add(name + "_book", k.box(0.3, 0.45, 0.8), k.mat("st_book%d" % i, c, 0.7), (wx + 0.8 + i * 0.4, ry1 - 0.3, 4.87), parent=g)
    k.add(name + "_sconce", k.ball(0.35, 1, 0.6, 1.2), k.mat("st_sconce", "#fff1c4", 0.3, emit=5.0), (wx + 1.8, ry1 - 0.25, 6.2), parent=g, smooth=True)
    for sx in (-1, 1):
        k.add(name + "_curtain", k.box(0.7, 0.25, win[3] - win[2] + 0.4), room_mats["curtain"],
              (wx + sx * (ww / 2 - 0.3), fy + 0.6, (win[2] + win[3]) / 2 + 0.1), parent=g, bevel=0.08)
    # inner wallpaper on the front wall + a desk under the window (seen from inside)
    k.add(name + "_rlin_lo", k.box(rx1 - rx0, 0.1, win[2] - FZ), wallm, ((rx0 + rx1) / 2, fy + 0.45, (win[2] + FZ) / 2), parent=g)
    k.add(name + "_rlin_hi", k.box(rx1 - rx0, 0.1, H - 0.3 - win[3]), wallm, ((rx0 + rx1) / 2, fy + 0.45, (H - 0.3 + win[3]) / 2), parent=g)
    wood = k.mat_tex("st_desk", "planks", "#c98a4e", "#b97a40", 1.0, plane="xy", c3="#7a4a26")
    k.add(name + "_desk", k.box(ww - 0.4, 0.8, 0.2), wood, (wx, fy + 0.9, 2.5), parent=g, bevel=0.05)
    k.add(name + "_deskfront", k.box(ww - 0.6, 0.1, 1.6), k.mat("st_deskfront", "#a86a36", 0.7), (wx, fy + 1.25, 1.6), parent=g, bevel=0.03)
    for i, c in enumerate(("#e2463c",)):
        k.add(name + "_dbook", k.box(1.0, 0.65, 0.18), k.mat("st_dbook%d" % i, c, 0.7), (wx - 1.2 + i * 0.1, fy + 0.9, 2.69 + i * 0.18), rot=(0, 0, i * 12), parent=g, bevel=0.02)
    k.add(name + "_mug", k.cyl(0.2, 0.4, 12), k.mat("st_mug", "#ffffff", 0.3), (wx + 0.2, fy + 0.9, 2.8), parent=g, bevel=0.03)
    lamp = k.point_light(name + "_lamp", (wx - 0.6, fy + 0.9, 6.0), energy=320, color=lamp_col, radius=0.6, parent=g)
    return g, lamp


def filler_house(k, name, cx, cy, yaw, w, d, h, wall_mat, roof_mat, roof="gable", door_col="#7a3f2a"):
    g = k.group(name, (cx, cy, 0), (0, 0, yaw))
    fy = -d / 2
    k.add(name + "_body", obox(k, w, d, h, 0, 0, h / 2), wall_mat, parent=g, bevel=0.06)
    trim = k.mat("st_trim_white", "#fbf7ee", 0.5)
    glass = k.mat("st_glass_warm", "#ffe6a3", 0.2, emit=1.2)
    k.add(name + "_door", k.box(1.8, 0.2, 3.8), k.mat("st_door_" + door_col, door_col, 0.6), (-w / 4, fy - 0.05, 2.3), parent=g, bevel=0.04)
    k.add(name + "_win", k.box(w / 2 - 1.2, 0.2, 2.2), glass, (w / 4 + 0.2, fy - 0.05, 3.7), parent=g, bevel=0.03)
    k.add(name + "_wsill", k.box(w / 2 - 0.6, 0.5, 0.25), trim, (w / 4 + 0.2, fy - 0.15, 2.5), parent=g, bevel=0.04)
    k.add(name + "_eave", k.box(w + 0.6, d + 0.6, 0.35), trim, (0, 0, h + 0.17), parent=g, bevel=0.05)
    if roof == "gable":
        k.add(name + "_roof", gable(k, w + 1.2, d + 1.6, 4.0), roof_mat, (0, 0, h + 0.3), parent=g, bevel=0.05)
    elif roof == "hip":
        k.add(name + "_roof", hip(k, w + 1.4, d + 1.4, 3.6), roof_mat, (0, 0, h + 0.3), parent=g, bevel=0.05)
    else:
        k.add(name + "_roof", k.box(w + 1.0, d + 1.0, 0.5), roof_mat, (0, 0, h + 0.55), parent=g, bevel=0.08)
    return g


def tree(k, name, x, y, s=1.0, kind="ball"):
    trunk = k.mat("st_trunk", "#7a4f2e", 0.8)
    k.add(name + "_trunk", k.cyl(0.45 * s, 4.5 * s, 12), trunk, (x, y, 2.25 * s), bevel=0.05)
    if kind == "ball":
        k.add(name + "_leaf", k.ball(2.8 * s, 1, 1, 1.05), k.mat_tex("st_leaf", "noise", "#2f8a2f", "#5cc23e", 0.9), (x, y, 6.3 * s), smooth=True)
    else:
        m = k.mat_tex("st_pine", "noise", "#1f6b3a", "#3c9a4f", 0.9)
        k.add(name + "_cone1", k.cone(2.8 * s, 4.0 * s, 10), m, (x, y, 5.2 * s), bevel=0.05)
        k.add(name + "_cone2", k.cone(2.1 * s, 3.4 * s, 10), m, (x, y, 7.6 * s), bevel=0.05)


def lamp_post(k, name, x, y, arm_dir):
    pole = k.mat("st_pole", "#2d3a4a", 0.4)
    k.add(name + "_pole", k.cyl(0.2, 9.0, 12), pole, (x, y, 4.75))
    k.add(name + "_arm", k.box(abs(arm_dir) * 2.2 + 0.3, 0.3, 0.3), pole, (x + arm_dir * 1.0, y, 9.15))
    k.add(name + "_head", k.box(1.2, 0.9, 0.4), pole, (x + arm_dir * 2.0, y, 9.0), bevel=0.06)
    k.add(name + "_bulb", k.box(0.9, 0.6, 0.15), k.mat("st_bulb", "#fff2c0", 0.2, emit=8.0), (x + arm_dir * 2.0, y, 8.75))
    k.point_light(name + "_light", (x + arm_dir * 2.0, y, 8.2), energy=900, color="#ffd89a", radius=0.4)


def mailbox(k, name, x, y, yaw, color):
    k.add(name + "_post", k.box(0.3, 0.3, 3.0), k.mat("st_mbpost", "#6a4a32", 0.8), (x, y, 1.5))
    k.add(name + "_box", k.box(1.2, 0.8, 0.8), k.mat("st_mb_" + color, color, 0.4), (x, y, 3.3), rot=(0, 0, yaw), bevel=0.15)
    k.add(name + "_flag", k.box(0.08, 0.3, 0.6), k.mat("st_mbflag", "#e23b3b", 0.5), (x + 0.45, y + 0.3, 3.6), rot=(0, 0, yaw))


def fence(k, name, x, y0, y1, color="#fbf7ee"):
    """Picket fence along Y at x from y0 to y1 (posts + 2 rails)."""
    m = k.mat("st_fence", color, 0.6)
    L = abs(y1 - y0)
    n = max(2, int(L / 2.0) + 1)
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        k.add(name + "_pk", k.box(0.25, 0.5, 2.2), m, (x, y, 1.1), bevel=0.06)
    for z in (0.7, 1.6):
        k.add(name + "_rail", k.box(0.2, L, 0.25), m, (x, (y0 + y1) / 2, z))


def taxi(k):
    g = k.group("taxi", (-3.0, -30.0, 0), (0, 0, 0))
    yel = k.mat("st_taxi_yellow", "#ffc61a", 0.35)
    blk = k.mat("st_taxi_black", "#1b1b1f", 0.5)
    glass = k.mat("st_taxi_glass", "#2c3e55", 0.15)
    chk = k.mat_tex("st_taxi_check", "checker", "#111111", "#f5f5f5", 2.0, plane="yz", rough=0.5)
    k.add("taxi_body", k.box(5.4, 11.0, 2.0), yel, (0, 0, 1.9), parent=g, bevel=0.3)
    k.add("taxi_cabin", k.box(4.8, 6.0, 1.9), yel, (0, 0.6, 3.75), parent=g, bevel=0.25)
    k.add("taxi_wind_f", k.box(4.3, 0.2, 1.4), glass, (0, -2.45, 3.75), rot=(-12, 0, 0), parent=g)
    k.add("taxi_wind_b", k.box(4.3, 0.2, 1.4), glass, (0, 3.65, 3.75), rot=(12, 0, 0), parent=g)
    k.add("taxi_wind_s", k.box(4.95, 5.0, 1.3), glass, (0, 0.6, 3.8), parent=g)
    k.add("taxi_stripe", k.box(5.5, 10.0, 0.45), chk, (0, 0, 2.2), parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add("taxi_wheel", k.cyl(1.05, 0.9, 20), blk, (sx * 2.5, sy * 3.5, 1.05), rot=(0, 90, 0), parent=g, bevel=0.15)
    k.add("taxi_bump_f", k.box(5.6, 0.6, 0.6), blk, (0, -5.6, 1.2), parent=g, bevel=0.15)
    k.add("taxi_bump_b", k.box(5.6, 0.6, 0.6), blk, (0, 5.6, 1.2), parent=g, bevel=0.15)
    for sx in (-1, 1):
        k.add("taxi_head", k.box(1.0, 0.2, 0.55), k.mat("st_headlight", "#fff8d8", 0.2, emit=4.0), (sx * 1.9, -5.52, 2.1), parent=g, bevel=0.05)
        k.add("taxi_tail", k.box(0.9, 0.2, 0.5), k.mat("st_taillight", "#ff2a2a", 0.3, emit=2.0), (sx * 2.0, 5.52, 2.1), parent=g, bevel=0.05)
    k.add("taxi_sign", k.box(2.6, 1.0, 0.9), k.mat("st_taxi_sign", "#fff4d0", 0.3, emit=0.8), (0, 0.6, 5.15), parent=g, bevel=0.12)
    for rz, off in ((90, (1.33, 0.6)), (-90, (-1.33, 0.6))):
        x, y = off
        k.text("TAXI", 0.62 if rz == 0 else 0.55, "#1b1b1f", (x, y, 5.12), rot=(90, 0, rz), parent=g, extrude=0.03, name="taxi_txt")
    return g


# ------------------------------------------------------------------ build
def build(k):
    rnd = random.Random(7)
    # ground, road, kerbs, sidewalks
    k.add("ground", k.box(220, 220, 0.2), k.mat_tex("st_grass", "noise", "#3f8f34", "#6fc24a", 0.35), (0, 0, -0.1))
    k.add("road", k.box(ROAD_HW * 2, 220, 0.1), k.mat_tex("st_asphalt", "noise", "#3a3d44", "#4b4f57", 1.5, rough=0.9), (0, 0, -0.03))
    for i in range(16):
        y = -105 + i * 14
        if abs(y + 74) < 4:
            continue
        k.add("dash", k.box(0.4, 4.0, 0.06), k.mat("st_line", "#ffd23f", 0.5), (0, y, 0.02))
    for sx in (-1, 1):
        k.add("kerb", k.box(0.5, 220, 0.32), k.mat("st_kerb", "#d8d4cc", 0.8), (sx * (ROAD_HW + 0.25), 0, 0.12), bevel=0.06)
        k.add("walk", k.box(WALK_OUT - WALK_IN, 220, 0.3), k.mat_tex("st_walk", "checker", "#b9b4ac", "#cfcac2", 0.28, plane="xy", rough=0.85),
              (sx * (WALK_IN + WALK_OUT) / 2, 0, 0.12))
        k.add("edge", k.box(0.3, 220, 0.22), k.mat("st_edge", "#8f8a82", 0.85), (sx * (WALK_OUT + 0.15), 0, 0.09))

    trim = k.mat("st_trim_white", "#fbf7ee", 0.5)
    # JUNO: blue siding, red gable roof, on the west side facing +X
    juno_wall = k.mat_tex("st_juno_wall", "planks", "#4aa3e8", "#3f95dc", 1.0, plane="xz", c3="#2d6fa8")
    juno_rooms = {
        "side": ("planks", "#4aa3e8", "#3f95dc", 1.0, "yz", "#2d6fa8"),
        "ceil": k.mat("st_juno_ceil", "#f6e7c8", 0.8),
        "wall": k.mat_tex("st_juno_room", "stripes", "#f5c97a", "#eab15e", 1.2, plane="yz"),
        "floor": k.mat_tex("st_juno_floor", "planks", "#b98552", "#a87646", 1.0, plane="xy", c3="#6e4a2a"),
        "pic": k.mat("st_juno_pic", "#5fc0ff", 0.5),
        "curtain": k.mat("st_juno_curtain", "#e2463c", 0.8),
    }
    _, lamp_juno = main_house(k, "juno", -HOUSE_CX, 0, 90, juno_wall, None, trim,
                              ("#e2463c", "#cf3a31", "#8a2520"), juno_rooms, "#ffcf8a")
    k.add("juno_roof", gable(k, HW + 1.4, HD + 1.8, 5.0), k.mat_tex("st_roof_red", "brick", "#d8352a", "#c22d24", 1.6, plane="xz", c3="#8f1f19"),
          (-HOUSE_CX, 0, 8.3), rot=(0, 0, 90), bevel=0.06)
    k.add("juno_chim", k.box(1.4, 1.4, 4.0), k.mat_tex("st_brick", "brick", "#b5523c", "#9c4331", 1.4), (-HOUSE_CX + 2.5, -3.5, 10.5), bevel=0.05)
    # BEA: salmon brick, flat roof with a parapet, east side facing -X
    bea_wall = k.mat_tex("st_bea_wall", "brick", "#ef7a55", "#e06a47", 1.4, plane="xz", c3="#f6e2d2")
    bea_rooms = {
        "side": ("brick", "#ef7a55", "#e06a47", 1.4, "yz", "#f6e2d2"),
        "ceil": k.mat("st_bea_ceil", "#fbeedd", 0.8),
        "wall": k.mat_tex("st_bea_room", "stripes", "#f7d9e8", "#efc2d8", 1.2, plane="yz"),
        "floor": k.mat_tex("st_bea_floor", "planks", "#c9945e", "#b5834f", 1.0, plane="xy", c3="#7a5232"),
        "pic": k.mat("st_bea_pic", "#ffd23f", 0.5),
        "curtain": k.mat("st_bea_curtain", "#7a4fd0", 0.8),
    }
    _, lamp_bea = main_house(k, "bea", HOUSE_CX, 0, -90, bea_wall, None, trim,
                             ("#2fae8f", "#27a083", "#1c6e5a"), bea_rooms, "#ffc88a")
    k.add("bea_roof", hip(k, HW + 1.6, HD + 1.6, 4.4), k.mat_tex("st_roof_teal", "brick", "#227a8c", "#1d6c7c", 1.6, plane="xz", c3="#134a55"),
          (HOUSE_CX, 0, 8.3), rot=(0, 0, 90), bevel=0.06)

    # front paths, fences, mailboxes, flower beds for the two main houses
    path_m = k.mat_tex("st_path", "checker", "#d9c6a5", "#c7b28f", 0.5, plane="xy")
    soil = k.mat("st_soil", "#6b4a2f", 0.95)
    flower_cols = ["#ff4f7a", "#ffd23f", "#ff8a2a", "#ffffff", "#b25cff"]
    for sx, door_y, mb in ((-1, -3.2, "#3f6fd8"), (1, 3.2, "#e2463c")):
        k.add("path", k.box(15 - WALK_OUT - 1.4, 2.6, 0.12), path_m, (sx * (WALK_OUT + (15 - WALK_OUT - 1.4) / 2), door_y, 0.06))
        fence(k, "fence", sx * (WALK_OUT + 0.6), door_y - 1.8, door_y - 1.8 - 6.5)
        fence(k, "fence", sx * (WALK_OUT + 0.6), door_y + 1.8, door_y + 1.8 + 6.5)
        mailbox(k, "mbox", sx * (WALK_OUT - 0.5), door_y + sx * 2.4, 0, mb)
        # flower bed along the front wall (under the window side)
        bed_y = -sx * 2.5
        k.add("bed", k.box(1.6, 5.4, 0.25), soil, (sx * 14.0, bed_y, 0.12), bevel=0.05)
        for i in range(4):
            yy = bed_y - 1.8 + i * 1.2
            k.add("flower", k.ball(0.38), k.mat("st_flc%d" % (i % 5), flower_cols[i % 5], 0.6), (sx * 14.0 + rnd.uniform(-0.3, 0.3), yy, 0.55), smooth=True)

    # filler houses
    fillers = [
        (-1, -26, 11, 9, 7, ("planks", "#7fd38a", "#6cc47a"), "#c0392b", "hip"),
        (-1, -50, 12, 10, 7.5, ("brick", "#f2e2b8", "#e8d4a2"), "#5b4bb5", "gable"),
        (-1, 26, 11, 9, 7, ("planks", "#c49be8", "#b78bdd"), "#2f4f8f", "gable"),
        (-1, 50, 12, 10, 7.5, ("brick", "#e8a34f", "#dc9542"), "#3a3a48", "hip"),
        (1, -26, 11, 9, 7, ("planks", "#ffe07a", "#f5d266"), "#2f7d4f", "gable"),
        (1, -50, 12, 10, 7, ("brick", "#9fd7ef", "#8ccbe6"), "#c0392b", "flat"),
        (1, 26, 11, 9, 7, ("brick", "#e88fb0", "#dc7fa2"), "#3a3a48", "hip"),
        (1, 50, 12, 10, 7.5, ("planks", "#f7f2e6", "#ebe4d2"), "#2f6fb5", "gable"),
        (-1, 74, 12, 10, 7, ("planks", "#ff9f6b", "#f39060"), "#2f4f8f", "gable"),
        (1, 74, 12, 10, 7, ("planks", "#a8e06b", "#98d45c"), "#7a3f2a", "hip"),
    ]
    for i, (sx, y, w, d, h, (kind, c1, c2), roofc, roof) in enumerate(fillers):
        wm = k.mat_tex("st_fill_wall%d" % i, kind, c1, c2, 1.4 if kind == "brick" else 1.0, plane="xz",
                       c3="#f2ece2" if kind == "brick" else "#8a8a8a")
        rm = k.mat_tex("st_fill_roof%d" % i, "brick", roofc, roofc, 1.6, plane="xz", c3="#222222")
        filler_house(k, "house%d" % i, sx * (15 + d / 2), y, -90 * sx, w, d, h, wm, rm, roof)

    # trees
    for i, (x, y, s, kind) in enumerate([(-12.5, 17, 1.0, "ball"), (12.8, -17, 1.05, "ball"), (-12.5, -38, 0.95, "pine"),
                                          (12.5, 38, 1.0, "ball"), (-12.5, 38, 1.1, "pine"), (12.5, -38, 1.0, "pine"),
                                          (-13, 62, 1.0, "ball"), (13, 62, 1.0, "pine"), (-13, -62, 1.1, "ball"), (13, -62, 1.0, "ball"),
                                          (-30, 14, 1.3, "ball"), (30, -14, 1.3, "ball")]):
        tree(k, "tree%d" % i, x, y, s, kind)

    # lamp posts (arm reaches over the road)
    for i, (x, y) in enumerate([(-9.6, -16), (9.6, 16), (9.6, -44), (-9.6, 44)]):
        lamp_post(k, "lamp%d" % i, x, y, 1 if x < 0 else -1)

    # the sign: "YOU GET ONE." on the west sidewalk, facing the road (+X)
    sx_, sy_ = -9.2, -20.0
    k.add("sign_post", k.cyl(0.18, 7.0, 12), k.mat("st_signpost", "#8f969e", 0.3), (sx_, sy_, 3.5))
    k.add("sign_back", k.box(0.25, 5.6, 3.6), k.mat("st_signback", "#20242b", 0.5), (sx_ + 0.02, sy_, 6.0), bevel=0.15)
    k.add("sign_plate", k.box(0.2, 5.2, 3.2), k.mat("st_signplate", "#ffd400", 0.45), (sx_ + 0.12, sy_, 6.0), bevel=0.12)
    k.text("YOU GET\nONE.", 1.25, "#111111", (sx_ + 0.24, sy_, 6.05), rot=(90, 0, 90), extrude=0.04, line=0.9, name="sign_text")

    # grass tufts + extra flowers on the lawns (ground detail)
    tuft = k.mat("st_tuft", "#4fae3a", 0.8)
    for i in range(22):
        sx = rnd.choice((-1, 1))
        x = sx * rnd.uniform(WALK_OUT + 0.6, 14.5)
        y = rnd.uniform(-70, 12)
        if abs(y) < 9 and abs(abs(x) - 14) < 1.2:
            continue
        k.add("tuft", k.cone(0.28, 0.75, 5), tuft, (x, y, 0.37), rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(0, 90)))
    for i in range(10):
        sx = rnd.choice((-1, 1))
        k.add("lflower", k.ball(0.3), k.mat("st_flc%d" % (i % 5), flower_cols[i % 5], 0.6),
              (sx * rnd.uniform(WALK_OUT + 0.8, 14.5), rnd.uniform(-60, 30), 0.3), smooth=True)
    # zebra crossing + manhole covers (road detail near the wide-shot camera)
    zebra = k.mat("st_zebra", "#f4f1e8", 0.7)
    for i in range(6):
        k.add("zebra", k.box(1.2, 4.0, 0.05), zebra, (-5.0 + i * 2.0, -74.0, 0.02))
    for y in (-60,):
        k.add("manhole", k.cyl(0.9, 0.05, 20), k.mat("st_manhole", "#5b5e66", 0.6), (2.6, y, 0.03))
    # a fire hydrant + bench for street dressing
    k.add("hydrant", k.cyl(0.4, 1.4, 12), k.mat("st_hydrant", "#e2302a", 0.4), (8.0, -32, 0.95), bevel=0.08)

    taxi_g = taxi(k)

    J, B = (-HOUSE_CX, 0), (HOUSE_CX, 0)
    # window marks: room centre behind the windows (house local (2.5, -3.2))
    juno_in = (-HOUSE_CX + 3.2, 2.5, 90, ROOM_Z)
    bea_in = (HOUSE_CX - 3.2, -2.5, -90, ROOM_Z)
    views = {
        "wide": dict(cam=(3.0, -86, 8.5), look=(1.5, -40, 3.0), lens=30, light="day",
                     marks={"p1": (7.4, -66, -10), "p2": (-6.9, -54, 15), "p3": (7.4, -45, 200)}),
        "person": dict(cam=(-0.6, -5.0, 3.7), look=(8.4, -5.0, 3.7), lens=50, fstop=2.0, light="day",
                       marks={"a": (8.4, -5.0, -90)}),
        "sign": dict(cam=(1.6, -23.0, 4.0), look=(-9.0, -20.0, 5.1), lens=35, light="day", marks={}),
        "speaker": dict(cam=(13.0, -8.6, 1.1), look=(8.0, -8.0, 5.0), lens=24, light="day",
                        marks={"a": (8.0, -8.0, 95)}),
        "taxi": dict(cam=(-5.0, -57, 3.6), look=(-5.0, -38, 3.0), lens=32, light="day",
                     marks={"a": (-7.6, -43, 10)}, poses={"a": "hail"}),
        "two_houses": dict(cam=(0, 21, 25), look=(0, -1, 1), lens=13, light="day",
                           marks={"juno": (-12.6, -3.2, 140), "bea": (12.6, 3.2, -140)}),
        "bea_door": dict(cam=(2.5, 1.0, 4.0), look=(12.6, 3.0, 3.8), lens=35, light="day",
                         marks={"bea": (12.4, 2.2, -80)}),
        "juno_window": dict(cam=(-5.5, 2.5, 4.8), look=(-15.5, 2.5, 4.6), lens=35, light="night",
                            marks={"juno": juno_in}),
        "bea_window": dict(cam=(5.5, -2.5, 4.8), look=(15.5, -2.5, 4.6), lens=35, light="night",
                           marks={"bea": bea_in}),
        "night_wide": dict(cam=(-19.2, 2.2, 5.0), look=(15.0, -2.5, -3.0), lens=22, light="night", marks={}),
    }
    return {
        "views": views,
        "props": {"taxi": taxi_g, "lamp_juno": lamp_juno, "lamp_bea": lamp_bea},
        "anchors": {"taxi_from": (-3.0, 15.0, 0.0, 0.0), "taxi_to": (-3.0, -75.0, 0.0, 0.0)},
    }
