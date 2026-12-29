"""Grandma's Secret: sets, cast and shot list. Every shot starts on a word: cue=(line, word).

Line numbers count the caption lines of story.py from 0; word numbers count the words of that line from 0.
Cast: Reem (white hijab), Sami (her little brother, the narrator), Grandma Huda, the baker, a dog.
"""
from timing import load

TL = load(__file__)
T, END = TL.T, TL.END

SETS = ["lineup"]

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


def build_shots():
    stand = {"arm_l": (0, 8), "arm_r": (0, 8)}
    chars = {
        "reem": dict(mark="reem", pose={"arm_l": (0, 8), "arm_r": (150, 18)}, face="happy"),
        "sami": dict(mark="sami", pose={"arm_l": (0, 30), "arm_r": (0, 30), "head": (-6, 0, 0)}, face="grin"),
        "huda": dict(mark="huda", pose={"arm_l": (40, 10), "arm_r": (40, 10)}, face="happy"),
        "baker": dict(mark="baker", pose={"arm_l": (20, 20), "arm_r": (20, 20), "lean": -4}, face="laugh"),
        "dog": dict(mark="dog", pose=stand, face="happy"),
    }
    S = []
    for i, v in enumerate(["full_reem", "full_sami", "full_huda", "full_baker", "full_dog", "reem", "sami", "huda", "baker"]):
        S.append(dict(cue=(0, 0), t0=i * 1.0, t1=(i + 1) * 1.0, set="lineup", view=v, chars=chars,
                      cam=dict(push=0.0), fx=[], light=None, peek=0.5))
    S[-1]["t1"] = END
    return S
