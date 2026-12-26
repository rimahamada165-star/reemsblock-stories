"""Build a film's sets and cast, then render it from its shot list. Runs inside Blender (tools/render.mjs,
tools/sheet.mjs and tools/info call it; you rarely run it by hand).

  Blender -b --factory-startup --python engine/director.py -- <film folder> <mode> [options]
  modes
    info                              the shot table (number, start-end, set.view)
    sheet [shot numbers...]           one still per shot                -> <out>/sheet/sNN.jpg
    frames                            every frame of the film           -> <out>/frames/fNNNNN.jpg
    times <seconds...>                stills at exact times             -> <out>/times/tSSS.SS.jpg
  options
    --res W H   --samples N   --fps N   --out DIR
    frames only:  --part I --parts N (this process renders every Nth frame, starting at I)
                  --shots 7 9 ...    (only these shots)   --from A --to B (frame range)   --skip-existing

Nothing is keyframed. For any time t the whole scene state is computed from the shot list and set directly, so any
frame can be rendered alone, in any order, by any number of processes.

A film folder holds:
  story.py   the script (TAKES)                              shots.py  SETS, CAST, WORDS3D (optional), build_shots()
  sets/      one module per location: build(k) -> {views, props, anchors}
  film.py    optional hooks for this film's own props and effects:
               build(D)                       after the sets and cast exist (make props, attach them to hands)
               begin(D, sh, t)                every frame, before the cast is posed (hide / reset your props)
               char(D, sh, who, cs, av, t)    every frame, for each character in the shot (extra per-character keys)
               FX = {"name": fn(D, sh, fx, t)}    your own effect kinds for a shot's fx list
"""
import importlib.util
import math
import sys
from math import sin, cos, pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector as V  # noqa: E402

import kit as k  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]


def opt(name, n, default, cast=int):
    if name in argv:
        i = argv.index(name)
        vals = argv[i + 1: i + 1 + n]
        del argv[i: i + 1 + n]
        return [cast(v) for v in vals]
    return default


def flag(name):
    if name in argv:
        argv.remove(name)
        return True
    return False


def many(name):
    """--name a b c (up to the next --option)."""
    if name not in argv:
        return []
    i = argv.index(name)
    j = i + 1
    while j < len(argv) and not argv[j].startswith("--"):
        j += 1
    vals = argv[i + 1: j]
    del argv[i: j]
    return vals


RES = opt("--res", 2, [1080, 1920])
SAMPLES = opt("--samples", 1, [32])[0]
FPS = opt("--fps", 1, [60])[0]
OUT = opt("--out", 1, [None], str)[0]
PART = opt("--part", 1, [0])[0]
PARTS = opt("--parts", 1, [1])[0]
FROM = opt("--from", 1, [None])[0]
TO = opt("--to", 1, [None])[0]
ONLY_SHOTS = [int(a) for a in many("--shots")]
SKIP = flag("--skip-existing")
FILM = Path(argv[0]).resolve()
mode = argv[1]
rest = argv[2:]
out = Path(OUT).resolve() if OUT else HERE.parent / "out" / FILM.name
sys.path.insert(0, str(FILM))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


SH = load_module("shots", FILM / "shots.py")
FM = load_module("film", FILM / "film.py") if (FILM / "film.py").exists() else None


# ------------------------------------------------------------------ helpers (also handed to film.py as D.*)
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def pop(x):
    """0..1 with a little overshoot."""
    x = clamp(x)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def set_visible(obj, on, scale=1.0):
    s = scale if on else 0.0
    obj.scale = (s, s, s)


class Director:
    """Everything a film's hooks need. D.k is the kit; D.SETS / D.CAST are the built sets and avatars."""
    k = k
    V = V
    clamp, ease, pop, set_visible = staticmethod(clamp), staticmethod(ease), staticmethod(pop), staticmethod(set_visible)

    def __init__(self):
        self.SETS, self.CAST, self.WORDS, self.SH = {}, {}, {}, SH
        self.cam_rot = self.cam_fwd = self.cam_right = self.O = self.S = None

    def make_word(self, key, body, size=1.0, color="#ffd84a", align="CENTER", line=0.95, shadow="#2a1f4a"):
        """A floating 3D word (bright face + dark drop shadow). Returns (front, back); also stored in D.WORDS[key]."""
        k.use_collection(self._fx)
        front = k.text(body or "X", size, color, rot=(0, 0, 0), extrude=0.09, emit=0.9, name="word_" + key, align=align, line=line)
        back = k.text(body or "X", size, shadow, (0.07, -0.07, -0.12), rot=(0, 0, 0), extrude=0.05, name="wordshadow_" + key,
                      parent=front, align=align, line=line)
        self.WORDS[key] = (front, back)
        return front, back

    def mouth(self, who):
        return self.CAST[who].mouth.matrix_world.translation


