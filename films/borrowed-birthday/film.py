"""Borrowed Birthday: this film's own costumes and hand props (hooks called by engine/director.py).

Costumes (always on): Noor's white hijab and rosy cheeks, Grandma's navy hijab, Reem's rosy cheeks, Lina's yellow skirt
and pigtails, the guards' fluffy pink slippers.
Per-character keys used in shots.py:
    candle=True | [(time, True/False), ...]   a lit birthday candle in the right hand (pose OFFER holds it out)
    balloon=True                              Noor's red balloon on a string, in the left hand
    hats=0..2                                 party hats stacked on Lina's head
"""
import shots as SH

CARDS = {}          # who -> {"group": g, "faces": {name: obj}}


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
        c.hide_render = True
        c.hide_viewport = True
        return c

    def cut(ob, c):
        m = ob.modifiers.new("cut_" + c.name, "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"

    face = cutter("hj_cut_" + who, 0.5, 3.0, -0.8)
    dome = k.add("hj_dome_" + who, k.ball(0.76, 1.0, 1.0, 1.1), cloth, (0, 0.03, 0.02), parent=g, smooth=True)
    cut(dome, face)
    rim = k.add("hj_rim_" + who, k.cyl(0.54, 0.12, 64), band, (0, -0.64, -0.03), rot=(90, 0, 0), parent=g)
    rim.scale = (0.98, 1.1, 1.0)
    cut(rim, cutter("hj_rimhole_" + who, 0.47, 0.6, -0.64))
    # the soft drape over the shoulders and chest, on the body so it doesn't swing with the head
    k.add("hj_drape_" + who, k.ball(1.0, 1.12, 0.78, 0.42), cloth, (0, -0.04, 1.72), parent=av.body, smooth=True)
    k.add("hj_fold_" + who, k.ball(0.62, 1.0, 0.5, 0.75), cloth, (-0.35, -0.42, 1.45), rot=(0, 18, 0), parent=av.body, smooth=True)


def cheeks(D, who, col="#f2a0a6"):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    m = k.mat("cheek_" + who, col, 0.7)
    for sx in (-1, 1):
        k.add("cheek_" + who, k.ball(0.11, 1.4, 0.3, 0.8), m, (sx * 0.33, -0.5, -0.12), rot=(0, 0, sx * 34), parent=av.head, smooth=True)


def slippers(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    fluff = k.mat_tex("slipper_" + who, "noise", "#ff9fc4", "#ffd1e3", 1.6)
    for key in ("l", "r"):
        k.add("slipper_" + who, k.ball(0.62, 1.0, 1.32, 0.48), fluff, (0, -0.12, -1.22), parent=av.leg[key], smooth=True)
        k.add("pompom_" + who, k.ball(0.26), k.mat("pompom", "#ffffff", 0.9), (0, -0.85, -0.98), parent=av.leg[key], smooth=True)



PROPS = {}          # (who, kind) -> [objects]


def lina_look(D):
    k = D.k
    av = D.CAST["lina"]
    k.use_collection(av.coll)
    dress = k.mat("lina_dress", "#ffd400", 0.7)
    k.add("lina_skirt", k.cone(1.55, 1.15, 32, r2=1.12), dress, (0, 0, 0.35), parent=av.body)
    k.add("lina_hem", k.cyl(1.58, 0.12, 32), k.mat("lina_hem", "#ffffff", 0.6), (0, 0, -0.18), parent=av.body)
    hair = k.mat("lina_hair", "#3a2418", 0.8)
    bow = k.mat("lina_bow", "#ff5d8f", 0.5)
    for sx in (-1, 1):
        k.add("lina_tail", k.ball(0.3, 1, 1, 1.5), hair, (sx * 0.86, 0.15, 0.05), rot=(0, sx * 20, 0), parent=av.head, smooth=True)
        k.add("lina_tie", k.ball(0.14), bow, (sx * 0.74, 0.12, 0.35), parent=av.head, smooth=True)


def hats(D):
    k = D.k
    av = D.CAST["lina"]
    k.use_collection(av.coll)
    out = []
    for i, (c1, c2) in enumerate((("#3fa0d8", "#ffffff"), ("#ff5d8f", "#ffd400"))):
        g = k.group("hat%d" % i, (0.12 * (1 if i else -1), 0.0, 0.62 + i * 0.7), rot=(0, (-8, 10)[i], 0), parent=av.head)
        k.add("hat_cone", k.cone(0.55, 1.2, 24), k.mat_tex("hat%d" % i, "stripes", c1, c2, 3.0, plane="xz"), (0, 0, 0.6), parent=g)
        k.add("hat_pom", k.ball(0.17), k.mat("hat_pom%d" % i, c2, 0.8), (0, 0, 1.25), parent=g, smooth=True)
        out.append(g)
    PROPS[("lina", "hats")] = out


def candle(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    g = k.group("hcandle_" + who, (0, 0, 0), rot=(SH.OFFER_FWD, 0, 0), parent=av.hand_r)
    k.add("hc_wax_" + who, k.cyl(0.09, 0.8, 12), k.mat_tex("hc_wax", "stripes", "#ffffff", "#3fa0d8", 3.0, plane="xz"), (0, -0.2, 0.45), parent=g)
    k.add("hc_flame_" + who, k.ball(0.12, 1, 1, 1.8), k.mat("hc_flame", "#ffc04d", 0.3, emit=12.0), (0, -0.2, 1.03), parent=g, smooth=True)
    PROPS[(who, "candle")] = [g]


def balloon(D, who):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    g = k.group("balloon_" + who, (0, 0, 0), rot=(SH.OFFER_FWD, 0, 0), parent=av.hand_l)
    k.add("bl_string", k.box(0.03, 0.03, 3.2), k.mat("bl_string", "#f2f2f2", 0.6), (0, -0.2, 1.6), parent=g)
    k.add("bl_ball", k.ball(0.95, 1, 1, 1.2), k.mat("bl_red", "#e8323c", 0.2), (0, -0.2, 4.2), parent=g, smooth=True)
    k.add("bl_knot", k.cone(0.14, 0.22, 10), k.mat("bl_red", "#e8323c", 0.2), (0, -0.2, 3.05), parent=g)
    PROPS[(who, "balloon")] = [g]


def build(D):
    hijab(D, "noor", "#f6f3ec", "#e4ddd0")
    cheeks(D, "noor")
    cheeks(D, "kid")
    cheeks(D, "lina")
    hijab(D, "gma", "#2f4f8f", "#243d70")
    lina_look(D)
    hats(D)
    for g in ("guard", "guard2"):
        slippers(D, g)
    for who in ("dad", "gma", "noor", "kid", "guard", "guard2", "mayor"):
        candle(D, who)
    balloon(D, "noor")


def begin(D, sh, t):
    for objs in PROPS.values():
        for g in objs:
            D.set_visible(g, False)


def _at(spec, t):
    if isinstance(spec, list):
        v = spec[0][1]
        for tt, x in spec:
            if t >= tt:
                v = x
        return v
    return spec


def char(D, sh, who, cs, av, t):
    if cs.get("candle") and _at(cs["candle"], t) and (who, "candle") in PROPS:
        D.set_visible(PROPS[(who, "candle")][0], True)
    if cs.get("balloon") and (who, "balloon") in PROPS:
        D.set_visible(PROPS[(who, "balloon")][0], True)
    if who == "lina":
        n = _at(cs.get("hats", 0), t) or 0
        for i, g in enumerate(PROPS[("lina", "hats")]):
            if i < n:
                D.set_visible(g, True)


FX = {}
