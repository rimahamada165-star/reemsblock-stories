"""Borrowed Birthday: sets, cast and shot list. Every shot starts on a word of the narration: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
"kid" is Reem, the narrator (Noor's little sister).
"""
from timing import load

TL = load(__file__)                 # word times: words.json (from the narration), or an estimate from story.py
T, END = TL.T, TL.END

SETS = ["town", "home", "table"]

WORDS3D = {
    "lalala": dict(text="LA LA LA!", size=0.8, color="#ff8fb1"),
}

CAST = {
    # the ones who matter: Reem (the narrator), Noor (white hijab), and their little cousin Lina (yellow dress, pigtails)
    "kid":    dict(skin="#d9a074", shirt="#ff6fa3", pants="#3d5a8a", shoes="#f2f2f2", hair="#1a1414", style="bun",
                   top="hoodie", bottom="jeans", scale=0.8),
    "noor":   dict(skin="#e0aa82", shirt="#efe6d4", fabric="knit", pants="#8a6f5a", shoes="#f4efe6", hair="#1a1414",
                   style="none", top="sweater", bottom="trousers", scale=0.95),
    "lina":   dict(skin="#e3b088", shirt="#ffd400", pants="#ffd400", shoes="#ff5d8f", hair="#3a2418", style="bob",
                   top="tee", bottom="shorts", scale=0.6),
    "dad":    dict(skin="#d29a70", shirt="#3f7a5f", fabric="knit", pants="#3b3b46", shoes="#3a2a20", hair="#1a1414",
                   style="short", top="sweater", bottom="trousers", acc=["mustache", "glasses"]),
    "gma":    dict(skin="#d9a074", shirt="#a98bd6", inner="#f6efe0", pants="#5a4a6a", shoes="#4a3222", hair="#e7e2da",
                   style="none", top="cardigan", bottom="trousers", acc=["glasses"], scale=0.95),
    "mayor":  dict(skin="#f1d0a8", shirt="#5b2c8f", inner="#f2c230", accent="#f2c230", pants="#2a1f4a", shoes="#1c1c22", hair="#d9d9de", style="bald", top="jacket", bottom="trousers", acc=["mustache"], scale=1.08),
    "guard":  dict(skin="#b9794f", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#1a1a1a", hat="#ffd400", style="cap", top="uniform", bottom="trousers", acc=["mustache"]),
    "guard2": dict(skin="#f1d0a8", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#6a3b22", hat="#ffd400", style="cap", top="uniform", bottom="trousers"),
    # the world
    "e1":     dict(skin="#8a5a3c", shirt="#2f6f8f", pants="#2d3550", hair="#151515", style="short", top="sweater", bottom="jeans"),
    "e2":     dict(skin="#f6d9b8", shirt="#b4443c", accent="#f1e7d0", pants="#5a4636", hair="#c08a3a", hat="#2e4a7a", style="ballcap", top="shirt", bottom="trousers"),
    "e3":     dict(skin="#d9a074", shirt="#7a4fb5", pants="#37506e", hair="#3a2a22", style="curly", top="tee", bottom="jeans"),
    "e4":     dict(skin="#b9794f", shirt="#3f8f5f", pants="#37506e", hair="#1a1a1a", style="bob", top="shirt", bottom="jeans"),
}

# poses this film needs
OFFER_FWD = 80                                           # film.py stands the candle upright at this arm angle
OFFER = {"arm_r": (OFFER_FWD, 0)}
BOTH = {"arm_r": (OFFER_FWD, 0), "arm_l": (OFFER_FWD, 0)}
SLUMP_SIT = {"leg_l": 90, "leg_r": 90, "dz": -0.5, "head": (22, 0, 0), "arm_l": (20, 4), "arm_r": (20, 4), "lean": 8}
HOLD_BOOK = {"arm_l": (70, 0), "arm_r": (70, 0), "head": (20, 0, 0)}
WRITE = {"arm_r": (55, 0), "head": (24, 0, 0), "lean": 10}
WAG = [{"arm_r": (120, 12)}, {"arm_r": (120, -6)}]
SHRUG = {"arm_l": (34, 52), "arm_r": (34, 52), "head": (0, 10, 0)}


def timeline(t0, t1, poses, step=0.32):
    """cycle through poses from t0 to t1"""
    out, t, i = [], t0, 0
    while t < t1:
        out.append((t, poses[i % len(poses)]))
        t += step
        i += 1
    return out


def build_shots():
    S = []

    def shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.7):
        S.append(dict(cue=cue, t0=max(0.0, T(*cue) - 0.05), set=set_, view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=light, peek=peek))

    def t0(line, word=0):
        return max(0.0, T(line, word) - 0.05)

    def show(obj, t=None, **kw):
        return dict(fx="show", obj=obj, t=t if t is not None else 0.0, **kw)

    def candles(n, slam_last_at=None):
        out = [show("cake")]
        for i in range(1, n + 1):
            if i == n and slam_last_at is not None:
                out.append(dict(fx="show", obj="cake_c%d" % i, t=slam_last_at, slam=True))
            else:
                out.append(show("cake_c%d" % i))
        return out

    walkers = {n: dict(mark=m, pose="stand", anim="walk", face="flat") for n, m in (("e1", "p1"), ("e2", "p2"), ("e3", "p3"), ("e4", "p4"))}
    lina_hats = lambda face, pose="stand", anim=None: dict(mark="lina", pose=pose, face=face, hats=2, **({"anim": anim} if anim else {}))

    # ---------------------------------------------------------------- 1 · the rule
    shot((0, 0), "town", "wide", walkers, cam=dict(push=0.1))
    shot((0, 7), "town", "sign", cam=dict(push=0.14), fx=[show("rule", T(0, 7) + 0.05)], peek=0.85)
    # ---------------------------------------------------------------- 2 · the mechanic: one tiny oven
    shot((1, 0), "town", "oven", {"e1": dict(mark="e1", pose="stand", face="frown"), "e2": dict(mark="e2", pose="point", face="flat")},
         cam=dict(push=0.12))
    shot((2, 0), "town", "ovenclose", cam=dict(push=0.2), peek=0.9)
    # ---------------------------------------------------------------- 3 · the world tour
    shot((3, 0), "home", "dad", {"dad": dict(mark="dad", pose="proud", face="grin")}, cam=dict(push=0.1))
    shot((4, 0), "table", "id", cam=dict(push=0.1), fx=[dict(fx="show", obj="stamp_ten", t=T(4, 2), slam=True)], peek=0.95)
    shot((5, 0), "home", "gmamayor", {"gma": dict(mark="gma", pose="stand", face="happy"),
                                      "mayor": dict(mark="mayor", pose=timeline(t0(5), T(6, 0), ["point", "stand"], 0.4), face="set")},
         fx=[show("cupcake")], cam=dict(push=0.1))
    shot((6, 0), "home", "cup", fx=[show("cupcake")], cam=dict(push=0.18), peek=0.9)
    shot((7, 0), "home", "gma", {"gma": dict(mark="gma", pose="stand", face="wish")}, fx=[show("cupcake")], cam=dict(push=0.1))
    shot((8, 0), "home", "mayor", {"mayor": dict(mark="mayor", pose=timeline(t0(8), T(9, 0), WAG, 0.22), face="angry")},
         cam=dict(push=0.1))
    shot((9, 0), "table", "sing", cam=dict(push=0.1), fx=[dict(fx="show", obj="stamp_sing", t=T(9, 3), slam=True)], peek=0.95)
    shot((10, 0), "table", "balloon", cam=dict(push=0.14), peek=0.9)
    # ---------------------------------------------------------------- 4 · Lina
    shot((11, 0), "home", "lina", {"lina": dict(mark="lina", pose="arms_up", anim="hop", face="laugh"),
                                   "noor": dict(mark="noor", pose="stand", face="happy"), "kid": dict(mark="kid", pose="stand", face="happy")},
         cam=dict(push=0.1))
    shot((12, 0), "table", "calendar", cam=dict(push=0.1), fx=[dict(fx="show", obj="stamp_notyear", t=T(12, 2), slam=True)], peek=0.95)
    shot((13, 0), "home", "bed", {"lina": dict(mark="lina", pose=SLUMP_SIT, face="sad")}, cam=dict(push=0.1))
    shot((14, 0), "home", "desk", {"lina": dict(mark="lina", pose=WRITE, face="set")}, cam=dict(push=0.1))
    shot((15, 0), "table", "wish", cam=dict(push=0.1), peek=0.9)
    shot((16, 0), "table", "wish", cam=dict(dolly=0.3, push=0.08), fx=[dict(fx="show", obj="wish_party", t=T(16, 0) + 0.05, slam=True)], peek=0.9)
    # ---------------------------------------------------------------- 5 · the loophole
    shot((17, 0), "home", "noorread", {"noor": dict(mark="noor", pose=HOLD_BOOK, face="set")}, cam=dict(push=0.1))
    shot((18, 0), "table", "rules", cam=dict(push=0.1))
    shot((19, 0), "table", "rules", cam=dict(dolly=0.3, push=0.1), fx=[show("ring_get", T(19, 4))], peek=0.9)
    shot((20, 0), "home", "sisters", {"noor": dict(mark="noor", pose="proud", face="grin"), "kid": dict(mark="kid", pose="arms_up", anim="hop", face="laugh")},
         cam=dict(push=0.12))
    # ---------------------------------------------------------------- 6 · the borrowing
    shot((21, 0), "home", "dad", {"dad": dict(mark="dad", pose=OFFER, face="happy", candle=True)}, cam=dict(push=0.1))
    ts = T(22, 5)
    shot((22, 0), "home", "gma", {"gma": dict(mark="gma", pose=OFFER, face=[(0, "happy"), (ts, "talk")], candle=True)},
         fx=[dict(fx="word", obj="lalala", who="gma", t=ts, rise=0.6, base=0.6, size=0.55)], cam=dict(push=0.1))
    shot((23, 0), "home", "noor", {"noor": dict(mark="noor", pose=BOTH, face="laugh", candle=True, balloon=True)}, cam=dict(push=0.1))
    shot((24, 0), "home", "reem", {"kid": dict(mark="kid", pose=OFFER, face="grin", candle=True)}, cam=dict(push=0.1))
    shot((24, 5), "home", "cake", fx=candles(4), cam=dict(push=0.12), peek=0.9)
    shot((25, 0), "home", "guards", {"guard": dict(mark="guard", pose=OFFER, face="set", candle=True),
                                     "guard2": dict(mark="guard2", pose=OFFER, face="happy", candle=True),
                                     "lina": dict(mark="lina", pose="stand", face="touched")}, fx=candles(4), cam=dict(push=0.1))
    shot((26, 0), "home", "linaparty", {"lina": lina_hats("laugh", "arms_up", "hop")}, fx=candles(6), cam=dict(push=0.1))
    # ---------------------------------------------------------------- 7 · the mayor
    tm = T(27, 3)
    everyone = {"dad": dict(mark="dad", pose="shock", face="scared"), "gma": dict(mark="gma", pose="stand", face="shock"),
                "noor": dict(mark="noor", pose="stand", face="gasp"), "kid": dict(mark="kid", pose="shock", face="scared"),
                "lina": lina_hats("scared"), "guard": dict(mark="guard", pose="stand", face="scared"),
                "guard2": dict(mark="guard2", pose="stand", face="scared"),
                "mayor": dict(at=(131.5, -1.5, -90), to=(125.5, -1.5), pose="stand", anim="walk", face="set")}
    shot((27, 0), "home", "party", everyone, fx=candles(6), cam=dict(push=0.08, shake=(tm, 0.2)))
    shot((28, 0), "home", "cake", fx=candles(6), cam=dict(push=0.14), peek=0.9)
    shot((29, 0), "home", "linaparty", {"lina": lina_hats("touched")}, fx=candles(6), cam=dict(push=0.12))
    tc = T(30, 3)
    shot((30, 0), "home", "mayor", {"mayor": dict(mark="mayor", pose=[(0, "stand"), (tc, OFFER)], face=[(0, "set"), (tc, "happy")],
                                                   candle=[(0, False), (tc, True)])}, cam=dict(push=0.1))
    shot((31, 0), "home", "cake", fx=candles(6), cam=dict(dolly=0.2, push=0.1), peek=0.9)
    shot((32, 0), "home", "cake", fx=candles(7, slam_last_at=T(32, 3)), cam=dict(dolly=0.35, push=0.08), peek=0.9)
    shot((33, 0), "home", "linaparty", {"lina": lina_hats("wish")}, fx=candles(7), cam=dict(push=0.12))
    shot((34, 0), "home", "linaparty", {"lina": lina_hats("smirk")}, fx=candles(7), cam=dict(dolly=0.3, push=0.08))
    # ---------------------------------------------------------------- 8 · the world after
    shot((35, 0), "town", "square", walkers, fx=[show("party")], cam=dict(push=0.1))
    shot((36, 0), "town", "square", {"kid": dict(mark="kid", pose="arms_up", anim="hop", face="laugh"),
                                      "noor": dict(mark="noor", pose={"arm_l": (OFFER_FWD, 0), "arm_r": (165, 25)}, face="laugh", balloon=True),
                                      "lina": dict(mark="lina", pose="arms_up", anim="hop", face="laugh", hats=2)},
         fx=[show("party")], cam=dict(dolly=0.25, push=0.08))
    # ---------------------------------------------------------------- 9 · the button
    shot((37, 0), "home", "dad", {"dad": dict(mark="dad", pose="stand", face="smirk")}, fx=candles(7), cam=dict(push=0.1))
    shot((38, 0), "home", "dad", {"dad": dict(mark="dad", pose=SHRUG, face="happy")}, fx=candles(7), cam=dict(dolly=0.2, push=0.1))
    shot((39, 0), "table", "id", cam=dict(push=0.1), fx=[show("stamp_ten")], peek=0.95)
    shot((39, 3), "home", "dad", {"dad": dict(mark="dad", pose="arms_up", anim="wave2", face="laugh")}, fx=candles(7), cam=dict(dolly=0.35, push=0.1))

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
