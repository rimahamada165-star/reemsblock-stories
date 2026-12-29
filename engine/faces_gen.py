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


if __name__ == "__main__":
    main(sys.argv[1])
