"""Ready-made set pieces: houses, trees, street furniture, a car, and the mesh helpers behind them.

    import pieces as P          (inside a set module; the engine folder is on the path)
    P.house(k, "h1", x, y, yaw, 10, 8, 7, wall_material, roof_material, roof="gable")
    P.tree(k, "t1", x, y, 1.0, "ball")       P.lamp_post(k, "l1", x, y, arm_dir=-1)
    P.fence(k, "f1", x, y0, y1)              P.mailbox(k, "m1", x, y, yaw, "#3f6fd8")
    P.car(k, "taxi", body="#ffc61a", sign="TAXI", checker=True)

Everything is plain boxes, cylinders and balls with a small bevel: the look of the style. Sizes are in units (a
character is 5.2 tall). Copy a piece into your set module and change it when you need a variation; add new pieces
here when two films need them.
"""
import math
import random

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
def house(k, name, cx, cy, yaw, w, d, h, wall_mat, roof_mat, roof="gable", door_col="#7a3f2a"):
    """A simple house facing local -Y (yaw turns it): body, door, one lit window, eave, roof (gable | hip | flat).
    wall_mat / roof_mat are materials (k.mat or k.mat_tex). Returns its group."""
    g = k.group(name, (cx, cy, 0), (0, 0, yaw))
    fy = -d / 2
    k.add(name + "_body", obox(k, w, d, h, 0, 0, h / 2), wall_mat, parent=g, bevel=0.06)
    trim = k.mat("pc_trim_white", "#fbf7ee", 0.5)
    glass = k.mat("pc_glass_warm", "#ffe6a3", 0.2, emit=1.2)
    k.add(name + "_door", k.box(1.8, 0.2, 3.8), k.mat("pc_door_" + door_col, door_col, 0.6), (-w / 4, fy - 0.05, 2.3), parent=g, bevel=0.04)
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
    trunk = k.mat("pc_trunk", "#7a4f2e", 0.8)
    k.add(name + "_trunk", k.cyl(0.45 * s, 4.5 * s, 12), trunk, (x, y, 2.25 * s), bevel=0.05)
    if kind == "ball":
        k.add(name + "_leaf", k.ball(2.8 * s, 1, 1, 1.05), k.mat_tex("pc_leaf", "noise", "#2f8a2f", "#5cc23e", 0.9), (x, y, 6.3 * s), smooth=True)
    else:
        m = k.mat_tex("pc_pine", "noise", "#1f6b3a", "#3c9a4f", 0.9)
        k.add(name + "_cone1", k.cone(2.8 * s, 4.0 * s, 10), m, (x, y, 5.2 * s), bevel=0.05)
        k.add(name + "_cone2", k.cone(2.1 * s, 3.4 * s, 10), m, (x, y, 7.6 * s), bevel=0.05)


def lamp_post(k, name, x, y, arm_dir):
    pole = k.mat("pc_pole", "#2d3a4a", 0.4)
    k.add(name + "_pole", k.cyl(0.2, 9.0, 12), pole, (x, y, 4.75))
    k.add(name + "_arm", k.box(abs(arm_dir) * 2.2 + 0.3, 0.3, 0.3), pole, (x + arm_dir * 1.0, y, 9.15))
    k.add(name + "_head", k.box(1.2, 0.9, 0.4), pole, (x + arm_dir * 2.0, y, 9.0), bevel=0.06)
    k.add(name + "_bulb", k.box(0.9, 0.6, 0.15), k.mat("pc_bulb", "#fff2c0", 0.2, emit=8.0), (x + arm_dir * 2.0, y, 8.75))
    k.point_light(name + "_light", (x + arm_dir * 2.0, y, 8.2), energy=900, color="#ffd89a", radius=0.4)


def mailbox(k, name, x, y, yaw, color):
    k.add(name + "_post", k.box(0.3, 0.3, 3.0), k.mat("pc_mbpost", "#6a4a32", 0.8), (x, y, 1.5))
    k.add(name + "_box", k.box(1.2, 0.8, 0.8), k.mat("pc_mb_" + color, color, 0.4), (x, y, 3.3), rot=(0, 0, yaw), bevel=0.15)
    k.add(name + "_flag", k.box(0.08, 0.3, 0.6), k.mat("pc_mbflag", "#e23b3b", 0.5), (x + 0.45, y + 0.3, 3.6), rot=(0, 0, yaw))


