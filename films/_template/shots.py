"""Sets, cast and shot list of the starter film. Every shot starts on a word of the narration: cue=(line, word).

A shot is: shot(cue, set, view, chars, cam, fx, light, peek)
  cue     (line, word): the shot starts 0.05 s before that word is spoken
  set     a module in sets/, view = one of its camera views (see them with: node tools/set.mjs <film> <set>)
  chars   {name: dict(mark="a", pose="wave", anim="wave", face="happy", ...)}   (the keys are listed in engine/README.md)
  cam     dict(dolly=0.2, push=0.1, d=(0, 0, -0.6), shake=(time, amount), ...)  moves on top of the view's camera
  fx      [dict(fx="word" | "show" | "move" | "hide", ...)]                    built-in effects (engine/README.md)
  peek    where in the shot (0..1) the contact-sheet still is taken; default 0.7
"""
from timing import load

TL = load(__file__)                 # word times: words.json (from the narration), or an estimate from story.py
T, END = TL.T, TL.END

SETS = ["town"]                     # sets/town.py

# floating 3D words a character says out loud (fx="word")
WORDS3D = {
    "sam": dict(text="SAM!", size=1.2, color="#ffd84a"),
    "long": dict(text="BARTHOLOMEW FEATHER-", size=1.0, color="#7fe0ff"),
}

CAST = {
    "sam":   dict(skin="#c98a5e", shirt="#e8742a", pants="#3d5a8a", shoes="#f2f2f2", hair="#241a16", style="messy", top="hoodie", bottom="jeans", scale=0.86),
    "bart":  dict(skin="#f1d0a8", shirt="#5f7a52", inner="#e9e4d8", pants="#4b4b55", shoes="#4a3222", hair="#d9d9de", style="side", top="cardigan", bottom="trousers", acc=["glasses", "mustache"]),
    "w1":    dict(skin="#8a5a3c", shirt="#2f6f8f", pants="#2d3550", hair="#151515", style="short", top="sweater", bottom="jeans"),
    "w2":    dict(skin="#f6d9b8", shirt="#b4443c", accent="#f1e7d0", pants="#5a4636", hair="#c08a3a", hat="#2e4a7a", style="ballcap", top="shirt", bottom="trousers"),
    "w3":    dict(skin="#d9a074", shirt="#7a4fb5", pants="#37506e", hair="#3a2a22", style="bun", top="tee", bottom="jeans"),
}

KID = dict(d=(0, 0, -0.6), look_d=(0, 0, -0.6))        # lower the camera for a 0.86-scale kid


def cam(base=None, **kw):
    out = dict(base or {})
    out.update(kw)
    return out


def build_shots():
    S = []

    def shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.7):
        S.append(dict(cue=cue, t0=max(0.0, T(*cue) - 0.05), set=set_, view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=light, peek=peek))

    # --- the hook: the world, then its rule on a sign
    shot((0, 0), "town", "wide", {"w1": dict(mark="p1", anim="walk", face="flat"), "w2": dict(mark="p2", anim="walk", face="happy"),
                                  "w3": dict(mark="p3", anim="walk", face="flat")})
    shot((0, 5), "town", "sign", cam=dict(push=0.14), fx=[dict(fx="show", obj="rule", t=T(0, 6))], peek=0.9)

    # --- why: a car goes by without slowing
    car = dict(fx="move", obj="car", **{"from": "car_from", "to": "car_to"}, t0=T(1, 0) - 0.2, t1=T(2, 3) + 0.5)
    shot((1, 0), "town", "road", {"sam": dict(mark="a", pose="stand", face=[(0, "flat"), (T(1, 4), "scared")])}, fx=[car], peek=0.75)

    # --- the narrator: easy
    t = T(3, 3)
    shot((3, 0), "town", "kerb_east", {"sam": dict(mark="a", pose=[(0, "inhale"), (t, "shout")], face=[(0, "gasp"), (t, "yell")])},
         cam=KID, fx=[dict(fx="word", obj="sam", who="sam", t=t, rise=0.7, base=1.0, size=0.8)], peek=0.9)
    shot((4, 0), "town", "kerb_east", {"sam": dict(mark="a", pose="proud", face="smirk")}, cam=cam(KID, dolly=0.2))

    # --- the button: the neighbour never finishes his name
    t = T(5, 4)
    long = dict(fx="word", obj="long", who="bart", t=t, rise=0.5, base=1.25, size=0.3, roll=-3)
    shot((5, 0), "town", "kerb_west", {"bart": dict(mark="b", pose=[(0, "inhale"), (t, "shout")], face=[(0, "gasp"), (t, "yell")])}, fx=[long], peek=0.95)
    shot((6, 0), "town", "kerb_west", {"bart": dict(mark="b", pose="pant", face="sad")}, cam=dict(dolly=0.15),
         fx=[dict(long, drop=T(6, 0) + 0.1)])

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
