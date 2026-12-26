#!/usr/bin/env node
// faces.mjs: draw the characters' face expressions as PNGs (run once at setup; again after you add an expression).
//   node tools/faces.mjs
// Every face is drawn in code by engine/faces_gen.py (eyes + brows + mouth combined per expression) into
// assets/faces/<name>.png, plus assets/faces/_sheet.png to look at them all. To add one, add a row to EXPRESSIONS in
// engine/faces_gen.py and run this again; shots then use it as face="<name>".
import path from "path";
import { py, ROOT } from "./lib.mjs";

py("engine/faces_gen.py", [path.join(ROOT, "assets/faces")], ["pillow"]);
console.log("✓ faces ready: assets/faces/_sheet.png shows them all");
