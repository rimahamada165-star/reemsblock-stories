#!/usr/bin/env node
// set.mjs: look at one location of a film: one still per camera view, with stand-in characters on its marks.
//   node tools/set.mjs <film> <set> [view …]
//     → out/<film>/sets/<set>__<view>.jpg + out/<film>/sets/<set>.jpg (a contact sheet of the views)
// Use it while building a set, before any shot uses it: every view must read at a glance and leave the caption band
// (about 60–76% down the frame) free of anything important.
import fs from "fs";
import path from "path";
import { blender, contactSheet, fail, film, shown } from "./lib.mjs";

const [name, set, ...views] = process.argv.slice(2);
const F = film(name);
if (!set) fail(`which set? Sets of ${F.slug}: ${fs.existsSync(path.join(F.dir, "sets")) ? fs.readdirSync(path.join(F.dir, "sets")).filter((f) => f.endsWith(".py")).map((f) => f.slice(0, -3)).join(", ") : "none"}`);
if (!fs.existsSync(path.join(F.dir, "sets", `${set}.py`))) fail(`films/${F.slug}/sets/${set}.py doesn't exist`);
const lines = await blender("engine/preview.py", [F.dir, "set", set, ...views, "--out", F.out], { keep: ["PREVIEW "], log: path.join(F.out, "logs", `set-${set}.log`) });
const files = lines.map((l) => path.join(F.out, "sets", `${set}__${l.split(" ")[2]}.jpg`)).filter((f) => fs.existsSync(f));
if (!files.length) fail("no views were rendered");
const sheet = path.join(F.out, "sets", `${set}.jpg`);
contactSheet(files, sheet, { cols: Math.min(files.length, 6) });
console.log(`✓ ${files.length} view(s): ${shown(sheet)} (in the order printed above)`);