D = Director()

# ------------------------------------------------------------------ build
k.setup(res=tuple(RES), samples=SAMPLES)
for i, name in enumerate(SH.SETS):
    coll = k.collection("set_" + name)
    origin = V((i * 500.0, 0, 0))
    root = k.group("root_" + name, origin)
    k.set_parent(root)
    mod = load_module("set_" + name, FILM / "sets" / f"{name}.py")
    info = mod.build(k)
    k.set_parent(None)
    D.SETS[name] = dict(coll=coll, origin=origin, views=info["views"], props=info.get("props", {}), anchors=info.get("anchors", {}))

D.CAST = {name: k.Avatar(name, look) for name, look in SH.CAST.items()}
D._fx = k.collection("fx")
for key, w in getattr(SH, "WORDS3D", {}).items():
    D.make_word(key, w["text"], w.get("size", 1.0), w.get("color", "#ffd84a"), w.get("align", "CENTER"))
if FM is not None and hasattr(FM, "build"):
    FM.build(D)
bpy.context.view_layer.update()

SHOTS = SH.build_shots()
END = SH.END
FILM_FX = getattr(FM, "FX", {}) if FM is not None else {}

# props that a shot can pop on ("show"), drive past ("move") or take away ("hide"): remembered so every frame starts
# from the same state whatever was rendered before it
SHOWN, MOVED, HIDDEN = set(), set(), set()
for sh in SHOTS:
    for fx in sh.get("fx", []):
        kind = fx["fx"]
        if kind in ("show", "move", "hide"):
            {"show": SHOWN, "move": MOVED, "hide": HIDDEN}[kind].add((sh["set"], fx["obj"]))
HOME_Z = {(s, o): D.SETS[s]["props"][o].location.z for s, o in HIDDEN if o in D.SETS[s]["props"]}


def timeline(spec, t, blend=0.15):
    """spec is a pose name/dict, or [(time, pose), ...]. Returns a full pose dict."""
    if not isinstance(spec, list):
        return dict(k.resolve_pose(spec))
    i = max([j for j, (tt, _) in enumerate(spec) if tt <= t] or [0])
    cur = k.resolve_pose(spec[i][1])
    if i == 0:
        return dict(cur)
    return k.blend_pose(k.resolve_pose(spec[i - 1][1]), cur, ease((t - spec[i][0]) / blend))


def step(spec, t):
    if not isinstance(spec, list):
        return spec
    return spec[max([j for j, (tt, _) in enumerate(spec) if tt <= t] or [0])][1]


def mark_of(sh, name):
    setname, view = sh["set"], sh["view"]
    if ":" in name:
        view, name = name.split(":")
    m = D.SETS[setname]["views"][view]["marks"][name]
    return (m[0], m[1], m[2], m[3] if len(m) > 3 else 0.0)


def shot_at(t):
    for sh in SHOTS:
        if sh["t0"] <= t < sh["t1"]:
            return sh
    return SHOTS[-1]


