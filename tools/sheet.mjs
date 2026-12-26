#!/usr/bin/env node
// sheet.mjs: look at a film without rendering it. One still per shot, plus a contact sheet of all of them.
//   node tools/sheet.mjs <film> [shot numbers…] [--full] [--times 3.2 7.5 …] [--info]
//     (no numbers)   every shot → out/<film>/sheet/sNN.jpg + out/<film>/sheet.jpg (the contact sheet, in shot order)
//     7 9 12         only those shots (the contact sheet then shows only them: out/<film>/sheet-part.jpg)
//     --full         1080×1920 at 32 samples (the final look) instead of the fast 540×960 preview at 16 samples
//     --times …      stills at exact times in seconds → out/<film>/times/tSSS.SS.jpg (to check a moment inside a shot)
//     --info         only print the shot table (number, start–end, set.view), render nothing
// Each still is taken 70% into its shot (a shot can set peek=0.9 to look later). Timing comes from the narration
// (films/<film>/words.json), or is estimated from the script until there is one.
import fs from "fs";
import path from "path";
import { blender, contactSheet, fail, film, shown } from "./lib.mjs";

const argv = process.argv.slice(2);
const full = argv.includes("--full"), infoOnly = argv.includes("--info");
const ti = argv.indexOf("--times");
const times = ti >= 0 ? argv.slice(ti + 1).filter((a) => !a.startsWith("--")) : [];
const pos = (ti >= 0 ? argv.slice(0, ti) : argv).filter((a) => !a.startsWith("--"));
const F = film(pos[0]);
const shots = pos.slice(1);
if (shots.some((s) => !/^\d+$/.test(s))) fail(`shot numbers are whole numbers (got ${shots.join(" ")})`);
const res = full ? ["--res", 1080, 1920, "--samples", 32] : ["--res", 540, 960, "--samples", 16];
const log = path.join(F.out, "logs", "sheet.log");

if (infoOnly) {
  await blender("engine/director.py", [F.dir, "info", "--out", F.out], { keep: ["SHOT ", "END "], log });
  process.exit(0);
}
if (times.length) {
  await blender("engine/director.py", [F.dir, "times", ...times, ...res, "--out", F.out], { keep: ["TIME "], log });
  console.log(`✓ stills in ${shown(path.join(F.out, "times"))}`);
  process.exit(0);
}
const lines = await blender("engine/director.py", [F.dir, "sheet", ...shots, ...res, "--out", F.out], { keep: ["SHEET "], log });
const files = lines.map((l) => path.join(F.out, "sheet", `s${l.split(" ")[1]}.jpg`)).filter((f) => fs.existsSync(f));
if (!files.length) fail(`no stills were rendered. See ${shown(log)}`);
const sheet = path.join(F.out, shots.length ? "sheet-part.jpg" : "sheet.jpg");
const cs = contactSheet(files, sheet, { cols: Math.min(files.length, files.length > 24 ? 10 : 8) });
console.log(`✓ ${files.length} still(s) in ${shown(path.join(F.out, "sheet"))}\n✓ contact sheet ${shown(sheet)} (${cs.cols} across, in shot order)`);
