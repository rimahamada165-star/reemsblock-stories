#!/usr/bin/env node
// finish.mjs: turn rendered frames into the finished video, and check it.
//   node tools/finish.mjs <film> [--draft] [--no-captions] [--name <FileName>]
//     1. captions   out/<film>/captions.ass          one word at a time, on the narration's word times
//     2. sound      films/<film>/audio/mix.wav       narration + music bed + effects (films/<film>/sound.py)
//     3. video      out/<film>/<Name>.mp4            frames + captions + sound, H.264, levelled to −14 LUFS
//     4. checks     size, frame rate, length, loudness, missing frames, flicker per shot
//   --draft uses out/<film>/draft/frames (540×960, 30 fps) → out/<film>/<Name>-draft.mp4
// Without a narration yet it still builds a silent-voice draft (music and effects only, captions on estimated times).
import fs from "fs";
import path from "path";
import { args, blender, config, fail, FFMPEG, film, loudness, probe, py, ROOT, run, shown } from "./lib.mjs";

const o = args(process.argv.slice(2), ["draft", "no-captions"]);
const F = film(o._[0]);
const cfg = config();
const base = o.draft ? path.join(F.out, "draft") : F.out;
const fps = o.draft ? 30 : 60;
const frames = path.join(base, "frames");
const have = fs.existsSync(frames) ? fs.readdirSync(frames).filter((f) => /^f\d{5}\.jpg$/.test(f)).sort() : [];
if (!have.length) fail(`no frames in ${shown(frames)}: run node tools/render.mjs ${F.slug}${o.draft ? " --draft" : ""} first`);
const info = await blender("engine/director.py", [F.dir, "info", "--fps", fps, "--out", base], { keep: ["SHOT ", "END "], quiet: true, log: path.join(F.out, "logs", "info.log") });
const end = info.find((l) => l.startsWith("END "));
const total = Number(end.match(/FRAMES (\d+)/)[1]);
const estimated = /TIMING estimated/.test(end);
const missing = [];
for (let fi = 0; fi < total; fi++) if (!fs.existsSync(path.join(frames, `f${String(fi).padStart(5, "0")}.jpg`))) missing.push(fi);
if (missing.length) fail(`${missing.length} of ${total} frames are missing (first: ${missing.slice(0, 8).join(", ")}): run node tools/render.mjs ${F.slug}${o.draft ? " --draft" : ""} again`);

// 1. captions
const ass = path.join(base, "captions.ass");
const cap = cfg.captions || {};
if (!o["no-captions"]) py("tools/py/captions.py", [F.dir, ass, "--font", cap.font || "Nunito Black", "--size", String(cap.size || 112), "--y", String(cap.y || 1306)]);
// 2. sound
py("tools/py/mix.py", [F.dir], ["numpy", "scipy"], { env: { ...process.env, KIT_FFMPEG: FFMPEG(), PYTHONPATH: path.join(ROOT, "engine") } });
// 3. video (paths relative to the kit folder: the subtitle filter can't take a Windows drive letter)
const mp4 = path.join(F.out, `${o.name || F.name}${o.draft ? "-draft" : ""}.mp4`);
const rel = (p) => path.relative(ROOT, p).split(path.sep).join("/");
const lufs = cfg.defaults?.loudness ?? -14;
// loudness: measure the mix, then one fixed gain to the target and a limiter for the peaks (no pumping)
const measured = loudness(F.mix);
const gain = measured.lufs !== null && measured.lufs > -60 ? lufs - measured.lufs : 0;
const tp = cfg.defaults?.truePeak ?? -1.5;
const vf = o["no-captions"] ? "null" : `ass=${rel(ass)}:fontsdir=assets/fonts`;
run(FFMPEG(), ["-nostdin", "-v", "error", "-y", "-framerate", String(fps), "-i", rel(path.join(frames, "f%05d.jpg")), "-i", rel(F.mix), "-vf", vf, "-af", `volume=${gain.toFixed(2)}dB,alimiter=limit=${(10 ** ((tp - 0.3) / 20)).toFixed(4)}:attack=5:release=60:level=false,apad`, "-t", (total / fps).toFixed(4),
  "-c:v", "libx264", "-preset", "slow", "-crf", o.draft ? "20" : "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", rel(mp4)]);
// 4. checks
const p = probe(mp4), l = loudness(mp4);
const want = o.draft ? [540, 960] : [1080, 1920];
const rows = [
  [p.width === want[0] && p.height === want[1], `size ${p.width}×${p.height}`],
  [Math.abs(p.fps - fps) < 0.01, `${p.fps.toFixed(2)} fps`],
  [Math.abs(p.duration - total / fps) < 0.1, `${p.duration.toFixed(2)} s (${total} frames)`],
  [p.hasAudio, p.hasAudio ? "has sound" : "NO sound"],
  // without a narration the sound is a quiet bed plus a few effects: the limiter holds the peaks, so it stays under the target
  [!fs.existsSync(F.vo) || (l.lufs !== null && Math.abs(l.lufs - lufs) <= 1.5 && l.tp <= tp + 0.6), `${l.lufs} LUFS (target ${lufs}${fs.existsSync(F.vo) ? "" : "; reached once there is a narration"}), true peak ${l.tp} dBFS`],
];
console.log(`\n${shown(mp4)}`);
for (const [ok, text] of rows) console.log(`${ok ? "✓" : "✗"} ${text}`);
if (estimated) console.log("! timing is ESTIMATED from the script (no narration yet): this is a draft, not the final video");
if (!fs.existsSync(F.vo)) console.log("! no narration (audio/vo.wav): music and effects only");
const shots = info.filter((x) => x.startsWith("SHOT ")).map((x) => x.match(/SHOT \d+\s+([\d.]+)-\s*([\d.]+)/)).map((m) => `${m[1]}:${m[2]}`);
console.log("\nflicker per shot (0 = clean; action, blinking lights and camera shakes score high for good reasons):");
py("tools/py/flicker.py", [mp4, String(fps), ...shots], ["numpy"], { env: { ...process.env, KIT_FFMPEG: FFMPEG() } });
console.log(`\nmeasured, not watched or listened to. Review frames with: node tools/review.mjs ${F.slug}${o.draft ? " --draft" : ""}`);
if (rows.some(([ok]) => !ok)) process.exit(1);
