#!/usr/bin/env node
// voice.mjs: turn a narration take into the film's voice track, shaped for this style and measured.
//   node tools/voice.mjs <film> <take.mp3|wav|m4a> [--speed auto|1.30|1] [--wpm 250] [--max-speed 1.35] [--polish]
//     → films/<film>/audio/vo.wav (48 kHz mono) and a copy of the take as films/<film>/audio/vo_raw.<ext>
// The take is one read of the whole script (the user's recording, or one generation from their text-to-speech tool).
// This cuts pauses over 0.26 s down to 0.18 s, then speeds the take up so the pitch rises with it (the bright,
// young, energetic narrator of the style), and prints pace and pitch before and after. `--speed 1` keeps a take
// that is already fast and bright (e.g. a child or a naturally quick reader). `--polish` adds a low cut and light
// compression. Run tools/words.mjs next: the film's cuts follow the words of THIS file.
import fs from "fs";
import path from "path";
import { args, fail, FFMPEG, film, py } from "./lib.mjs";

const o = args(process.argv.slice(2), ["polish"]);
const F = film(o._[0]);
const take = o._[1];
if (!take || !fs.existsSync(take)) fail(`usage: node tools/voice.mjs <film> <take.mp3|wav>   (${take ? `${take} not found` : "no take given"})`);
fs.mkdirSync(F.audio, { recursive: true });
const rawCopy = path.join(F.audio, `vo_raw${path.extname(take).toLowerCase() || ".wav"}`);
if (path.resolve(take) !== rawCopy) fs.copyFileSync(take, rawCopy);
const a = [F.dir, rawCopy];
for (const k of ["speed", "wpm", "max-speed", "pause", "keep"]) if (o[k]) a.push(`--${k}`, o[k]);
if (o.polish) a.push("--polish");
py("tools/py/voice.py", a, ["numpy", "librosa"], { env: { ...process.env, KIT_FFMPEG: FFMPEG() } });
console.log(`next: node tools/words.mjs ${F.slug}`);
