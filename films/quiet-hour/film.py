"""The Quiet Hour: this film's own costumes and hand props (hooks called by engine/director.py).

Costumes (always on): Noor's white hijab and rosy cheeks, Grandma's navy hijab, the guards' fluffy pink slippers.
Per-character keys used in shots.py:
    card="hello" | [(time, "hello"), (time, "idea"), ...]     the card held at the chest (pose HOLD_CARD)
        Noor's cards: blank, hello, idea, truck, thanks.  The mayor's: blank, winner.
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


def card_prop(D, who, faces, fwd=SH.CARD_FWD, gold=False):
    k = D.k
    av = D.CAST[who]
    k.use_collection(av.coll)
    g = k.group("card_" + who, (0, 0, 0), rot=(fwd, 0, 0), parent=av.hand_r)
    paper = k.group("card_paper_" + who, (-1.5, -0.45, -0.25), rot=(90, 0, 0), parent=g)
    k.add("cd_sheet_" + who, k.box(2.5, 1.75, 0.06), k.mat("cd_sheet", "#fffdf6", 0.8), (0, 0, 0), parent=paper, bevel=0.02)
    if gold:
        k.add("cd_border_" + who, k.box(2.36, 1.6, 0.02), k.mat("cd_gold", "#f2c230", 0.4), (0, 0, 0.035), parent=paper)
        k.add("cd_inner_" + who, k.box(2.16, 1.4, 0.02), k.mat("cd_sheet", "#fffdf6", 0.8), (0, 0, 0.045), parent=paper)
    objs = {}
    for name, (body, size, color) in faces.items():
        if not body:
            objs[name] = None
            continue
        objs[name] = k.text(body, size, color, (0, 0, 0.07), rot=(0, 0, 0), parent=paper, extrude=0.01, line=0.92, name="cd_%s_%s" % (who, name))
    CARDS[who] = dict(group=g, faces=objs)


def build(D):
    hijab(D, "noor", "#f6f3ec", "#e4ddd0")
    cheeks(D, "noor")
    hijab(D, "gma", "#2f4f8f", "#243d70")
    for g in ("guard", "guard2"):
        slippers(D, g)
    ink = "#1c1c22"
    card_prop(D, "noor", {"blank": ("", 0, ""), "hello": ("HELLO.", 0.52, ink), "idea": ("MY IDEA:", 0.44, "#2f4f8f"),
                          "truck": ("LET THE\nICE CREAM\nTRUCK SING!", 0.27, "#d7266b"), "thanks": ("THANK\nYOU.", 0.46, ink)})
    card_prop(D, "mayor", {"blank": ("", 0, ""), "winner": ("WINNER", 0.46, "#c8961a")}, gold=True)


def begin(D, sh, t):
    for c in CARDS.values():
        D.set_visible(c["group"], False)
        for ob in c["faces"].values():
            if ob is not None:
                D.set_visible(ob, False)


def char(D, sh, who, cs, av, t):
    if "card" in cs and who in CARDS:
        c = CARDS[who]
        spec = cs["card"]
        name = spec
        if isinstance(spec, list):
            name = spec[0][1]
            for tt, nm in spec:
                if t >= tt:
                    name = nm
        D.set_visible(c["group"], True)
        ob = c["faces"].get(name)
        if ob is not None:
            D.set_visible(ob, True)


FX = {}
