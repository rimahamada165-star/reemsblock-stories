"""Break the Rules: four kids against a squad of soldiers in a ruined, burning city, cut to the user's song clip
(16.8 s: the school line, "Boys and girls...", the discotheque lines, the school line again). Every cut sits on a sung
word: T(line, word) from words.json (the clip's measured word times).
"""
from timing import load

TL = load(__file__)
T, END = TL.T, TL.END

SETS = ["warzone"]

# iris colour of each character's anime face (kept for the anime faces, unused while KIT faces are on)
IRIS = {"jay": "amber", "mira": "violet", "tobi": "green", "pip": "teal",
        "s1": "grey", "s2": "grey", "s3": "brown", "s4": "grey", "s5": "grey", "s6": "grey", "s7": "grey"}


# the user chose the kit's original faces for everyone (2027-01-02): each planned expression maps to a kit face
KIT = {"happy": "happy", "grin": "grin", "wink": "smirk", "star": "laugh", "xd": "wish", "dizzy": "shock", "cry": "sad",
       "sweat": "scared", "vein": "angry", "glare": "set", "shock": "shock", "tongue": "laugh", "yell": "yell", "scared": "scared"}


def F(who, expr):
    return KIT[expr]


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
KIDS = ("jay", "mira", "tobi", "pip")
MEN = ("s1", "s2", "s4", "s5", "s6", "s7")