# ------------------------------------------------------------------ per-frame state
def apply(t):
    sh = shot_at(t)
    S = D.SETS[sh["set"]]
    O = S["origin"]
    view = S["views"][sh["view"]]
    u, d = t - sh["t0"], sh["t1"] - sh["t0"]
    f = clamp(u / d)
    for name, s in D.SETS.items():
        s["coll"].hide_render = name != sh["set"]
    k.light(sh.get("light") or view.get("light", "day"))

    # camera
    c = sh.get("cam", {})
    cam0 = V(view["cam"]) + V(c.get("d", (0, 0, 0)))
    look0 = V(view["look"]) + V(c.get("look_d", (0, 0, 0)))
    if "dolly" in c:                                    # start closer (+) or further (-) along the view axis
        cam0 = cam0 + (look0 - cam0) * c["dolly"]
    cam1 = cam0 + V(c.get("move", (0, 0, 0)))
    look1 = look0 + V(c.get("look_move", (0, 0, 0)))
    cam1 = cam1 + (look1 - cam1) * c.get("push", 0.07)
    cam, look = cam0.lerp(cam1, f), look0.lerp(look1, f)
    lens0 = view.get("lens", 40) * c.get("zoom", 1.0)
    lens = lens0 + (lens0 * c.get("zoom_to", 1.0) - lens0) * f
    if "shake" in c and t >= c["shake"][0]:
        a = c["shake"][1] * math.exp(-(t - c["shake"][0]) * 8)
        off = V((a * sin(t * 97), 0, a * cos(t * 113)))
        cam, look = cam + off, look + off
    k.camera(O + cam, O + look, lens, c.get("fstop", view.get("fstop")))

    # cast
    for av in D.CAST.values():
        av.show(False)
    D.O, D.S = O, S
    if FM is not None and hasattr(FM, "begin"):
        FM.begin(D, sh, t)
    for i, (who, cs) in enumerate(sh.get("chars", {}).items()):
        av = D.CAST[who]
        x, y, yaw, z = mark_of(sh, cs["mark"]) if "mark" in cs else (*cs["at"][:3], cs["at"][3] if len(cs["at"]) > 3 else 0.0)
        yaw = cs.get("yaw", yaw)
        if "off" in cs:
            x, y = x + cs["off"][0], y + cs["off"][1]
        pose = timeline(cs.get("pose", "stand"), t)
        anim, ph = cs.get("anim"), i * 1.7
        pose["dz"] += 0.025 * sin(2 * pi * 0.8 * t + ph)
        nod, tilt, turn = pose["head"]
        pose["head"] = (nod, tilt + 1.4 * sin(2 * pi * 0.45 * t + ph), turn)
        if cs.get("to_mark") or cs.get("to"):
            tx, ty = mark_of(sh, cs["to_mark"])[:2] if cs.get("to_mark") else cs["to"][:2]
            g = clamp((t - cs.get("go", sh["t0"])) / max(0.01, cs.get("arrive", sh["t1"]) - cs.get("go", sh["t0"])))
            x, y = x + (tx - x) * g, y + (ty - y) * g
        elif anim in ("walk", "run"):
            speed = 2.4 if anim == "walk" else 7.0
            dist = speed * (u - d / 2)
            x, y = x + sin(math.radians(yaw)) * dist, y - cos(math.radians(yaw)) * dist
        if anim in ("walk", "run"):
            hz, amp, arm = (2.1, 30, 22) if anim == "walk" else (3.4, 50, 0)
            s = sin(2 * pi * hz * t + ph)
            pose["leg_l"], pose["leg_r"] = amp * s, -amp * s
            if arm:
                pose["arm_l"] = (-arm * s, pose["arm_l"][1])
                pose["arm_r"] = (arm * s, pose["arm_r"][1])
            pose["dz"] += (0.05 if anim == "walk" else 0.14) * abs(s)
        elif anim == "wave":
            fw, lift = pose["arm_r"]
            pose["arm_r"] = (fw, lift + 15 * sin(2 * pi * 3.0 * t + ph))
        elif anim == "wave2":
            for key in ("arm_l", "arm_r"):
                fw, lift = pose[key]
                pose[key] = (fw, lift + 14 * sin(2 * pi * 3.0 * t + ph + (1 if key == "arm_l" else 0)))
        elif anim == "hop":
            pose["dz"] += 0.42 * abs(sin(2 * pi * 2.6 * t + ph))
        elif anim == "tremble":
            x += 0.045 * sin(70 * t)
        av.place(O.x + x, O.y + y, O.z + z, yaw)
        av.set_pose(pose)
        av.set_face(step(cs.get("face", "happy"), t))
        av.show(True)
        if FM is not None and hasattr(FM, "char"):
            FM.char(D, sh, who, cs, av, t)

    # props and effects: reset first, so a frame never depends on the one rendered before it
    for setname, prop in SHOWN:
        obj = D.SETS[setname]["props"].get(prop)
        if obj is not None:
            set_visible(obj, False)
    for setname, prop in MOVED:
        obj = D.SETS[setname]["props"].get(prop)
        if obj is not None:
            obj.location.z = -400
    for (setname, prop), z in HOME_Z.items():
        D.SETS[setname]["props"][prop].location.z = z
    for front, _ in D.WORDS.values():
        set_visible(front, False)
    bpy.context.view_layer.update()
    camobj = bpy.context.scene.camera
    D.cam_rot = cam_rot = camobj.matrix_world.to_euler("XYZ")
    D.cam_fwd = cam_fwd = (O + look - (O + cam)).normalized()
    D.cam_right = cam_right = camobj.matrix_world.to_3x3() @ V((1, 0, 0))
    for fx in sh.get("fx", []):
        kind = fx["fx"]
        if kind == "show":                              # a prop pops on (or slams on) at a word
            obj = S["props"].get(fx["obj"])
            if obj is not None and t >= fx.get("t", sh["t0"]):
                p = (t - fx.get("t", sh["t0"])) / 0.12
                set_visible(obj, True, 1.0 + 0.9 * (1 - clamp(p)) if fx.get("slam") else pop(p))
        elif kind == "move":                            # a prop travels between two anchors of the set
            obj = S["props"].get(fx["obj"])
            if obj is not None:
                a, b = S["anchors"][fx["from"]], S["anchors"][fx["to"]]
                g = (t - fx["t0"]) / (fx["t1"] - fx["t0"])
                obj.location = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, a[2] + (b[2] - a[2]) * g)
                obj.rotation_euler = (0, 0, math.radians(a[3] if len(a) > 3 else 0.0))
        elif kind == "hide":                            # a prop is gone for this shot
            obj = S["props"].get(fx["obj"])
            if obj is not None:
                obj.location.z = -400
        elif kind == "word":                            # a 3D word floats up from a character's mouth
            if t < fx["t"]:
                continue
            front, back = D.WORDS[fx["obj"]]
            p = t - fx["t"]
            mouth = D.mouth(fx["who"])
            rise = fx.get("rise", 2.4) * (1 - math.exp(-p * 2.2)) + fx.get("drift", 0.5) * p
            pos = mouth - cam_fwd * 1.0 + cam_right * fx.get("side", 0.0) + V((0, 0, fx.get("base", 0.9) + rise))
            if "drop" in fx and t >= fx["drop"]:
                q = t - fx["drop"]
                pos -= cam_fwd * min(1.6, 8 * q)      # fall in front of the speaker, not through his arm
                pos.z = max(O.z + 0.5, pos.z - 14 * q * q)
            scale = pop(p / 0.16) * fx.get("size", 1.0)
            if "shrink" in fx and t >= fx["shrink"]:
                scale *= max(0.0, 1 - (t - fx["shrink"]) / fx.get("shrink_time", 1.6))
            front.location, front.rotation_euler = pos, cam_rot
            front.rotation_euler.rotate_axis("Z", math.radians(fx.get("roll", -6) + 4 * sin(p * 5)))
            set_visible(front, True, scale)
        elif kind in FILM_FX:
            FILM_FX[kind](D, sh, fx, t)
        else:
            raise SystemExit(f"shot {SHOTS.index(sh) + 1}: unknown fx '{kind}' (built in: show, move, hide, word; this film's: {sorted(FILM_FX)})")
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ render
NFRAMES = int(END * FPS)
if mode == "info":
    first, last = {}, {}
    for fi in range(NFRAMES):
        i = SHOTS.index(shot_at(fi / FPS)) + 1
        first.setdefault(i, fi)
        last[i] = fi
    for i, sh in enumerate(SHOTS, 1):
        print(f"SHOT {i:02d} {sh['t0']:6.2f}-{sh['t1']:6.2f} f{first.get(i, -1)}-{last.get(i, -1)} {sh['set']}.{sh['view']}")
    print(f"END {END} FRAMES {NFRAMES} FPS {FPS} TIMING {'estimated' if getattr(SH, 'TL', None) is not None and SH.TL.estimated else 'narration'}")
