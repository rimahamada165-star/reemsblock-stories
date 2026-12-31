"""Break the Rules, 4-second test: a squad of soldiers marches on four kids in a ruined city; the kids don't back
down; the commander sweats; the kids charge. Cued in seconds (a music video: the cuts go on the song's beats once
the song is in).
"""
from timing import load

TL = load(__file__)
END = 4.0

SETS = ["warzone"]

# iris colour of each character's anime face: faces are "anime/<iris>/<expression>"
IRIS = {"jay": "amber", "mira": "violet", "tobi": "green", "pip": "teal",
        "s1": "grey", "s2": "grey", "s3": "brown", "s4": "grey", "s5": "grey", "s6": "grey", "s7": "grey"}


def F(who, expr):
    return f"anime/{IRIS[who]}/{expr}"


SOLDIER = dict(shirt="#566040", fabric="camo", camo=True, top="jacket", bottom="trousers", pants="#566040",
               shoes="#16161a", sole="#0c0c0c", style="short", hair="#1a1612", belt="#22241c")
CAST = {
    # the kids: four silhouettes (spiky + bandana, hijab, cap + tall, small + curls), one strong colour each
    "jay":  dict(skin="#b87a52", shirt="#d8322c", hood="#b82824", pants="#22252c", shoes="#f2f2f2", hair="#14110f", style="spiky", top="hoodie", bottom="jeans", scale=0.86),
    "mira": dict(skin="#f0c9a0", shirt="#f2c230", pants="#3d4f7a", shoes="#2a2a30", hair="#2a1a14", style="none", top="jacket", bottom="jeans", scale=0.84),
    "tobi": dict(skin="#6b4630", shirt="#3aa860", pants="#2c3550", shoes="#e8e4dc", hair="#120e0c", hat="#2f6fb5", style="ballcap", top="tee", bottom="jeans", acc=["glasses"], scale=0.92),
    "pip":  dict(skin="#f6d6b8", shirt="#f08a24", pants="#4a6aa0", shoes="#c8322a", hair="#d9752e", style="curly", top="raincoat", bottom="shorts", scale=0.62),
    # the squad
    "s1": dict(SOLDIER, skin="#c98a5e"),
    "s2": dict(SOLDIER, skin="#f1d0a8"),
    "s3": dict(SOLDIER, skin="#e0b08a", shirt="#4a5236", pants="#4a5236", acc=["mustache"], hair="#3a2a20", scale=1.08),
    "s4": dict(SOLDIER, skin="#8a5a3c"),
    "s5": dict(SOLDIER, skin="#f6d9b8"),
    "s6": dict(SOLDIER, skin="#5e3c28"),
    "s7": dict(SOLDIER, skin="#d9a074"),
}


def build_shots():
    S = []

    def shot(t0, view, chars=None, cam=None, fx=None, peek=0.7):
        S.append(dict(cue=(0, 0), t0=t0, set="warzone", view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=None, peek=peek))

    squad = lambda face="glare", anim="walk": {w: dict(mark=w, anim=anim, face=F(w, face)) for w in ("s1", "s2", "s4", "s5", "s6", "s7")}

    # 1 · the standoff: the kids' backs, the squad marching out of the smoke, the tank behind them
    shot(0.0, "standoff", {**squad(), "s3": dict(mark="s3", anim="walk", face=F("s3", "glare")),
                           "jay": dict(mark="k1", pose="proud", face=F("jay", "glare")), "mira": dict(mark="k2", face=F("mira", "glare")),
                           "tobi": dict(mark="k3", face=F("tobi", "glare")), "pip": dict(mark="k4", face=F("pip", "scared"))},
         cam=dict(push=0.1), peek=0.6)

    # 2 · low angle up at the squad: boots stomp, the commander out in front
    shot(0.8, "squad", {**squad(), "s3": dict(mark="s3", anim="walk", face=F("s3", "glare"))},
         cam=dict(push=0.12, shake=(0.85, 0.05)), peek=0.6)

    # 3 · Jay close: the glare, then the anger mark and a finger pointed right at them
    t = 1.85
    shot(1.45, "leader", {"jay": dict(mark="k1", pose=[(0, "stand"), (t, "point")], face=[(0, F("jay", "glare")), (t, F("jay", "vein"))]),
                          "mira": dict(mark="k2", face=F("mira", "glare"))},
         cam=dict(push=0.16), peek=0.85)

    # 4 · the crew: star eyes, a wink, a sweat drop that turns into >< courage
    shot(2.15, "crew", {"jay": dict(mark="k1", pose="proud", face=F("jay", "vein")),
                        "mira": dict(mark="k2", pose="arms_up", anim="wave2", face=F("mira", "star")),
                        "tobi": dict(mark="k3", pose="proud", face=F("tobi", "wink")),
                        "pip": dict(mark="k4", pose=[(0, "stand"), (2.45, "arms_up")], face=[(0, F("pip", "sweat")), (2.45, F("pip", "xd"))])},
         cam=dict(push=0.1), peek=0.75)

    # 5 · the commander close: his glare drops into shock, then a sweat drop
    shot(2.75, "boss", {"s3": dict(mark="s3", face=[(0, F("s3", "glare")), (2.88, F("s3", "shock")), (3.0, F("s3", "sweat"))]),
                        "s2": dict(mark="s2", face=F("s2", "shock")), "s4": dict(mark="s4", face=F("s4", "sweat"))},
         cam=dict(push=0.14), peek=0.8)

    # 6 · the charge: the kids run straight at the lens
    shot(3.15, "charge", {"jay": dict(mark="k1", anim="run", pose="run", face=F("jay", "yell")),
                          "mira": dict(mark="k2", anim="run", pose="run", face=F("mira", "yell")),
                          "tobi": dict(mark="k3", anim="run", pose="run", face=F("tobi", "vein")),
                          "pip": dict(mark="k4", anim="run", pose="run", face=F("pip", "xd"))},
         cam=dict(push=0.08, shake=(3.22, 0.12)), peek=0.6)

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
