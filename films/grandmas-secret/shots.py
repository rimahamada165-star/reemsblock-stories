"""Grandma's Secret: sets, cast and shot list. Every shot starts on a word: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
Cast: Reem (white hijab), Sami (her little brother, the narrator), Grandma Huda, the baker, a dog.
Film keys (film.py): stache=True|[(t, bool)], hold="walkie"|"cookie"|"box"|"bag", talk=False.
Mouths move by themselves on a character's own spoken words.
"""
from timing import load

TL = load(__file__)
T, END = TL.T, TL.END

SETS = ["home", "street", "bakery", "table"]

CAST = {
    "reem":  dict(skin="#e0aa82", shirt="#8fb4ff", fabric="knit", pants="#f1e8d8", shoes="#ffffff", hair="#1a1414",
                  style="none", top="sweater", bottom="trousers", scale=0.95),
    "sami":  dict(skin="#c98a5e", shirt="#ff7a3c", stripes="#ffe0a8", pants="#5f6b3a", shoes="#e8323c", hair="#1a1414",
                  style="curly", top="tee", bottom="shorts", scale=0.78),
    "huda":  dict(skin="#d9a074", shirt="#e3a92f", fabric="knit", inner="#fbf2dc", pants="#4f6b3a", shoes="#5a3a26",
                  hair="#e7e2da", style="none", top="cardigan", bottom="trousers", acc=["glasses"], scale=0.92),
    "baker": dict(skin="#8a5a3c", shirt="#6a8fd0", pants="#2f3a4f", shoes="#1c1c22", hair="#151515", style="bald",
                  top="shirt", accent="#ffffff", bottom="trousers", acc=["mustache"], scale=1.12),
    "dog":   dict(skin="#d88a3c", shirt="#d88a3c", pants="#d88a3c", style="none", top="tee", bottom="shorts", scale=0.5),
}

# poses this film needs (arm = (forward, sideways lift))
HOLD_W = {"arm_r": (100, 0), "arm_l": (0, 6), "head": (4, 0, 0)}          # walkie at the face
HOLD_C = {"arm_r": (120, 20)}                              # a cookie held out
HOLD_B = {"arm_r": (80, 0)}                              # the box held out
SHRUG = {"arm_l": (34, 52), "arm_r": (34, 52), "head": (0, 10, 0)}
TALK_R = {"arm_r": (55, 10)}                             # a hand gesture while talking
TALK_L = {"arm_l": (55, 10)}
POINT_UP = {"arm_r": (165, 6), "head": (-4, 0, 0)}
CROUCH = {"leg_l": 40, "leg_r": 40, "dz": -0.45, "lean": 10}
SNEAK = {"lean": 18, "arm_l": (40, 8), "arm_r": (40, 8), "head": (-8, 0, 0)}
SIT = {"leg_l": 55, "leg_r": 55, "dz": -0.5, "arm_l": (20, 6), "arm_r": (20, 6), "head": (10, 0, 0)}
SIT_TALK = {"leg_l": 55, "leg_r": 55, "dz": -0.5, "arm_l": (40, 8), "arm_r": (55, 10), "head": (0, 0, 0)}
HANDS_FACE = {"arm_l": (150, 8), "arm_r": (150, 8), "head": (6, 0, 0)}
HUG_SELF = {"arm_l": (70, 0), "arm_r": (70, 0), "head": (-6, 4, 0)}


def gest(t0, t1, a, b, step=0.42):
    """alternate two poses from t0 to t1 (talking hands)"""
    out, t, i = [], t0, 0
    while t < t1:
        out.append((t, (a, b)[i % 2]))
        t += step
        i += 1
    return out