elif mode == "sheet":
    (out / "sheet").mkdir(parents=True, exist_ok=True)
    wanted = [int(a) for a in rest]
    for i, sh in enumerate(SHOTS, 1):
        if wanted and i not in wanted:
            continue
        t = sh["t0"] + (sh["t1"] - sh["t0"]) * sh.get("peek", 0.7)
        apply(min(t, sh["t1"] - 0.02))
        k.render(out / "sheet" / f"s{i:02d}.jpg")
        print(f"SHEET {i:02d} t={t:.2f} {sh['set']}.{sh['view']}", flush=True)
elif mode == "times":
    (out / "times").mkdir(parents=True, exist_ok=True)
    for a in rest:
        t = float(a)
        apply(t)
        k.render(out / "times" / f"t{t:07.2f}.jpg")
        print(f"TIME {t:.2f}", flush=True)
elif mode == "frames":
    (out / "frames").mkdir(parents=True, exist_ok=True)
    todo = list(range(FROM or 0, min(NFRAMES, TO if TO is not None else NFRAMES)))
    if ONLY_SHOTS:
        todo = [fi for fi in todo if SHOTS.index(shot_at(fi / FPS)) + 1 in ONLY_SHOTS]
    todo = todo[PART::PARTS]
    done = 0
    for fi in todo:
        p = out / "frames" / f"f{fi:05d}.jpg"
        if SKIP and p.exists() and p.stat().st_size > 0:
            continue
        apply(fi / FPS)
        k.render(p)
        done += 1
        if done % 20 == 0:
            print(f"PROGRESS part {PART} {done}", flush=True)
    print(f"FRAMES part {PART}/{PARTS}: rendered {done} of {len(todo)}", flush=True)
else:
    raise SystemExit(f"unknown mode '{mode}' (info, sheet, times, frames)")
