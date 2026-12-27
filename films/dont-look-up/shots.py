"""Don't Look Up: sets, cast and shot list. Every shot starts on a word of the narration: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
"""
from timing import load

TL = load(__file__)                 # word times: words.json (from the narration), or an estimate from story.py
T, END = TL.T, TL.END

SETS = ["town", "pier", "home", "table"]

WORDS3D = {
    "bonk": dict(text="BONK!", size=1.1, color="#ffd84a"),
    "bonk2": dict(text="BONK!", size=1.4, color="#ff7a4a"),
}

CAST = {
    # the two who matter: the narrator (teal hoodie, messy black hair) and Mia (small, yellow raincoat, red bob)
    "kid":    dict(skin="#c98a5e", shirt="#1f9e9a", pants="#2f4f8a", shoes="#f2f2f2", hair="#1a1414", style="messy", top="hoodie", bottom="jeans", scale=0.86),
    "mia":    dict(skin="#c98a5e", shirt="#f2c230", pants="#d9577a", shoes="#d7262b", hair="#a8452a", style="bob", top="raincoat", bottom="trousers", scale=0.6),
    # the mayor: the tallest, purple and gold, bald with a moustache
    "mayor":  dict(skin="#f1d0a8", shirt="#5b2c8f", inner="#f2c230", accent="#f2c230", pants="#2a1f4a", shoes="#1c1c22", hair="#d9d9de", style="bald", top="jacket", bottom="trousers", acc=["mustache"], scale=1.08),
    # the family
    "uncle":  dict(skin="#e9b58c", shirt="#5f7a52", inner="#e9e4d8", pants="#4b4b55", shoes="#4a3222", hair="#b9b9c2", style="side", top="cardigan", bottom="trousers", acc=["glasses"]),
    "cousin": dict(skin="#f6c9a0", shirt="#d7392f", pants="#3d5a8a", shoes="#f2f2f2", hair="#e07a2a", style="spiky", top="tee", bottom="shorts"),
    "gma":    dict(skin="#f1d0a8", shirt="#a98bd6", inner="#f6efe0", pants="#5a4a6a", shoes="#4a3222", hair="#e7e2da", style="bun", top="cardigan", bottom="trousers", acc=["glasses"]),
    "gpa":    dict(skin="#d9a074", shirt="#e9e1cc", fabric="knit", pants="#3b3b46", shoes="#3a2a20", hair="#f2f2f2", hat="#1f3e7a", style="cap", top="sweater", bottom="trousers", acc=["mustache"]),
    # the guards: yellow hats
    "guard":  dict(skin="#b9794f", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#1a1a1a", hat="#ffd400", style="cap", top="uniform", bottom="trousers", acc=["mustache"]),
    "guard2": dict(skin="#f1d0a8", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#6a3b22", hat="#ffd400", style="cap", top="uniform", bottom="trousers"),
    # the world
    "e1":     dict(skin="#8a5a3c", shirt="#2f6f8f", pants="#2d3550", hair="#151515", style="short", top="sweater", bottom="jeans"),
    "e2":     dict(skin="#f6d9b8", shirt="#b4443c", accent="#f1e7d0", pants="#5a4636", hair="#c08a3a", hat="#2e4a7a", style="ballcap", top="shirt", bottom="trousers"),
    "e3":     dict(skin="#d9a074", shirt="#7a4fb5", pants="#37506e", hair="#3a2a22", style="curly", top="tee", bottom="jeans"),
    "e4":     dict(skin="#b9794f", shirt="#3f8f5f", pants="#37506e", hair="#1a1a1a", style="bun", top="shirt", bottom="jeans"),
}

KID = dict(d=(0, 0, -0.6), look_d=(0, 0, -0.6))        # lower the camera for the 0.86-scale narrator

# poses this film needs
DOWN = {"head": (28, 0, 0)}                                                       # everyone in town walks like this
SIT_DOWN = {"leg_l": 90, "leg_r": 90, "dz": -0.5, "head": (26, 0, 0), "arm_l": (40, 4), "arm_r": (40, 4)}
SKYWARD = {"head": (-38, 0, 0), "lean": -6, "arm_l": (0, 22), "arm_r": (0, 22)}   # the mayor, always
BLISS = {"head": (-38, 0, 0), "lean": -8, "arm_l": (150, 30), "arm_r": (150, 30)}
PRONE = {"lean": -90, "dz": -1.45, "arm_l": (8, 12), "arm_r": (8, 12), "head": (55, 0, 0)}
PRONE_LOW = dict(PRONE, head=(30, 0, 0))
CHECK = {"head": (-10, 0, 0), "lean": -3}                                         # chin up a little: caught


def cam(base=None, **kw):
    out = dict(base or {})
    out.update(kw)
    return out


def build_shots():
    S = []

    def shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.7):
        S.append(dict(cue=cue, t0=max(0.0, T(*cue) - 0.05), set=set_, view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=light, peek=peek))

    walkers = {"e1": dict(mark="p1", pose=DOWN, anim="walk", face="flat"), "e2": dict(mark="p2", pose=DOWN, anim="walk", face="flat"),
               "e3": dict(mark="p3", pose=DOWN, anim="walk", face="flat"), "e4": dict(mark="p4", pose=DOWN, anim="walk", face="flat")}
    mayor_up = {"mayor": dict(mark="mayor", pose=SKYWARD, face="happy")}

    # ---------------------------------------------------------------- 1 · the rule
    shot((0, 0), "town", "wide", walkers)
    shot((0, 5), "town", "sign", cam=dict(push=0.14), fx=[dict(fx="show", obj="rule", t=T(0, 7))], peek=0.9)
    # ---------------------------------------------------------------- 2 · the mechanic
    shot((1, 0), "town", "hall", mayor_up)
    shot((1, 4), "table", "deed", cam=dict(push=0.12))
    shot((2, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=SKYWARD, face=[(0, "happy"), (T(2, 4), "grin")])}, cam=dict(push=0.1))
    shot((3, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=BLISS, face="laugh")}, cam=dict(dolly=-0.25), light="golden")
    shot((3, 3), "town", "hall", mayor_up, cam=dict(dolly=0.35, push=0.12))
    # ---------------------------------------------------------------- 3 · the world tour
    shot((4, 0), "town", "bench", {"uncle": dict(mark="uncle", pose=SIT_DOWN, face="flat")}, cam=dict(push=0.1))
    shot((5, 0), "table", "birds", fx=[dict(fx="show", obj="heard", t=T(5, 2))], peek=0.9)
    t_hit = T(6, 3)
    shot((6, 0), "town", "lamp", {"cousin": dict(at=(20.0, 2.0, 0), to=(20.0, -3.6), arrive=t_hit, pose=DOWN, anim="walk",
                                                 face=[(0, "flat"), (t_hit, "shock")])},
         fx=[dict(fx="word", obj="bonk", who="cousin", t=t_hit, rise=0.6, base=1.0, size=0.8)], peek=0.85)
    t_hit2 = T(6, 7)
    shot((6, 7), "town", "lamp", {"cousin": dict(mark="a", pose=[(0, DOWN), (t_hit2, "shock")], face=[(0, "flat"), (t_hit2, "yell")])},
         cam=dict(dolly=0.1), fx=[dict(fx="word", obj="bonk2", who="cousin", t=t_hit2, rise=0.6, base=1.0, size=0.8, roll=6)], peek=0.8)
    shot((7, 0), "town", "lamp", {"cousin": dict(mark="a", pose="slump", face="sleepy")}, cam=dict(dolly=0.15))
    shot((8, 0), "town", "grandma", {"gma": dict(mark="gma", pose=dict(DOWN, arm_r=(66, 0)), face="set", bucket=True)})
    shot((9, 0), "town", "bucket", cam=dict(push=0.12), fx=[dict(fx="show", obj="drops", t=T(9, 1))], peek=0.85)
    checked = {"guard": dict(mark="guard", pose="point", face="angry", gauge=True), "e2": dict(mark="kid", pose=CHECK, face="scared"),
               "guard2": dict(mark="guard2", pose="stand", face="angry")}
    shot((10, 0), "town", "guards", checked)
    shot((11, 0), "town", "guards", dict(checked, e2=dict(mark="kid", pose="shock", face="scared")), cam=dict(dolly=0.12))
    shot((11, 4), "table", "ticket", cam=dict(push=0.12), fx=[dict(fx="show", obj="fine_total", t=T(11, 4) + 0.15)])
    shot((12, 0), "town", "board", cam=dict(push=0.14), fx=[dict(fx="show", obj="fine", t=T(12, 0) + 0.1)], peek=0.85)
    # ---------------------------------------------------------------- the plant: Grandpa's sea
    shot((13, 0), "pier", "grandpa", {"gpa": dict(mark="gp", pose=SIT_DOWN, face="happy")})
    shot((14, 0), "pier", "sparkle", cam=dict(push=0.12), fx=[dict(fx="show", obj="stars_few", t=T(14, 4))], peek=0.9)
    shot((15, 0), "pier", "grandpa", {"gpa": dict(mark="gp", pose=SIT_DOWN, face="smirk")}, cam=dict(dolly=0.15))
    # ---------------------------------------------------------------- 4 · the narrator and Mia
    shot((16, 0), "home", "two", {"mia": dict(mark="mia", pose="sit", face="happy"), "kid": dict(mark="kid", pose="stand", face="happy")})
    shot((16, 5), "home", "mia", {"mia": dict(mark="mia", pose=dict(SIT_DOWN, head=(0, 0, 0), arm_l=(66, 0), arm_r=(66, 0)), face="grin", drawing=True)})
    shot((17, 0), "home", "mia", {"mia": dict(mark="mia", pose=dict(SIT_DOWN, head=(-6, 0, 0), arm_l=(66, 0), arm_r=(66, 0)), face="touched", drawing=True)},
         cam=dict(dolly=0.3))
    shot((18, 0), "table", "calendar", fx=[dict(fx="show", obj="ring_fri", t=T(18, 1))], peek=0.85)
    shot((19, 0), "table", "note", cam=dict(push=0.14))
    # ---------------------------------------------------------------- 5 · the problem and the loophole
    shot((20, 0), "town", "guards", {"guard": dict(mark="guard", pose="point", face="angry", gauge=True), "kid": dict(mark="kid", pose=CHECK, face="sad"),
                                     "guard2": dict(mark="guard2", pose="stand", face="angry")})
    shot((21, 0), "table", "price", fx=[dict(fx="show", obj="price_total", t=T(21, 3))], peek=0.85)
    shot((22, 0), "home", "two", {"mia": dict(mark="mia", pose=SIT_DOWN, face="sad"),
                                  "kid": dict(mark="kid", pose=[(0, "stand"), (T(22, 1), "point")], face=[(0, "flat"), (T(22, 1), "gasp")])})
    shot((22, 3), "pier", "sparkle", cam=dict(dolly=0.2), fx=[dict(fx="show", obj="stars_few", t=T(22, 3))], light="night")
    shot((23, 0), "table", "rules", fx=[dict(fx="show", obj="ring_up", t=T(23, 5))], peek=0.9)
    shot((24, 0), "table", "rules", cam=dict(dolly=0.2), fx=[dict(fx="show", obj="ring_up"), dict(fx="show", obj="down_note", t=T(24, 4))], peek=0.9)
    # ---------------------------------------------------------------- 6 · the doing
    shot((25, 0), "pier", "walk", {"kid": dict(mark="kid", anim="walk", pose="stand", face="set", torch=True),
                                   "mia": dict(mark="mia", anim="walk", face="happy")}, cam=dict(push=0.12))
    shot((26, 0), "pier", "blanket", fx=[dict(fx="show", obj="blanket", t=T(26, 0) + 0.08)], peek=0.8)
    shot((27, 0), "pier", "crowd", {"kid": dict(at=(-0.6, 35.0, 200), pose="torch", face="set", torch=True), "mia": dict(at=(1.2, 35.4, 170), face="happy")},
         fx=[dict(fx="show", obj="blanket")], cam=dict(dolly=0.25))
    shot((28, 0), "pier", "torch", {"kid": dict(mark="kid", pose="torch", face="set", torch=[(0, T(28, 1) + 0.05)])}, cam=KID, peek=0.85)
    belly = {"kid": dict(mark="kid", pose=PRONE, face="set"), "mia": dict(mark="mia", pose=PRONE, face="happy")}
    shot((29, 0), "pier", "bellies", belly, fx=[dict(fx="show", obj="blanket")])
    shot((30, 0), "pier", "chins", belly)
    shot((31, 0), "pier", "chins", {"kid": dict(mark="kid", pose=PRONE_LOW, face="set"), "mia": dict(mark="mia", pose=PRONE_LOW, face="set")}, cam=dict(dolly=0.3))
    shot((32, 0), "pier", "water", cam=dict(push=0.05))
    shot((32, 3), "pier", "water", cam=dict(dolly=0.1, push=0.05), fx=[dict(fx="hide", obj="waves")])
    shot((33, 0), "pier", "water", cam=dict(dolly=0.15, push=0.1), fx=[dict(fx="hide", obj="waves"), dict(fx="show", obj="stars", t=T(33, 3))], peek=0.9)
    shot((34, 0), "pier", "above", {"kid": dict(mark="kid", pose=PRONE_LOW, face="gasp"), "mia": dict(mark="mia", pose=PRONE_LOW, face="gasp")},
         fx=[dict(fx="hide", obj="waves"), dict(fx="show", obj="stars"), dict(fx="show", obj="blanket")], cam=dict(push=0.1))
    sky = [dict(fx="hide", obj="waves"), dict(fx="show", obj="stars")]
    shot((35, 0), "pier", "mia", {"kid": dict(mark="kid", pose=PRONE, face="happy"), "mia": dict(mark="mia", pose=PRONE, face=[(0, "gasp"), (T(35, 1), "grin")])}, fx=sky)
    shot((36, 0), "pier", "mia", {"kid": dict(mark="kid", pose=PRONE, face="happy"), "mia": dict(mark="mia", pose=PRONE, face="wish")}, cam=dict(dolly=0.3), fx=sky)
    shot((37, 0), "pier", "water", cam=dict(dolly=0.45, push=0.15), fx=sky)
    shot((38, 0), "pier", "chins", {"kid": dict(mark="kid", pose=PRONE, face="frown"), "mia": dict(mark="mia", pose=PRONE, face="smirk")}, fx=sky)
    # ---------------------------------------------------------------- 7 · the world after
    crowd = ["uncle", "gma", "cousin", "e1", "e2", "e3", "e4", "gpa"]
    shot((39, 0), "pier", "crowd", {n: dict(mark="c%d" % i, pose=SIT_DOWN, face="happy") for i, n in enumerate(crowd)}, fx=sky)
    shot((40, 0), "table", "news", fx=[dict(fx="show", obj="fish_zero", t=T(40, 1))], peek=0.85)
    shot((41, 0), "pier", "crowd", {n: dict(mark="c%d" % i, pose=SIT_DOWN, face="grin" if i % 2 else "happy") for i, n in enumerate(crowd)},
         cam=dict(dolly=0.4), fx=sky)
    shot((42, 0), "home", "bed", {"mia": dict(mark="mia", pose="arms_up", anim="wave2", face="grin")})
    # ---------------------------------------------------------------- 8 · the button
    shot((43, 0), "town", "hall", mayor_up, cam=dict(dolly=0.15))
    shot((44, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=SKYWARD, face="happy")}, cam=dict(push=0.1))
    shot((45, 0), "town", "night", {"mayor": dict(mark="mayor", pose=SKYWARD, face="happy")}, cam=dict(push=0.08),
         fx=[dict(fx="show", obj="fount_stars")], light="night")

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
