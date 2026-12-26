"""Sets, cast and shot list of One Word. Every shot starts on a word of the narration: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
"""
from timing import load

TL = load(__file__)                 # word times: words.json (from the narration), or an estimate from story.py
T, END, WORDS = TL.T, TL.END, TL.WORDS
MEGA = "FINNYOUREMYBESTFRIENDILLBLINKEVERYNIGHTPLEASEDONTFORGETME"
MEGA_LINES = "FINNYOUREMYBESTFRIEND\nILLBLINKEVERYNIGHT\nPLEASEDONTFORGETME"

SETS = ["street", "office", "dock", "table"]        # films/one-word/sets/<name>.py

# floating 3D words a character says out loud (fx="word")
WORDS3D = {
    "hello": dict(text="HELLO!", size=1.15, color="#ffd84a"),
    "taxi": dict(text="TAXI!", size=1.3, color="#ffd84a"),
    "achoo": dict(text="ACHOO!", size=1.25, color="#7fe0ff"),
}

CAST = {
    "milo":  dict(skin="#c98a5e", shirt="#6f3fb0", pants="#3d5a8a", shoes="#f2f2f2", hair="#241a16", style="messy", top="hoodie", bottom="jeans", scale=0.86),
    "finn":  dict(skin="#f6c9a0", shirt="#f2c230", pants="#2f4f8a", shoes="#c93a2f", hair="#c8552a", style="spiky", top="raincoat", bottom="jeans", scale=0.86),
    "uncle": dict(skin="#e9b58c", shirt="#7d8a5a", inner="#dfe7f0", pants="#4b4b55", shoes="#4a3222", hair="#b9b9c2", style="side", top="cardigan", bottom="trousers", acc=["glasses"]),
    "toby":  dict(skin="#c98a5e", shirt="#3f8f5f", stripes="#f3f0e0", pants="#2f4f8a", shoes="#3a6fd8", hair="#241a16", style="curly", top="tee", bottom="shorts", scale=0.6),
    "clerk": dict(skin="#f1d0a8", shirt="#2e4a7a", pants="#22263a", hair="#3a2a22", hat="#2e4a7a", style="cap", top="uniform", bottom="trousers", acc=["mustache"]),
    "man":   dict(skin="#f8c860", shirt="#b4443c", accent="#f1e7d0", pants="#3d5a8a", hair="#5a3d28", style="short", top="shirt", bottom="jeans"),
    "e1":    dict(skin="#8a5a3c", shirt="#6b4a2f", inner="#f0eee8", pants="#2d3550", hair="#151515", style="spiky", top="jacket", bottom="jeans"),
    "e2":    dict(skin="#f6d9b8", shirt="#2f6f8f", pants="#5a4636", shoes="#5a3a26", hair="#d9b25a", hat="#c0392b", style="ballcap", top="sweater", bottom="trousers"),
    "e3":    dict(skin="#d9a074", shirt="#4a6f9e", fabric="denim", inner="#e9e4d8", pants="#2d3550", shoes="#3a2a20", hair="#6a3b22", style="short", top="jacket", bottom="trousers", acc=["glasses"]),
    "e4":    dict(skin="#f1c9a0", shirt="#8a3b3b", pants="#3b3b46", hair="#e7e2da", style="bald", top="sweater", bottom="trousers", acc=["mustache"]),
    "e5":    dict(skin="#b9794f", shirt="#2f5f8f", accent="#e8c84a", pants="#37506e", hair="#1a1a1a", style="bun", top="shirt", bottom="jeans"),
}


YELL = {"lean": -8, "arm_l": (-18, 58), "arm_r": (-18, 58), "head": (-14, 0, 0)}
BREATH = {"lean": -10, "arm_l": (-22, 34), "arm_r": (-22, 34), "head": (-8, 0, 0)}
KID = dict(d=(0, 0, -0.6), look_d=(0, 0, -0.6))        # lower the camera for the 0.86-scale kids
TOT = dict(d=(0, 0, -1.7), look_d=(0, 0, -1.7))        # and for the little brother


def cam(base=None, **kw):
    out = dict(base or {})
    out.update(kw)
    return out


