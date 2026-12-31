"""Avatar rig, poses, faces, hair and clothing for the block characters.

Imported at the bottom of kit.py, so everything is also reachable as kit.Avatar, kit.POSES, ...
An avatar is 5.2 units tall, feet at z=0, faces -Y at yaw 0. All angles are DEGREES.

Body (classic 6-part block body, body-space coordinates, body origin = hip height z=2):
  torso 2 wide x 1 deep x 2 tall (z 0..2), arms and legs 1 x 1 x 2, head a bevelled cylinder.
  Arm tops are level with the torso top and hang flush against the torso sides.

Arm rig: one pivot per arm at (+-1.25, 0, 1.75), i.e. a quarter unit in from the arm's top inner
edge, rotation order YXZ: first the sideways lift (about Y), then the forward swing (about X).
The top edges of the sleeve are rounded with radius 0.25 about that pivot, so for any lift in
0..90 and any forward angle the arm stays in its own slab |x| >= 1 beside the torso and head.
set_pose clamps lift to 0..90; raise an arm "straight up" with forward ~170..180 (+ a little lift).
Leg rig: pivot 0.5 below the torso bottom, legs have a half-round top, so swings of +-90 never
reach into the torso. Hair and head details stay inside |x| < 0.95 so raised arms clear them.

look keys (all optional):
  skin, shirt, pants, shoes, hair      '#rrggbb' colours (shirt = top colour, pants = bottom colour)
  style    hair: short | messy | quiff | spiky | curly | side | bob | bun | hood | cap | ballcap | bald | none
  top      hoodie | sweater | cardigan | tee | shirt | jacket | uniform | raincoat
  bottom   jeans | trousers | shorts
  fabric   override the top fabric: knit | cotton | plaid | denim | twill | rain | camo
  camo     True: camouflage trousers too (the top takes fabric="camo")
  sleeves  sleeve colour, stripes  second colour -> horizontal stripes on the top
  inner    colour of the tee under a jacket / shirt under a cardigan
  accent   drawstrings, toggles, plaid line colour      sole   shoe sole colour
  hat      cap colour (cap/ballcap; default: hair colour for 'cap')   hood  hood colour
  belt     belt colour                                  ears   True/False (default by style)
  acc      list from glasses | mustache                 scale  default 1
"""
import math
import random
from math import radians

import bmesh
import bpy
from mathutils import Matrix, Vector

from kit import *  # noqa: F401,F403  (shapes, materials, text, group, add, ...)
from kit import _ctx, _bsdf  # noqa: F401
from kit import FACES_DIR, collection, group, lin, mat

# ------------------------------------------------------------------ poses
# arm = (forward, sideways-lift) per arm; leg = forward swing; head = (nod down, tilt, turn)
# forward 180 = arm straight up beside the head. lift 0..90 (clamped), 90 = arm horizontal sideways.
POSES = {
    "stand":      {},
    "wave":       {"arm_r": (166, 36)},                                   # film adds +-15 lift
    "arms_up":    {"arm_l": (172, 22), "arm_r": (172, 22)},               # film 'wave2' adds +-14
    "shock":      {"arm_l": (142, 44), "arm_r": (142, 44), "lean": -6},
    "panic":      {"arm_l": (176, 38), "arm_r": (176, 38), "head": (-8, 0, 0)},
    "point":      {"arm_r": (86, 3)},
    "hail":       {"arm_r": (174, 16), "lean": -4},
    "hold":       {"arm_l": (66, 0), "arm_r": (66, 0)},
    "hold_up":    {"arm_l": (148, 2), "arm_r": (148, 2)},
    "torch":      {"arm_r": (92, 0)},
    "slump":      {"lean": 10, "head": (16, 0, 0), "arm_l": (8, 2), "arm_r": (8, 2)},
    "inhale":     {"lean": -14, "arm_l": (-26, 34), "arm_r": (-26, 34), "head": (-16, 0, 0)},
    "shout":      {"lean": 16, "arm_l": (-38, 26), "arm_r": (-38, 26), "head": (-6, 0, 0)},
    "pant":       {"lean": 32, "arm_l": (30, 6), "arm_r": (30, 6), "head": (14, 0, 0)},
    "stamp_up":   {"arm_r": (158, 4)},
    "stamp_down": {"arm_r": (78, 0), "lean": 8},      # stops with the rubber on the page, not through it
    "sit":        {"leg_l": 90, "leg_r": 90, "dz": -0.5},
    "write":      {"leg_l": 90, "leg_r": 90, "dz": -0.5, "arm_r": (62, 0), "lean": 8, "head": (14, 0, 0)},
    "proud":      {"arm_l": (0, 22), "arm_r": (0, 22), "lean": -5, "head": (-6, 0, 0)},
    "run":        {"lean": 14},
}
_POSE_DEFAULT = {"arm_l": (0, 4), "arm_r": (0, 4), "leg_l": 0, "leg_r": 0, "lean": 0, "roll": 0, "head": (0, 0, 0), "dz": 0}

R_SH = 0.25          # shoulder rounding radius = pivot inset from the arm's top inner edge
LIFT_MAX = 90.0
LEG_MAX = 90.0
TOPS = ("hoodie", "sweater", "cardigan", "tee", "shirt", "jacket", "uniform", "raincoat")
BOTTOMS = ("jeans", "trousers", "shorts")
STYLES = ("short", "messy", "quiff", "spiky", "curly", "side", "bob", "bun", "hood", "cap", "ballcap", "bald", "none")
_TOP_FABRIC = {"hoodie": "cotton", "sweater": "knit", "cardigan": "knit", "tee": "cotton", "shirt": "plaid",
               "jacket": "twill", "uniform": "twill", "raincoat": "rain"}
_NO_EARS = ("bob", "hood")


def resolve_pose(p):
    """Pose name or dict -> full pose dict."""
    out = dict(_POSE_DEFAULT)
    out.update(POSES[p] if isinstance(p, str) else (p or {}))
    return out


