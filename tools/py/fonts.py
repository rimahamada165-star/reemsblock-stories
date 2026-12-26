"""Turn the kit's three fonts from the web format npm delivers (.woff) into .ttf files Blender and ffmpeg can load.

    uv run --no-project --with fonttools python tools/py/fonts.py <node_modules> <assets/fonts>

Only the container changes (WOFF -> TTF): the outlines, names and licence text inside each font stay as published.
"""
import shutil
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

NM, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FONTS = [
    # npm package, file, saved as, used for
    ("@fontsource/archivo-black", "archivo-black-latin-400-normal.woff", "ArchivoBlack-Regular.ttf", "signs, pages, floating words"),
    ("@fontsource/archivo", "archivo-latin-700-normal.woff", "Archivo-Bold.ttf", "small print on props"),
    ("@fontsource/nunito", "nunito-latin-900-normal.woff", "Nunito-Black.ttf", "captions"),
]
OUT.mkdir(parents=True, exist_ok=True)
for pkg, src, dst, use in FONTS:
    f = NM / pkg / "files" / src
    if not f.exists():
        sys.exit(f"missing {f}: run npm install in the kit folder first")
    font = TTFont(f)
    font.flavor = None
    font.save(OUT / dst)
    shutil.copyfile(NM / pkg / "LICENSE", OUT / (dst.rsplit(".", 1)[0] + ".LICENSE.txt"))
    print(f"  {dst:26s} {font['name'].getDebugName(4):22s} OFL-1.1   {use}")