def fence(k, name, x, y0, y1, color="#fbf7ee"):
    """Picket fence along Y at x from y0 to y1 (posts + 2 rails)."""
    m = k.mat("pc_fence", color, 0.6)
    L = abs(y1 - y0)
    n = max(2, int(L / 2.0) + 1)
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        k.add(name + "_pk", k.box(0.25, 0.5, 2.2), m, (x, y, 1.1), bevel=0.06)
    for z in (0.7, 1.6):
        k.add(name + "_rail", k.box(0.2, L, 0.25), m, (x, (y0 + y1) / 2, z))


def car(k, name="car", body="#ffc61a", sign=None, checker=False, at=(0, 0, 0)):
    """A boxy car driving along -Y (rotate the returned group to turn it). sign="TAXI" adds a lit roof sign with
    that word; checker=True adds a checker stripe. Returns its group (move it with a shot's fx="move")."""
    g = k.group(name, at, (0, 0, 0))
    yel = k.mat("pc_car_" + body, body, 0.35)
    blk = k.mat("pc_taxi_black", "#1b1b1f", 0.5)
    glass = k.mat("pc_taxi_glass", "#2c3e55", 0.15)
    chk = k.mat_tex("pc_taxi_check", "checker", "#111111", "#f5f5f5", 2.0, plane="yz", rough=0.5)
    k.add(name + "_body", k.box(5.4, 11.0, 2.0), yel, (0, 0, 1.9), parent=g, bevel=0.3)
    k.add(name + "_cabin", k.box(4.8, 6.0, 1.9), yel, (0, 0.6, 3.75), parent=g, bevel=0.25)
    k.add(name + "_wind_f", k.box(4.3, 0.2, 1.4), glass, (0, -2.45, 3.75), rot=(-12, 0, 0), parent=g)
    k.add(name + "_wind_b", k.box(4.3, 0.2, 1.4), glass, (0, 3.65, 3.75), rot=(12, 0, 0), parent=g)
    k.add(name + "_wind_s", k.box(4.95, 5.0, 1.3), glass, (0, 0.6, 3.8), parent=g)
    if checker:
        k.add(name + "_stripe", k.box(5.5, 10.0, 0.45), chk, (0, 0, 2.2), parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.add(name + "_wheel", k.cyl(1.05, 0.9, 20), blk, (sx * 2.5, sy * 3.5, 1.05), rot=(0, 90, 0), parent=g, bevel=0.15)
    k.add(name + "_bump_f", k.box(5.6, 0.6, 0.6), blk, (0, -5.6, 1.2), parent=g, bevel=0.15)
    k.add(name + "_bump_b", k.box(5.6, 0.6, 0.6), blk, (0, 5.6, 1.2), parent=g, bevel=0.15)
    for sx in (-1, 1):
        k.add(name + "_head", k.box(1.0, 0.2, 0.55), k.mat("pc_headlight", "#fff8d8", 0.2, emit=4.0), (sx * 1.9, -5.52, 2.1), parent=g, bevel=0.05)
        k.add(name + "_tail", k.box(0.9, 0.2, 0.5), k.mat("pc_taillight", "#ff2a2a", 0.3, emit=2.0), (sx * 2.0, 5.52, 2.1), parent=g, bevel=0.05)
    if sign:
        k.add(name + "_sign", k.box(2.6, 1.0, 0.9), k.mat("pc_taxi_sign", "#fff4d0", 0.3, emit=0.8), (0, 0.6, 5.15), parent=g, bevel=0.12)
        for rz, off in ((90, (1.33, 0.6)), (-90, (-1.33, 0.6))):
            x, y = off
            k.text(sign, 0.62 if rz == 0 else 0.55, "#1b1b1f", (x, y, 5.12), rot=(90, 0, rz), parent=g, extrude=0.03, name=name + "_txt")
    return g