def build_shots():
    S = []

    def shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.7):
        S.append(dict(cue=cue, t0=max(0.0, T(*cue) - 0.05), set=set_, view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=light, peek=peek))

    # --- hook
    shot((0, 0), "street", "wide", {"e1": dict(mark="p1", anim="walk", face="flat"), "e2": dict(mark="p2", anim="walk", face="happy"),
                                    "e3": dict(mark="p3", anim="walk", face="flat")})
    shot((0, 3), "street", "person", {"man": dict(mark="a", pose="wave", anim="wave", face="happy")}, cam=dict(dolly=-0.15))
    shot((1, 0), "street", "sign", cam=dict(push=0.14))
    t = T(3, 5)
    hello = dict(fx="word", obj="hello", who="man", t=t)
    shot((3, 0), "street", "speaker", {"man": dict(mark="a", pose=[(0, "stand"), (t, "proud")], face=[(0, "happy"), (t, "talk")])}, fx=[hello])
    shot((3, 8), "street", "speaker", {"man": dict(mark="a", pose="shock", face="shock", anim="tremble")},
         cam=dict(dolly=0.1), fx=[dict(hello, shrink=T(3, 8), shrink_time=2.2)])

    # --- wasted words
    t = T(4, 5)
    taxi = dict(fx="move", obj="taxi", **{"from": "taxi_from", "to": "taxi_to"}, t0=T(4, 0) - 0.1, t1=T(5, 0) + 0.6)
    tcam = dict(d=(-1.5, 0, 0), look_d=(-1.2, 0, 0))
    shot((4, 0), "street", "taxi", {"uncle": dict(mark="a", pose=[(0, "stand"), (T(4, 2), "hail")], face=[(0, "happy"), (t, "yell")])},
         cam=tcam, fx=[taxi, dict(fx="word", obj="taxi", who="uncle", t=t, rise=1.4, side=1.9, size=0.8)], peek=0.9)
    shot((5, 0), "street", "taxi", {"uncle": dict(mark="a", pose=[(0, "hail"), (T(5, 0) + 0.1, "slump")], face="frown")},
         cam=cam(tcam, dolly=0.2), fx=[taxi, dict(fx="word", obj="taxi", who="uncle", t=t, rise=1.4, side=1.9, size=0.8, drop=T(5, 1))])
    t = T(6, 3)
    achoo = dict(fx="word", obj="achoo", who="toby", t=t, rise=0.2, base=0.45, size=0.36)
    shot((6, 0), "street", "person", {"toby": dict(mark="a", pose=[(0, "inhale"), (t, "shout")], face=[(0, "gasp"), (t, "laugh")])},
         cam=cam(TOT, dolly=0.25), fx=[achoo], peek=0.9)
    t = T(7, 3)
    shot((7, 0), "office", "clerk", {"clerk": dict(mark="clerk", pose=[(0, "stamp_up"), (t, "stamp_down")], face="frown")},
         cam=dict(shake=(t + 0.12, 0.12)))
    shot((7, 4), "office", "book", cam=dict(push=0.16), fx=[dict(fx="show", obj="stamp_mark", slam=True)])
    shot((8, 0), "street", "person", {"toby": dict(mark="a", pose="slump", face="sad")}, cam=cam(TOT, dolly=0.45))

    # --- the narrator and his friend
    shot((9, 0), "street", "person", {"milo": dict(mark="a", pose="wave", anim="wave", face="happy")}, cam=KID)
    shot((9, 2), "street", "person", {"milo": dict(mark="a", pose="proud", face="smirk")}, cam=cam(KID, dolly=0.2))
    shot((10, 0), "street", "bea_door", {"finn": dict(mark="bea", pose="wave", anim="wave", face="grin")}, cam=KID)
    shot((10, 4), "street", "night_wide", {"finn": dict(mark="bea_window:bea", pose="wave", anim="wave", face="grin")}, light="day")
    a = T(11, 0)
    shot((11, 0), "street", "juno_window", {"milo": dict(mark="juno", pose="torch", face="happy", torch=[(a + 0.15, a + 0.6), (a + 0.85, 99)])})
    a, b = T(12, 0), T(12, 3)
    blinks = [(a + (b - a) * i / 3 + 0.03, a + (b - a) * (i + 0.6) / 3) for i in range(3)]
    shot((12, 0), "street", "night_wide", {"finn": dict(mark="bea_window:bea", pose="torch", face="grin", torch=blinks)}, cam=dict(zoom=2.1, push=0.0), peek=0.1)
    shot((12, 3), "street", "bea_window", {"finn": dict(mark="bea", pose="torch", face="grin", torch=True)})

    # --- the problem
    shot((13, 0), "table", "ticket", cam=dict(dolly=0.12, push=0.16))
    shot((14, 0), "dock", "wide", light="morning")
    shot((15, 0), "street", "person", {"milo": dict(mark="a", pose="shock", face="shock")}, cam=cam(KID, dolly=0.22))
    shot((16, 0), "street", "juno_window", {"milo": dict(mark="juno", pose="slump", face="sad")}, cam=dict(dolly=0.3))
    shot((17, 0), "table", "bye", cam=dict(dolly=0.15), fx=[dict(fx="show", obj="cross_bye", t=T(17, 2))], peek=0.9)
    shot((18, 0), "table", "stay", cam=dict(dolly=0.15), fx=[dict(fx="show", obj="cross_stay", t=T(18, 1))], peek=0.9)

    # --- the loophole
    shot((19, 0), "office", "rules", {"milo": dict(at=(-7.2, -1.6, 0, 1.5), pose="proud", face="set")})
    shot((20, 0), "office", "rules", {"milo": dict(at=(-7.2, -1.6, 0, 1.5), pose="proud", anim="hop", face="grin")}, cam=dict(dolly=0.04, d=(0, 0, 0.5), look_d=(0, 0, 0.5)))
    shot((21, 0), "table", "p212", cam=dict(dolly=0.1))
    shot((22, 0), "table", "p212", cam=dict(dolly=0.42, look_d=(0, 1.2, 0), d=(0, 1.2, 0), push=0.1))
    shot((23, 0), "table", "p213", cam=dict(dolly=0.1))
    shot((24, 0), "table", "p213", cam=dict(dolly=0.42, look_d=(0, 1.2, 0), d=(0, 1.2, 0), push=0.1))
    shot((25, 0), "office", "fee", cam=dict(push=0.12))
    shot((26, 0), "table", "coins", cam=dict(dolly=0.3, push=0.14))
    shot((27, 0), "street", "juno_window", {"milo": dict(mark="juno", pose="proud", face="set")}, cam=dict(dolly=0.15))

    # --- the dock
    crowd = ["e1", "uncle", "e2", "man", "e3", "e4"]
    shot((28, 0), "dock", "wide", {n: dict(mark=f"c{i + 1}", pose="wave", anim="wave", face="happy") for i, n in enumerate(crowd)}, light="morning")
    t = T(28, 9)
    shot((28, 6), "dock", "juno", {"milo": dict(mark="juno", pose=[(0, "stand"), (t, BREATH)], face=[(0, "set"), (t, "gasp")])},
         cam=dict(d=(0, 0, -1.9), look_d=(0, 0, -0.3), dolly=-0.3), peek=0.9)
    t = T(29, 3)
    shot((29, 0), "dock", "juno", {"milo": dict(mark="juno", pose=[(0, BREATH), (t, "shout")], face=[(0, "gasp"), (t, "yell")])},
         cam=dict(d=(0, 0, -1.9), look_d=(0, 0, -0.5), dolly=0.1), peek=0.95)
    block = dict(fx="block", who="milo", t0=T(30, 0), t1=T(30, 7), size=0.33, up=2.7)
    shot((30, 0), "dock", "juno", {"milo": dict(mark="juno", pose=YELL, face="yell", anim="tremble")},
         cam=dict(d=(0, 0, -2.2), look_d=(0, 0, 1.3), dolly=-0.9, push=-0.06), fx=[block], peek=0.97)
    t = T(30, 11)
    shot((30, 8), "dock", "bea", {"finn": dict(mark="bea", yaw=-100, pose="stand", face=[(0, "shock"), (t, "touched")])}, cam=KID)
    shot((31, 0), "dock", "clerk_run", {"clerk": dict(at=(0.6, 35.0, 5.0), to_mark="to", pose="hold", anim="run", face="frown", book=True)})
    shot((31, 6), "table", "dict", cam=dict(dolly=0.05))
    shot((32, 0), "table", "dict", cam=dict(dolly=0.2, push=0.12))
    shot((33, 0), "table", "dict", cam=dict(dolly=0.2, look_d=(0, 1.0, 0), d=(0, 1.0, 0), push=0.08))
    shot((34, 0), "table", "dict", cam=dict(dolly=0.2, look_d=(0, 0.4, 0), d=(0, 0.4, 0), push=0.0, shake=(T(34, 0) + 0.05, 0.25)),
         fx=[dict(fx="show", obj="approved", slam=True)], peek=0.9)

    # --- the answer
    shot((35, 0), "dock", "bea", {"finn": dict(mark="bea", yaw=-100, pose="stand", face="touched")}, cam=KID)
    shot((36, 0), "dock", "bea", {"finn": dict(mark="bea", yaw=-100, pose="stand", face="happy")}, cam=cam(KID, dolly=0.1))
    t = T(37, 2)
    shot((37, 0), "dock", "bea_light", {"finn": dict(mark="bea2", pose=[(0, "stand"), (t, "torch")], face="smirk", torch=[], glow=0.5)}, cam=KID, peek=0.95)
    blinks = [(T(38, i), T(38, i) + 0.2) for i in range(3)]
    shot((38, 0), "dock", "bea_light", {"finn": dict(mark="bea2", pose="torch", face="grin", torch=blinks, glow=0.5)}, cam=cam(KID, dolly=0.2), peek=0.08)

    # --- button
    shot((39, 0), "street", "juno_window", {"milo": dict(mark="juno", pose="torch", face="happy", torch=True)})
    a = T(40, 0)
    shot((40, 0), "street", "juno_window", {"milo": dict(mark="juno", pose="torch", face="grin",
                                                         torch=[(a + 0.02, a + 0.14), (a + 0.2, a + 0.32), (a + 0.38, 99)])}, cam=dict(dolly=0.3))
    shot((41, 0), "street", "person", {"milo": dict(mark="a", pose="proud", face="smirk")}, cam=cam(KID, dolly=0.2))
    shot((42, 0), "dock", "final", {"milo": dict(mark="juno", pose="arms_up", anim="wave2", face="grin")}, cam=dict(push=0.05), fx=[dict(fx="sky", fit=0.92, roll=3), dict(fx="hide", obj="ferry")], light="morning")

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
