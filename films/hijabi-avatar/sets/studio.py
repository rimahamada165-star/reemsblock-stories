"""A soft pastel studio backdrop for a portrait."""


def build(k):
    k.add("floor", k.box(80, 80, 0.2), k.mat("st_floor", "#d6efe8", 0.8), (0, 0, -0.1))
    k.add("backdrop", k.box(80, 0.4, 40), k.mat("st_back", "#bfe6dc", 0.9), (0, 14, 20))
    views = {"portrait": dict(cam=(0.0, -7.6, 4.75), look=(0.0, 0.0, 4.45), lens=50, fstop=2.0, light="indoor",
                              marks={"girl": (0.0, 0.0, 0)})}
    return {"views": views, "props": {}, "anchors": {}}
