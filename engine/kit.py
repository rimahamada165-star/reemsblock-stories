"""The scene kit for block-character story shorts in Blender (tested on 5.2 LTS, EEVEE, headless).

Units are "units". An avatar is 5.2 tall, 4 wide including arms, feet at z=0,
and faces -Y when yaw=0 (yaw 90 faces +X). All angles in this API are DEGREES.
"""
import math
import random
from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

import look as LK

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FACES_DIR = ASSETS / "faces"            # drawn in code at setup (tools/faces.mjs)
# The kit's fonts (free, OFL; fetched at setup by tools/fonts.mjs). A missing file falls back to a system font, so a
# scene still renders, only with different lettering.
FONTS = {
    "black": [ASSETS / "fonts" / "ArchivoBlack-Regular.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", "C:/Windows/Fonts/ariblk.ttf"],
    "bold": [ASSETS / "fonts" / "Archivo-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"],
    "round": [ASSETS / "fonts" / "Nunito-Black.ttf", "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "C:/Windows/Fonts/arlrdbd.ttf"],
}


def font_path(font):
    """A font name from FONTS (or a path to any .ttf/.otf) -> the first file that exists, or None."""
    for p in FONTS.get(font, [font]):
        if Path(p).exists():
            return str(p)
    return None


_ctx = {"parent": None, "coll": None, "cam": None, "target": None, "sun": None, "world": None}


# ------------------------------------------------------------------ basics
def scene():
    return bpy.context.scene


def lin(hexstr):
    """'#rrggbb' (sRGB) -> linear RGBA tuple."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def collection(name):
    """Create a collection, make it the current one for new objects, return it."""
    coll = bpy.data.collections.new(name)
    scene().collection.children.link(coll)
    _ctx["coll"] = coll
    return coll


def use_collection(coll):
    _ctx["coll"] = coll


def set_parent(obj):
    """Objects created without an explicit parent get this one (used for set roots)."""
    _ctx["parent"] = obj


def _link(ob, parent):
    (_ctx["coll"] or scene().collection).objects.link(ob)
    p = parent if parent is not None else _ctx["parent"]
    if p is not None and p is not ob:
        ob.parent = p
    return ob


def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def mat(name, color, rough=0.65, emit=0.0):
    """Plain coloured material (cached by name). emit>0 makes it glow (and bloom).
    Non-emissive ones get a very subtle object-space bump / roughness drift (LK.plain)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return LK.plain(m, color, rough, emit)


def mat_tex(name, kind, c1, c2, scale=1.0, plane="xz", c3=None, rough=0.8):
    """Procedural material in object space, so patterns keep their size on any box.

    kind: 'brick' (c1,c2 bricks, c3 mortar) | 'planks' (c1,c2 boards, c3 gaps)
          | 'checker' (c1,c2 tiles, c3 grout) | 'noise' (soft variation c1..c2 with fine
          clumpy relief: grass, sand, water, foliage) | 'stripes' (horizontal bands)
    plane: which object-space plane the pattern lies in: 'xz' walls facing Y,
           'yz' walls facing X, 'xy' floors.
    c3: mortar / gap colour; default None = dark ~40% grey mortar (brick, checker) or a
        darkened c2 (planks).  Every kind gets bump, per-brick/plank variation (~10%),
        large-scale dirt and roughness variation; planks get wood grain (LK.textured).
    """
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return LK.textured(m, kind, c1, c2, scale, plane, c3, rough)


# ------------------------------------------------------------------ shapes
def box(w, d, h):
    """Box w (x) by d (y) by h (z), centred on its origin."""
    def build(bm):
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    return build


def cyl(r, h, seg=32):
    """Upright cylinder (axis along z)."""
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)


def cone(r, h, seg=8, r2=0.0):
    """Cone or tapered cylinder pointing up +z."""
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2, depth=h)


