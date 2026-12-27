"""One shot: the portrait."""
from timing import load

TL = load(__file__)
T, END = TL.T, TL.END
SETS = ["studio"]
CAST = {
    "girl": dict(skin="#c98a5e", shirt="#f4ead8", fabric="knit", pants="#3d5a8a", shoes="#f2f2f2", hair="#1a1414",
                 style="none", top="sweater", bottom="jeans"),
}


def build_shots():
    S = [dict(cue=(0, 0), t0=0.0, t1=END, set="studio", view="portrait",
              chars={"girl": dict(mark="girl", pose={"arm_l": (0, 8), "arm_r": (0, 8), "head": (-3, 0, 4)}, face="grin")},
              cam=dict(push=0.0), fx=[], light=None, peek=0.5)]
    return S
