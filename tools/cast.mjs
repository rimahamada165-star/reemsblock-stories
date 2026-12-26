#!/usr/bin/env node
// cast.mjs: look at a film's characters: the cast standing in a row, and a close-up of every face.
//   node tools/cast.mjs <film> [name …]
//     → out/<film>/cast/line_N.jpg (up to 6 characters each) and out/<film>/cast/face_<name>.jpg
// Use it after writing CAST in shots.py: every character must be told apart at a glance by silhouette (hair, hat,
// height) and by colour, and the two leads must be the most distinct pair.
import path from "path";
import { blender, film, shown } from "./lib.mjs";

const [name, ...who] = process.argv.slice(2);
const F = film(name);
await blender("engine/preview.py", [F.dir, "cast", ...who, "--out", F.out], { keep: ["CAST "], log: path.join(F.out, "logs", "cast.log") });
console.log(`✓ ${shown(path.join(F.out, "cast"))}`);
