#!/usr/bin/env node
// words.mjs: time every word of the script against the film's narration (films/<film>/audio/vo.wav).
//   node tools/words.mjs <film> [--model <name>]
//     → films/<film>/words.json  [{ word, line, take, start, end }, …]  (seconds)
// Every shot, caption and sound cue is placed on these times, so run this after EVERY change to the voice (and
// then re-render: all the cuts moved). Transcribes with mlx-whisper on Apple Silicon and faster-whisper elsewhere
// (model large-v3-turbo, about 1.6 GB, downloaded on first use), then matches what was heard to the script: the
// caption text always comes from the script. The differences are printed; read them (a missing phrase means the
// voice doesn't match the script).
import fs from "fs";
import os from "os";
import path from "path";
import { spawnSync } from "child_process";
import { args, fail, film, need, py, ROOT, UV } from "./lib.mjs";

const o = args(process.argv.slice(2));
const F = film(o._[0]);
if (!fs.existsSync(F.vo)) fail(`films/${F.slug}/audio/vo.wav doesn't exist yet: run node tools/voice.mjs ${F.slug} <take> first`);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "kit-words-"));
process.on("exit", () => fs.rmSync(tmp, { recursive: true, force: true }));
const heardFile = path.join(tmp, "heard.json");
const apple = process.platform === "darwin" && process.arch === "arm64";
if (apple) {
  const uvx = need("uvx", "uvx comes with uv: install uv (node tools/doctor.mjs prints the command).");
  const model = o.model || "mlx-community/whisper-large-v3-turbo";
  console.log(`transcribing with mlx-whisper (${model})…`);
  const r = spawnSync(uvx, ["--from", "mlx-whisper", "mlx_whisper", F.vo, "--model", model, "--word-timestamps", "True", "--output-format", "json", "--output-dir", tmp, "--language", "en"], { encoding: "utf8" });
  const jf = path.join(tmp, "vo.json");
  if (r.status !== 0 || !fs.existsSync(jf)) fail(`mlx-whisper failed (exit ${r.status}):\n${(r.stderr || "").trim().split("\n").slice(-6).join("\n")}`);
  const heard = JSON.parse(fs.readFileSync(jf, "utf8")).segments.flatMap((s) => (s.words || []).map((w) => ({ word: w.word.trim(), start: w.start, end: w.end })));
  fs.writeFileSync(heardFile, JSON.stringify(heard));
} else {
  const model = o.model || "large-v3-turbo";
  console.log(`transcribing with faster-whisper (${model})…`);
  const r = spawnSync(UV(), ["run", "--quiet", "--no-project", "--with", "faster-whisper", "--with", "av<17", "python", path.join(ROOT, "tools/py/fw_words.py"), F.vo, heardFile, "--model", model], { encoding: "utf8" });
  if (r.status !== 0 || !fs.existsSync(heardFile)) fail(`faster-whisper failed (exit ${r.status}):\n${(r.stderr || "").trim().split("\n").slice(-6).join("\n")}`);
}
py("tools/py/align.py", [F.dir, heardFile]);
console.log(`next: node tools/sheet.mjs ${F.slug}   (the cuts moved: look at every shot again), then node tools/render.mjs ${F.slug} --fresh`);
