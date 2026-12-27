"""The hijab: a soft shell around the head with the face cut open, a band at the forehead, and a drape over the
shoulders. Parented to the head, so it moves with it."""
import bpy

ROSE, ROSE_DARK = "#e7839f", "#c9607f"


def build(D):
    k = D.k
    av = D.CAST["girl"]
    k.use_collection(av.coll)
    cloth = k.mat("hijab", ROSE, 0.85)
    band = k.mat("hijab_band", ROSE_DARK, 0.85)
    g = k.group("hijab", (0, 0, 0), parent=av.head)

    def cutter(name, r, depth, y):
        c = k.add(name, k.cyl(r, depth, 64), None, (0, y, -0.03), rot=(90, 0, 0), parent=g)
        c.scale = (0.98, 1.1, 1.0)
        c.hide_render = True
        c.hide_viewport = True
        return c

    face = cutter("hijab_cut", 0.5, 3.0, -0.8)

    def cut(ob, c):
        m = ob.modifiers.new("cut_" + c.name, "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"

    # a smooth dome over the head that closes under the chin, with the face cut open
    dome = k.add("hijab_dome", k.ball(0.82, 1.0, 0.95, 1.12), cloth, (0, 0.04, 0.0), parent=g, smooth=True)
    cut(dome, face)
    # the soft drape over the shoulders and chest
    k.add("hijab_drape", k.ball(1.0, 1.12, 0.78, 0.42), cloth, (0, -0.04, 1.72), parent=av.body, smooth=True)
    # the inner cap framing the face
    rim = k.add("hijab_rim", k.cyl(0.54, 0.12, 64), band, (0, -0.64, -0.03), rot=(90, 0, 0), parent=g)
    rim.scale = (0.98, 1.1, 1.0)
    cut(rim, cutter("hijab_rim_hole", 0.47, 0.6, -0.64))


def begin(D, sh, t):
    pass


def char(D, sh, who, cs, av, t):
    pass


FX = {}
