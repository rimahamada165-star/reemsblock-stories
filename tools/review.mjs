#!/usr/bin/env node
// review.mjs: contact sheets of the FINISHED video (captions burned in), for the frame review before delivery.
//   node tools/review.mjs <film> [--draft] [--every 0.5]
//     → out/<film>/review/sheet_NN.jpg: frames every 0.5 s, 20 per sheet (5 across), in time order
// The reviewer looks for: a limb or prop passing through a body, a caption covering a face or a sign, a shot that
// doesn't read in half a second, a character facing the wrong way, an empty or dark frame, text cut off by the frame.
import fs from "fs";
import path from "path";
import { args, contactSheet, fail, FFMPEG, film, probe, run, shown } from "./lib.mjs";

const o = args(process.argv.slice(2), ["draft"]);
const F = film(o._[0]);
const mp4 = path.join(F.out, `${o.name || F.name}${o.draft ? "-draft" : ""}.mp4`);
if (!fs.existsSync(mp4)) fail(`${shown(mp4)} doesn't exist: run node tools/finish.mjs ${F.slug}${o.draft ? " --draft" : ""} first`);
const every = Number(o.every || 0.5);
const dir = path.join(F.out, "review");
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(path.join(dir, "f"), { recursive: true });
run(FFMPEG(), ["-nostdin", "-v", "error", "-y", "-i", mp4, "-vf", `fps=${1 / every},scale=360:640`, "-q:v", "3", path.join(dir, "f", "r%04d.jpg")]);
const files = fs.readdirSync(path.join(dir, "f")).sort().map((f) => path.join(dir, "f", f));
const sheets = [];
for (let i = 0; i < files.length; i += 20) {
  const s = path.join(dir, `sheet_${String(i / 20 + 1).padStart(2, "0")}.jpg`);
  contactSheet(files.slice(i, i + 20), s, { cols: 5, w: 360, h: 640 });
  sheets.push(s);
  console.log(`${shown(s)}   ${(i * every).toFixed(1)}–${(Math.min(files.length, i + 20) * every).toFixed(1)} s`);
}
console.log(`✓ ${sheets.length} sheet(s), one frame every ${every} s of ${probe(mp4).duration.toFixed(1)} s, read left to right, top to bottom`);
