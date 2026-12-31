"""Draw original 2D face expressions as transparent PNGs (for use as head decals).

usage: python faces.py <out_dir>
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2048          # supersampled canvas
OUT = 512         # final size
INK = (24, 20, 22, 255)


def line(d, p0, p1, w, fill=INK):
    d.line([p0, p1], fill=fill, width=int(w))
    r = w / 2
    for x, y in (p0, p1):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def eye(d, cx, cy, kind, side):
    if kind == "oval":
        w, h = 0.085 * S, 0.135 * S
        d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=INK)
        d.ellipse([cx - w * 0.05, cy - h * 0.36, cx + w * 0.28, cy - h * 0.1], fill=(255, 255, 255, 255))
    elif kind == "wide":
        w, h = 0.17 * S, 0.21 * S
        d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(255, 255, 255, 255), outline=INK, width=int(0.014 * S))
        r = 0.03 * S
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    elif kind == "happy":
        w, h = 0.13 * S, 0.13 * S
        d.arc([cx - w / 2, cy - h / 3, cx + w / 2, cy + h], start=200, end=340, fill=INK, width=int(0.032 * S))
    elif kind == "squeeze":
        a = 0.055 * S
        tip = cx - side * a * 0.9          # points toward the nose
        line(d, (cx + side * a, cy - a), (tip, cy), 0.03 * S)
        line(d, (cx + side * a, cy + a), (tip, cy), 0.03 * S)
    elif kind == "lid":
        w, h = 0.1 * S, 0.1 * S
        d.pieslice([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], start=0, end=180, fill=INK)
        line(d, (cx - w * 0.62, cy), (cx + w * 0.62, cy), 0.026 * S)


def brow(d, cx, cy, kind, side):
    if kind == "none":
        return
    half = 0.075 * S
    tilt = {"angry": 0.045, "worried": -0.045, "flat": 0.0, "raised": 0.0}[kind] * S
    y = cy - (0.05 * S if kind == "raised" else 0)
    inner = (cx - side * half, y + tilt)     # inner end sits toward the nose
    outer = (cx + side * half, y - tilt)
    line(d, inner, outer, 0.03 * S)


def mouth(d, cx, cy, kind):
    if kind == "smile":
        w, h = 0.3 * S, 0.24 * S
        d.arc([cx - w / 2, cy - h * 0.75, cx + w / 2, cy + h * 0.25], start=25, end=155, fill=INK, width=int(0.032 * S))
    elif kind == "frown":
        w, h = 0.26 * S, 0.2 * S
        d.arc([cx - w / 2, cy, cx + w / 2, cy + h], start=205, end=335, fill=INK, width=int(0.032 * S))
    elif kind == "flat":
        line(d, (cx - 0.09 * S, cy + 0.02 * S), (cx + 0.09 * S, cy + 0.02 * S), 0.032 * S)
    elif kind == "smirk":
        w, h = 0.26 * S, 0.2 * S
        d.arc([cx - w * 0.3, cy - h * 0.7, cx + w * 0.7, cy + h * 0.3], start=20, end=120, fill=INK, width=int(0.032 * S))
    elif kind == "o":
        w, h = 0.085 * S, 0.11 * S
        d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(92, 22, 30, 255), outline=INK, width=int(0.014 * S))
    elif kind in ("open", "scream"):
        w, h = (0.22 * S, 0.2 * S) if kind == "open" else (0.2 * S, 0.3 * S)
        box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
        layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse(box, fill=(110, 24, 34, 255))
        ld.ellipse([cx - w * 0.36, cy + h * 0.12, cx + w * 0.36, cy + h * 0.8], fill=(236, 120, 130, 255))   # tongue
        if kind == "scream":
            ld.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h * 0.3], fill=(255, 255, 255, 255))      # teeth
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).ellipse(box, fill=255)
        d._image.paste(layer, (0, 0), mask)
        d.ellipse(box, outline=INK, width=int(0.016 * S))
    elif kind == "grin":
        w, h = 0.34 * S, 0.13 * S
        box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
        d.rounded_rectangle(box, radius=h / 2, fill=(255, 255, 255, 255), outline=INK, width=int(0.016 * S))
        for i in range(1, 5):
            x = cx - w / 2 + w * i / 5
            d.line([(x, cy - h * 0.42), (x, cy + h * 0.42)], fill=INK, width=int(0.008 * S))


EXPRESSIONS = {
    #            eyes       brows      mouth
    "happy":   ("oval",    "none",    "smile"),
    "grin":    ("happy",   "none",    "grin"),
    "shock":   ("wide",    "raised",  "open"),
    "sad":     ("oval",    "worried", "frown"),
    "angry":   ("oval",    "angry",   "flat"),
    "smirk":   ("lid",     "flat",    "smirk"),
    "scared":  ("wide",    "worried", "scream"),
    "laugh":   ("squeeze", "none",    "open"),
    "gasp":    ("oval",    "raised",  "o"),
    "flat":    ("oval",    "none",    "flat"),
    "set":     ("oval",    "angry",   "smirk"),     # determined
    "frown":   ("oval",    "angry",   "frown"),
    "touched": ("oval",    "worried", "smile"),     # teary and smiling
    "talk":    ("oval",    "none",    "o"),
    "sleepy":  ("lid",     "none",    "flat"),
    "yell":    ("squeeze", "angry",   "scream"),
    "wish":    ("squeeze", "worried", "flat"),      # eyes squeezed shut, wishing hard
}


# Talking: the mouth each expression flaps to while its character speaks. The eyes and brows stay those of the
# expression, so a talking face never looks like two different faces. Saved as faces/talk/<name>.png.
TALK_MOUTH = {"smile": "o", "frown": "o", "flat": "o", "smirk": "o", "grin": "o",
              "open": "o", "scream": "open", "o": "flat"}


def draw_face(name, talk=False):
    e, b, m = EXPRESSIONS[name]
    if talk:
        m = TALK_MOUTH.get(m, "o")
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d._image = im
    ey = 0.45 * S
    for side, ex in ((-1, 0.335 * S), (1, 0.665 * S)):
        eye(d, ex, ey, e, side)
        this_brow = b
        if name == "smirk" and side == 1:
            this_brow = "raised"
        brow(d, ex, ey - 0.155 * S, this_brow, side)
    mouth(d, 0.5 * S, 0.72 * S, m)
    if name in ("touched", "sad"):
        for ex in (0.335 * S, 0.665 * S):
            d.ellipse([ex - 0.03 * S, ey + 0.085 * S, ex + 0.03 * S, ey + 0.175 * S], fill=(120, 190, 255, 255))
    return im.resize((OUT, OUT), Image.LANCZOS)


# ------------------------------------------------------------------ anime-style faces
# Big glossy eyes with a coloured iris, a lash line with a flick at the outer corner, two highlights; comic marks
# (tears, sweat drop, anger vein, blush). One set per iris colour: faces/anime/<iris>/<expr>.png, so a shot names
# face="anime/teal/wink". Talking mouths go to faces/talk/anime/<iris>/<expr>.png as for the plain faces.
IRIS = {"teal": ((40, 150, 170), (14, 70, 92)), "amber": ((236, 160, 40), (140, 70, 10)),
        "violet": ((150, 100, 220), (70, 36, 130)), "brown": ((150, 96, 56), (70, 40, 22)),
        "green": ((70, 180, 90), (24, 92, 44)), "grey": ((130, 140, 156), (60, 66, 80))}
WHITE = (255, 255, 255, 255)


def _layer():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _star(cx, cy, r_out, r_in, n=4, rot=0.0):
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n - math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def a_eye(im, cx, cy, side, iris, kind="open"):
    """kind: open | star | glare | tiny (shock: small pupils) | sad (open, lids tilted)."""
    lite, dark = IRIS[iris]
    w, h = 0.18 * S, 0.24 * S
    top_cut = {"glare": 0.42, "sad": 0.12}.get(kind, 0.0)
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    lay, d = _layer()
    d.ellipse(box, fill=WHITE)
    if kind == "tiny":
        r = 0.026 * S
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    else:
        iw, ih = 0.148 * S, 0.21 * S
        icy = cy + 0.012 * S
        ib = [cx - iw / 2, icy - ih / 2, cx + iw / 2, icy + ih / 2]
        d.ellipse(ib, fill=dark + (255,))
        d.ellipse([cx - iw * 0.4, icy - ih * 0.1, cx + iw * 0.4, icy + ih * 0.46], fill=lite + (255,))
        d.ellipse([cx - iw * 0.22, icy + ih * 0.12, cx + iw * 0.22, icy + ih * 0.42], fill=tuple(min(255, int(c * 1.25 + 30)) for c in lite) + (255,))
        if kind == "star":
            d.polygon(_star(cx, icy, iw * 0.46, iw * 0.15), fill=(255, 236, 120, 255), outline=INK)
            d.polygon(_star(cx, icy, iw * 0.3, iw * 0.09), fill=WHITE)
        else:
            pw, ph = 0.058 * S, 0.1 * S
            d.ellipse([cx - pw / 2, icy - ph / 2, cx + pw / 2, icy + ph / 2], fill=(10, 8, 14, 255))
            hx = cx - side * 0.022 * S
            d.ellipse([hx - 0.03 * S, cy - 0.07 * S, hx + 0.026 * S, cy - 0.012 * S], fill=WHITE)
            d.ellipse([cx + side * 0.03 * S - 0.012 * S, cy + 0.04 * S, cx + side * 0.03 * S + 0.012 * S, cy + 0.064 * S], fill=WHITE)
        d.ellipse(ib, outline=dark + (255,), width=int(0.006 * S))
    if top_cut:
        # the upper lid comes down (glare: flat; sad: higher at the inner corner)
        y = cy - h / 2 + h * top_cut
        tilt = -0.045 * S if kind == "sad" else 0.03 * S
        d.polygon([(cx - w, cy - h), (cx + w, cy - h), (cx + w, y - side * tilt), (cx - w, y + side * tilt)], fill=(0, 0, 0, 0))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    if top_cut:
        y = cy - h / 2 + h * top_cut
        tilt = -0.045 * S if kind == "sad" else 0.03 * S
        ImageDraw.Draw(mask).polygon([(cx - w, cy - h), (cx + w, cy - h), (cx + w, y - side * tilt), (cx - w, y + side * tilt)], fill=0)
    im.paste(lay, (0, 0), mask)
    d = ImageDraw.Draw(im)
    # lash line over the top of the eye (or along the lid), with a flick at the outer corner
    if top_cut:
        y = cy - h / 2 + h * top_cut
        tilt = -0.045 * S if kind == "sad" else 0.03 * S
        line(d, (cx - w * 0.56, y + side * tilt), (cx + w * 0.56, y - side * tilt), 0.032 * S)
    else:
        d.arc([box[0] - 0.006 * S, box[1] - 0.004 * S, box[2] + 0.006 * S, box[3]], start=200, end=340, fill=INK, width=int(0.03 * S))
    ox = cx + side * w * 0.5
    line(d, (ox - side * 0.01 * S, cy - h * 0.3), (ox + side * 0.04 * S, cy - h * 0.42), 0.022 * S)
    # a thin lower line
    d.arc([box[0] + w * 0.18, box[1] + h * 0.1, box[2] - w * 0.18, box[3] + 0.002 * S], start=60, end=120, fill=INK, width=int(0.01 * S))


def a_mark(im, kind):
    d = ImageDraw.Draw(im)
    if kind == "blush":
        for ex in (0.3 * S, 0.7 * S):
            lay, ld = _layer()
            ld.ellipse([ex - 0.08 * S, 0.585 * S, ex + 0.08 * S, 0.635 * S], fill=(255, 120, 140, 150))
            im.alpha_composite(lay)
            for i in range(3):
                x = ex - 0.04 * S + i * 0.035 * S
                line(d, (x + 0.012 * S, 0.592 * S), (x - 0.008 * S, 0.628 * S), 0.008 * S, fill=(220, 70, 100, 255))
    elif kind == "tears":
        for ex in (0.335 * S, 0.665 * S):
            lay, ld = _layer()
            ld.rounded_rectangle([ex - 0.035 * S, 0.53 * S, ex + 0.035 * S, 0.86 * S], radius=0.035 * S, fill=(110, 190, 255, 230))
            ld.ellipse([ex - 0.05 * S, 0.83 * S, ex + 0.05 * S, 0.92 * S], fill=(110, 190, 255, 230))
            ld.line([(ex - 0.012 * S, 0.56 * S), (ex - 0.012 * S, 0.82 * S)], fill=(230, 245, 255, 255), width=int(0.012 * S))
            im.alpha_composite(lay)
    elif kind == "sweat":
        cx, cy = 0.86 * S, 0.24 * S
        pts = [(cx, cy - 0.11 * S)] + [(cx + 0.055 * S * math.sin(a), cy + 0.055 * S * math.cos(a)) for a in [math.pi * (0.5 + i / 20) for i in range(21)]]
        pts = [(cx, cy - 0.11 * S)] + [(cx + 0.055 * S * math.cos(a), cy + 0.055 * S * math.sin(a)) for a in [-0.15 * math.pi + i * 1.3 * math.pi / 20 for i in range(21)]]
        d.polygon(pts, fill=(140, 205, 255, 255), outline=(40, 90, 150, 255))
        d.ellipse([cx - 0.02 * S, cy - 0.01 * S, cx + 0.0 * S, cy + 0.03 * S], fill=WHITE)
    elif kind == "vein":
        cx, cy, r = 0.2 * S, 0.17 * S, 0.06 * S
        red = (230, 40, 50, 255)
        for qx, qy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            bx, by = cx + qx * r * 1.05, cy + qy * r * 1.05
            start = {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}[(qx, qy)]
            d.arc([bx - r, by - r, bx + r, by + r], start=start, end=start + 90, fill=red, width=int(0.03 * S))
    elif kind == "spiral":
        for ex in (0.335 * S, 0.665 * S):
            pts = [(ex + (0.004 * S + 0.0085 * S * a) * math.cos(a), 0.45 * S + (0.004 * S + 0.0085 * S * a) * math.sin(a)) for a in [i * 0.12 for i in range(0, 120)]]
            d.line(pts, fill=(120, 60, 160, 255), width=int(0.018 * S), joint="curve")


def a_mouth(im, kind):
    d = ImageDraw.Draw(im)
    cx, cy = 0.5 * S, 0.72 * S
    if kind == "small":
        d.arc([cx - 0.06 * S, cy - 0.05 * S, cx + 0.06 * S, cy + 0.02 * S], start=20, end=160, fill=INK, width=int(0.02 * S))
    elif kind in ("dopen", "tongue"):
        w, h = 0.2 * S, 0.16 * S
        lay, ld = _layer()
        ld.chord([cx - w / 2, cy - h, cx + w / 2, cy + h], start=0, end=180, fill=(120, 26, 40, 255))
        ld.ellipse([cx - w * 0.3, cy + h * 0.35, cx + w * 0.3, cy + h * 1.2], fill=(244, 120, 140, 255))
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).chord([cx - w / 2, cy - h, cx + w / 2, cy + h], start=0, end=180, fill=255)
        im.paste(lay, (0, 0), mask)
        d = ImageDraw.Draw(im)
        d.chord([cx - w / 2, cy - h, cx + w / 2, cy + h], start=0, end=180, outline=INK, width=int(0.014 * S))
        if kind == "tongue":
            d.chord([cx + 0.005 * S, cy + 0.02 * S, cx + 0.085 * S, cy + 0.17 * S], start=0, end=180, fill=(244, 120, 140, 255), outline=INK, width=int(0.01 * S))
    elif kind == "teeth":
        w, h = 0.24 * S, 0.1 * S
        box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
        d.rounded_rectangle(box, radius=h * 0.3, fill=WHITE, outline=INK, width=int(0.014 * S))
        d.line([(box[0], cy), (box[2], cy)], fill=INK, width=int(0.008 * S))
        for i in range(1, 6):
            x = box[0] + w * i / 6
            d.line([(x, box[1]), (x, box[3])], fill=INK, width=int(0.006 * S))
    elif kind == "wobble":
        pts = [(cx - 0.1 * S + 0.2 * S * i / 30, cy + 0.015 * S * math.sin(i / 30 * 3 * math.tau)) for i in range(31)]
        d.line(pts, fill=INK, width=int(0.016 * S), joint="curve")
    elif kind == "smirk_a":
        d.arc([cx - 0.04 * S, cy - 0.07 * S, cx + 0.12 * S, cy + 0.02 * S], start=20, end=130, fill=INK, width=int(0.02 * S))
    else:
        mouth(d, cx, cy, kind)


def a_brow(im, kind, side, ex):
    d = ImageDraw.Draw(im)
    if kind == "none":
        return
    y = 0.25 * S
    half = 0.065 * S
    tilt = {"angry": 0.04, "worried": -0.035, "soft": -0.008, "raised": 0.0}[kind] * S
    if kind == "raised":
        y -= 0.03 * S
    line(d, (ex - side * half, y + tilt), (ex + side * half, y - tilt), 0.02 * S)


ANIME = {
    #            left eye    right eye   brows      mouth     marks
    "happy":   ("open",     "open",     "soft",    "small",  ()),
    "grin":    ("happy",    "happy",    "soft",    "dopen",  ("blush",)),
    "wink":    ("open",     "happy",    "soft",    "tongue", ()),
    "star":    ("star",     "star",     "raised",  "dopen",  ()),
    "xd":      ("squeeze",  "squeeze",  "none",    "dopen",  ("blush",)),
    "dizzy":   ("spiral",   "spiral",   "worried", "wobble", ()),
    "cry":     ("sad",      "sad",      "worried", "wobble", ("tears",)),
    "sweat":   ("open",     "open",     "worried", "wobble", ("sweat",)),
    "vein":    ("glare",    "glare",    "angry",   "teeth",  ("vein",)),
    "glare":   ("glare",    "glare",    "angry",   "smirk_a", ()),
    "shock":   ("tiny",     "tiny",     "raised",  "open",   ()),
    "tongue":  ("happy",    "happy",    "soft",    "tongue", ()),
    "yell":    ("squeeze",  "squeeze",  "angry",   "scream", ()),
    "scared":  ("tiny",     "tiny",     "worried", "wobble", ("sweat",)),
}
A_TALK = {"small": "o", "dopen": "o", "tongue": "dopen", "teeth": "open", "wobble": "o", "smirk_a": "o",
          "open": "o", "scream": "open"}


def draw_anime(expr, iris, talk=False):
    le, re, b, m, marks = ANIME[expr]
    if talk:
        m = A_TALK.get(m, "o")
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ey = 0.45 * S
    for side, ex, kind in ((-1, 0.335 * S, le), (1, 0.665 * S, re)):
        if kind in ("happy", "squeeze"):
            d = ImageDraw.Draw(im)
            d._image = im
            eye(d, ex, ey, kind, side)
        elif kind != "spiral":
            a_eye(im, ex, ey, side, iris, kind)
        a_brow(im, b, side, ex)
    if le == "spiral":
        a_mark(im, "spiral")
    for mk in marks:
        a_mark(im, mk)
    a_mouth(im, m)
    return im.resize((OUT, OUT), Image.LANCZOS)


def main_anime(out):
    tile, pad = 200, 16
    sheet = Image.new("RGB", (pad + len(ANIME) * (tile + pad), pad + len(IRIS) * (tile + pad)), (245, 245, 245))
    for r, iris in enumerate(IRIS):
        for sub in ("anime", "talk/anime"):
            (out / sub / iris).mkdir(parents=True, exist_ok=True)
        for c, expr in enumerate(ANIME):
            im = draw_anime(expr, iris)
            im.save(out / "anime" / iris / f"{expr}.png")
            draw_anime(expr, iris, talk=True).save(out / "talk" / "anime" / iris / f"{expr}.png")
            x, y = pad + c * (tile + pad), pad + r * (tile + pad)
            ImageDraw.Draw(sheet).rounded_rectangle([x, y, x + tile, y + tile], radius=56, fill=(248, 206, 160))
            f = im.resize((tile, tile), Image.LANCZOS)
            sheet.paste(f, (x, y), f)
    sheet.save(out / "anime" / "_sheet.png")
    print("anime faces:", ", ".join(ANIME), "in", ", ".join(IRIS), "→ faces/anime/<iris>/<expr>.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    faces = {}
    for name in EXPRESSIONS:
        faces[name] = draw_face(name)
        faces[name].save(out / f"{name}.png")
    (out / "talk").mkdir(exist_ok=True)
    talk = {}
    for name in EXPRESSIONS:
        talk[name] = draw_face(name, talk=True)
        talk[name].save(out / "talk" / f"{name}.png")
    # reference sheet on a skin-coloured tile
    cols, tile, pad = 4, 240, 20
    rows = math.ceil(len(faces) / cols)
    sheet = Image.new("RGB", (cols * (tile + pad) + pad, rows * (tile + pad + 40) + pad), (245, 245, 245))
    sd = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for fp in (Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Archivo-Bold.ttf", "/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arial.ttf"):
        try:
            font = ImageFont.truetype(str(fp), 26)
            break
        except OSError:
            continue
    for i, (name, im) in enumerate(faces.items()):
        x = pad + (i % cols) * (tile + pad)
        y = pad + (i // cols) * (tile + pad + 40)
        sd.rounded_rectangle([x, y, x + tile, y + tile], radius=70, fill=(248, 200, 96))
        face = im.resize((tile, tile), Image.LANCZOS)
        sheet.paste(face, (x, y), face)
        sd.text((x + tile / 2, y + tile + 8), name, fill=(30, 30, 30), font=font, anchor="ma")
    sheet.save(out / "_sheet.png")
    # the same sheet with each face's talking mouth beside it, to check the pairs
    pairs = Image.new("RGB", (pad + 4 * (tile + pad), pad + math.ceil(len(faces) / 2) * (tile + pad + 40)), (245, 245, 245))
    pd = ImageDraw.Draw(pairs)
    for i, name in enumerate(faces):
        for j, im in enumerate((faces[name], talk[name])):
            x = pad + ((i % 2) * 2 + j) * (tile + pad)
            y = pad + (i // 2) * (tile + pad + 40)
            pd.rounded_rectangle([x, y, x + tile, y + tile], radius=70, fill=(248, 200, 96))
            face = im.resize((tile, tile), Image.LANCZOS)
            pairs.paste(face, (x, y), face)
            pd.text((x + tile / 2, y + tile + 8), name + (" (talk)" if j else ""), fill=(30, 30, 30), font=font, anchor="ma")
    pairs.save(out / "talk" / "_pairs.png")
    print("faces:", ", ".join(faces))
    print("talking mouths: faces/talk/ (see faces/talk/_pairs.png)")
    main_anime(out)


if __name__ == "__main__":
    main(sys.argv[1])
