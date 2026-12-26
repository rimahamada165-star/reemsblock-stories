"""Look development for the block-avatar shorts: sky, sun, haze, post grade, render tuning,
procedural surface detail and depth of field.  Used by kit.py (kit.setup / light / camera /
render / mat / mat_tex call into here).  Tested on Blender 5.2 EEVEE, headless.

Everything here is built ONCE (world nodes, compositor node group) and afterwards only
default_values are changed, so calling apply() every frame creates no datablocks.

Blender 5.x notes (discovered with dir() on 5.2.3):
  * compositing: bpy.data.node_groups.new(name, "CompositorNodeTree") with an interface
    output socket "Image" (NodeSocketColor), assigned to scene.compositing_node_group;
    scene.render.use_compositing = True.  scene.node_tree is gone.
  * Glare/ColorBalance/Blur/EllipseMask options are now input sockets (MENU type), e.g.
    glare.inputs["Type"].default_value = "Bloom", inputs["Quality"] = "High".
  * Generic math in compositor trees uses the shader-style nodes (ShaderNodeMath,
    ShaderNodeMix, ShaderNodeMapRange, ShaderNodeVectorMath ...); colours come from
    CompositorNodeRGB.  CompositorNodeImageCoordinates gives per-pixel UVs.
  * Render Layers exposes "Depth" once view_layer.use_pass_z is on.
"""
import math

import bpy
from mathutils import Euler, Vector

# A block character is ~5.2 units tall, a person ~1.75 m: one unit ~ 0.34 m.  Blender treats a
# unit as a metre, so a "real" f-stop gives ~3x too little blur.  camera() divides by this.
UNIT_SCALE = 0.2


def lin(hexstr):
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def _mul(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, 1.0)


# ------------------------------------------------------------------ presets
# sun: energy (W/m2), colour, elevation and azimuth in degrees (azimuth 0 = sun behind a
#      camera looking +Y; the old LIGHTS rot_z), angle = softness of the shadow in degrees.
# sky: top / horizon / ground colours as seen by the camera, vis = strength seen by camera,
#      amb = strength of the sky as LIGHT (ambient), amb_top / amb_ground tint the ambient.
# clouds: cover 0..1, cloud colour, cloud shadow colour; glow = sun glow on the sky.
# haze: colour, amount (max mix), dist (units for ~63% of max), start (units, clear zone).
# grade: temp (+warm/-cool, roughly kelvin-ish units of the White Point node), tint,
#        sat, contrast look, gain (exposure multiplier), lift (shadow tint), vignette 0..1,
#        bloom threshold / strength / size.
PRESETS = {
    "day": dict(
        sky_mid="#82b6ea",
        sun=(4.2, "#fff0d9", 32, -38, 3.5),
        sky=("#2f74cc", "#bcd8f0", "#7d8a6a", 1.0), amb=0.45, amb_top="#9fc3f0", amb_ground="#b5a684",
        clouds=(0.62, "#ffffff", "#b9c7d9"), glow=("#fff1d6", 0.55),
        haze=("#c4daf0", 0.55, 230.0, 22.0),
        grade=dict(temp=150, tint=0, sat=0.93, look=("Khronos PBR Neutral", "None"), gain=1.06,
                   lift="#000000", vignette=0.28, bloom=(2.6, 0.35, 0.75)),
    ),
    "morning": dict(
        sky_mid="#93bfe8",
        sun=(3.8, "#ffd9a8", 26, -60, 4.0),
        sky=("#4a8ed8", "#ffe2c4", "#8a8468", 1.0), amb=0.42, amb_top="#a9c4e8", amb_ground="#c9a98a",
        clouds=(0.52, "#fff2e2", "#cdc6cc"), glow=("#ffd9a8", 0.85),
        haze=("#e9dcd2", 0.45, 220.0, 22.0),
        grade=dict(temp=250, tint=0, sat=0.93, look=("Khronos PBR Neutral", "None"), gain=1.08,
                   lift="#050302", vignette=0.30, bloom=(2.4, 0.4, 0.8)),
    ),
    "golden": dict(
        sky_mid="#f2a27e",
        sun=(4.6, "#ffad62", 17, 48, 5.0),
        sky=("#e48c7a", "#ffc58a", "#7a5e52", 1.0), amb=0.4, amb_top="#c79aa8", amb_ground="#d2905e",
        clouds=(0.55, "#ffcfa0", "#b7708a"), glow=("#ffb070", 1.6),
        haze=("#f6b98c", 0.45, 200.0, 20.0),
        grade=dict(temp=450, tint=3, sat=0.95, look=("Khronos PBR Neutral", "None"), gain=1.06,
                   lift="#0a0306", vignette=0.36, bloom=(2.0, 0.5, 0.85)),
    ),
    "night": dict(
        sky_mid="#1c2638",
        sun=(0.9, "#a9bde0", 38, -30, 2.5),
        sky=("#0c1220", "#33405a", "#1a1e26", 1.0), amb=0.6, amb_top="#4d5f80", amb_ground="#2a2a30",
        clouds=(0.30, "#4b5872", "#1c2433"), glow=("#8090b0", 0.25),
        haze=("#28344a", 0.6, 160.0, 18.0),
        grade=dict(temp=-120, tint=0, sat=0.8, look=("Khronos PBR Neutral", "None"), gain=1.0,
                   lift="#020408", vignette=0.42, bloom=(1.6, 0.55, 0.85)),
    ),
    "indoor": dict(
        sky_mid="#efe6d8",
        sun=(2.2, "#fff0d8", 55, -28, 6.0),
        sky=("#efe6d8", "#efe6d8", "#cbbfae", 1.0), amb=0.8, amb_top="#f3ead9", amb_ground="#d8b98f",
        clouds=(0.0, "#ffffff", "#ffffff"), glow=("#ffffff", 0.0),
        haze=("#efe2cc", 0.0, 400.0, 30.0),
        grade=dict(temp=200, tint=1, sat=0.94, look=("Khronos PBR Neutral", "None"), gain=1.12,
                   lift="#030201", vignette=0.30, bloom=(2.2, 0.4, 0.8)),
    ),
}

