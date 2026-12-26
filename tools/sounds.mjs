#!/usr/bin/env node
// sounds.mjs: build the kit's sound effects, all made in code (run once at setup; again after you add a sound).
//   node tools/sounds.mjs                 → assets/sfx/<name>.wav + assets/sfx/INDEX.md (what each one is for)
//   node tools/sounds.mjs music <mood> <seconds> <out.wav>   a music bed to keep or edit (the mix makes its own)
//   node tools/sounds.mjs list            the sounds and the music moods
// Nothing is downloaded: tools/py/sounds.py synthesises every sound with fixed seeds, so they are yours to publish.
import path from "path";
import { py, ROOT } from "./lib.mjs";

const a = process.argv.slice(2);
const pkgs = ["numpy", "scipy"];
if (!a.length) {
  py("tools/py/sounds.py", ["sfx", path.join(ROOT, "assets/sfx")], pkgs);
  console.log("✓ sounds ready: assets/sfx/INDEX.md lists them");
} else py("tools/py/sounds.py", a, pkgs);