def build_shots():
    S = []

    def shot(cue, view, chars=None, cam=None, fx=None, peek=0.7, at=None):
        t0 = at if at is not None else max(0.0, T(*cue) - 0.05)
        S.append(dict(cue=cue, t0=t0, set="warzone", view=view, chars=chars or {}, cam=cam or {}, fx=fx or [], light=None, peek=peek))

    squad = lambda face="glare", anim="walk": {w: dict(mark=w, anim=anim, face=F(w, face)) for w in MEN}

    def dance(t0, t1, a="arms_up", b="stand", step=0.22):
        """a pose list that bounces between two poses on the beat"""
        out, t, k = [], t0, 0
        while t < t1:
            out.append((t, a if k % 2 == 0 else b)); t += step; k += 1
        return out

    # ── "I don't wanna go to school" ──────────────────────────────────────────────────────────────────────────
    # the standoff: the kids' backs, the squad marching out of the smoke
    shot((0, 0), "standoff", {**squad(), "s3": dict(mark="s3", anim="walk", face=F("s3", "glare")),
                              "jay": dict(mark="k1", pose="proud", face=F("jay", "glare")), "mira": dict(mark="k2", face=F("mira", "glare")),
                              "tobi": dict(mark="k3", face=F("tobi", "glare")), "pip": dict(mark="k4", face=F("pip", "scared"))},
         cam=dict(push=0.14), peek=0.6, at=0.0)
    # "go to" · low angle up at the squad
    shot((0, 3), "squad", {**squad(), "s3": dict(mark="s3", anim="walk", face=F("s3", "glare"))},
         cam=dict(push=0.12, shake=(T(0, 3), 0.05)), peek=0.6)
    # "school" · the word on the riot shield
    shot((0, 5), "shield", {"s2": dict(mark="s2", pose="stand", face=F("s2", "glare")), "s1": dict(mark="s1", face=F("s1", "glare")),
                            "s3": dict(mark="s3", face=F("s3", "glare"))},
         cam=dict(push=0.2), peek=0.6)

    # ── "I just wanna break the rules" ────────────────────────────────────────────────────────────────────────
    shot((1, 0), "leader", {"jay": dict(mark="k1", pose="stand", face=F("jay", "glare")), "mira": dict(mark="k2", face=F("mira", "glare"))},
         cam=dict(push=0.12), peek=0.7)
    shot((1, 3), "leader", {"jay": dict(mark="k1", pose="point", face=F("jay", "vein")), "mira": dict(mark="k2", face=F("mira", "glare"))},
         cam=dict(dolly=0.22, push=0.1, shake=(T(1, 3), 0.06)), peek=0.6)

    # ── "Boys and girls across the world" ─────────────────────────────────────────────────────────────────────
    # "Boys" · Jay and Tobi strike a pose
    shot((2, 0), "crew", {"jay": dict(mark="k1", pose="proud", face="smirk"), "tobi": dict(mark="k3", pose="proud", face="grin")},
         cam=dict(dolly=0.12, push=0.1), peek=0.6)
    # "girls" · Mira steps up, Pip beside her
    shot((2, 2), "leader", {"mira": dict(mark="k1", pose="proud", face="smirk"), "pip": dict(mark="k2", pose="arms_up", face="grin")},
         cam=dict(push=0.12), peek=0.6)
    # "world" · pull way back over the whole burning city
    shot((2, 5), "standoff", {**squad("glare", None), "s3": dict(mark="s3", face=F("s3", "glare")),
                              "jay": dict(mark="k1", pose="arms_up", face="grin"), "mira": dict(mark="k2", pose="arms_up", face="happy"),
                              "tobi": dict(mark="k3", pose="proud", face="grin"), "pip": dict(mark="k4", pose="arms_up", face="laugh")},
         cam=dict(dolly=-0.25, push=0.18), peek=0.6)

    # ── "put it on our Johnson shoes" ─────────────────────────────────────────────────────────────────────────
    # "put it on" · the commander orders the squad forward
    shot((3, 0), "boss", {"s3": dict(mark="s3", pose="point", face="yell"),
                          "s2": dict(mark="s2", face=F("s2", "glare")), "s4": dict(mark="s4", face=F("s4", "glare"))},
         cam=dict(push=0.14, shake=(T(3, 0), 0.04)), peek=0.6)
    # "Johnson shoes" · low on the road: the kids stomp, sneakers first
    t = T(3, 4)
    shot((3, 4), "victory", {"jay": dict(mark="k1", pose=dance(t - 0.05, END, "stamp_up", "stamp_down", 0.2), face="set"),
                             "mira": dict(mark="k2", pose=dance(t + 0.05, END, "stamp_up", "stamp_down", 0.2), face="set"),
                             "tobi": dict(mark="k3", pose=dance(t, END, "stamp_down", "stamp_up", 0.2), face="set"),
                             "pip": dict(mark="k4", pose=dance(t + 0.1, END, "stamp_up", "stamp_down", 0.2), face="set")},
         cam=dict(push=0.1, look_d=(0, 0, -1.6)), peek=0.5)

    # ── "Going to the discotheque" ────────────────────────────────────────────────────────────────────────────
    # "Going" · the kids break into a dance in the middle of the war
    t = T(4, 0)
    shot((4, 0), "crew", {"jay": dict(mark="k1", pose=dance(t, END), anim="hop", face="laugh"),
                          "mira": dict(mark="k2", pose=dance(t + 0.11, END, "arms_up", "proud"), anim="wave2", face="grin"),
                          "tobi": dict(mark="k3", pose=dance(t, END, "proud", "arms_up"), face="smirk"),
                          "pip": dict(mark="k4", pose=dance(t + 0.05, END), anim="hop", face="laugh")},
         cam=dict(push=0.12), peek=0.6)
    # "discotheque" · the squad can't help it: the soldiers dance too
    t = T(4, 3)
    shot((4, 3), "squad", {**{w: dict(mark=w, pose=dance(t + 0.07 * i, END, "arms_up", "stand"), anim="hop", face=("shock" if i % 2 else "laugh"))
                              for i, w in enumerate(MEN)},
                           "s3": dict(mark="s3", pose="shock", face="shock")},
         cam=dict(push=0.12, shake=(T(4, 3), 0.05)), peek=0.5)

    # ── "getting high, getting wrecked" ───────────────────────────────────────────────────────────────────────
    # "getting high" · the kids jump sky-high
    shot((5, 0), "victory", {"jay": dict(mark="k1", pose="arms_up", anim="hop", face="yell"),
                             "mira": dict(mark="k2", pose="arms_up", anim="hop", face="laugh"),
                             "tobi": dict(mark="k3", pose="arms_up", anim="hop", face="grin"),
                             "pip": dict(mark="k4", pose="arms_up", anim="hop", face="laugh")},
         cam=dict(push=0.08), peek=0.45)
    # "getting wrecked" · the commander gets rocked: boom, shock, his squad shaking
    t = T(5, 2)
    shot((5, 2), "boss", {"s3": dict(mark="s3", pose=[(0, "stand"), (t, "shock")], anim="tremble", face=[(0, "set"), (t, "shock")]),
                          "s2": dict(mark="s2", pose="panic", face="scared"), "s4": dict(mark="s4", pose="panic", face="scared")},
         cam=dict(dolly=0.08, push=0.12, shake=(t, 0.12)), peek=0.6)

    # ── "I don't wanna go to school" ──────────────────────────────────────────────────────────────────────────
    # "I don't wanna" · the charge: the kids run straight at the lens
    shot((6, 0), "charge", {"jay": dict(mark="k1", anim="run", pose="run", face=F("jay", "yell")),
                            "mira": dict(mark="k2", anim="run", pose="run", face=F("mira", "yell")),
                            "tobi": dict(mark="k3", anim="run", pose="run", face=F("tobi", "vein")),
                            "pip": dict(mark="k4", anim="run", pose="run", face=F("pip", "xd"))},
         cam=dict(push=0.08, shake=(T(6, 0), 0.1)), peek=0.6)
    # "go to" · the squad breaks: panic, a big shake
    shot((6, 3), "squad", {**{w: dict(mark=w, pose="panic", anim="tremble", face=F(w, "dizzy" if i % 2 else "cry")) for i, w in enumerate(MEN)},
                           "s3": dict(mark="s3", pose="shock", anim="tremble", face=F("s3", "dizzy"))},
         cam=dict(dolly=0.05, push=0.1, shake=(T(6, 3), 0.16)), peek=0.5)
    # "school" · the SCHOOL shield soldier, scared stiff
    shot((6, 5), "shield", {"s2": dict(mark="s2", pose="stand", anim="tremble", face="scared"), "s1": dict(mark="s1", face="shock"),
                            "s3": dict(mark="s3", face="sad")},
         cam=dict(push=0.2, shake=(T(6, 5), 0.06)), peek=0.6)

    # ── "I just wanna break the rules" ────────────────────────────────────────────────────────────────────────
    # "I just wanna" · the commander gives up
    shot((7, 0), "boss", {"s3": dict(mark="s3", pose="slump", face="sad"),
                          "s2": dict(mark="s2", pose="slump", face="sad"), "s4": dict(mark="s4", pose="shock", face="shock")},
         cam=dict(push=0.14), peek=0.6)
    # "break" · Jay, close: the grin of a kid who won
    shot((7, 3), "leader", {"jay": dict(mark="k1", pose="point", face="grin"), "mira": dict(mark="k2", pose="arms_up", face="laugh")},
         cam=dict(dolly=0.22, push=0.1, shake=(T(7, 3), 0.08)), peek=0.5)
    # "rules" · the kids jump for joy to the end
    shot((7, 5), "victory", {"jay": dict(mark="k1", pose="arms_up", anim="hop", face=F("jay", "grin")),
                             "mira": dict(mark="k2", pose="arms_up", anim="wave2", face=F("mira", "wink")),
                             "tobi": dict(mark="k3", pose="proud", anim="hop", face=F("tobi", "tongue")),
                             "pip": dict(mark="k4", pose="arms_up", anim="hop", face=F("pip", "star"))},
         cam=dict(push=0.06), peek=0.6)

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
