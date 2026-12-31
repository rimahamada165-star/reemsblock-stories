"""Break the Rules: this film's costumes and effects (hooks called by engine/director.py).

Costumes (always on):
  soldiers s1..s7   a round combat helmet with goggles on its front, a tactical vest with pouches, a rifle slung
                    across the back; s2 and s4 also carry a riot shield that says SCHOOL
  sarge (s3)        a red beret, black sunglasses, a vest with a badge
  jay               a red bandana headband and a backpack
  mira              a teal hijab
  tobi              a backpack
Embers drift up through every warzone shot (the set's "embers" group).
"""
import math

SOLDIERS = ["s1", "s2", "s4", "s5", "s6", "s7"]
SHIELDS = ["s2", "s4"]


def _cut(ob, cutter):
    m = ob.modifiers.new("cut_" + cutter.name, "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", cutter, "EXACT"


def _hidden(c):
    c.hide_render = True
    c.hide_viewport = True
    return c


def helmet(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    shell = k.mat_tex("helmet_shell", "noise", "#3c4530", "#4d573a", 2.2, rough=0.7)
    strap = k.mat("helmet_strap", "#1e1f1a", 0.7)
    lens = k.mat("goggle_lens", "#d88a30", 0.1)
    frame = k.mat("goggle_frame", "#15161a", 0.4)
    g = k.group("helmet_" + who, (0, 0, 0), parent=av.head)
    dome = k.add("helmet_dome_" + who, k.ball(0.8, 1.0, 1.0, 0.78), shell, (0, 0.02, 0.2), parent=g, smooth=True)
    _cut(dome, _hidden(k.add("helmet_cut_" + who, k.box(3, 3, 2), None, (0, 0, -0.85), parent=g)))
    k.add("helmet_rim_" + who, k.cyl(0.84, 0.12, 48), shell, (0, 0.02, 0.2), parent=g, bevel=0.04)
    # goggles pushed up on the front of the helmet
    k.add("goggle_band_" + who, k.cyl(0.815, 0.14, 48), strap, (0, 0.02, 0.48), parent=g)
    for sx in (-1, 1):
        k.add("goggle_frame_" + who, k.cyl(0.21, 0.14, 24), frame, (sx * 0.24, -0.7, 0.52), rot=(78, 0, 0), parent=g, bevel=0.03)
        k.add("goggle_lens_" + who, k.cyl(0.16, 0.06, 24), lens, (sx * 0.24, -0.78, 0.53), rot=(78, 0, 0), parent=g)
    # chin strap down the sides of the face
    for sx in (-1, 1):
        k.add("chin_strap_" + who, k.box(0.06, 0.08, 0.7), strap, (sx * 0.61, -0.1, -0.1), parent=g)


def vest(D, who, badge=False):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    m = k.mat_tex("vest_cloth", "noise", "#2c3122", "#383f2b", 3.5, rough=0.85)
    pouch = k.mat_tex("vest_pouch", "noise", "#3a4130", "#465038", 3.5, rough=0.85)
    buckle = k.mat("vest_buckle", "#141414", 0.4)
    k.add("vest_" + who, k.box(2.1, 1.18, 1.55), m, (0, 0, 1.18), parent=av.body, bevel=0.1)
    for sx in (-1, 1):
        k.add("vest_strap_" + who, k.box(0.42, 1.12, 0.5), m, (sx * 0.62, 0, 2.02), parent=av.body, bevel=0.06)
    for i, x in enumerate((-0.62, -0.2, 0.22)):
        k.add("vest_pouch_" + who, k.box(0.36, 0.22, 0.5), pouch, (x, -0.68, 0.78), parent=av.body, bevel=0.05)
        k.add("vest_flap_" + who, k.box(0.38, 0.24, 0.14), buckle if i == 1 else pouch, (x, -0.69, 1.0), parent=av.body, bevel=0.03)
    k.add("vest_radio_" + who, k.box(0.28, 0.2, 0.62), buckle, (0.68, -0.68, 1.55), parent=av.body, bevel=0.05)
    k.add("vest_antenna_" + who, k.cyl(0.025, 0.9, 6), buckle, (0.76, -0.68, 2.25), parent=av.body)
    if badge:
        k.add("vest_badge_" + who, k.cyl(0.17, 0.05, 6), k.mat("badge_gold", "#e0b44c", 0.3), (-0.55, -0.62, 1.62), rot=(90, 0, 0), parent=av.body)


def rifle_on_back(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    gun = k.mat("rifle_black", "#18191c", 0.45)
    wood = k.mat("rifle_stock", "#3a2a1e", 0.6)
    g = k.group("rifle_" + who, (0, 0.72, 1.15), (0, -38, 0), parent=av.body)
    k.add("rifle_body_" + who, k.box(0.22, 0.22, 2.4), gun, (0, 0, 0), parent=g, bevel=0.04)
    k.add("rifle_barrel_" + who, k.cyl(0.06, 1.0, 10), gun, (0, 0, 1.6), parent=g)
    k.add("rifle_stock_" + who, k.box(0.26, 0.3, 0.9), wood, (0, 0, -1.5), parent=g, bevel=0.05)
    k.add("rifle_mag_" + who, k.box(0.18, 0.4, 0.5), gun, (0, 0.26, 0.2), parent=g, bevel=0.03)
    k.add("rifle_sling_" + who, k.box(0.08, 0.05, 2.6), k.mat("sling", "#2a2a22", 0.7), (0.0, -0.25, 0.0), rot=(0, 76, 0), parent=g)


def shield(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    g = k.group("shield_" + who, (0, 0, 0), parent=av.hand_l)
    clear = k.mat("shield_clear", "#5a6a78", 0.15)
    rim = k.mat("shield_rim", "#121316", 0.4)
    k.add("shield_plate_" + who, k.box(1.9, 0.12, 3.2), clear, (0.55, -0.55, 0.3), parent=g, bevel=0.08)
    k.add("shield_rim_" + who, k.box(2.0, 0.08, 0.2), rim, (0.55, -0.6, 1.9), parent=g, bevel=0.04)
    k.text("SCHOOL", 0.42, "#ffffff", (0.55, -0.63, 0.75), rot=(90, 0, 0), parent=g, font="black", extrude=0.02)


def beret_and_shades(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    red = k.mat("beret_red", "#8a1c1f", 0.85)
    k.add("beret_" + who, k.ball(0.72, 1.0, 1.0, 0.36), red, (0.12, 0.04, 0.66), rot=(0, -12, 0), parent=av.head, smooth=True)
    k.add("beret_band_" + who, k.cyl(0.64, 0.12, 40), k.mat("beret_band", "#1a1414", 0.6), (0, 0, 0.58), parent=av.head)
    k.add("beret_pin_" + who, k.cyl(0.1, 0.05, 6), k.mat("badge_gold", "#e0b44c", 0.3), (-0.3, -0.62, 0.66), rot=(90, 0, 0), parent=av.head)
    shades = k.mat("shades", "#0b0b0e", 0.08)
    for sx in (-1, 1):
        k.add("shade_lens_" + who, k.box(0.42, 0.06, 0.26), shades, (sx * 0.27, -0.64, 0.1), parent=av.head, bevel=0.05)
    k.add("shade_bridge_" + who, k.box(0.16, 0.05, 0.05), shades, (0, -0.64, 0.17), parent=av.head)


def headband(D, who, col="#c8282a"):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    m = k.mat("bandana_" + who, col, 0.8)
    k.add("bandana_" + who, k.cyl(0.64, 0.2, 40), m, (0, 0, 0.42), parent=av.head)
    for sx in (-1, 1):
        k.add("bandana_tail_" + who, k.box(0.12, 0.5, 0.16), m, (sx * 0.12, 0.85, 0.38), rot=(-20, 0, sx * 20), parent=av.head)


def backpack(D, who, col):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    m = k.mat("pack_" + who, col, 0.7)
    dark = k.mat("pack_strap", "#1c1c22", 0.7)
    k.add("pack_" + who, k.box(1.6, 0.7, 1.7), m, (0, 0.88, 1.05), parent=av.body, bevel=0.2)
    k.add("pack_pocket_" + who, k.box(1.1, 0.25, 0.7), m, (0, 1.28, 0.7), parent=av.body, bevel=0.1)
    for sx in (-1, 1):
        k.add("pack_strap_" + who, k.box(0.2, 1.1, 0.12), dark, (sx * 0.55, 0.0, 2.0), parent=av.body)


def hijab(D, who, cloth_col, band_col):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    cloth = k.mat("hijab_" + who, cloth_col, 0.9)
    band = k.mat("hijab_band_" + who, band_col, 0.9)
    g = k.group("hijab_" + who, (0, 0, 0), parent=av.head)

    def cutter(name, r, depth, y):
        c = k.add(name, k.cyl(r, depth, 64), None, (0, y, -0.03), rot=(90, 0, 0), parent=g)
        c.scale = (0.98, 1.1, 1.0)
        return _hidden(c)

    dome = k.add("hj_dome_" + who, k.ball(0.8, 1.0, 1.0, 1.1), cloth, (0, 0.0, -0.02), parent=g, smooth=True)
    _cut(dome, cutter("hj_cut_" + who, 0.5, 3.0, -0.8))
    neck = k.add("hj_neck_" + who, k.cyl(0.74, 0.7, 48), cloth, (0, 0.04, -0.93), parent=g, smooth=True)
    neck.scale = (1.0, 0.88, 1.0)
    rim = k.add("hj_rim_" + who, k.cyl(0.54, 0.12, 64), band, (0, -0.68, -0.03), rot=(90, 0, 0), parent=g)
    rim.scale = (0.98, 1.1, 1.0)
    _cut(rim, cutter("hj_rimhole_" + who, 0.47, 0.6, -0.68))
    k.add("hj_drape_" + who, k.ball(1.0, 1.12, 0.78, 0.42), cloth, (0, -0.04, 1.72), parent=av.body, smooth=True)


def build(D):
    for who in SOLDIERS:
        helmet(D, who)
        vest(D, who)
        rifle_on_back(D, who)
    for who in SHIELDS:
        shield(D, who)
    vest(D, "s3", badge=True)
    beret_and_shades(D, "s3")
    headband(D, "jay")
    backpack(D, "jay", "#262a33")
    backpack(D, "tobi", "#e0a020")
    hijab(D, "mira", "#2a9d96", "#1d6f6a")


def begin(D, sh, t):
    """Embers drift up and sideways on the hot air; each wraps around so there are always some in view."""
    emb = D.SETS["warzone"]["props"]["embers"]
    for i, e in enumerate(emb.children):
        s = e["seed"]
        x = -14 + (s * 97.3 % 1) * 28 + 1.6 * math.sin(t * 0.9 + s * 40)
        y = -24 + (s * 53.1 % 1) * 50
        z = (s * 31.7 % 1 * 16 + t * (1.2 + s)) % 16
        e.location = (x + 0.6 * t, y, z)
        e.rotation_euler = (t * 3 + s * 9, t * 2 + s * 5, 0)