def ball(r, sx=1, sy=1, sz=1):
    def build(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return build


def add(name, shape, material=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False, bevel=0.0):
    """Create a mesh object. rot in degrees (XYZ euler). bevel rounds sharp edges."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    shape(bm)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    _link(ob, parent)
    ob.location = loc
    ob.rotation_euler = [radians(a) for a in rot]
    if material:
        me.materials.append(material)
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
        mod.limit_method, mod.angle_limit = "ANGLE", radians(40)
    return ob


def group(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """Empty used as a movable parent."""
    e = bpy.data.objects.new(name, None)
    _link(e, parent)
    e.location = loc
    e.rotation_euler = [radians(a) for a in rot]
    return e


def text(body, size=0.5, color="#222222", loc=(0, 0, 0), rot=(90, 0, 0), parent=None, font="black",
         align="CENTER", valign="CENTER", extrude=0.01, line=0.95, emit=0.0, name=None):
    """3D text. Default rot=(90,0,0) stands it upright facing -Y (readable from a camera at -Y).
    rot=(0,0,0) lays it flat on the ground/table readable from above with +Y as 'up' of the page.
    Use '\\n' for line breaks. Returns the object (obj.data.body can be changed later)."""
    cu = bpy.data.curves.new(name or "text", "FONT")
    cu.body = body
    cu.align_x, cu.align_y = align, valign
    cu.size, cu.extrude, cu.space_line = size, extrude, line
    fp = font_path(font)
    if fp:
        cu.font = bpy.data.fonts.load(fp, check_existing=True)
    ob = bpy.data.objects.new(name or "text", cu)
    _link(ob, parent)
    ob.location = loc
    ob.rotation_euler = [radians(a) for a in rot]
    cu.materials.append(mat(f"txt_{color}_{emit}", color, 0.6, emit))
    return ob


def point_light(name, loc, energy=300, color="#ffd9a0", radius=0.4, parent=None):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, lin(color)[:3], radius
    ob = bpy.data.objects.new(name, li)
    _link(ob, parent)
    ob.location = loc
    return ob


# ------------------------------------------------------------------ light, camera, render
# The lighting presets live in LK.PRESETS (sun, sky, clouds, haze, grade per mood).
# LIGHTS is kept as the public name list / dict for code that inspects it.
LIGHTS = LK.PRESETS
MOODS = LK.MOODS


def setup(res=(1080, 1920), samples=32):
    """Wipe the startup scene and create sun, sky, camera, compositor and render settings."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = scene()
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = engine
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    LK.tune_render(sc, samples)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky")
    LK.build_world(world)
    sc.world = world
    LK.build_comp(sc)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.clip_end = 2000.0
    sc.camera = cam
    target = bpy.data.objects.new("cam_target", None)
    sc.collection.objects.link(target)
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    _ctx.update(cam=cam, target=target, sun=sun, world=world, parent=None, coll=None, mood=None, applied=None)
    light("day")


def grade(mood=None):
    """Sticky mood override layered on every following kit.light() call, e.g.
    kit.grade("flashback_warm"), kit.grade("sad_cool"), kit.grade("dream"), kit.grade("tense"),
    or a dict of grade keys (see LK.MOODS).  kit.grade(None) clears it."""
    _ctx["mood"] = mood
    _ctx["applied"] = None


def light(name, mood=None):
    """Apply a lighting preset: day / morning / golden / night / indoor.
    mood: optional one-shot override (name from kit.MOODS or a dict); default = kit.grade()."""
    mood = mood if mood is not None else _ctx.get("mood")
    key = (name, mood if not isinstance(mood, dict) else tuple(sorted(mood.items())))
    LK.tune_lights()
    if _ctx.get("applied") == key:          # unchanged since last frame: touch nothing
        return
    LK.apply(scene(), _ctx["sun"], _ctx["world"], name, mood)
    _ctx["applied"] = key


def camera(pos, look, lens=40, fstop=None, focus=None, blur=None):
    """Aim the camera. pos/look are world coordinates.
    fstop (e.g. 2.0) blurs the background like a real lens on a human-sized subject (the
    toy scale is compensated, see look.UNIT_SCALE). Focus is on look unless focus= gives a
    distance or a world point. blur= multiplies the blur strength (2 = twice as blurry)."""
    cam, target = _ctx["cam"], _ctx["target"]
    cam.location, target.location, cam.data.lens = pos, look, lens
    LK.dof(cam, pos, look, fstop, focus, blur)


def render(path):
    """Render the current frame through the compositor (haze, bloom, grade, vignette)."""
    sc = scene()
    p = str(path)
    sc.render.image_settings.file_format = "JPEG" if p.lower().endswith((".jpg", ".jpeg")) else "PNG"
    if sc.render.image_settings.file_format == "JPEG":
        sc.render.image_settings.quality = 95
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ avatar (lives in avatar.py)
from avatar import Avatar, POSES, resolve_pose, blend_pose, load_face  # noqa: E402,F401
