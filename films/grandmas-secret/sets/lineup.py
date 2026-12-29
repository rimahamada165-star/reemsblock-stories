"""A plain studio backdrop for the cast lineup."""


def build(k):
    k.add("floor", k.box(120, 80, 0.2), k.mat("lu_floor", "#f3e6d3", 0.8), (0, 0, -0.1))
    k.add("backdrop", k.box(120, 0.4, 40), k.mat("lu_back", "#ffd9c2", 0.9), (0, 10, 20))
    marks = {"reem": (-6.6, 0, 8), "sami": (-3.4, 0, 4), "huda": (0.0, 0, 0), "baker": (3.6, 0, -4), "dog": (6.8, -0.6, -30)}
    views = {
        "all": dict(cam=(0.0, -26, 5.0), look=(0.0, 0.0, 3.3), lens=42, fstop=4.0, light="indoor", marks=marks),
        "full_reem": dict(cam=(-6.6, -15, 3.6), look=(-6.6, 0.0, 3.2), lens=50, fstop=4.0, light="indoor", marks=marks),
        "full_sami": dict(cam=(-3.4, -15, 3.2), look=(-3.4, 0.0, 2.8), lens=50, fstop=4.0, light="indoor", marks=marks),
        "full_huda": dict(cam=(0.0, -15, 3.5), look=(0.0, 0.0, 3.1), lens=50, fstop=4.0, light="indoor", marks=marks),
        "full_baker": dict(cam=(3.6, -15, 4.2), look=(3.6, 0.0, 3.8), lens=50, fstop=4.0, light="indoor", marks=marks),
        "full_dog": dict(cam=(6.8, -10, 2.2), look=(6.8, -0.6, 1.4), lens=50, fstop=4.0, light="indoor", marks=marks),
        "reem": dict(cam=(-6.6, -7.0, 4.9), look=(-6.6, 0.0, 4.4), lens=50, fstop=2.2, light="indoor", marks=marks),
        "sami": dict(cam=(-3.4, -6.4, 4.0), look=(-3.4, 0.0, 3.7), lens=50, fstop=2.2, light="indoor", marks=marks),
        "huda": dict(cam=(0.0, -7.0, 4.8), look=(0.0, 0.0, 4.3), lens=50, fstop=2.2, light="indoor", marks=marks),
        "baker": dict(cam=(3.6, -8.0, 5.6), look=(3.6, 0.0, 5.0), lens=50, fstop=2.2, light="indoor", marks=marks),
    }
    return {"views": views, "props": {}, "anchors": {}}
