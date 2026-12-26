#!/usr/bin/env node
// render.mjs: render a film's frames with several Blender processes at once. It can be stopped and started again:
// frames that already exist are skipped.
//   node tools/render.mjs <film> [--draft] [--shots 7 9 …] [--from A --to B] [--procs N] [--fresh] [--samples N]
//     (default)   1080×1920, 60 fps, 32 samples (kit.config.json → render.samples) → out/<film>/frames/fNNNNN.jpg
//     --draft     540×960, 30 fps, 16 samples → out/<film>/draft/frames/ (about 8× faster: for checking the motion and cuts)
//     --shots …   only these shots (re-render after a fix; their old frames are replaced)
//     --from/--to a frame range instead
//     --procs N   Blender processes (default: kit.config.json → render.processes, else 3)
//     --fresh     delete this film's frames first (after the narration changed: every cut moved)
// Then:  node tools/finish.mjs <film> [--draft]   (captions, sound mix, the MP4, the checks)
// Every process builds the whole scene first (a few seconds), then renders every Nth frame, so the load is even.
import fs from "fs";
import path from "path";
import { args, blender, config, fail, film, PROCESSES, shown } from "./lib.mjs";

const raw = process.argv.slice(2);
const si = raw.indexOf("--shots");
let shots = [];
if (si >= 0) {
  let j = si + 1;
  while (j < raw.length && !raw[j].startsWith("--")) j++;
  shots = raw.slice(si + 1, j);
  raw.splice(si, j - si);
}
const o = args(raw, ["draft", "fresh"]);
const F = film(o._[0]);
const outDir = o.draft ? path.join(F.out, "draft") : F.out;
const fps = o.draft ? 30 : 60;
const res = o.draft ? [540, 960] : [1080, 1920];
const samples = o.samples || (o.draft ? 16 : config().render?.samples || 32);
const procs = Math.max(1, Number(o.procs) || PROCESSES());
const frames = path.join(outDir, "frames");
if (o.fresh) fs.rmSync(frames, { recursive: true, force: true });

const info = await blender("engine/director.py", [F.dir, "info", "--fps", fps, "--out", outDir], { keep: ["SHOT ", "END "], quiet: true, log: path.join(F.out, "logs", "info.log") });
const end = info.find((l) => l.startsWith("END "));
const total = Number(end.match(/FRAMES (\d+)/)[1]);
const estimated = /TIMING estimated/.test(end);
const table = info.filter((l) => l.startsWith("SHOT ")).map((l) => {
  const m = l.match(/SHOT (\d+)\s+[\d.]+-\s*[\d.]+ f(-?\d+)-(-?\d+)/);
  return { n: Number(m[1]), a: Number(m[2]), b: Number(m[3]) }; // first and last frame of the shot
});
// a re-render of chosen shots replaces their frames
if (shots.length) {
  for (const s of shots) {
    const sh = table.find((x) => x.n === Number(s));
    if (!sh) fail(`there is no shot ${s} (this film has ${table.length})`);
    for (let fi = sh.a; fi <= sh.b && fi >= 0; fi++) fs.rmSync(path.join(frames, `f${String(fi).padStart(5, "0")}.jpg`), { force: true });
  }
}
// a frame count from an older narration: frames past the new end would stay in the video
if (fs.existsSync(frames)) for (const f of fs.readdirSync(frames)) if (/^f\d{5}\.jpg$/.test(f) && Number(f.slice(1, 6)) >= total) fs.rmSync(path.join(frames, f));
const want = shots.length ? table.filter((x) => shots.map(Number).includes(x.n)).reduce((n, x) => n + (x.b - x.a + 1), 0) : (o.to ? Number(o.to) : total) - (o.from ? Number(o.from) : 0);
console.log(`${F.slug}: ${total} frames at ${fps} fps (${(total / fps).toFixed(1)} s), ${res.join("×")}, ${samples} samples, ${procs} process(es)${estimated ? "\n! timing is ESTIMATED from the script (no narration yet): fine for a draft, not for the final video" : ""}`);
const t0 = Date.now();
const base = [F.dir, "frames", "--res", ...res, "--samples", samples, "--fps", fps, "--out", outDir, "--skip-existing", "--parts", procs];
if (shots.length) base.push("--shots", ...shots);
if (o.from) base.push("--from", o.from);
if (o.to) base.push("--to", o.to);
const count = () => (fs.existsSync(frames) ? fs.readdirSync(frames).filter((f) => /^f\d{5}\.jpg$/.test(f)).length : 0);
const start = count();
const timer = setInterval(() => {
  const done = count() - start, sec = (Date.now() - t0) / 1000;
  if (done > 0) console.log(`  ${count()} of ${total} frames on disk · ${(sec / done).toFixed(2)} s per frame · about ${Math.max(0, Math.round(((want - done) * sec) / done / 60))} min left`);
}, 30000);
await Promise.all(Array.from({ length: procs }, (_, i) => blender("engine/director.py", [...base, "--part", i], { keep: ["FRAMES "], log: path.join(F.out, "logs", `render-${i}.log`) })));
clearInterval(timer);
const have = count();
const missing = [];
for (let fi = 0; fi < total; fi++) if (!fs.existsSync(path.join(frames, `f${String(fi).padStart(5, "0")}.jpg`))) missing.push(fi);
console.log(`✓ ${have} of ${total} frames in ${shown(frames)} (${((Date.now() - t0) / 60000).toFixed(1)} min)`);
if (missing.length && !shots.length && !o.from && !o.to) fail(`${missing.length} frame(s) missing (first: ${missing.slice(0, 8).join(", ")}). Run the same command again: it renders only what is missing.`);
console.log(`next: node tools/finish.mjs ${F.slug}${o.draft ? " --draft" : ""}`);
