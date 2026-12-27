"""The Quiet Hour: sets, cast and shot list. Every shot starts on a word of the narration: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
"""
from timing import load

TL = load(__file__)                 # word times: words.json (from the narration), or an estimate from story.py
T, END = TL.T, TL.END

SETS = ["town", "home", "table"]

WORDS3D = {
    "peep": dict(text="peep!", size=0.8, color="#ffffff"),
    "achoo": dict(text="ACHOO!", size=1.2, color="#ffd84a"),
    "hello": dict(text="HELLO!", size=0.9, color="#ff8fb1"),
}

CAST = {
    # the two who matter: Noor (white hijab, cream cable-knit sweater) and her little brother, the narrator
    "noor":   dict(skin="#e0aa82", shirt="#efe6d4", fabric="knit", pants="#8a6f5a", shoes="#f4efe6", hair="#1a1414",
                   style="none", top="sweater", bottom="trousers", scale=0.95),
    "kid":    dict(skin="#d9a074", shirt="#f08a24", pants="#2f4f8a", shoes="#f2f2f2", hair="#1a1414", style="curly",
                   top="hoodie", bottom="jeans", scale=0.8),
    "dad":    dict(skin="#d29a70", shirt="#3f7a5f", fabric="knit", pants="#3b3b46", shoes="#3a2a20", hair="#1a1414",
                   style="short", top="sweater", bottom="trousers", acc=["mustache", "glasses"]),
    "gma":    dict(skin="#d9a074", shirt="#a98bd6", inner="#f6efe0", pants="#5a4a6a", shoes="#4a3222", hair="#e7e2da",
                   style="none", top="cardigan", bottom="trousers", acc=["glasses"], scale=0.95),
    # the mayor and the guards, as in Don't Look Up
    "mayor":  dict(skin="#f1d0a8", shirt="#5b2c8f", inner="#f2c230", accent="#f2c230", pants="#2a1f4a", shoes="#1c1c22", hair="#d9d9de", style="bald", top="jacket", bottom="trousers", acc=["mustache"], scale=1.08),
    "guard":  dict(skin="#b9794f", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#1a1a1a", hat="#ffd400", style="cap", top="uniform", bottom="trousers", acc=["mustache"]),
    "guard2": dict(skin="#f1d0a8", shirt="#24345a", pants="#1c2238", shoes="#111111", hair="#6a3b22", hat="#ffd400", style="cap", top="uniform", bottom="trousers"),
    # the world
    "k1":     dict(skin="#f6c9a0", shirt="#d7392f", pants="#3d5a8a", shoes="#f2f2f2", hair="#e07a2a", style="spiky", top="tee", bottom="shorts", scale=0.78),
    "k2":     dict(skin="#8a5a3c", shirt="#7fd38a", pants="#37506e", shoes="#f2f2f2", hair="#151515", style="bun", top="tee", bottom="shorts", scale=0.74),
    "e1":     dict(skin="#8a5a3c", shirt="#2f6f8f", pants="#2d3550", hair="#151515", style="short", top="sweater", bottom="jeans"),
    "e2":     dict(skin="#f6d9b8", shirt="#b4443c", accent="#f1e7d0", pants="#5a4636", hair="#c08a3a", hat="#2e4a7a", style="ballcap", top="shirt", bottom="trousers"),
    "e3":     dict(skin="#d9a074", shirt="#7a4fb5", pants="#37506e", hair="#3a2a22", style="curly", top="tee", bottom="jeans"),
    "e4":     dict(skin="#b9794f", shirt="#3f8f5f", pants="#37506e", hair="#1a1a1a", style="bob", top="shirt", bottom="jeans"),
}

KID = dict(d=(0, 0, -0.7), look_d=(0, 0, -0.7))        # lower the camera for the 0.8-scale narrator

# poses this film needs
CARD_FWD = 80                                            # film.py turns the card upright by this arm angle
HOLD_CARD = {"arm_l": (80, 0), "arm_r": (80, 0)}
READ = dict(HOLD_CARD, head=(22, 0, 0))
BOW = dict(HOLD_CARD, lean=16, head=(16, 0, 0))
TIPTOE = {"head": (8, 0, 0), "arm_l": (30, 18), "arm_r": (30, 18), "lean": 4}
SLUMP_SIT = {"leg_l": 90, "leg_r": 90, "dz": -0.5, "head": (22, 0, 0), "arm_l": (20, 4), "arm_r": (20, 4), "lean": 8}
JAZZ = "arms_up"
LOOK_L, LOOK_R = {"head": (0, 0, 40)}, {"head": (0, 0, -40)}
GEST = [{"arm_r": (100, 14)}, {"arm_l": (110, 20), "arm_r": (60, 6)}, {"arm_r": (140, 24), "arm_l": (40, 10)}, "point"]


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

    def truck(a, b, ta, tb):
        return dict(fx="move", obj="truck", **{"from": a, "to": b}, t0=ta, t1=tb)

    def cat(a, b, ta, tb):
        return dict(fx="move", obj="cat", **{"from": a, "to": b}, t0=ta, t1=tb)

    tiptoers = {n: dict(mark=m, pose=TIPTOE, anim="walk", face="flat") for n, m in (("e1", "p1"), ("e2", "p2"), ("e3", "p3"), ("e4", "p4"))}
    guards = {"guard": dict(mark="guard", pose="proud", face="set"), "guard2": dict(mark="guard2", pose="proud", face="set")}
    crowd_marks = {"e1": "c1", "gma": "c2", "dad": "dad", "e2": "c4", "e3": "c5", "kid": "kid", "e4": "c7"}

    def crowd(pose="stand", face="flat", anim=None):
        out = {}
        for n, m in crowd_marks.items():
            d = dict(mark=m, pose=pose, face=face)
            if anim:
                d["anim"] = anim
            out[n] = d
        return out

    # ---------------------------------------------------------------- 1 · the rule
    shot((0, 0), "town", "wide", tiptoers, cam=dict(push=0.1))
    shot((0, 7), "town", "sign", cam=dict(push=0.14), fx=[show("rule", T(0, 7) + 0.05)], peek=0.85)
    # ---------------------------------------------------------------- 2 · the mechanic
    shot((1, 0), "town", "clock", cam=dict(push=0.12), fx=[show("hands_300"), show("ear", T(1, 8))], peek=0.95)
    tp = T(2, 1)
    shot((2, 0), "town", "dad", {"k1": dict(mark="dad", pose=[(0, "stand"), (tp, "shock")], face=[(0, "flat"), (tp, "gasp"), (tp + 0.45, "scared")])},
         cam=dict(KID, dolly=0.25), fx=[dict(fx="word", obj="peep", who="k1", t=tp, rise=0.5, base=0.6, size=0.6)], peek=0.6)
    shot((2, 3), "table", "voice", cam=dict(push=0.1), fx=[dict(fx="show", obj="stamp_week", t=T(2, 9), slam=True)], peek=0.95)
    # ---------------------------------------------------------------- 3 · the world tour
    ts = T(3, 2)
    shot((3, 0), "town", "dad", {"dad": dict(mark="dad", pose=[(0, "inhale"), (ts, "shout")], face=[(0, "gasp"), (ts, "yell")]),
                                 "e1": dict(mark="e1", pose=[(0, "stand"), (ts + 0.1, "shock")], face=[(0, "flat"), (ts + 0.1, "shock")])},
         cam=dict(shake=(ts, 0.5)), fx=[dict(fx="word", obj="achoo", who="dad", t=ts, rise=0.8, base=0.8, size=0.85)], peek=0.75)
    shot((3, 3), "town", "clock", cam=dict(dolly=0.15, push=0.1), fx=[show("hands_315"), show("ear")])
    a, b = t0(4), T(4, 2)
    shot((4, 0), "home", "kitchen", {"dad": dict(mark="dad", pose=timeline(a, a + 2.5, ["point", "hold_up", "shock", "wave", "proud"]), face="smirk"),
                                     "gma": dict(mark="gma", pose="stand", face="flat"), "kid": dict(mark="kid", pose="stand", face="frown")},
         cam=dict(push=0.1))
    shot((4, 2), "table", "calendar", cam=dict(push=0.1), fx=[show("ring_tue", T(4, 3))], peek=0.9)
    shot((5, 0), "home", "kitchen", {"dad": dict(mark="dad", pose=JAZZ, anim="wave2", face="laugh"),
                                     "gma": dict(mark="gma", pose="stand", face="flat"), "kid": dict(mark="kid", pose="stand", face="flat")},
         cam=dict(dolly=0.3, push=0.12))
    shot((6, 0), "home", "cat", fx=[cat("cat_a", "cat_mid", t0(6), T(6, 3))], cam=dict(push=0.06))
    shot((6, 3), "home", "socks", fx=[cat("cat_c", "cat_b", t0(6, 3), T(7, 0) + 0.3)], cam=dict(push=0.05), peek=0.4)
    shot((7, 0), "home", "kitchen", {"gma": dict(mark="gma", pose="proud", face="happy")},
         fx=[cat("cat_a", "cat_b", t0(7) - 0.8, T(8, 0) + 0.4)], cam=dict(dolly=-0.1))
    shot((8, 0), "town", "guards", guards, cam=dict(push=0.1))
    shot((9, 0), "town", "slippers", {"guard": dict(mark="guard", pose="stand", anim="walk", face="set"),
                                      "guard2": dict(mark="guard2", pose="stand", anim="walk", face="set")}, cam=dict(push=0.08), peek=0.5)
    shot((10, 0), "town", "street", fx=[truck("truck_a", "truck_mid", t0(10) - 0.6, T(10, 6))], cam=dict(push=0.06), peek=0.85)
    shot((10, 6), "town", "clock", cam=dict(dolly=0.1), fx=[show("hands_300"), show("ear")])
    shot((11, 0), "town", "truck", fx=[truck("truck_park", "truck_park", 0, 1), dict(fx="show", obj="mute", t=T(11, 3), slam=True)],
         cam=dict(push=0.1), peek=0.9)
    look = timeline(t0(12), T(13, 0), [LOOK_L, LOOK_R], step=0.35)
    shot((12, 0), "town", "street", {"k1": dict(mark="k1", pose=look, face="frown"), "kid": dict(mark="kid", pose=look[1:] + look[:1], face="frown"),
                                     "k2": dict(mark="k2", pose=look, face="scared")},
         fx=[truck("truck_mid", "truck_b", t0(12) - 0.4, T(13, 0) + 0.8)], cam=dict(KID, dolly=0.15))
    # ---------------------------------------------------------------- 4 · the narrator and Noor
    shot((13, 0), "home", "noor", {"noor": dict(mark="noor", pose="proud", face="laugh"), "kid": dict(mark="kid", pose="point", face="happy")},
         cam=dict(push=0.1))
    shot((13, 5), "home", "noor", {"noor": dict(mark="noor", pose="arms_up", anim="wave2", face="laugh")}, cam=dict(dolly=0.35, push=0.1))
    shot((14, 0), "table", "flyer", cam=dict(push=0.12), fx=[show("judge", T(15, 1))], peek=0.6)
    shot((15, 0), "town", "hall", {"mayor": dict(mark="mayor", pose="proud", face="smirk")}, cam=dict(dolly=0.2, push=0.12))
    shot((16, 0), "table", "schedule", cam=dict(push=0.1), fx=[show("ring_330", T(16, 8))], peek=0.95)
    shot((17, 0), "table", "schedule", cam=dict(dolly=0.25, shake=(T(17, 0) + 0.1, 0.25)),
         fx=[show("ring_330"), dict(fx="show", obj="stamp_sharp", t=T(17, 0) + 0.05, slam=True)], peek=0.8)
    a = t0(18)
    shot((18, 0), "home", "noor", {"noor": dict(mark="noor", pose=timeline(a, a + 2.0, GEST), face="talk"), "kid": dict(mark="kid", pose="stand", face="flat")},
         cam=dict(push=0.1))
    shot((19, 0), "home", "noor", {"noor": dict(mark="noor", pose=[(0, "inhale"), (T(19, 0) + 0.1, "shout")], face="yell")},
         cam=dict(dolly=0.4, push=0.1), fx=[dict(fx="word", obj="hello", who="noor", t=T(19, 0) + 0.1, rise=0.6, base=0.6, size=0.6)])
    a = t0(20)
    shot((20, 0), "home", "bath", {"noor": dict(mark="noor", pose=timeline(a, a + 1.5, GEST, step=0.28), face="talk")}, cam=dict(push=0.12))
    shot((21, 0), "home", "bed", {"noor": dict(mark="noor", pose=SLUMP_SIT, face="sad")}, cam=dict(push=0.1))
    shot((21, 5), "town", "clock", cam=dict(dolly=0.2, push=0.12), fx=[show("hands_315"), show("ear")])
    # ---------------------------------------------------------------- 5 · the loophole
    shot((22, 0), "table", "rules", cam=dict(push=0.1))
    shot((23, 0), "table", "rules", cam=dict(dolly=0.3, push=0.1), fx=[show("ring_sound", T(23, 3))], peek=0.9)
    shot((24, 0), "home", "noor", {"noor": dict(mark="noor", pose=HOLD_CARD, face=[(0, "set"), (T(24, 2), "laugh")], card="blank")},
         cam=dict(dolly=0.3, push=0.12))
    # ---------------------------------------------------------------- 6 · the doing
    shot((25, 0), "town", "clock", cam=dict(dolly=0.3, push=0.14), fx=[show("hands_330"), show("ear")])
    shot((26, 0), "town", "stage", dict(crowd(), noor=dict(mark="noor", pose=HOLD_CARD, face="set", card="blank"),
                                        mayor=dict(mark="mayor", pose="proud", face="flat")), fx=[show("stage")], cam=dict(push=0.1))
    shot((27, 0), "town", "noor", {"noor": dict(mark="noor", pose=HOLD_CARD, face="set", card="blank")}, fx=[show("stage")], cam=dict(push=0.1))
    shot((28, 0), "town", "noor", {"noor": dict(mark="noor", pose=HOLD_CARD, face="laugh", card="hello")}, fx=[show("stage")], cam=dict(dolly=0.1, push=0.08))
    shot((29, 0), "town", "noor", {"noor": dict(mark="noor", pose=HOLD_CARD, face="happy", card="idea")}, fx=[show("stage")], cam=dict(dolly=0.18, push=0.08))
    shot((30, 0), "town", "noor", {"noor": dict(mark="noor", pose=HOLD_CARD, face="laugh", card="truck")}, fx=[show("stage")], cam=dict(dolly=0.25, push=0.14))
    shot((31, 0), "town", "crowd", crowd(face="laugh", anim="tremble"), fx=[show("stage")], cam=dict(push=0.1))
    shot((32, 0), "town", "dadclose", crowd(face="laugh", anim="tremble"), fx=[show("stage")], cam=dict(push=0.08))
    shot((33, 0), "town", "dadclose", crowd(face="laugh", anim="tremble"), fx=[show("stage")], cam=dict(dolly=0.25, d=(0, 0, -0.6), look_d=(0, 0, -0.8)))
    shot((34, 0), "town", "noor", {"noor": dict(mark="noor", pose=[(0, HOLD_CARD), (T(34, 1), BOW)], face="laugh", card="thanks")},
         fx=[show("stage")], cam=dict(dolly=0.1))
    shot((35, 0), "town", "crowd", crowd(pose=JAZZ, face="grin", anim="wave2"), fx=[show("stage")], cam=dict(push=0.12))
    shot((35, 3), "town", "stage", dict(crowd(pose=JAZZ, face="grin", anim="wave2"), noor=dict(mark="noor", pose="arms_up", face="laugh"),
                                        mayor=dict(mark="mayor", pose="proud", face="flat")), fx=[show("stage")], cam=dict(dolly=0.1, push=0.1))
    read = [(0, READ), (T(36, 5), dict(READ, head=(22, 0, 25))), (T(36, 5) + 0.25, READ)]
    shot((36, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=read, face="flat", card="blank"),
                                    "noor": dict(mark="noor", pose="stand", face="set")}, fx=[show("stage")], cam=dict(push=0.08))
    shot((37, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=HOLD_CARD, face="smirk", card="blank"),
                                    "noor": dict(mark="noor", pose="stand", face="set")}, fx=[show("stage")], cam=dict(dolly=0.1, push=0.08))
    tw = T(38, 0)
    shot((38, 0), "town", "mayor", {"mayor": dict(mark="mayor", pose=HOLD_CARD, face="grin", card="winner"),
                                    "noor": dict(mark="noor", pose=[(0, "shock"), (tw + 0.3, "arms_up")], face="laugh", anim="hop")},
         fx=[show("stage")], cam=dict(dolly=0.2, shake=(tw + 0.05, 0.3)))
    # ---------------------------------------------------------------- 7 · the world after
    shot((39, 0), "town", "truck", fx=[truck("truck_park", "truck_park", 0, 1), show("notes", T(39, 3))], cam=dict(push=0.12), peek=0.9)
    shot((39, 6), "town", "clock", cam=dict(dolly=0.2, push=0.1), fx=[show("hands_401"), show("ear")])
    runners = {n: dict(at=(x, -40.5, 180), to=(x, -33.0), pose="run", anim="run", face="laugh")
               for n, x in (("k1", -3.4), ("kid", 0.0), ("k2", 3.2), ("e3", 6.0))}
    shot((40, 0), "town", "street", runners, fx=[truck("truck_park", "truck_park", 0, 1), show("notes")], cam=dict(push=0.1))
    # ---------------------------------------------------------------- 8 · the button
    shot((41, 0), "town", "dad", {"dad": dict(mark="dad", pose="stand", face="smirk")}, cam=dict(dolly=0.2, push=0.1))
    shot((42, 0), "town", "dad", {"dad": dict(mark="dad", pose=JAZZ, anim="wave2", face="laugh"),
                                  "kid": dict(at=(2.2, -8.6, 30), pose="stand", face="flat")}, cam=dict(dolly=0.1, push=0.1))
    shot((43, 0), "town", "dadclose", {"dad": dict(mark="dad", pose=JAZZ, anim="wave2", face="smirk")}, cam=dict(push=0.12), peek=0.6)

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