# Optional mood overrides layered on top of a preset: kit.grade("sad_cool") or
# kit.light("day", mood="flashback_warm").  Keys: any grade key, plus haze_mul, amb_mul,
# sun_mul, sat_mul (multipliers).
MOODS = {
    "flashback_warm": dict(temp=2400, tint=8, sat_mul=0.72, vignette=0.55, lift="#140a04",
                           bloom=(1.4, 0.8, 0.95), haze_mul=1.3, look=("Khronos PBR Neutral", "None")),
    "sad_cool": dict(temp=-900, tint=-2, sat_mul=0.65, vignette=0.5, lift="#03060c", gain_mul=0.9,
                     look=("Khronos PBR Neutral", "None")),
    "dream": dict(temp=200, tint=10, sat_mul=0.85, vignette=0.4, bloom=(1.0, 1.0, 0.95), haze_mul=1.6,
                  look=("Filmic", "Low Contrast"), gain_mul=1.08),
    "tense": dict(temp=-200, sat_mul=0.8, vignette=0.6, look=("Standard", "Medium High Contrast"), gain_mul=0.95),
}


# ------------------------------------------------------------------ render settings
def tune_render(sc, samples):
    ee = sc.eevee
    vals = dict(
        taa_render_samples=max(int(samples), 1),
        use_shadows=True,
        shadow_ray_count=2,
        shadow_step_count=8,
        shadow_resolution_scale=1.0,
        use_raytracing=True,
        ray_tracing_method="SCREEN",
        use_fast_gi=True,
        fast_gi_method="GLOBAL_ILLUMINATION",
        fast_gi_resolution="2",
        fast_gi_ray_count=2,
        fast_gi_step_count=8,
        fast_gi_distance=6.0,
        fast_gi_thickness_near=0.5,
        fast_gi_bias=0.05,
        light_threshold=0.01,
        clamp_surface_indirect=8.0,
        bokeh_max_size=160.0,
        bokeh_threshold=1.0,
        bokeh_neighbor_max=10.0,
        use_bokeh_jittered=False,
        gi_diffuse_bounces=3,
    )
    for k, v in vals.items():
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except (TypeError, ValueError):
                pass
    rto = ee.ray_tracing_options
    for k, v in dict(resolution_scale="2", use_denoise=True, denoise_spatial=True, denoise_temporal=True,
                     denoise_bilateral=True, screen_trace_quality=0.25, trace_max_roughness=0.5).items():
        try:
            setattr(rto, k, v)
        except (TypeError, ValueError, AttributeError):
            pass
    sc.render.filter_size = 1.6
    sc.render.use_compositing = True
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    for vl in sc.view_layers:
        vl.use_pass_z = True


def tune_lights():
    """Soft, jittered shadows on every light the sets created (done once per light)."""
    for li in bpy.data.lights:
        if li.get("_look"):
            continue
        li["_look"] = 1
        # jittered (truly soft) shadows only for the sun: on the many small practical
        # lights it costs ~0.6 s/frame at 1080x1920; they use filtered PCF softness instead.
        if hasattr(li, "use_shadow_jitter"):
            li.use_shadow_jitter = li.type == "SUN"
        if hasattr(li, "shadow_jitter_overblur"):
            li.shadow_jitter_overblur = 15.0
        if hasattr(li, "shadow_filter_radius"):
            li.shadow_filter_radius = 1.0 if li.type == "SUN" else 3.0
        if li.type in ("POINT", "SPOT", "AREA"):
            li.shadow_soft_size = max(li.shadow_soft_size, 0.35)


