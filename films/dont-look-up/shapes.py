"""Shapes this film needs that the kit doesn't have: a five-point star (drawings, the wish)."""
import math


def star5(r, h, inner=0.45):
    """A flat five-point star in the xy plane, h thick, point up (+y)."""
    def build(bm):
        pts = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * inner
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        bot = [bm.verts.new((x, y, -h / 2)) for x, y in pts]
        top = [bm.verts.new((x, y, h / 2)) for x, y in pts]
        bm.faces.new(bot[::-1])
        bm.faces.new(top)
        for i in range(10):
            j = (i + 1) % 10
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
    return build
