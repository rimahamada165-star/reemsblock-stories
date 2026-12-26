#!/usr/bin/env node
// fonts.mjs: put the kit's fonts in assets/fonts/ (run once at setup, after npm install; again only after an update).
//   node tools/fonts.mjs
// The kit ships no font files. npm brings three free fonts (SIL Open Font License 1.1) and this converts each from
// the web container (.woff) to .ttf, which Blender (signs, pages, floating words) and ffmpeg (captions) can load:
//   Archivo Black  → ArchivoBlack-Regular.ttf   font="black" in engine/kit.py
//   Archivo Bold   → Archivo-Bold.ttf           font="bold"
//   Nunito Black   → Nunito-Black.ttf           font="round" and the captions
// To use other fonts: put any .ttf/.otf in assets/fonts/ and pass its path as font=, or set captions.font in
// kit.config.json to its family name. The Latin alphabet is covered; other scripts need a font of your own.
import fs from "fs";
import path from "path";
import { fail, py, ROOT } from "./lib.mjs";

const PINS = { "@fontsource/archivo-black": "5.3.0", "@fontsource/archivo": "5.3.0", "@fontsource/nunito": "5.3.0" };
for (const [pkg, pin] of Object.entries(PINS)) {
  let ver = null;
  try {
    ver = JSON.parse(fs.readFileSync(path.join(ROOT, "node_modules", pkg, "package.json"), "utf8")).version;
  } catch {}
  if (!ver) fail(`${pkg} isn't installed in this folder. Run: npm install   (then node tools/fonts.mjs)`);
  if (ver !== pin) console.log(`! ${pkg} ${ver} (the kit pins ${pin}): converting it anyway`);
}
console.log("fonts → assets/fonts/");
py("tools/py/fonts.py", [path.join(ROOT, "node_modules"), path.join(ROOT, "assets/fonts")], ["fonttools"]);
console.log("✓ fonts ready");