# ------------------------------------------------------------------ sky
def _n(nodes, typ, name=None, **inputs):
    n = nodes.new(typ)
    if name:
        n.name = n.label = name
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def _math(nodes, links, op, a, b=None, c=None, clamp=False):
    m = nodes.new("ShaderNodeMath")
    m.operation = op
    m.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            links.new(v, m.inputs[i])
    return m.outputs[0]


def _mix(nodes, links, fac, a, b, blend="MIX"):
    m = nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    m.blend_type = blend
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = v
        else:
            links.new(v, sock)
    return m.outputs[2]


def _rgb(nodes, name, col=(1, 1, 1, 1)):
    n = nodes.new("ShaderNodeRGB")
    n.name = n.label = name
    n.outputs[0].default_value = col
    return n.outputs[0]


def _val(nodes, name, v=0.0):
    n = nodes.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _scale(nodes, links, col, s):
    vm = nodes.new("ShaderNodeVectorMath")
    vm.operation = "SCALE"
    links.new(col, vm.inputs[0])
    if isinstance(s, (int, float)):
        vm.inputs["Scale"].default_value = s
    else:
        links.new(s, vm.inputs["Scale"])
    return vm.outputs[0]


def build_world(world):
    """Camera sees: gradient + sun glow + procedural clouds + ground below the horizon.
    Lighting (non camera rays) sees a smooth top/ground ambient without clouds."""
    world.use_nodes = True
    nt = world.node_tree
    N, L = nt.nodes, nt.links
    for n in list(N):
        N.remove(n)
    out = N.new("ShaderNodeOutputWorld")
    bg = N.new("ShaderNodeBackground")
    bg.name = "Background"
    L.new(bg.outputs[0], out.inputs["Surface"])

    tc = N.new("ShaderNodeTexCoord")
    dirn = N.new("ShaderNodeVectorMath")
    dirn.operation = "NORMALIZE"
    L.new(tc.outputs["Generated"], dirn.inputs[0])
    d = dirn.outputs[0]
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(d, sep.inputs[0])
    z = sep.outputs["Z"]

    top, hor, gnd = _rgb(N, "sky_top"), _rgb(N, "sky_hor"), _rgb(N, "sky_gnd")
    # gradient: horizon -> top with a curve so the horizon band is wide
    zc = _math(N, L, "MAXIMUM", z, 0.0)
    # three-stop gradient: a narrow horizon band, a light mid sky, a deep zenith
    # (a straight blue->peach blend goes lavender in the middle)
    mid = _rgb(N, "sky_mid")
    t1 = N.new("ShaderNodeMapRange")
    t1.interpolation_type = "SMOOTHSTEP"
    L.new(zc, t1.inputs["Value"])
    t1.inputs["From Min"].default_value = 0.0
    t1.inputs["From Max"].default_value = 0.16
    sky = _mix(N, L, t1.outputs["Result"], hor, mid)
    t2 = N.new("ShaderNodeMapRange")
    L.new(zc, t2.inputs["Value"])
    t2.inputs["From Min"].default_value = 0.06
    t2.inputs["From Max"].default_value = 0.85
    sky = _mix(N, L, _math(N, L, "POWER", t2.outputs["Result"], 0.75), sky, top)

    # sun glow
    sdir = N.new("ShaderNodeCombineXYZ")
    sdir.name = "sun_dir"
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L.new(d, dot.inputs[0])
    L.new(sdir.outputs[0], dot.inputs[1])
    cosang = _math(N, L, "MAXIMUM", dot.outputs["Value"], 0.0)
    wide = _math(N, L, "POWER", cosang, 6.0)
    tight = _math(N, L, "POWER", cosang, 60.0)
    disk = _math(N, L, "POWER", cosang, 2500.0)
    horizon_band = _math(N, L, "POWER", _math(N, L, "SUBTRACT", 1.0, zc, clamp=True), 6.0)
    g_amt = _val(N, "glow_amt", 0.5)
    glow = _math(N, L, "ADD", _math(N, L, "MULTIPLY", wide, 0.5), _math(N, L, "MULTIPLY", tight, 1.0))
    glow = _math(N, L, "MULTIPLY", glow, _math(N, L, "ADD", 0.35, horizon_band))
    glow = _math(N, L, "MULTIPLY", glow, g_amt)
    glow = _math(N, L, "ADD", glow, _math(N, L, "MULTIPLY", disk, _math(N, L, "MULTIPLY", g_amt, 12.0)))
    gcol = _rgb(N, "glow_col")
    sky = _mix(N, L, 1.0, sky, _scale(N, L, gcol, glow), "ADD")

    # clouds: project direction onto a plane above the camera
    proj_z = _math(N, L, "ADD", zc, 0.1)
    pdiv = N.new("ShaderNodeVectorMath")
    pdiv.operation = "DIVIDE"
    L.new(d, pdiv.inputs[0])
    cz = N.new("ShaderNodeCombineXYZ")
    L.new(proj_z, cz.inputs[0])
    L.new(proj_z, cz.inputs[1])
    L.new(proj_z, cz.inputs[2])
    L.new(cz.outputs[0], pdiv.inputs[1])
    stretch = N.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (0.55, 1.0, 1.0)
    stretch.inputs["Location"].default_value = (3.1, 7.7, 0.0)
    L.new(pdiv.outputs[0], stretch.inputs["Vector"])
    noise = _n(N, "ShaderNodeTexNoise", None, Scale=0.9, Detail=5.0, Roughness=0.55, Distortion=0.25)
    noise.noise_dimensions = "2D"
    L.new(stretch.outputs[0], noise.inputs["Vector"])
    cover = _val(N, "cloud_cover", 0.5)
    lo = _math(N, L, "SUBTRACT", 0.78, _math(N, L, "MULTIPLY", cover, 0.36))
    mr = N.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    L.new(noise.outputs["Fac"], mr.inputs["Value"])
    L.new(lo, mr.inputs["From Min"])
    L.new(_math(N, L, "ADD", lo, 0.16), mr.inputs["From Max"])
    fade = N.new("ShaderNodeMapRange")
    fade.interpolation_type = "SMOOTHSTEP"
    L.new(z, fade.inputs["Value"])
    fade.inputs["From Min"].default_value = 0.05
    fade.inputs["From Max"].default_value = 0.32
    cmask = _math(N, L, "MULTIPLY", mr.outputs["Result"], fade.outputs["Result"])
    cmask = _math(N, L, "MULTIPLY", cmask, _math(N, L, "MINIMUM", _math(N, L, "MULTIPLY", cover, 6.0), 1.0))
    # cloud shading: darker in the dense core, brighter toward the sun
    shade = _math(N, L, "POWER", mr.outputs["Result"], 2.0)
    ccol = _mix(N, L, shade, _rgb(N, "cloud_col"), _rgb(N, "cloud_shadow"))
    ccol = _mix(N, L, _math(N, L, "MULTIPLY", wide, 0.6), ccol, gcol, "SCREEN")
    sky = _mix(N, L, _math(N, L, "MULTIPLY", cmask, 0.92), sky, ccol)

    # below the horizon: ground colour, soft edge
    below = N.new("ShaderNodeMapRange")
    L.new(z, below.inputs["Value"])
    below.inputs["From Min"].default_value = 0.0
    below.inputs["From Max"].default_value = -0.08
    sky = _mix(N, L, below.outputs["Result"], sky, _mix(N, L, 0.5, hor, gnd))
    vis = _scale(N, L, sky, _val(N, "sky_vis", 1.0))

    # ambient (what surfaces are lit by)
    zz = N.new("ShaderNodeMapRange")
    L.new(z, zz.inputs["Value"])
    zz.inputs["From Min"].default_value = -0.6
    zz.inputs["From Max"].default_value = 0.6
    amb = _mix(N, L, zz.outputs["Result"], _rgb(N, "amb_ground"), _rgb(N, "amb_top"))
    amb = _mix(N, L, _math(N, L, "MULTIPLY", wide, 0.25), amb, gcol, "ADD")
    amb = _scale(N, L, amb, _val(N, "amb", 0.5))

    lp = N.new("ShaderNodeLightPath")
    final = _mix(N, L, lp.outputs["Is Camera Ray"], amb, vis)
    L.new(final, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    world.mist_settings.start = 0.0
    world.mist_settings.depth = 200.0
    return world


# ------------------------------------------------------------------ compositor
COMP_NAME = "look_post"


def build_comp(sc):
    ng = bpy.data.node_groups.get(COMP_NAME)
    if ng is None:
        ng = bpy.data.node_groups.new(COMP_NAME, "CompositorNodeTree")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    else:
        ng.nodes.clear()
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    rl.scene = sc
    img = rl.outputs["Image"]

    # ---- haze from depth (sky masked out: sky depth is ~1e10)
    z = rl.outputs["Depth"]
    start = _cval(N, "haze_start", 12.0)
    dist = _cval(N, "haze_dist", 140.0)
    amt = _cval(N, "haze_amt", 0.6)
    zz = _math(N, L, "MAXIMUM", _math(N, L, "SUBTRACT", z, start), 0.0)
    f = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "EXPONENT", _math(N, L, "DIVIDE", _math(N, L, "MULTIPLY", zz, -1.0), dist)))
    f = _math(N, L, "MULTIPLY", f, amt)
    notsky = _math(N, L, "LESS_THAN", z, 1900.0)  # sky depth == camera clip_end (2000)
    f = _math(N, L, "MULTIPLY", f, notsky)
    hc = N.new("CompositorNodeRGB")
    hc.name = "haze_col"
    img = _mix(N, L, f, img, hc.outputs[0])

    # ---- bloom
    gl = N.new("CompositorNodeGlare")
    gl.name = "bloom"
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Quality"].default_value = "Medium"
    gl.inputs["Smoothness"].default_value = 0.6
    gl.inputs["Saturation"].default_value = 1.0
    L.new(img, gl.inputs["Image"])
    img = gl.outputs["Image"]

    # ---- white balance / lift / gain
    cb = N.new("CompositorNodeColorBalance")
    cb.name = "wb"
    cb.inputs["Type"].default_value = "White Point"
    L.new(img, cb.inputs["Image"])
    img = cb.outputs["Image"]
    lg = N.new("CompositorNodeColorBalance")
    lg.name = "lgg"
    lg.inputs["Type"].default_value = "Offset/Power/Slope (ASC-CDL)"
    L.new(img, lg.inputs["Image"])
    img = lg.outputs["Image"]

    # ---- saturation
    # (toward luminance, not HSV: HueSat's HSV desaturation turns reds pink)
    bw = N.new("CompositorNodeRGBToBW")
    L.new(img, bw.inputs[0])
    sat = _cval(N, "sat", 1.0)
    img = _mix(N, L, _math(N, L, "SUBTRACT", 1.0, sat), img, bw.outputs[0])

    # ---- vignette: radial falloff from the frame centre (aspect corrected)
    ic = N.new("CompositorNodeImageCoordinates")
    L.new(rl.outputs["Image"], ic.inputs["Image"])
    sepv = N.new("ShaderNodeSeparateXYZ")
    L.new(ic.outputs["Normalized"], sepv.inputs[0])
    dx = _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", sepv.outputs["X"], 0.5), 1.0)
    dy = _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", sepv.outputs["Y"], 0.5), 1.0)
    r = _math(N, L, "SQRT", _math(N, L, "ADD", _math(N, L, "MULTIPLY", dx, dx), _math(N, L, "MULTIPLY", dy, dy)))
    mr = N.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    L.new(r, mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    vig = _cval(N, "vignette", 0.3)
    k = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", mr.outputs["Result"], vig))
    vm = N.new("ShaderNodeMix")
    vm.data_type = "RGBA"
    vm.blend_type = "MULTIPLY"
    vm.inputs[0].default_value = 1.0
    L.new(img, vm.inputs[6])
    comb = N.new("CompositorNodeCombineColor")
    for ch in ("Red", "Green", "Blue"):
        L.new(k, comb.inputs[ch])
    comb.inputs["Alpha"].default_value = 1.0
    L.new(comb.outputs[0], vm.inputs[7])
    img = vm.outputs[2]

    out = N.new("NodeGroupOutput")
    L.new(img, out.inputs[0])
    sc.compositing_node_group = ng
    return ng


def _cval(N, name, v):
    n = N.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


# ------------------------------------------------------------------ apply a preset
def resolve(name, mood=None):
    p = PRESETS[name]
    g = dict(p["grade"])
    haze = list(p["haze"])
    amb = p["amb"]
    sun = list(p["sun"])
    if mood:
        m = MOODS[mood] if isinstance(mood, str) else dict(mood)
        for k, v in m.items():
            if k == "sat_mul":
                g["sat"] *= v
            elif k == "gain_mul":
                g["gain"] *= v
            elif k == "haze_mul":
                haze[1] = min(haze[1] * v, 0.95)
            elif k == "amb_mul":
                amb *= v
            elif k == "sun_mul":
                sun[0] *= v
            elif k == "temp":
                g["temp"] = g["temp"] + v
            else:
                g[k] = v
    return p, g, haze, amb, sun


def apply(sc, sun_ob, world, name, mood=None):
    p, g, haze, amb, sun = resolve(name, mood)
    energy, scol, elev, azim, angle = sun
    sun_ob.data.energy = energy
    sun_ob.data.color = lin(scol)[:3]
    sun_ob.data.angle = math.radians(angle)
    rx = math.radians(90 - elev)
    rz = math.radians(azim)
    sun_ob.rotation_euler = (rx, 0, rz)
    to_sun = Euler((rx, 0, rz)).to_matrix() @ Vector((0, 0, 1))

    N = world.node_tree.nodes
    top, hor, gnd, vis = p["sky"]
    N["sky_top"].outputs[0].default_value = lin(top)
    N["sky_hor"].outputs[0].default_value = lin(hor)
    N["sky_mid"].outputs[0].default_value = lin(p.get("sky_mid", hor))
    N["sky_gnd"].outputs[0].default_value = lin(gnd)
    N["sky_vis"].outputs[0].default_value = vis
    N["amb"].outputs[0].default_value = amb
    N["amb_top"].outputs[0].default_value = lin(p["amb_top"])
    N["amb_ground"].outputs[0].default_value = lin(p["amb_ground"])
    cover, ccol, cshadow = p["clouds"]
    N["cloud_cover"].outputs[0].default_value = cover
    N["cloud_col"].outputs[0].default_value = lin(ccol)
    N["cloud_shadow"].outputs[0].default_value = lin(cshadow)
    gcol, gamt = p["glow"]
    N["glow_col"].outputs[0].default_value = lin(gcol)
    N["glow_amt"].outputs[0].default_value = gamt
    sd = N["sun_dir"]
    for i in range(3):
        sd.inputs[i].default_value = to_sun[i]

    ng = sc.compositing_node_group
    if ng is None or ng.name != COMP_NAME:
        return
    C = ng.nodes
    hcol, hamt, hdist, hstart = haze
    # haze colour in scene-linear, matched to what the camera sees at the horizon
    C["haze_col"].outputs[0].default_value = _mul(lin(hcol), vis)
    C["haze_amt"].outputs[0].default_value = hamt
    C["haze_dist"].outputs[0].default_value = hdist
    C["haze_start"].outputs[0].default_value = hstart
    thr, strength, size = g["bloom"]
    b = C["bloom"]
    b.inputs["Threshold"].default_value = thr
    b.inputs["Strength"].default_value = strength
    b.inputs["Size"].default_value = size
    wb = C["wb"]
    # White Point type: output temperature lower than input = warmer picture
    wb.inputs["Input Temperature"].default_value = 6500.0
    wb.inputs["Output Temperature"].default_value = 6500.0 - g["temp"]
    wb.inputs["Input Tint"].default_value = 10.0
    wb.inputs["Output Tint"].default_value = 10.0 - g["tint"]
    lgg = C["lgg"]
    lift = lin(g["lift"])
    lgg.inputs["Color Offset"].default_value = (lift[0], lift[1], lift[2], 1.0)
    lgg.inputs["Base Slope"].default_value = g["gain"]
    C["sat"].outputs[0].default_value = g["sat"]
    C["vignette"].outputs[0].default_value = g["vignette"]
    vt, lk = g["look"]
    try:
        if sc.view_settings.view_transform != vt:
            sc.view_settings.view_transform = vt
        if sc.view_settings.look != lk:
            sc.view_settings.look = lk
    except TypeError:
        pass


# ------------------------------------------------------------------ depth of field
def dof(cam, pos, look, fstop=None, focus=None, blur=None):
    """fstop: human-scale f-stop (2.0 = portrait look).  blur: optional strength multiplier.
    focus: optional focus distance override (units) or a world point."""
    d = cam.data.dof
    if not fstop and not blur:
        d.use_dof = False
        return
    d.use_dof = True
    f = float(fstop or 2.0) * UNIT_SCALE / float(blur or 1.0)
    d.aperture_fstop = max(f, 0.05)
    d.aperture_blades = 0
    if focus is None:
        d.focus_distance = (Vector(pos) - Vector(look)).length
    elif isinstance(focus, (int, float)):
        d.focus_distance = float(focus)
    else:
        d.focus_distance = (Vector(pos) - Vector(focus)).length


# ------------------------------------------------------------------ materials
def _coords(N, L, plane):
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    a, b = {"xz": ("X", "Z"), "yz": ("Y", "Z"), "xy": ("X", "Y")}[plane]
    L.new(sep.outputs[a], comb.inputs["X"])
    L.new(sep.outputs[b], comb.inputs["Y"])
    return tc.outputs["Object"], comb.outputs[0]


def _noise(N, L, vec, scale, detail=3.0, rough=0.5, distortion=0.0, dims="3D", stretch=None):
    if stretch is not None:
        mp = N.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        L.new(vec, mp.inputs["Vector"])
        vec = mp.outputs[0]
    t = N.new("ShaderNodeTexNoise")
    t.noise_dimensions = dims
    t.inputs["Scale"].default_value = scale
    t.inputs["Detail"].default_value = detail
    t.inputs["Roughness"].default_value = rough
    t.inputs["Distortion"].default_value = distortion
    L.new(vec, t.inputs["Vector"])
    return t.outputs["Fac"]


def _remap(N, L, v, a, b, c, d, smooth=False):
    m = N.new("ShaderNodeMapRange")
    if smooth:
        m.interpolation_type = "SMOOTHSTEP"
    L.new(v, m.inputs["Value"])
    m.inputs["From Min"].default_value = a
    m.inputs["From Max"].default_value = b
    m.inputs["To Min"].default_value = c
    m.inputs["To Max"].default_value = d
    return m.outputs["Result"]


def _bump(N, L, height, strength, distance, normal=None):
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = distance
    L.new(height, bp.inputs["Height"])
    if normal is not None:
        L.new(normal, bp.inputs["Normal"])
    return bp.outputs["Normal"]


def plain(m, color, rough, emit):
    """Subtle large-scale value/roughness drift and micro bump for flat coloured parts."""
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    base = lin(color)
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = base
        b.inputs["Emission Strength"].default_value = emit
        return m
    tc = N.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    big = _noise(N, L, obj, 0.35, 2.0, 0.5)
    fine = _noise(N, L, obj, 7.0, 3.0, 0.55)
    b_col = _scale(N, L, _rgb(N, "base", base), _remap(N, L, big, 0.3, 0.7, 0.965, 1.02))
    L.new(b_col, b.inputs["Base Color"])
    L.new(_remap(N, L, big, 0.3, 0.7, max(rough - 0.06, 0.02), min(rough + 0.08, 1.0)), b.inputs["Roughness"])
    L.new(_bump(N, L, fine, 0.035, 0.02), b.inputs["Normal"])
    return m


def textured(m, kind, c1, c2, scale=1.0, plane="xz", c3=None, rough=0.8):
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    obj, uv = _coords(N, L, plane)

    def brick_pair(width, row, mortar, smooth, offset=0.5, squash=1.0, mortar_col=None):
        t = N.new("ShaderNodeTexBrick")
        r = N.new("ShaderNodeTexBrick")
        for tex in (t, r):
            tex.inputs["Scale"].default_value = scale
            tex.inputs["Brick Width"].default_value = width
            tex.inputs["Row Height"].default_value = row
            tex.inputs["Mortar Size"].default_value = mortar
            tex.inputs["Mortar Smooth"].default_value = smooth
            tex.offset = offset
            tex.squash = squash
            L.new(uv, tex.inputs["Vector"])
        t.inputs["Color1"].default_value = lin(c1)
        t.inputs["Color2"].default_value = lin(c2)
        t.inputs["Mortar"].default_value = mortar_col or lin(c3 or "#666666")
        r.inputs["Color1"].default_value = (0, 0, 0, 1)
        r.inputs["Color2"].default_value = (1, 1, 1, 1)
        r.inputs["Mortar"].default_value = (0.5, 0.5, 0.5, 1)
        r.inputs["Bias"].default_value = 0.0
        rs = N.new("ShaderNodeSeparateColor")
        L.new(r.outputs["Color"], rs.inputs[0])
        return t.outputs["Color"], t.outputs["Fac"], rs.outputs[0]

    dirt = _noise(N, L, obj, 0.07, 4.0, 0.6)          # ~15 unit blotches
    grain = _noise(N, L, obj, 9.0 * max(scale, 0.5), 4.0, 0.6)

    if kind in ("brick", "planks", "checker"):
        mortar_given = c3 is not None
        if kind == "brick":
            mc = lin(c3) if mortar_given else lin("#6b6660")
            if mortar_given:
                mc = _mul(mc, 0.8)
            col, fac, rnd = brick_pair(0.5, 0.25, 0.02, 0.25, mortar_col=mc)
            var, bump_h, bump_s = 0.11, 0.6, 0.5
        elif kind == "planks":
            mc = lin(c3) if mortar_given else _mul(lin(c2), 0.35)
            col, fac, rnd = brick_pair(6.0, 0.55, 0.012, 0.2, mortar_col=mc)
            var, bump_h, bump_s = 0.13, 0.6, 0.4
        else:
            # brick texture laid out as a square grid: per-tile variation + thin grout
            mc = lin(c3) if mortar_given else lin("#5f5b56")
            col_b, fac, rnd = brick_pair(1.0, 1.0, 0.012, 0.3, offset=0.0, mortar_col=mc)
            chk = N.new("ShaderNodeTexChecker")
            chk.inputs["Color1"].default_value = lin(c1)
            chk.inputs["Color2"].default_value = lin(c2)
            chk.inputs["Scale"].default_value = scale
            # nudge into the tile so checker and grid agree exactly
            L.new(uv, chk.inputs["Vector"])
            col = _mix(N, L, _math(N, L, "MULTIPLY", fac, 0.85), chk.outputs["Color"], mc)
            var, bump_h, bump_s = 0.06, 0.3, 0.35
        # per-brick brightness variation of +-var
        k = _remap(N, L, rnd, 0.0, 1.0, 1.0 - var, 1.0 + var)
        col = _scale(N, L, col, k)
        if kind == "planks":
            # wood grain: noise stretched along the board, offset per board
            off = N.new("ShaderNodeCombineXYZ")
            L.new(_math(N, L, "MULTIPLY", rnd, 37.0), off.inputs["X"])
            L.new(_math(N, L, "MULTIPLY", rnd, 11.0), off.inputs["Y"])
            add = N.new("ShaderNodeVectorMath")
            add.operation = "ADD"
            L.new(uv, add.inputs[0])
            L.new(off.outputs[0], add.inputs[1])
            g1 = _noise(N, L, add.outputs[0], 2.2 * scale, 5.0, 0.6, distortion=1.4, dims="3D",
                        stretch=(0.12, 3.2, 1.0))
            wave = N.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "Y"
            wave.inputs["Scale"].default_value = 6.0 * scale
            wave.inputs["Distortion"].default_value = 6.0
            wave.inputs["Detail"].default_value = 3.0
            L.new(add.outputs[0], wave.inputs["Vector"])
            gr = _math(N, L, "MULTIPLY", g1, wave.outputs["Fac"])
            gk = _remap(N, L, gr, 0.1, 0.6, 1.08, 0.72)
            col = _scale(N, L, col, gk)
            grain = _math(N, L, "ADD", _math(N, L, "MULTIPLY", gr, 0.6), _math(N, L, "MULTIPLY", grain, 0.4))
        # large-scale dirt + fine grain on the colour
        col = _scale(N, L, col, _remap(N, L, dirt, 0.3, 0.75, 0.84, 1.03))
        col = _scale(N, L, col, _remap(N, L, grain, 0.3, 0.7, 0.95, 1.04))
        L.new(col, b.inputs["Base Color"])
        h = _math(N, L, "ADD", _math(N, L, "MULTIPLY", fac, -1.0), _math(N, L, "MULTIPLY", grain, 0.18))
        L.new(_bump(N, L, h, bump_s, 0.02 * bump_h / max(scale, 0.3)), b.inputs["Normal"])
        r = _math(N, L, "ADD", _remap(N, L, grain, 0.3, 0.7, rough - 0.08, rough + 0.06),
                  _math(N, L, "MULTIPLY", fac, 0.12))
        L.new(_remap(N, L, _math(N, L, "ADD", r, _remap(N, L, dirt, 0.3, 0.7, -0.05, 0.06)), 0, 1, 0, 1),
              b.inputs["Roughness"])
        return m

    if kind == "stripes":
        t = N.new("ShaderNodeTexBrick")
        t.inputs["Color1"].default_value = lin(c1)
        t.inputs["Color2"].default_value = lin(c2)
        t.inputs["Mortar"].default_value = lin(c3 or c1)
        t.inputs["Scale"].default_value = scale
        t.inputs["Brick Width"].default_value = 1000.0
        t.inputs["Row Height"].default_value = 0.5
        t.inputs["Mortar Size"].default_value = 0.0
        t.offset = 0.0
        L.new(uv, t.inputs["Vector"])
        fab = _noise(N, L, obj, 18.0, 2.0, 0.5)
        col = _scale(N, L, t.outputs["Color"], _remap(N, L, dirt, 0.3, 0.7, 0.95, 1.02))
        col = _scale(N, L, col, _remap(N, L, fab, 0.3, 0.7, 0.97, 1.02))
        L.new(col, b.inputs["Base Color"])
        L.new(_bump(N, L, fab, 0.06, 0.02), b.inputs["Normal"])
        L.new(_remap(N, L, fab, 0.3, 0.7, rough - 0.05, min(rough + 0.05, 1.0)), b.inputs["Roughness"])
        return m

    # 'noise': soft large variation c1..c2 (as before) + fine clumpy detail and relief.
    # Works for grass (bumpy, speckled) and water (rippled, sheen) alike.
    t = N.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = scale
    t.inputs["Detail"].default_value = 4.0
    L.new(obj, t.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin(c1)
    ramp.color_ramp.elements[1].color = lin(c2)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    L.new(t.outputs["Fac"], ramp.inputs["Fac"])
    fs = min(max(scale * 25.0, 1.2), 10.0)
    fine = _noise(N, L, obj, fs, 6.0, 0.62, distortion=0.3)
    mid = _noise(N, L, obj, fs * 0.22, 3.0, 0.5)
    vor = N.new("ShaderNodeTexVoronoi")
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = fs * 1.6
    L.new(obj, vor.inputs["Vector"])
    speck = _remap(N, L, vor.outputs["Distance"], 0.0, 0.6, 0.0, 1.0)
    col = _scale(N, L, ramp.outputs["Color"], _remap(N, L, fine, 0.3, 0.7, 0.86, 1.1))
    col = _scale(N, L, col, _remap(N, L, mid, 0.3, 0.7, 0.92, 1.06))
    col = _scale(N, L, col, _remap(N, L, speck, 0.0, 1.0, 1.04, 0.94))
    L.new(col, b.inputs["Base Color"])
    h = _math(N, L, "ADD", fine, _math(N, L, "MULTIPLY", speck, 0.35))
    L.new(_bump(N, L, h, 0.35, 0.06), b.inputs["Normal"])
    L.new(_remap(N, L, fine, 0.3, 0.7, max(rough - 0.12, 0.05), min(rough + 0.08, 1.0)), b.inputs["Roughness"])
    return m