def build_shots():
    S = []

    def shot(cue, set_, view, chars=None, cam=None, fx=None, light=None, peek=0.6):
        S.append(dict(cue=cue, t0=max(0.0, T(*cue) - 0.05), set=set_, view=view, chars=chars or {}, cam=cam or {},
                      fx=fx or [], light=light, peek=peek))

    def show(obj, t, slam=False):
        return dict(fx="show", obj=obj, t=t, slam=slam)

    st_on = dict(stache=True)

    # ---- 0  My grandma has been lying to us for eleven years.
    shot((0, 0), "home", "kwide", {
        "huda": dict(mark="gma", pose={"arm_r": (120, 20), "arm_l": (40, 6)}, face="happy", hold="cookie"),
        "reem": dict(mark="reem", pose={"arm_r": (60, 0)}, face="happy"),
        "sami": dict(mark="sami", pose=HOLD_C, face="laugh", hold="cookie")}, cam=dict(push=0.12))
    shot((0, 4), "home", "gma", {"huda": dict(mark="gma", pose={"arm_r": (120, 20), "head": (0, 8, 0)}, face="happy", hold="cookie")},
         cam=dict(push=0.14))
    # ---- 1  REEM: Her cookies come from a box.
    shot((1, 0), "home", "reem", {"reem": dict(mark="reem", pose=gest(T(1, 0), T(2, 0), TALK_R, {"arm_r": (30, 6)}), face="set")},
         cam=dict(push=0.12))
    # ---- 2  Reem found the proof in the recycling.
    shot((2, 0), "home", "bin", cam=dict(push=0.22), peek=0.7)
    # ---- 3  REEM: "Granny Bea's Bakery."
    shot((3, 0), "table", "box", cam=dict(push=0.16))
    # ---- 4  REEM: Our grandma's name is Huda.
    shot((4, 0), "home", "duo", {"reem": dict(mark="reem", pose=gest(T(4, 0), T(5, 0), TALK_R, {"arm_r": (100, 20)}), face="angry"),
                                 "sami": dict(mark="sami", pose="shock", face="gasp")}, cam=dict(push=0.12))
    # ---- 5  So we planned a stakeout.
    shot((5, 0), "home", "duo", {"reem": dict(mark="reem", pose="proud", face="smirk"),
                                 "sami": dict(mark="sami", pose="proud", face="smirk")},
         cam=dict(dolly=0.15, push=0.14))
    # ---- 6  REEM: Walkie-talkies?
    shot((6, 0), "home", "duo", {"reem": dict(mark="reem", pose=HOLD_W, face="set", hold="walkie"), "sami": dict(mark="sami", pose="stand", face="smirk")}, cam=dict(dolly=-0.15, push=0.12))
    # ---- 7  Check.
    shot((7, 0), "home", "duo", {"reem": dict(mark="reem", pose=HOLD_W, face="set", hold="walkie"), "sami": dict(mark="sami", pose=HOLD_W, face="set", hold="walkie")}, cam=dict(dolly=-0.05, push=0.1))
    # ---- 8  REEM: Fake mustaches?
    shot((8, 0), "home", "duo_reem", {"reem": dict(mark="reem", pose={"arm_r": (150, 10), "head": (-4, 6, 0)}, face="smirk", **st_on)},
         cam=dict(push=0.1))
    # ---- 9  Why?
    shot((9, 0), "home", "duo_sami", {"sami": dict(mark="sami", pose=SHRUG, face="flat")}, cam=dict(push=0.06))
    # ---- 10 REEM: Check.  (Sami is already wearing one)
    shot((10, 0), "home", "duo", {"reem": dict(mark="reem", pose={"arm_l": (0, 30), "arm_r": (0, 30)}, face="set", **st_on),
                                  "sami": dict(mark="sami", pose={"arm_l": (0, 30), "arm_r": (0, 30)}, face="set", **st_on)},
         cam=dict(push=0.16))
    # ---- 11-12 Sunday. Cookie day.
    shot((11, 0), "table", "calendar", cam=dict(push=0.14), fx=[show("ring_sun", T(11, 0)), show("cal_cookie", T(12, 0), slam=True)], peek=0.9)
    # ---- 13 Grandma said she was going out for flour.
    shot((13, 0), "home", "door", {"huda": dict(mark="gma", pose={"arm_l": (0, 8), "arm_r": (150, 20)}, anim="wave", face="happy", hold="bag"),
                                   "reem": dict(mark="reem", pose="stand", face="smirk", **st_on),
                                   "sami": dict(mark="sami", pose="stand", face="smirk", **st_on)}, cam=dict(push=0.1))
    # ---- 14 We followed her.
    shot((14, 0), "street", "swide", {"huda": dict(mark="gma", anim="walk", face="happy", hold="bag"),
                                      "reem": dict(mark="reem", pose=SNEAK, anim="walk", face="set", **st_on),
                                      "sami": dict(mark="sami", pose=SNEAK, anim="walk", face="set", **st_on)},
         cam=dict(move=(3.0, 0, 0), look_move=(3.0, 0, 0)))
    # ---- 15 Behind a bush.
    shot((15, 0), "street", "bush", {"reem": dict(mark="reem", pose=CROUCH, face="set", **st_on),
                                     "sami": dict(mark="sami", pose={"head": (-6, 0, 0)}, face="set", **st_on)}, cam=dict(push=0.1))
    # ---- 16 Behind a mailbox.
    shot((16, 0), "street", "pbox", {"reem": dict(mark="reem", pose={"arm_l": (20, 0), "arm_r": (20, 0)}, face="scared", **st_on),
                                     "sami": dict(mark="sami", pose={"arm_l": (20, 0), "arm_r": (20, 0)}, face="set", **st_on)}, cam=dict(push=0.1))
    # ---- 17 Behind a very confused dog.
    shot((17, 0), "street", "dog", {"dog": dict(mark="dog"),
                                    "reem": dict(mark="reem", pose=CROUCH, face="set", **st_on),
                                    "sami": dict(mark="sami", pose=CROUCH, face="flat", **st_on)}, cam=dict(push=0.16), peek=0.7)
    # ---- 18 She walked straight into the bakery.
    shot((18, 0), "street", "front", {"huda": dict(mark="gma", to=(22.6, 5.4), face="happy", hold="bag", anim="walk")}, cam=dict(push=0.1))
    # ---- 19 REEM: Gotcha!
    shot((19, 0), "bakery", "gotcha", {"reem": dict(mark="reem", pose="arms_up", face="yell", **st_on),
                                       "sami": dict(mark="sami", pose="arms_up", face="yell", **st_on)},
         cam=dict(shake=(T(19, 0), 0.25), push=0.1))
    # ---- 20 GRANDMA: Ahh!
    shot((20, 0), "bakery", "gma_in", {"huda": dict(mark="gma", pose="shock", anim="tremble", face="shock", hold="bag"),
                                       "baker": dict(mark="baker", pose="stand", face="gasp")}, cam=dict(shake=(T(20, 0), 0.18)))
    # ---- 21 Who are you?
    shot((21, 0), "bakery", "gma_in", {"huda": dict(mark="gma", pose={"arm_r": (60, 6), "head": (6, -8, 0), "lean": 6}, face="frown", hold="bag"),
                                       "baker": dict(mark="baker", pose="stand", face="flat")}, cam=dict(dolly=0.2, push=0.12))
    # ---- 22 REEM: It's us.
    shot((22, 0), "bakery", "kids_in", {"reem": dict(mark="reem", pose={"arm_r": (60, 20), "arm_l": (0, 10)}, face="happy", **st_on),
                                        "sami": dict(mark="sami", pose="stand", face="grin", **st_on)}, cam=dict(push=0.1))
    # ---- 23 Mustaches.
    shot((23, 0), "bakery", "kids_in", {"reem": dict(mark="reem", pose="proud", face="set", **st_on),
                                        "sami": dict(mark="sami", pose="proud", face="set", **st_on)}, cam=dict(dolly=0.2, push=0.1))
    # ---- 24 BAKER: Same as always, Huda?
    shot((24, 0), "bakery", "baker_in", {"baker": dict(mark="baker", pose={"arm_r": (80, 0), "arm_l": (40, 10)}, face="grin", hold="box")},
         cam=dict(push=0.12))
    # ---- 25 Grandma sat down on the bench outside.
    shot((25, 0), "street", "bench", {"huda": dict(mark="gma", pose=SIT, face="sad", hold="bag"),
                                      "reem": dict(mark="reem", pose="stand", face="sad", **st_on),
                                      "sami": dict(mark="sami", pose="stand", face="sad", **st_on)}, cam=dict(push=0.12))
    # ---- 26-27 GRANDMA: I can't cook. I never could.
    shot((26, 0), "street", "bench_gma", {"huda": dict(mark="gma", pose=gest(T(26, 0), T(28, 0), SIT_TALK, SIT), face="sad")},
         cam=dict(push=0.12))
    # ---- 28 I once burned water.
    shot((28, 0), "street", "bench", {"huda": dict(mark="gma", pose={**SIT, "arm_l": (34, 52), "arm_r": (34, 52)}, face="frown"),
                                      "reem": dict(mark="reem", pose="shock", face="gasp", **st_on),
                                      "sami": dict(mark="sami", pose="shock", face="shock", **st_on)}, cam=dict(dolly=0.15, push=0.1))
    # ---- 29 But you two loved those cookies so much.
    shot((29, 0), "street", "bench_gma", {"huda": dict(mark="gma", pose={**SIT, "arm_l": (70, 0), "arm_r": (70, 0)}, face="touched")},
         cam=dict(dolly=0.1, push=0.14))
    # ---- 30 And I loved watching you love them.
    shot((30, 0), "street", "bench", {"huda": dict(mark="gma", pose={**SIT, "arm_l": (40, 30), "arm_r": (40, 30)}, face="touched"),
                                      "reem": dict(mark="reem", pose=HUG_SELF, face="touched", **st_on),
                                      "sami": dict(mark="sami", pose=HUG_SELF, face="touched", **st_on)}, cam=dict(dolly=0.25, push=0.1))
    # ---- 31 Reem took off her mustache.
    shot((31, 0), "street", "bench_reem", {"reem": dict(mark="reem", pose=[(T(31, 0), {"arm_r": (150, 10)}), (T(31, 3), {"arm_r": (95, 30)})],
                                                         face="touched", stache=[(0, True), (T(31, 3), False)])}, cam=dict(push=0.12))
    # ---- 32 REEM: Then let's make our own.
    shot((32, 0), "street", "bench_reem", {"reem": dict(mark="reem", pose=[(T(32, 0), TALK_R), (T(32, 4), "arms_up")], face="grin")},
         cam=dict(dolly=0.1, push=0.12))
    # ---- 33 It took four tries.
    shot((33, 0), "home", "bake", {"huda": dict(mark="gma", pose={"arm_l": (70, 0), "arm_r": (70, 0)}, face="set"),
                                   "reem": dict(mark="reem", pose="proud", face="set"),
                                   "sami": dict(mark="sami", pose="proud", face="set")}, cam=dict(push=0.1))
    # ---- 34 The first batch was black.
    shot((34, 0), "table", "tray1", cam=dict(push=0.16), fx=[show("smoke1", T(34, 4))], peek=0.9)
    # ---- 35 The second batch was soup.
    shot((35, 0), "table", "tray2", cam=dict(push=0.16))
    # ---- 36 The third batch set off the fire alarm.
    shot((36, 0), "home", "alarm", cam=dict(push=0.1, shake=(T(36, 4), 0.15)), fx=[show("alarm_on", T(36, 3))], peek=0.9)
    shot((36, 6), "home", "bake", {"huda": dict(mark="gma", pose=HANDS_FACE, anim="tremble", face="scared"),
                                   "reem": dict(mark="reem", pose="panic", anim="hop", face="yell"),
                                   "sami": dict(mark="sami", pose="panic", anim="hop", face="scared")},
         cam=dict(shake=(T(36, 6), 0.2)), fx=[show("alarm_on", 0), show("smoke", 0)])
    # ---- 37 The fourth batch was...
    shot((37, 0), "table", "tray4", cam=dict(push=0.12))
    # ---- 38 still pretty bad.
    shot((38, 0), "home", "bake_sami", {"sami": dict(mark="sami", pose={"arm_r": (120, 20)}, face="flat", hold="cookie")}, cam=dict(dolly=-0.3, push=0.1))
    # ---- 39 GRANDMA: Best cookies I ever ate.
    shot((39, 0), "home", "bake_gma", {"huda": dict(mark="gma", pose={"arm_r": (120, 20)}, face="touched", hold="cookie")}, cam=dict(dolly=-0.3, push=0.14))
    # ---- 40 Now it really is a secret family recipe.
    shot((40, 0), "home", "bake", {"huda": dict(mark="gma", pose={"arm_l": (40, 30), "arm_r": (40, 30)}, face="laugh"),
                                   "reem": dict(mark="reem", pose="arms_up", face="laugh"),
                                   "sami": dict(mark="sami", pose="arms_up", face="laugh")}, cam=dict(dolly=0.1, push=0.12))
    shot((40, 4), "table", "recipe", cam=dict(push=0.12), fx=[dict(fx="hide", obj="step1"), dict(fx="hide", obj="justin")])
    # ---- 41 REEM: Step one:
    shot((41, 0), "home", "reem", {"reem": dict(mark="reem", pose=POINT_UP, face="set")}, cam=dict(dolly=-0.45, push=0.1))
    # ---- 42 buy the box.
    shot((42, 0), "table", "recipe", cam=dict(push=0.1), fx=[show("step1", T(42, 0), slam=True), show("justin", T(43, 0))], peek=0.4)
    # ---- 43 Just in case.
    shot((43, 0), "home", "reem", {"reem": dict(mark="reem", pose=HOLD_B, face="smirk", hold="box")}, cam=dict(dolly=-0.45, push=0.1), peek=0.7)

    for i, sh in enumerate(S):
        sh["t1"] = S[i + 1]["t0"] if i + 1 < len(S) else END
    return S
