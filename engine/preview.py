"""Look at a film's sets and cast without rendering the film. Runs inside Blender (tools/set.mjs and tools/cast.mjs call it).

  Blender -b --factory-startup --python engine/preview.py -- <film folder> set <set name> [view ...] [--out DIR]
      one still per view of the set, with stand-in characters on its marks      -> <out>/sets/<set>__<view>.jpg
  Blender -b --factory-startup --python engine/preview.py -- <film folder> cast [name ...] [--out DIR]
      the film's cast in a row (up to 6 per image), then a close-up of each face -> <out>/cast/line_N.jpg, face_<name>.jpg
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit as k  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = None
if "--out" in argv:
    i = argv.index("--out")
    OUT = argv[i + 1]
    del argv[i: i + 2]
FILM = Path(argv[0]).resolve()
mode, rest = argv[1], argv[2:]
out = Path(OUT).resolve() if OUT else HERE.parent / "out" / FILM.name
sys.path.insert(0, str(FILM))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


STAND_INS = [
    dict(skin="#c98a5e", shirt="#7a4fb5", pants="#2c2f3a", hair="#241a16", style="curly", top="hoodie"),
    dict(skin="#f6c9a0", shirt="#f2c230", pants="#3f6fb0", hair="#7a4a2a", style="short", top="tee"),
    dict(skin="#f8c860", shirt="#3f8f5f", pants="#4a3a2e", hair="#5a3d28", style="side", top="sweater", acc=["mustache"]),
    dict(skin="#e9b58c", shirt="#d86a8a", pants="#4b4b55", hair="#b9b9c2", style="bun", top="cardigan", acc=["glasses"]),
    dict(skin="#f1d0a8", shirt="#2e4a7a", pants="#22263a", hair="#22263a", style="cap", top="uniform"),
    dict(skin="#8a5a3c", shirt="#e8742a", pants="#333333", hair="#151515", style="messy", top="jacket"),
]

if mode == "set":
    set_name, wanted = rest[0], rest[1:]
    k.setup(res=(540, 960), samples=16)
    k.collection("set_" + set_name)
    root = k.group("root_" + set_name)
    k.set_parent(root)
    info = load_module("set_" + set_name, FILM / "sets" / f"{set_name}.py").build(k)
    k.set_parent(None)
    avatars = [k.Avatar(f"standin{i}", look, face=["happy", "grin", "flat", "smirk", "gasp", "touched"][i]) for i, look in enumerate(STAND_INS)]
    (out / "sets").mkdir(parents=True, exist_ok=True)
    for name, v in info["views"].items():
        if wanted and name not in wanted:
            continue
        k.light(v.get("light", "day"))
        for av in avatars:
            av.show(False)
        for av, (mark, m) in zip(avatars, v.get("marks", {}).items()):
            x, y, yaw = m[:3]
            av.place(x, y, m[3] if len(m) > 3 else 0.0, yaw)
            av.set_pose(k.resolve_pose(v.get("poses", {}).get(mark, "stand")))
            av.show(True)
        k.camera(v["cam"], v["look"], v.get("lens", 40), v.get("fstop"))
        k.render(out / "sets" / f"{set_name}__{name}.jpg")
        print("PREVIEW", set_name, name, "marks:", ", ".join(v.get("marks", {})) or "none", flush=True)
elif mode == "cast":
    SH = load_module("shots", FILM / "shots.py")
    names = [n for n in SH.CAST if not rest or n in rest]
    k.setup(res=(1600, 640), samples=24)
    k.light("day")
    k.add("ground", k.box(160, 160, 0.2), k.mat_tex("pv_pave", "checker", "#b9b3a8", "#aaa397", scale=0.25, plane="xy"), (0, 0, -0.1))
    k.add("wall", k.box(120, 1, 18), k.mat_tex("pv_wall", "planks", "#7fb6e8", "#72a9dc", scale=0.5, c3="#4d86bd"), (0, 9, 9))
    avs = {n: k.Avatar(n, SH.CAST[n]) for n in names}
    (out / "cast").mkdir(parents=True, exist_ok=True)
    for row in range(0, len(names), 6):
        group = names[row: row + 6]
        for av in avs.values():
            av.show(False)
        for j, n in enumerate(group):
            x = (j - (len(group) - 1) / 2) * 4.6
            avs[n].place(x, 0, 0, x * -1.2)
            avs[n].show(True)
        k.camera((0, -30, 4.6), (0, 0, 2.9), 50)
        k.render(out / "cast" / f"line_{row // 6 + 1}.jpg")
        print("CAST line", row // 6 + 1, ":", ", ".join(group), flush=True)
    k.scene().render.resolution_x, k.scene().render.resolution_y = 540, 540
    for n in names:
        for av in avs.values():
            av.show(False)
        avs[n].place(0, 0, 0, -14)
        avs[n].show(True)
        s = SH.CAST[n].get("scale", 1.0)
        k.camera((1.3 * s, -7.6 * s, 4.5 * s), (0, 0, 4.15 * s), 40, 2.8)
        k.render(out / "cast" / f"face_{n}.jpg")
        print("CAST face", n, flush=True)
else:
    raise SystemExit("usage: preview.py -- <film folder> set <set name> [views...]  |  cast [names...]")