def blend_pose(a, b, t):
    """Blend two full pose dicts, t in 0..1."""
    out = {}
    for k in _POSE_DEFAULT:
        x, y = a[k], b[k]
        out[k] = tuple(u + (v - u) * t for u, v in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return out


# ------------------------------------------------------------------ face
def _face_material(name, skin_hex, face_png):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = _bsdf(m)
    b.inputs["Roughness"].default_value = 0.6
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(sep.outputs["X"], comb.inputs["X"])
    l.new(sep.outputs["Z"], comb.inputs["Y"])
    mp = n.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.inputs["Scale"].default_value = (1 / 1.2, 1 / 1.2, 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    l.new(comb.outputs[0], mp.inputs["Vector"])
    img = n.new("ShaderNodeTexImage")
    img.name = "face"
    img.image = load_face(face_png)
    img.extension = "CLIP"
    l.new(mp.outputs[0], img.inputs["Vector"])
    sepn = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Normal"], sepn.inputs[0])
    front = n.new("ShaderNodeMath")
    front.operation = "LESS_THAN"
    front.inputs[1].default_value = -0.3
    l.new(sepn.outputs["Y"], front.inputs[0])
    fac = n.new("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    l.new(img.outputs["Alpha"], fac.inputs[0])
    l.new(front.outputs[0], fac.inputs[1])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(fac.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value = lin(skin_hex)
    l.new(img.outputs["Color"], mix.inputs[7])
    l.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def load_face(name):
    return bpy.data.images.load(str(FACES_DIR / f"{name}.png"), check_existing=True)


# ------------------------------------------------------------------ shader expression helper
class _S:
    """A float (or colour) socket with arithmetic that creates Math nodes."""
    __slots__ = ("g", "s")

    def __init__(self, g, s):
        self.g, self.s = g, s

    def __add__(a, b): return a.g.math("ADD", a, b)
    def __radd__(a, b): return a.g.math("ADD", b, a)
    def __sub__(a, b): return a.g.math("SUBTRACT", a, b)
    def __rsub__(a, b): return a.g.math("SUBTRACT", b, a)
    def __mul__(a, b): return a.g.math("MULTIPLY", a, b)
    def __rmul__(a, b): return a.g.math("MULTIPLY", b, a)
    def __truediv__(a, b): return a.g.math("DIVIDE", a, b)
    def __neg__(a): return a.g.math("MULTIPLY", a, -1.0)
    def sin(a): return a.g.math("SINE", a)
    def abs(a): return a.g.math("ABSOLUTE", a)
    def fract(a): return a.g.math("FRACT", a)
    def floor(a): return a.g.math("FLOOR", a)
    def sqrt(a): return a.g.math("SQRT", a)
    def exp(a): return a.g.math("EXPONENT", a)
    def pow(a, b): return a.g.math("POWER", a, b)
    def max(a, b): return a.g.math("MAXIMUM", a, b)
    def min(a, b): return a.g.math("MINIMUM", a, b)
    def lt(a, b): return a.g.math("LESS_THAN", a, b)
    def clamp(a): return a.g.math("ADD", a, 0.0, clamp=True)
    def ss(a, lo, hi): return a.g.ss(a, lo, hi)
    def gauss(a, c, w):
        d = (a - c) / w
        return (d * d * -1.0).exp()


class _G:
    def __init__(self, m):
        self.m, self.nt = m, m.node_tree
        self._tc, self._attr, self._sep = None, {}, {}

    def new(self, typ, **kw):
        nd = self.nt.nodes.new(typ)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def put(self, v, sock):
        if isinstance(v, _S):
            self.nt.links.new(v.s, sock)
        elif isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        elif isinstance(v, (tuple, list)):
            v = tuple(v)
            if sock.type == "RGBA" and len(v) == 3:
                v = v + (1.0,)
            sock.default_value = v
        else:
            sock.default_value = float(v)

    def math(self, op, *args, clamp=False):
        nd = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, a in enumerate(args):
            self.put(a, nd.inputs[i])
        return _S(self, nd.outputs[0])

    def tc(self):
        if self._tc is None:
            self._tc = self.new("ShaderNodeTexCoord")
        return self._tc

    def sep(self, out):
        if out not in self._sep:
            s = self.new("ShaderNodeSeparateXYZ")
            self.nt.links.new(self.tc().outputs[out], s.inputs[0])
            self._sep[out] = tuple(_S(self, s.outputs[i]) for i in range(3))
        return self._sep[out]

    obj = property(lambda s: s.sep("Object"))
    gen = property(lambda s: s.sep("Generated"))
    nrm = property(lambda s: s.sep("Normal"))

    def attr(self, name):
        """Per-object custom property (colour list or float) -> (colour, factor)."""
        if name not in self._attr:
            a = self.new("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name)
            self._attr[name] = (_S(self, a.outputs[0]), _S(self, a.outputs[2]))
        return self._attr[name]

    def vec(self, x, y, z):
        c = self.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.put(v, c.inputs[i])
        return _S(self, c.outputs[0])

    def noise(self, vec=None, scale=5.0, detail=2.0, rough=0.5, dist=0.0):
        nd = self.new("ShaderNodeTexNoise")
        self.put(vec if vec is not None else self.tc().outputs["Object"], nd.inputs["Vector"])
        nd.inputs["Scale"].default_value = scale
        nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough
        nd.inputs["Distortion"].default_value = dist
        return _S(self, nd.outputs[0])

    def ss(self, v, lo, hi):
        nd = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(v, nd.inputs[0])
        nd.inputs[1].default_value, nd.inputs[2].default_value = lo, hi
        return _S(self, nd.outputs[0])

    def band(self, v, lo, hi, soft=0.01):
        return (v - lo).ss(0.0, soft) * (hi - v).ss(0.0, soft)

    def line(self, v, c, w, soft=0.006):
        return 1.0 - (v - c).abs().ss(w, w + soft)

    def mix(self, fac, a, b):
        nd = self.new("ShaderNodeMix", data_type="RGBA")
        self.put(fac, nd.inputs[0])
        self.put(a, nd.inputs[6])
        self.put(b, nd.inputs[7])
        return _S(self, nd.outputs[2])

    def cscale(self, c, f):
        nd = self.new("ShaderNodeVectorMath", operation="SCALE")
        self.put(c, nd.inputs[0])
        self.put(f, nd.inputs[3])
        return _S(self, nd.outputs[0])

    def cadd(self, c, k):
        nd = self.new("ShaderNodeVectorMath", operation="ADD")
        self.put(c, nd.inputs[0])
        self.put((k, k, k) if not isinstance(k, (tuple, list, _S)) else k, nd.inputs[1])
        return _S(self, nd.outputs[0])

    def finish(self, col, h=None, strength=0.5, dist=0.02, rough=0.8, sheen=0.0, coat=0.0, metal=0.0, spec=0.5):
        b = _bsdf(self.m)
        self.put(col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        b.inputs["Specular IOR Level"].default_value = spec
        if h is not None:
            bp = self.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = strength
            bp.inputs["Distance"].default_value = dist
            self.put(h, bp.inputs["Height"])
            self.nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if sheen:
            b.inputs["Sheen Weight"].default_value = sheen
            b.inputs["Sheen Roughness"].default_value = 0.4
        if coat:
            b.inputs["Coat Weight"].default_value = coat
            b.inputs["Coat Roughness"].default_value = 0.15


# ------------------------------------------------------------------ fabrics (shared materials, colour from object props)
_STITCH = lin("#d39a45")[:3]


def _folds(g, col, amount=1.0):
    """Large-scale shading: darker toward hems, painted creases at elbows/knees/cuffs and
    diagonal drape lines under the arms on the torso. Returns (colour, fold height)."""
    x, y, z = g.obj
    gx, gy, gz = g.gen
    part = g.attr("part")[1]
    warp = g.noise(scale=1.2, detail=1.0)
    warp2 = g.noise(scale=3.5, detail=2.0)
    lf = (z * 9.0 + warp * 7.0 + warp2 * 3.0).sin().abs().ss(0.72, 1.0) * warp2.ss(0.35, 0.6)
    lm = gz.gauss(0.5, 0.1) * 0.6 + (1.0 - gz.ss(0.02, 0.22)) * 0.55
    tf = ((x.abs() * 1.5 + z * 0.9) * 5.5 + warp * 4.0).sin().abs().ss(0.65, 1.0)
    tm = x.abs().ss(0.3, 0.95) * gz.gauss(0.6, 0.2) + (1.0 - gz.ss(0.02, 0.2)) * 0.5
    fold = (tf * tm + (lf * lm - tf * tm) * part) * amount
    shade = (0.8 + 0.2 * gz.ss(0.0, 0.3)) * (1.0 - 0.22 * fold)
    return g.cscale(col, shade), fold


def _stripes(g, slot, col):
    if slot not in ("top", "sleeve"):
        return col
    x, y, z = g.obj
    on = g.attr("stripe")[1]
    st = 1.0 - ((z / 0.36).fract() - 0.5).abs().ss(0.22, 0.24)
    return g.mix(st * on, col, g.attr("top2")[0])


def _f_knit(g, slot):
    x, y, z = g.obj
    c = g.attr(slot)[0]
    u = x + y
    colw = u / 0.42
    s = colw.fract()
    cable = (colw.floor() * 0.5).fract() * 2.0
    rib = (s * (3 * math.pi)).sin().abs().pow(0.6)
    wv = ((z / 0.34) * (2 * math.pi)).sin() * 0.25
    d1 = (1.0 - (s - 0.5 - wv).abs() / 0.19).clamp()
    d2 = (1.0 - (s - 0.5 + wv).abs() / 0.19).clamp()
    braid = d1.max(d2).pow(0.7)
    gutter = (s - 0.5).abs().ss(0.4, 0.5)
    h = (rib * 0.7 + (braid - rib * 0.7) * cable) * (1.0 - gutter * 0.8)
    st = ((z * 32.0 + ((u * 16.0).fract() - 0.5).abs()).fract() - 0.5).abs() * 2.0
    h = h * 0.78 + st * 0.22
    n = g.noise(scale=40.0, detail=1.0)
    col = g.cscale(c, (0.62 + 0.38 * h) * (0.94 + 0.12 * n))
    col = _stripes(g, slot, col)
    col, fold = _folds(g, col, 0.8)
    g.finish(col, h * 0.9 - fold * 0.5, strength=0.8, dist=0.03, rough=0.95, sheen=0.5)


def _f_rib(g, slot):
    x, y, z = g.obj
    c = g.attr(slot)[0]
    h = ((x + y) * (2 * math.pi * 7.0)).sin().abs().pow(0.6)
    col = g.cscale(c, 0.68 + 0.27 * h)
    col = _stripes(g, slot, col)
    g.finish(col, h, strength=0.8, dist=0.02, rough=0.95, sheen=0.4)


def _f_cotton(g, slot):
    c = g.attr(slot)[0]
    n1 = g.noise(scale=60.0, detail=2.0)
    n2 = g.noise(scale=7.0, detail=4.0, rough=0.6)
    col = g.cscale(c, 0.92 + 0.14 * n1)
    col = _stripes(g, slot, col)
    col, fold = _folds(g, col)
    g.finish(col, n2 * 0.5 + n1 * 0.15 - fold * 0.7, strength=0.45, dist=0.03, rough=0.9, sheen=0.35)


def _f_plaid(g, slot):
    x, y, z = g.obj
    c = g.attr(slot)[0]
    a = g.attr("plaid")[0]
    u = x + y
    bu = ((u / 0.5).fract() - 0.5).abs()
    bz = ((z / 0.5).fract() - 0.5).abs()
    vb = 1.0 - bu.ss(0.15, 0.18)
    hb = 1.0 - bz.ss(0.15, 0.18)
    col = g.mix((vb + hb) * 0.42, c, g.cscale(c, 0.32))
    ln = g.line(bu, 0.34, 0.012).max(g.line(bz, 0.34, 0.012))
    col = g.mix(ln * 0.85, col, a)
    tw = ((u + z) * 70.0).fract()
    n = g.noise(scale=50.0, detail=1.0)
    col = g.cscale(col, 0.93 + 0.1 * tw + 0.05 * n)
    col, fold = _folds(g, col)
    g.finish(col, tw * 0.15 + n * 0.2 - fold * 0.7, strength=0.45, dist=0.03, rough=0.85, sheen=0.2)


def _f_twill(g, slot):
    x, y, z = g.obj
    nx, ny, nz = g.nrm
    c = g.attr(slot)[0]
    u = x + y
    tw = (((u + z) * 40.0).fract() - 0.5).abs() * 2.0
    n = g.noise(scale=30.0, detail=2.0)
    col = g.cscale(c, 0.9 + 0.1 * tw + 0.08 * n)
    crease = g.attr("crease")[1] * g.line(x, 0.0, 0.012, 0.02) * (-ny).ss(0.6, 0.9)
    side = nx.abs().ss(0.6, 0.9) * g.attr("part")[1]
    seam = g.line(y, 0.0, 0.006, 0.01) * side
    col = g.cadd(col, crease * 0.04)
    col = g.mix(seam * 0.5, col, g.cscale(c, 0.5))
    col = _stripes(g, slot, col)
    col, fold = _folds(g, col)
    g.finish(col, tw * 0.15 + n * 0.2 + crease * 0.8 - seam * 0.6 - fold * 0.7, strength=0.5, dist=0.03, rough=0.8, sheen=0.15)


def _f_camo(g, slot):
    """Woodland camouflage: the colour as the base, dark and sand blotches from two noise fields, on twill."""
    x, y, z = g.obj
    c = g.attr(slot)[0]
    u = x + y
    b1 = g.noise(g.vec(x * 1.3, y * 1.3, z * 0.9), scale=1.6, detail=1.5, rough=0.4, dist=0.6).ss(0.53, 0.56)
    b2 = g.noise(g.vec(x * 1.7 + 7.0, y * 1.7, z * 1.2 + 3.0), scale=1.4, detail=1.5, rough=0.4, dist=0.5).ss(0.58, 0.61)
    b3 = g.noise(g.vec(x * 2.4 + 2.0, y * 2.4 + 5.0, z * 1.8), scale=1.5, detail=1.0, rough=0.4, dist=0.4).ss(0.62, 0.65)
    col = g.mix(b1, c, g.cscale(c, 0.45))
    col = g.mix(b2 * 0.95, col, g.cadd(g.cscale(c, 1.15), (0.10, 0.08, 0.03)))
    col = g.mix(b3, col, (0.018, 0.016, 0.012))
    tw = (((u + z) * 40.0).fract() - 0.5).abs() * 2.0
    n = g.noise(scale=30.0, detail=2.0)
    col = g.cscale(col, 0.9 + 0.1 * tw + 0.08 * n)
    col, fold = _folds(g, col)
    g.finish(col, tw * 0.15 + n * 0.2 - fold * 0.7, strength=0.5, dist=0.03, rough=0.85, sheen=0.1)


def _f_denim(g, slot, inside=False):
    x, y, z = g.obj
    nx, ny, nz = g.nrm
    gx, gy, gz = g.gen
    c = g.attr(slot)[0]
    u = x + y
    tw = (((u + z) * 55.0).fract() - 0.5).abs() * 2.0
    slub = g.noise(g.vec(x * 26.0, y * 26.0, z * 2.6), scale=1.0, detail=2.0)
    if inside:
        c = g.cadd(g.cscale(c, 1.45), 0.07)
    dark, lite = g.cscale(c, 0.78), g.cadd(g.cscale(c, 1.28), 0.035)
    col = g.mix(tw * 0.5 + slub * 0.35, dark, lite)
    wear = g.noise(scale=1.7, detail=2.0).ss(0.42, 0.72) * (-ny).ss(0.1, 0.8) * gz.gauss(0.62, 0.22) * g.attr("part")[1]
    col = g.mix(wear * 0.6, col, g.cadd(g.cscale(c, 1.55), 0.06))
    side = nx.abs().ss(0.6, 0.9)
    seam = g.line(y, 0.0, 0.007, 0.01) * side
    dash = (z * 22.0).fract().lt(0.62)
    stitch = g.line(y, 0.035, 0.006, 0.006) * side * dash
    pk = g.attr("pocket")[1]
    front = (-ny).ss(0.15, 0.6)
    dx, dz = x - 0.49, z - 0.36
    d = (dx * dx + dz * dz).sqrt()
    opening = g.line(d, 0.42, 0.01, 0.012) * front * pk
    ps = g.line(d, 0.48, 0.006, 0.006) * front * pk * (z * 22.0 + x * 22.0).fract().lt(0.62)
    back = ny.ss(0.6, 0.9) * pk
    inner = g.band(x, -0.3, 0.26, 0.01) * g.band(z, -0.55, -0.08, 0.01)
    inner2 = g.band(x, -0.27, 0.23, 0.01) * g.band(z, -0.52, -0.11, 0.01)
    bp = (inner - inner2).clamp() * back
    col = g.mix(seam * 0.6 + opening * 0.85, col, g.cscale(c, 0.35))
    col = g.mix((stitch + ps + bp).clamp() * 0.9, col, _STITCH)
    col, fold = _folds(g, col)
    h = tw * 0.25 + slub * 0.2 - seam * 0.7 - opening - fold * 0.8
    g.finish(col, h, strength=0.6, dist=0.03, rough=0.88, sheen=0.1)


def _f_rain(g, slot):
    c = g.attr(slot)[0]
    n = g.noise(scale=2.4, detail=6.0, rough=0.62)
    col = g.cscale(c, 0.94 + 0.1 * n)
    col = _stripes(g, slot, col)
    col, fold = _folds(g, col, 1.0)
    g.finish(col, n * 0.6 - fold * 0.8, strength=0.5, dist=0.03, rough=0.32, coat=0.4)


def _f_leather(g, slot):
    c = g.attr(slot)[0]
    n = g.noise(scale=45.0, detail=3.0)
    w = g.noise(scale=3.0, detail=2.0)
    col = g.cscale(c, 0.9 + 0.12 * n + 0.1 * w)
    g.finish(col, n * 0.3, strength=0.3, dist=0.01, rough=0.42, spec=0.6)


def _f_sole(g, slot):
    x, y, z = g.obj
    c = g.attr(slot)[0]
    grooves = g.line((z * 18.0).fract(), 0.5, 0.06, 0.05)
    g.finish(g.cscale(c, 1.0 - 0.15 * grooves), -grooves, strength=0.4, dist=0.01, rough=0.75)


def _f_plain(g, slot, rough=0.55):
    g.finish(g.attr(slot)[0], None, rough=rough)


def _f_hair(g, slot):
    x, y, z = g.obj
    nx, ny, nz = g.nrm
    c = g.attr(slot)[0]
    ang = g.math("ARCTAN2", x, -y)
    n = g.noise(scale=3.0, detail=2.0)
    st = (ang * 30.0 + n * 5.0 + z * 3.0).sin().abs().pow(0.7)
    fine = (ang * 110.0 + n * 9.0).sin().abs()
    hl = nz.ss(0.3, 0.6) * (1.0 - nz.ss(0.78, 0.96))
    col = g.cscale(c, 0.68 + 0.38 * st + 0.08 * fine)
    col = g.mix(hl * (0.25 + 0.4 * fine * st), col, g.cadd(g.cscale(c, 1.9), 0.06))
    g.finish(col, st * 0.7 + fine * 0.3, strength=0.6, dist=0.025, rough=0.5, sheen=0.25, spec=0.6)


def _f_badge(g, slot):
    x, y, z = g.obj
    txt = g.band(z, 1.62, 1.65, 0.004) * g.band(x, -0.72, -0.4, 0.004) + g.band(z, 1.68, 1.71, 0.004) * g.band(x, -0.72, -0.36, 0.004)
    g.finish(g.mix(txt.clamp(), (0.92, 0.92, 0.9), (0.04, 0.05, 0.12)), None, rough=0.35)


_FABRICS = {"knit": _f_knit, "rib": _f_rib, "cotton": _f_cotton, "plaid": _f_plaid, "twill": _f_twill,
            "denim": _f_denim, "camo": _f_camo, "denim_in": lambda g, s: _f_denim(g, s, inside=True), "rain": _f_rain,
            "leather": _f_leather, "sole": _f_sole, "plain": _f_plain, "skin": _f_plain, "hair": _f_hair,
            "gloss": lambda g, s: _f_plain(g, s, 0.25), "badge": _f_badge}


def _fab(kind, slot):
    """Shared procedural material; colour comes from the object's custom property `slot`."""
    name = f"avf_{kind}_{slot}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    _FABRICS[kind](_G(m), slot)
    return m


def _metal(name, hexcol, rough=0.3):
    m = bpy.data.materials.get("avm_" + name)
    if m:
        return m
    m = mat("avm_" + name, hexcol, rough)
    _bsdf(m).inputs["Metallic"].default_value = 1.0
    return m


# ------------------------------------------------------------------ mesh building
def _box(x0, x1, y0, y1, z0, z1, round_top=0.0, seg=4):
    def build(bm):
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        for v in vs:
            v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
        if round_top:
            es = list({e for v in vs for e in v.link_edges if all(abs(w.co.z - z1) < 1e-6 for w in e.verts)})
            bmesh.ops.bevel(bm, geom=es, offset=round_top, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=False)
    return build


def _rot_to(axis):
    axis = Vector(axis).normalized()
    return axis.to_track_quat("Z", "Y").to_matrix().to_4x4()


def _cyl(r, h, seg=24, at=(0, 0, 0), axis=(0, 0, 1), r2=None):
    M = Matrix.Translation(Vector(at)) @ _rot_to(axis)
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                                            depth=h, matrix=M)


def _ball(r, at=(0, 0, 0), scale=(1, 1, 1), seg=(16, 8), M=None, ico=0):
    S = Matrix.Diagonal((*scale, 1.0))
    T = Matrix.Translation(Vector(at)) @ (M if M is not None else Matrix()) @ S
    if ico:
        return lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=ico, radius=r, matrix=T)
    return lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=r, matrix=T)


def _ring(r_in, r_out, z0, z1, seg=40, at=(0, 0, 0)):
    """Flat tube (collar) around the z axis."""
    def build(bm):
        rows = []
        for r, z in ((r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0)):
            rows.append([bm.verts.new((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + z))
                         for a in (math.tau * i / seg for i in range(seg))])
        for k in range(4):
            A, B = rows[k], rows[(k + 1) % 4]
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((A[i], A[j], B[j], B[i]))
    return build


def _prism_yz(pts, x0, x1):
    """Polygon in the (y, z) plane (counter-clockwise seen from +x) extruded from x0 to x1."""
    def build(bm):
        a = [bm.verts.new((x0, y, z)) for y, z in pts]
        b = [bm.verts.new((x1, y, z)) for y, z in pts]
        bm.faces.new(list(reversed(a)))
        bm.faces.new(b)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return build


def _prism_xz(pts, y0, y1):
    """Polygon in the (x, z) plane (counter-clockwise seen from -y, i.e. from the front) extruded from y0 to y1."""
    def build(bm):
        a = [bm.verts.new((x, y0, z)) for x, z in pts]
        b = [bm.verts.new((x, y1, z)) for x, z in pts]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[j], a[i], b[i], b[j]))
    return build


def _xf(shape, M):
    def build(bm):
        before = set(bm.verts)
        shape(bm)
        bmesh.ops.transform(bm, matrix=M, verts=[v for v in bm.verts if v not in before])
    return build


def _mesh(name, parts, parent=None, loc=(0, 0, 0), bevel=0.0, recalc=True):
    """One object from several (shape, material, smooth) parts."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    mats = []
    for shape, material, smooth in parts:
        before = set(bm.faces)
        shape(bm)
        if material not in mats:
            mats.append(material)
        mi = mats.index(material)
        for f in bm.faces:
            if f not in before:
                f.material_index = mi
                f.smooth = smooth
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    (_ctx["coll"] or bpy.context.scene.collection).objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = loc
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
        mod.limit_method, mod.angle_limit = "ANGLE", radians(40)
    return ob


# ------------------------------------------------------------------ hair shell geometry (head space, head centre = origin)
_LC = math.pi / 2 * 0.16          # arc length of the head's rounded top edge (bevel 0.16)


def _prof(s, t):
    """(rho, z) of the head silhouette offset outward by t, at arc length s from the crown."""
    if s <= 0.44:
        return s, 0.6 + t
    if s <= 0.44 + _LC:
        a = (s - 0.44) / 0.16
        return 0.44 + (0.16 + t) * math.sin(a), 0.44 + (0.16 + t) * math.cos(a)
    return 0.6 + t, 0.44 - (s - 0.44 - _LC)


def _prof_n(s):
    if s <= 0.44:
        return 0.0, 1.0
    if s <= 0.44 + _LC:
        a = (s - 0.44) / 0.16
        return math.sin(a), math.cos(a)
    return 1.0, 0.0


def _arc_to(zb):
    """Arc length from the crown to a hairline at height zb."""
    if zb >= 0.44:
        return 0.44 + 0.16 * math.acos(max(-1.0, min(1.0, (zb - 0.44) / 0.16)))
    return 0.44 + _LC + (0.44 - zb)


def _xyz(th, rho, z):
    return Vector((rho * math.sin(th), -rho * math.cos(th), z))


def _wrap(th):
    return (th + math.pi) % math.tau - math.pi


def _table(tab):
    """[(deg, value), ...] for 0..180, mirrored -> f(theta) with smooth interpolation."""
    def f(th):
        d = abs(math.degrees(_wrap(th)))
        for (a0, v0), (a1, v1) in zip(tab, tab[1:]):
            if d <= a1:
                u = (d - a0) / (a1 - a0)
                u = u * u * (3 - 2 * u)
                return v0 + (v1 - v0) * u
        return tab[-1][1]
    return f


def _saw(u, peak):
    u = u % 1.0
    return u / peak if u < peak else (1.0 - u) / (1.0 - peak)


class _Shell:
    """Hair surface around the head: zb(theta) hairline height, thick(theta, q, s) offset from the head."""

    def __init__(self, zb, thick, nt=96, ns=26, face_clear=0.38):
        def zbc(th):
            z = zb(th)
            if abs(math.degrees(_wrap(th))) < 52:
                z = max(z, face_clear)          # keep brows/eyes clear
            return z
        self.zb, self.thick, self.nt, self.ns = zbc, thick, nt, ns

    def point(self, th, q, extra=0.0):
        S = _arc_to(self.zb(th))
        s = S * q
        t = self.thick(th, q, s) + extra
        rho, z = _prof(s, t)
        nr, nz = _prof_n(s)
        return _xyz(th, rho, z), Vector((nr * math.sin(th), -nr * math.cos(th), nz))

    def shape(self, th0=None, th1=None, q0=0.0):
        def build(bm):
            full = th0 is None
            nt = self.nt
            ths = [math.tau * i / nt for i in range(nt)] if full else [th0 + (th1 - th0) * i / (nt - 1) for i in range(nt)]
            js = range(1, self.ns + 1) if q0 == 0 else range(0, self.ns + 1)
            grid = [[bm.verts.new(self.point(th, q0 + (1 - q0) * j / self.ns)[0]) for j in js] for th in ths]
            pairs = [(i, (i + 1) % nt) for i in range(nt)] if full else [(i, i + 1) for i in range(nt - 1)]
            if full and q0 == 0:
                pole = bm.verts.new((0, 0, 0.6 + self.thick(0.0, 0.0, 0.0)))
                for i, k in pairs:
                    bm.faces.new((pole, grid[i][0], grid[k][0]))
            for i, k in pairs:
                a, b = grid[i], grid[k]
                for j in range(len(a) - 1):
                    bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        return build


def _thick(base, amp=0.0, n=0, twist=0.0, jitter=0.0, rnd=None, edge=0.012, taper=0.8, extra=None, sweep=0.0):
    J = [1.0 + jitter * (rnd.random() * 2 - 1) for _ in range(max(1, n))] if rnd else [1.0] * max(1, n)

    def f(th, q, s):
        b = base(th) if callable(base) else base
        r = 0.0
        if n:
            sw = sweep * math.exp(-(_wrap(th) / 0.9) ** 2) * q * q
            a = (th + twist * q + sw) * n / 2.0
            k = int(math.floor(a / math.pi)) % n
            r = amp * abs(math.sin(a)) ** 0.7 * J[k] * min(1.0, s / 0.2)
        t = b + r
        if extra:
            t += extra(th, q, s)
        tp = 1.0 if q < taper or taper >= 1.0 else max(0.0, 1.0 - (q - taper) / (1.0 - taper))
        tp = tp * tp * (3 - 2 * tp)
        return edge + (t - edge) * tp
    return f


def _locks(zb, length, count, peak=0.5, phase=0.0):
    """Jagged hairline: pointed locks hanging below zb. length may be a function of theta."""
    def f(th):
        L = length(th) if callable(length) else length
        return zb(th) - L * _saw(count * th / math.tau + phase, peak)
    return f


def _clampr(tip, rmax=0.9, front_y=-0.86):
    r = math.hypot(tip.x, tip.y)
    if r > rmax:
        tip.x, tip.y = tip.x * rmax / r, tip.y * rmax / r
    tip.y = max(tip.y, front_y)
    return tip


def _cone_between(base, tip, r, seg=5, flat=1.0, roll=0.0):
    d = tip - base
    L = d.length
    R = d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    M = Matrix.Translation(base + d * 0.5) @ R @ Matrix.Diagonal((1.0, flat, 1.0, 1.0))
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=L, matrix=M)


def _brim(cx, cy, cz, ax, ay, th=0.045, tilt=-10.0, seg=32):
    M = (Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(radians(tilt), 4, "X")
         @ Matrix.Diagonal((ax, ay, 1.0, 1.0)))
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=1.0, radius2=1.0, depth=th, matrix=M)


# ------------------------------------------------------------------ look defaults
def _luma(hexcol):
    r, g, b, _ = lin(hexcol)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _hexmix(a, b, t):
    pa, pb = lin(a), lin(b)
    return tuple(pa[i] + (pb[i] - pa[i]) * t for i in range(3))


def _resolve_look(name, look):
    g = look.get
    rnd = random.Random("look:" + name)
    style = g("style", "short")
    scale = g("scale", 1.0)
    top = g("top")
    if top not in TOPS:
        if g("stripes"):
            top = "tee"
        elif style == "cap":
            top = "uniform"
        elif scale < 0.95:
            top = rnd.choice(["hoodie", "tee", "jacket", "sweater"])
        else:
            top = rnd.choice(["shirt", "sweater", "jacket", "cardigan", "tee"])
    bottom = g("bottom")
    if bottom not in BOTTOMS:
        if top == "uniform":
            bottom = "trousers"
        elif scale <= 0.7:
            bottom = "shorts"
        elif top in ("shirt", "cardigan"):
            bottom = rnd.choice(["trousers", "jeans"])
        else:
            bottom = "jeans"
    shirt = g("shirt", "#d9c9a8")
    shoes = g("shoes", "#2a2a2e")
    hair = g("hair", "#3a2a22")
    return dict(
        style=style, top=top, bottom=bottom, scale=scale,
        fabric=g("fabric") or _TOP_FABRIC[top],
        ears=g("ears", style not in _NO_EARS),
        acc=g("acc", []),
        col=dict(
            skin=lin(g("skin", "#f8c860"))[:3], hair=lin(hair)[:3],
            top=lin(shirt)[:3], sleeve=lin(g("sleeves") or shirt)[:3],
            top2=lin(g("stripes") or "#f3f0e0")[:3], stripe=1.0 if g("stripes") else 0.0,
            inner=lin(g("inner") or ("#dfe7f0" if top == "cardigan" else "#f0eee8"))[:3],
            accent=lin(g("accent") or "#f2f0ea")[:3],
            plaid=lin(g("accent"))[:3] if g("accent") else _hexmix(shirt, "#fff6e0", 0.6),
            bot=lin(g("pants", "#3a3f55"))[:3], shoe=lin(shoes)[:3],
            sole=lin(g("sole") or ("#f2efe8" if _luma(shoes) < 0.45 else "#6a625a"))[:3],
            sock=lin("#eeeeea")[:3], belt=lin(g("belt", "#3a2618"))[:3],
            button=lin(g("button") or ("#f4f0e6" if top == "shirt" else "#3a2a20"))[:3],
            hat=lin(g("hat") or (hair if style == "cap" else "#c0392b"))[:3],
            hood=lin(g("hood") or (shirt if top in ("hoodie", "raincoat", "jacket") else hair))[:3],
            band=lin("#16171d")[:3],
        ),
    )


# ------------------------------------------------------------------ avatar
class Avatar:
    """Classic 6-part block character with clothes and hair. See the module docstring for look keys."""

    B = 0.045

    def __init__(self, name, look, face="happy"):
        self.name, self.look = name, look
        prev_coll, prev_parent = _ctx["coll"], _ctx["parent"]
        self.coll = collection("av_" + name)
        _ctx["parent"] = None
        L = self.L = _resolve_look(name, look)
        top, fabric = L["top"], L["fabric"]
        knitty = top in ("hoodie", "sweater", "cardigan")
        self.M = M = dict(
            top=_fab(fabric, "top"), sleeve=_fab(fabric, "sleeve"),
            rib=_fab("rib", "top"), rib_sleeve=_fab("rib", "sleeve") if knitty else _fab(fabric, "sleeve"),
            inner=_fab("cotton", "inner"), accent=_fab("cotton", "accent"),
            bot=_fab("camo" if look.get("camo") else "denim" if L["bottom"] == "jeans" else "twill", "bot"), bot_in=_fab("denim_in", "bot"),
            skin=_fab("skin", "skin"), shoe=_fab("leather", "shoe"), sole=_fab("sole", "sole"), sock=_fab("rib", "sock"),
            belt=_fab("leather", "belt"), button=_fab("gloss", "button"), hair=_fab("hair", "hair"),
            hat=_fab("twill", "hat"), hood=_fab("cotton" if top != "raincoat" else "rain", "hood"),
            band=_fab("gloss", "band"), badge=_fab("badge", "badge"),
            gold=_metal("gold", "#e0b44c"), silver=_metal("silver", "#c9ccd2", 0.25),
        )
        self.root = group(name)
        self.root.scale = (L["scale"],) * 3
        self.body = group(name + "_body", (0, 0, 2), parent=self.root)
        self.torso = _mesh(name + "_torso", self._torso_parts(), parent=self.body, bevel=self.B)
        self.torso["part"] = 0.0
        self.arm, self.leg = {}, {}
        for key, sx in (("l", -1), ("r", 1)):
            sh = group(f"{name}_shoulder_{key}", (sx * (1 + R_SH), 0, 2 - R_SH), parent=self.body)
            sh.rotation_mode = "YXZ"
            a = _mesh(f"{name}_arm_{key}", self._arm_parts(), parent=sh, bevel=self.B)
            a.scale.x = sx
            a["part"] = 1.0
            self.arm[key] = sh
            hip = group(f"{name}_hip_{key}", (sx * 0.5, 0, -0.5), parent=self.body)
            lg = _mesh(f"{name}_leg_{key}", self._leg_parts(), parent=hip, bevel=self.B)
            lg.scale.x = sx
            lg["part"] = 1.0
            lg["pocket"] = 1.0 if L["bottom"] == "jeans" else 0.0
            lg["crease"] = 1.0 if L["bottom"] == "trousers" else 0.0
            self.leg[key] = hip
        self.hand_r = group(name + "_grip_r", (0.5 - R_SH, -0.1, -1.8), parent=self.arm["r"])
        self.hand_l = group(name + "_grip_l", (-(0.5 - R_SH), -0.1, -1.8), parent=self.arm["l"])
        self.face_mat = _face_material(name + "_face", look.get("skin", "#f8c860"), face)
        hp = [(_cyl(0.6, 1.2, 48), self.face_mat, True)]
        if L["ears"]:
            for sx in (-1, 1):
                hp.append((_ball(1.0, (sx * 0.6, 0.06, -0.03), (0.075, 0.12, 0.165)), M["skin"], True))
        self.head = _mesh(name + "_head", hp, parent=self.body, loc=(0, 0, 2.62), bevel=0.16)
        self.mouth = group(name + "_mouth", (0, -0.62, -0.25), parent=self.head)
        self._hair(L["style"])
        for acc in L["acc"]:
            self._acc(acc)
        for ob in self.coll.objects:
            if ob.type == "MESH":
                for k, v in L["col"].items():
                    ob[k] = list(v) if isinstance(v, tuple) else v
                if "part" not in ob:
                    ob["part"] = 0.0
        self.objects = list(self.coll.objects)
        _ctx["coll"], _ctx["parent"] = prev_coll, prev_parent
        self.set_pose(resolve_pose("stand"))

    # -- clothes ------------------------------------------------------------
    def _torso_parts(self):
        L, M = self.L, self.M
        top, T = L["top"], M["top"]
        P = [(_box(-1, 1, -0.5, 0.5, 0, 2), T, False)]
        W = 1.006                                      # side details never pass x=1.006 (arms hang at x>=1)
        add = P.append

        def waist(h, belt=True):
            add((_box(-W, W, -0.512, 0.512, 0, h), M["bot"], False))
            if belt:
                add((_box(-W, W, -0.528, 0.528, 0.08, 0.22), M["belt"], False))
                add((_box(-0.12, 0.12, -0.55, -0.52, 0.06, 0.24), M["silver"] if top != "uniform" else M["gold"], False))
                for x in (-0.62, 0.62, -0.3, 0.3):
                    add((_box(x - 0.035, x + 0.035, -0.54, -0.51, 0.05, 0.27), M["bot"], False))

        def hood_roll(mt):
            # the hood lies folded behind the neck: a soft back roll plus flattened side lobes
            add((_ball(1.0, (0, 0.36, 2.12), (0.6, 0.26, 0.3), seg=(24, 12)), mt, True))
            add((_cyl(0.2, 0.9, 20, (0, 0.3, 2.08), (1, 0, 0)), mt, True))
            for sx in (-1, 1):
                add((_ball(0.2, (sx * 0.45, 0.3, 2.08)), mt, True))
                add((_ball(1.0, (sx * 0.6, 0.02, 2.05), (0.15, 0.36, 0.12)), mt, True))

        def collar_points(mt, y0=-0.535):
            for sx in (-1, 1):
                pts = [(sx * 0.05, 2.04), (sx * 0.44, 2.04), (sx * 0.2, 1.72)]
                if sx < 0:
                    pts = list(reversed(pts))
                add((_prism_xz(pts, y0, -0.5), mt, False))

        def buttons(xs_zs, mt, r=0.045, y=-0.53):
            for x, z in xs_zs:
                add((_cyl(r, 0.03, 12, (x, y, z), (0, 1, 0)), mt, True))

        def flap(x0, x1, z0, z1, mt, btn=None):
            xm = (x0 + x1) / 2
            pts = [(x0, z1), (x0, z0 + 0.04), (xm, z0), (x1, z0 + 0.04), (x1, z1)]
            if x1 < x0:
                pts = list(reversed(pts))
            add((_prism_xz(list(reversed(pts)), -0.532, -0.51), mt, False))
            if btn:
                buttons([(xm, z0 + 0.06)], btn, 0.035, -0.537)

        if top == "hoodie":
            add((_box(-W, W, -0.525, 0.525, 0, 0.22), M["rib"], False))
            add((_prism_xz([(-0.58, 0.3), (0.58, 0.3), (0.42, 0.86), (-0.42, 0.86)], -0.54, -0.5), T, False))
            add((_box(-0.42, 0.42, -0.545, -0.535, 0.8, 0.86), T, False))
            if L["style"] != "hood":
                hood_roll(M["hood"])
            for sx in (-1, 1):
                add((_cyl(0.026, 0.52, 8, (sx * 0.17, -0.535, 1.68), (0, 0, 1)), M["accent"], True))
                add((_cyl(0.036, 0.09, 8, (sx * 0.17, -0.535, 1.39), (0, 0, 1)), M["silver"], True))
        elif top == "sweater":
            add((_box(-W, W, -0.525, 0.525, 0, 0.24), M["rib"], False))
            add((_ring(0.4, 0.55, 1.99, 2.09), M["rib"], True))
        elif top == "cardigan":
            add((_box(-W, W, -0.525, 0.525, 0, 0.22), M["rib"], False))
            add((_prism_xz([(-0.38, 1.995), (0.0, 1.04), (0.38, 1.995)][::-1], -0.513, -0.5), M["inner"], False))
            collar_points(M["inner"], -0.524)
            for sx in (-1, 1):
                pts = [(sx * 0.38, 2.0), (sx * 0.27, 2.0), (sx * -0.06, 1.02), (sx * 0.06, 1.02)]
                if sx < 0:
                    pts = list(reversed(pts))
                add((_prism_xz(pts[::-1] if sx > 0 else pts, -0.53, -0.5), M["rib"], False))
            add((_box(-0.075, 0.075, -0.53, -0.5, 0.2, 1.06), M["rib"], False))
            buttons([(0, 0.42), (0, 0.66), (0, 0.9)], M["button"], 0.05, -0.545)
            for sx in (-1, 1):
                add((_box(min(sx * 0.34, sx * 0.82), max(sx * 0.34, sx * 0.82), -0.525, -0.5, 0.3, 0.72), T, False))
                add((_box(min(sx * 0.34, sx * 0.82), max(sx * 0.34, sx * 0.82), -0.535, -0.5, 0.64, 0.72), M["rib"], False))
        elif top == "tee":
            waist(0.14, belt=False)
            add((_box(-W, W, -0.518, 0.518, 0.13, 0.21), T, False))
            add((_ring(0.42, 0.53, 1.99, 2.05), M["rib"], True))
        elif top == "shirt":
            waist(0.3)
            add((_ring(0.42, 0.56, 1.99, 2.1), T, False))
            collar_points(T)
            add((_box(-0.075, 0.075, -0.518, -0.5, 0.3, 1.99), T, False))
            buttons([(0, z) for z in (0.55, 0.85, 1.15, 1.45, 1.75)], M["button"], 0.038, -0.525)
            add((_box(0.28, 0.7, -0.516, -0.5, 1.08, 1.5), T, False))
            flap(0.26, 0.72, 1.38, 1.53, T, M["button"])
        elif top == "jacket":
            add((_box(-0.34, 0.34, -0.513, -0.5, 0.0, 1.995), M["inner"], False))
            add((_ring(0.42, 0.5, 1.99, 2.04), M["inner"], True))
            add((_box(-0.34, 0.34, -0.522, -0.5, 0.0, 0.27), M["bot"], False))
            add((_box(-0.34, 0.34, -0.535, -0.5, 0.08, 0.21), M["belt"], False))
            add((_box(-0.1, 0.1, -0.552, -0.53, 0.06, 0.23), M["silver"], False))
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.34, sx * 0.47))
                add((_box(x0, x1, -0.538, -0.5, 0.0, 2.0), T, False))
                z0, z1 = sorted((sx * 0.31, sx * 0.345))
                add((_box(z0, z1, -0.543, -0.505, 0.04, 1.96), M["silver"], False))
                x0, x1 = sorted((sx * 0.47, sx * W))
                add((_box(x0, x1, -0.53, 0.53, 0.0, 0.16), M["rib_sleeve"] if L["fabric"] == "knit" else T, False))
                x0, x1 = sorted((sx * 0.52, sx * 0.9))
                add((_box(x0, x1, -0.533, -0.5, 0.44, 0.56), T, False))
                x0, x1 = sorted((sx * 0.46, sx * 0.63))
                add((_box(x0, x1, -0.38, 0.44, 1.99, 2.22), T, False))
            add((_box(-0.34, 0.34, 0.0, 0.53, 0.0, 0.16), T, False))
            add((_box(-0.62, 0.62, 0.14, 0.44, 1.99, 2.26), T, False))
        elif top == "uniform":
            waist(0.3)
            collar_points(T)
            add((_box(-0.07, 0.07, -0.516, -0.5, 0.3, 1.99), T, False))
            buttons([(0, z) for z in (0.5, 0.82, 1.14, 1.46, 1.78)], M["gold"], 0.052, -0.53)
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.3, sx * 0.78))
                add((_box(x0, x1, -0.516, -0.5, 1.02, 1.48), T, False))
                flap(x0 - 0.02, x1 + 0.02, 1.36, 1.54, T, M["gold"])
                x0, x1 = sorted((sx * 0.42, sx * 0.95))
                add((_box(x0, x1, -0.3, 0.3, 1.995, 2.07), T, False))
                add((_cyl(0.045, 0.03, 12, (sx * 0.52, 0, 2.085)), M["gold"], True))
            add((_box(-0.76, -0.3, -0.53, -0.512, 1.59, 1.74), M["badge"], False))
        elif top == "raincoat":
            add((_box(-W, W, -0.528, 0.528, 0, 0.14), T, False))
            add((_box(-0.09, 0.09, -0.53, -0.5, 0.0, 1.98), T, False))
            add((_box(-0.62, 0.62, 0.12, 0.46, 1.99, 2.28), T, False))
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.45, sx * 0.64))
                add((_box(x0, x1, -0.4, 0.46, 1.99, 2.24), T, False))
            for z in (0.5, 0.95, 1.4):
                add((_cyl(0.04, 0.24, 10, (0, -0.56, z), (1, 0, 0)), M["button"], True))
                add((_box(-0.02, 0.02, -0.55, -0.525, z - 0.02, z + 0.12), M["band"], False))
            for sx in (-1, 1):
                x0, x1 = sorted((sx * 0.4, sx * 0.88))
                add((_box(x0, x1, -0.536, -0.5, 0.48, 0.62), T, False))
        return P

    def _arm_parts(self):
        """Right arm in shoulder-pivot space, +x outward (the left arm mirrors it)."""
        L, M = self.L, self.M
        S, R = M["sleeve"], R_SH
        x0, x1 = -R, 1 - R
        if L["top"] == "tee":
            return [(_box(x0, x1, -0.5, 0.5, -0.62, R, round_top=R), S, False),
                    (_box(x0 + 0.004, x1 + 0.024, -0.524, 0.524, -0.66, -0.52), S, False),
                    (_box(x0 + 0.012, x1 - 0.012, -0.486, 0.486, -1.75, -0.6), M["skin"], False)]
        P = [(_box(x0, x1, -0.5, 0.5, -1.3, R, round_top=R), S, False),
             (_box(x0 + 0.004, x1 + 0.022, -0.522, 0.522, -1.34, -1.1), M["rib_sleeve"], False),
             (_box(x0 + 0.012, x1 - 0.012, -0.486, 0.486, -1.75, -1.3), M["skin"], False)]
        if L["top"] in ("shirt", "uniform"):
            P.append((_cyl(0.035, 0.03, 10, (x1 + 0.035, 0.0, -1.22), (1, 0, 0)), M["gold"] if L["top"] == "uniform" else M["button"], True))
        if L["top"] == "uniform":
            P.append((_box(x0 + 0.004, x1 + 0.03, -0.53, 0.53, -1.07, -1.04), M["gold"], False))
        return P

    def _leg_parts(self):
        """Right leg in hip-pivot space (pivot 0.5 below the torso), +x outward."""
        L, M = self.L, self.M
        bottom = L["bottom"]
        xi, xo = -0.49, 0.49
        arc = [(0.5 * math.cos(math.pi * i / 16), 0.5 * math.sin(math.pi * i / 16)) for i in range(17)]
        hem = -1.2 if bottom != "shorts" else -0.42
        prof = [(0.5, hem)] + arc + [(-0.5, hem)]
        P = []
        # the round top is smooth, the flat sides flat
        P.append((_prism_yz(prof, xi, xo), M["bot"], False))
        if bottom == "jeans":
            P.append((_box(xi + 0.004, xo + 0.026, -0.524, 0.524, -1.2, -1.02), M["bot_in"], False))
        elif bottom == "trousers":
            P.append((_box(xi + 0.004, xo + 0.01, -0.51, 0.51, -1.21, -1.15), M["bot"], False))
        else:
            P.append((_box(xi + 0.004, xo + 0.022, -0.506, 0.506, -0.46, -0.34), M["bot"], False))
            P.append((_box(xi + 0.02, xo - 0.02, -0.47, 0.47, -1.02, -0.4), M["skin"], False))
            P.append((_box(xi + 0.012, xo - 0.012, -0.485, 0.485, -1.24, -0.98), M["sock"], False))
        # sneaker: upper, toe box, white sole with a toe bumper, laces
        P.append((_box(xi + 0.005, xo - 0.005, -0.52, 0.5, -1.4, -1.17), M["shoe"], False))
        P.append((_box(xi + 0.02, xo - 0.02, -0.66, -0.45, -1.4, -1.25), M["shoe"], False))
        P.append((_box(xi, xo, -0.69, 0.53, -1.5, -1.39), M["sole"], False))
        P.append((_box(xi + 0.03, xo - 0.03, -0.695, -0.6, -1.43, -1.31), M["sole"], False))
        for y in (-0.63, -0.565):
            P.append((_box(-0.2, 0.2, y, y + 0.03, -1.255, -1.235), M["sole"], False))
        return P

    # -- hair ---------------------------------------------------------------
    def _hair(self, style):
        n, head, M = self.name, self.head, self.M
        H = M["hair"]
        rnd = random.Random(n + style)
        P = []
        short_zb = _table([(0, 0.43), (30, 0.42), (55, 0.3), (70, 0.1), (82, 0.2), (108, 0.19), (130, -0.1), (180, -0.32)])

        def shell(zb, th, **kw):
            sh = _Shell(zb, th, **kw)
            P.append((sh.shape(), H, True))
            return sh

        if style == "short":
            shell(_locks(short_zb, lambda t: 0.035 if abs(_wrap(t)) < 1.0 else 0.03, 26),
                  _thick(0.06, 0.02, 44, 0.3, 0.3, rnd, extra=lambda t, q, s: 0.05 * math.exp(-(_wrap(t) / 0.6) ** 2) * math.sin(min(1, s / 0.7) * math.pi)))
        elif style == "messy":
            zb = _table([(0, 0.52), (40, 0.5), (60, 0.3), (72, 0.12), (82, 0.2), (106, 0.19), (125, -0.05), (180, -0.36)])
            zb = _locks(zb, lambda t: 0.14 if abs(_wrap(t)) < 1.1 else 0.1, 13, peak=0.78, phase=0.1)
            sh = shell(zb, _thick(0.1, 0.07, 16, 0.9, 0.6, rnd, sweep=0.9, taper=0.78))
            for i in range(15):
                th = rnd.uniform(-math.pi, math.pi)
                q = rnd.uniform(0.05, 0.62)
                if abs(_wrap(th)) < 0.7:
                    q = min(q, 0.5)
                p, nn = sh.point(th, q, -0.04)
                down = Vector((math.sin(th + 0.9), -math.cos(th + 0.9), -0.4))
                d = (nn * 0.55 + down.normalized() * 0.8 + Vector((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0.2))).normalized()
                tip = _clampr(p + d * rnd.uniform(0.3, 0.42))
                tip.z = max(tip.z, 0.46 if tip.y < -0.3 else -1)
                P.append((_cone_between(p, tip, rnd.uniform(0.13, 0.17), 5, 0.55, rnd.uniform(0, 3)), H, True))
        elif style == "quiff":
            zb = _locks(_table([(0, 0.44), (35, 0.42), (60, 0.28), (72, 0.1), (82, 0.22), (106, 0.2), (130, -0.1), (180, -0.3)]), 0.03, 30)

            def qb(t, q, s):
                return 0.12 * math.exp(-(_wrap(t) / 0.75) ** 2) * math.sin(min(1.0, s / 0.8) * math.pi)
            base = _table([(0, 0.08), (60, 0.07), (90, 0.035), (180, 0.04)])
            shell(zb, _thick(base, 0.03, 24, 0.0, 0.3, rnd, extra=qb, taper=0.85))
            for i in range(7):                     # big swept-up locks forming the quiff
                x = -0.36 + 0.12 * i
                R = (Matrix.Rotation(radians(-x * 30), 4, "Z") @ Matrix.Rotation(radians(24 + rnd.uniform(-5, 5)), 4, "X"))
                c = (x, -0.24 - 0.04 * math.cos(x * 3), 0.76 + 0.07 * math.cos(x * 4))
                P.append((_ball(1.0, c, (0.115, 0.44, 0.15 + 0.02 * math.cos(x * 4)), M=R, seg=(14, 8)), H, True))
        elif style == "spiky":
            sh = shell(_locks(short_zb, 0.04, 22), _thick(0.06, 0.02, 30, 0.0, 0.3, rnd))
            rings = [(0.0, 1), (0.22, 5), (0.42, 8), (0.62, 9), (0.8, 8)]
            for q, cnt in rings:
                for i in range(cnt):
                    th = math.tau * (i + rnd.uniform(-0.25, 0.25) + (0.5 if q > 0.5 else 0)) / cnt
                    front = abs(_wrap(th)) < 0.9
                    if front and q > 0.7:
                        continue
                    p, nn = sh.point(th, q, -0.05)
                    d = (nn + Vector((0, 0.25, 0.9 if front else 0.55)) + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0))).normalized()
                    tip = _clampr(p + d * rnd.uniform(0.42, 0.58), 0.9)
                    if front:
                        tip.z = max(tip.z, 0.9)
                    P.append((_cone_between(p, tip, rnd.uniform(0.17, 0.21), 4, 1.0, rnd.uniform(0, 1.5)), H, True))
        elif style == "curly":
            zb = _table([(0, 0.47), (40, 0.45), (60, 0.26), (74, 0.14), (84, 0.2), (106, 0.2), (130, -0.1), (180, -0.32)])
            sh = shell(zb, _thick(0.07, 0.0, 0))
            for q, cnt in ((0.0, 1), (0.16, 6), (0.32, 11), (0.48, 15), (0.63, 18), (0.78, 20), (0.92, 21)):
                for i in range(cnt):
                    th = math.tau * (i + rnd.uniform(-0.3, 0.3) + 0.5 * (q * 10 % 2)) / cnt
                    if abs(_wrap(th)) < 0.85 and q > 0.8:
                        continue
                    r = rnd.uniform(0.12, 0.165)
                    p, nn = sh.point(th, min(q + rnd.uniform(-0.03, 0.03), 0.95), r * 0.35)
                    if math.hypot(p.x, p.y) + r > 0.92:
                        p.x, p.y = p.x * (0.92 - r) / math.hypot(p.x, p.y), p.y * (0.92 - r) / math.hypot(p.x, p.y)
                    if p.y < -0.3 and p.z - r < 0.36:
                        p.z = 0.36 + r
                    P.append((_ball(r, p, ico=1), H, True))
        elif style == "side":
            def part(t, q, s):
                rho, z = _prof(s, 0)
                x = rho * math.sin(t)
                g = -0.05 * math.exp(-((x - 0.26) / 0.035) ** 2) if z > 0.45 else 0.0
                return g + (0.05 if x < 0.26 and z > 0.3 else 0.0) * min(1, s / 0.3)
            shell(_locks(short_zb, 0.03, 30), _thick(0.06, 0.012, 50, -0.5, 0.15, rnd, extra=part))
        elif style == "bob":          # boys' shaggy mop
            zb = _table([(0, 0.47), (45, 0.45), (60, 0.2), (80, -0.14), (180, -0.45)])
            shell(_locks(zb, 0.09, 22, 0.55), _thick(0.12, 0.04, 28, 0.25, 0.4, rnd, taper=0.86, edge=0.03))
        elif style == "bun":          # man bun: slicked back, bun on the crown
            shell(_locks(_table([(0, 0.45), (35, 0.43), (60, 0.3), (72, 0.1), (82, 0.2), (106, 0.19), (130, -0.15), (180, -0.36)]), 0.02, 30),
                  _thick(0.05, 0.022, 28, 0.0, 0.2, rnd))
            P.append((_ball(0.24, (0, 0.42, 0.66), (1, 0.9, 0.9), ico=2), H, True))
            P.append((_cyl(0.15, 0.08, 16, (0, 0.33, 0.6), (0, 0.6, 0.4)), M["band"], True))
        elif style == "hood":
            hzb = _table([(0, 0.44), (36, 0.43), (50, 0.05), (64, -0.62), (180, -0.62)])
            hood = _Shell(hzb, _thick(0.16, 0.0, 0, taper=1.0, edge=0.16), face_clear=0.43)
            P.append((hood.shape(), M["hood"], True))
            prev = None
            for i in range(25):
                th = radians(-66 + 132 * i / 24)
                p, nn = hood.point(th, 1.0, -0.06)
                P.append((_ball(0.075, p, seg=(10, 6)), M["hood"], True))
                if prev is not None:
                    d = p - prev
                    P.append((_cyl(0.075, d.length, 10, (prev + p) * 0.5, d), M["hood"], True))
                prev = p
            fz = _locks(_table([(0, 0.42), (40, 0.42), (60, 0.3), (180, 0.3)]), 0.03, 24)
            P.append((_Shell(fz, _thick(0.05)).shape(), H, True))
        elif style in ("cap", "ballcap"):
            cz = _table([(0, 0.44), (35, 0.42), (60, 0.28), (72, 0.1), (82, 0.18), (106, 0.17), (130, -0.1), (180, -0.3)])
            shell(_locks(cz, 0.03, 28), _thick(0.05, 0.015, 30, 0.0, 0.2, rnd))
            if style == "cap":
                P.append((_cyl(0.69, 0.17, 40, (0, 0, 0.5)), M["band"], True))
                P.append((_cyl(0.69, 0.33, 40, (0, 0.02, 0.745), r2=0.79), M["hat"], True))
                P.append((_brim(0, -0.56, 0.44, 0.64, 0.37, 0.045, -12), M["band"], True))
                P.append((_box(-0.13, 0.13, -0.79, -0.73, 0.64, 0.82), M["gold"], False))
            else:
                dome = _Shell(_table([(0, 0.38), (180, 0.28)]), _thick(0.075, 0.0, 0, taper=1.0, edge=0.075), face_clear=0.36)
                P.append((dome.shape(), M["hat"], True))
                P.append((_cyl(0.05, 0.04, 12, (0, 0, 0.695)), M["hat"], True))
                P.append((_brim(0, -0.52, 0.39, 0.6, 0.4, 0.045, -8), M["hat"], True))
        elif style == "bald":         # horseshoe fringe of an older man
            zb = _table([(0, 0.2), (70, 0.12), (82, 0.22), (106, 0.2), (130, -0.1), (180, -0.3)])
            sh = _Shell(_locks(zb, 0.03, 30), _thick(0.05, 0.015, 30, 0, 0.2, rnd, taper=0.7), nt=60, ns=10)
            P.append((sh.shape(radians(68), radians(292), q0=0.72), H, True))
        if P:
            self.hair = _mesh(n + "_hair", P, parent=head, recalc=False)
        else:
            self.hair = None

    def _acc(self, acc):
        n, head = self.name, self.head
        if acc == "glasses":
            frame = mat("glasses_frame", "#1c1c20", 0.35)
            P = []
            for sx in (-1, 1):
                cx = sx * 0.27
                P += [(_box(cx - 0.22, cx + 0.22, -0.66, -0.62, 0.15, 0.21), frame, False),
                      (_box(cx - 0.22, cx + 0.22, -0.66, -0.62, -0.17, -0.12), frame, False),
                      (_box(cx - 0.22, cx - 0.17, -0.66, -0.62, -0.17, 0.21), frame, False),
                      (_box(cx + 0.17, cx + 0.22, -0.66, -0.62, -0.17, 0.21), frame, False)]
                a, b = Vector((sx * 0.47, -0.64, 0)), Vector((sx * 0.625, -0.06, 0))
                d = b - a
                Rz = Matrix.Rotation(-math.atan2(d.x, d.y), 4, "Z")
                P.append((_xf(_box(-0.016, 0.016, 0, d.length, 0.12, 0.17), Matrix.Translation(a) @ Rz), frame, False))
                x0, x1 = sorted((sx * 0.61, sx * 0.64))
                P.append((_box(x0, x1, -0.07, 0.14, 0.12, 0.17), frame, False))
            P.append((_box(-0.06, 0.06, -0.66, -0.62, 0.07, 0.12), frame, False))
            _mesh(n + "_glasses", P, parent=head)
        elif acc in ("mustache", "moustache"):
            H = self.M["hair"]
            P = []
            for sx in (-1, 1):
                R = Matrix.Rotation(radians(sx * 14), 4, "Y")
                P.append((_xf(_box(-0.15, 0.15, -0.06, 0.06, -0.075, 0.075), Matrix.Translation((sx * 0.15, -0.635, -0.19)) @ R), H, False))
            _mesh(n + "_mustache", P, parent=head, bevel=0.05)

    # -- control ------------------------------------------------------------
    def place(self, x, y, z=0.0, yaw=0.0):
        self.root.location = (x, y, z)
        self.root.rotation_euler = (0, 0, radians(yaw))

    def set_pose(self, p):
        self.body.location = (0, 0, 2 + p["dz"])
        self.body.rotation_euler = (radians(-p["lean"]), radians(p["roll"]), 0)
        for key, sx in (("l", -1), ("r", 1)):
            fwd, lift = p["arm_" + key]
            lift = max(0.0, min(LIFT_MAX, lift))
            self.arm[key].rotation_euler = (radians(-fwd), radians(-sx * lift), 0)
            leg = max(-LEG_MAX, min(LEG_MAX, p["leg_" + key]))
            self.leg[key].rotation_euler = (radians(-leg), 0, 0)
        nod, tilt, turn = p["head"]
        self.head.rotation_euler = (radians(-nod), radians(tilt), radians(turn))

    def set_face(self, name):
        self.face_mat.node_tree.nodes["face"].image = load_face(name)

    def show(self, on):
        self.coll.hide_render = not on

    def attach(self, obj, hand="r"):
        """Parent a prop to a hand (prop origin sits in the grip)."""
        obj.parent = self.hand_r if hand == "r" else self.hand_l
        obj.location = (0, 0, 0)
