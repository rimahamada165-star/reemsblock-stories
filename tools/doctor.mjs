#!/usr/bin/env node
// doctor.mjs: is this machine ready to make a film? Checks every tool and file the kit needs and prints why each
// missing one matters, the exact command that fixes it on this OS, and who runs that command.
// Run it at the start of EVERY film.
//   node tools/doctor.mjs            human-readable report; exit code 1 until everything required is ready
//   node tools/doctor.mjs --json     the same as JSON (for the agent)
// If `node` itself is missing this can't run: Node.js is the first thing to install.
import fs from "fs";
import os from "os";
import path from "path";
import { spawnSync } from "child_process";
import { BLENDER_WANT, config, films, findBlender, PROCESSES, ROOT, which } from "./lib.mjs";

const plat = process.platform; // darwin | win32 | linux
const asJson = process.argv.includes("--json");
const PINS = { "@fontsource/archivo-black": "5.3.0", "@fontsource/archivo": "5.3.0", "@fontsource/nunito": "5.3.0" };

// who installs it: "user" = system software (the user runs it; it may ask for their password), "folder" = into this
// folder (the agent runs it after the user says yes), "agent" = a kit step the agent runs
const FIX = {
  node: { who: "user", darwin: "brew install node   (or the LTS installer from https://nodejs.org)", win32: "winget install OpenJS.NodeJS.LTS   (then open a NEW terminal)", linux: "install Node 22+ from https://nodejs.org, your package manager, or nvm" },
  ffmpeg: { who: "user", darwin: "brew install ffmpeg", win32: "winget install Gyan.FFmpeg   (then open a NEW terminal)", linux: "sudo apt install ffmpeg   (or your distro's package)" },
  uv: { who: "user", darwin: "brew install uv   (or: curl -LsSf https://astral.sh/uv/install.sh | sh)", win32: "winget install astral-sh.uv   (then open a NEW terminal)", linux: "curl -LsSf https://astral.sh/uv/install.sh | sh" },
  brew: { who: "user", darwin: "Homebrew is needed for the brew commands: install it from https://brew.sh (it asks for your password)" },
  blender: {
    who: "user",
    darwin: "download Blender 5.2 LTS from https://www.blender.org/download/lts/ and drag it into Applications   (or: brew install --cask blender)",
    win32: "winget install BlenderFoundation.Blender   (or the 5.2 LTS installer from https://www.blender.org/download/lts/; then open a NEW terminal)",
    linux: "download Blender 5.2 LTS from https://www.blender.org/download/lts/, unpack it to /opt/blender-5.2 (or set BLENDER=/path/to/blender)",
  },
  npm: { who: "folder", any: "npm install   (in this folder: three small font packages, exact versions)" },
  fonts: { who: "agent", any: "node tools/fonts.mjs   (converts the three fonts from node_modules into assets/fonts/)" },
  faces: { who: "agent", any: "node tools/faces.mjs   (draws the face expressions into assets/faces/)" },
  sounds: { who: "agent", any: "node tools/sounds.mjs   (makes the sound effects in code into assets/sfx/)" },
  config: { who: "agent", any: "finish the setup: the kit-setup skill writes kit.config.json" },
};
const fixFor = (k) => FIX[k]?.[plat] ?? FIX[k]?.any ?? "";
const rows = [];
const row = (ok, name, detail, key, why, soft = false) => rows.push({ ok, soft, name, detail, key, why, fix: ok ? "" : fixFor(key), who: FIX[key]?.who ?? "" });
const ver = (cmd, a = ["--version"]) => {
  const r = spawnSync(cmd, a, { encoding: "utf8" });
  return r.status === 0 ? (r.stdout || r.stderr).split("\n")[0].trim() : null;
};

// ---------- system tools (the user installs these) ----------
const major = Number(process.versions.node.split(".")[0]);
row(major >= 20, "Node.js ≥ 20", `v${process.versions.node}`, "node", "runs every tool in tools/");
const ff = which("ffmpeg");
const fp = which("ffprobe");
row(!!ff, "ffmpeg", ff ? (ver(ff, ["-version"])?.split(" Copyright")[0] ?? "found") : "not found", "ffmpeg", "shapes the voice, burns the captions, joins frames and sound into the MP4, measures loudness");
row(!!fp, "ffprobe", fp ? "found" : "not found (it comes with ffmpeg)", "ffmpeg", "measures the finished video");
if (ff) {
  const flt = spawnSync(ff, ["-hide_banner", "-filters"], { encoding: "utf8" }).stdout || "";
  const miss = ["ass", "ebur128", "xstack", "alimiter", "asetrate"].filter((f) => !new RegExp(`\\s${f}\\s`).test(flt));
  row(!miss.length, "ffmpeg: filters", miss.length ? `missing ${miss.join(", ")}` : "ass (captions), ebur128, xstack, alimiter, asetrate", "ffmpeg", "a full ffmpeg build has them all; 'ass' needs libass (the Homebrew, Gyan and distro builds include it)");
}
const uv = which("uv");
row(!!uv, "uv (runs the Python)", uv ? ver(uv) : "not found", "uv", "runs the voice, sound, caption and transcription tools with no Python setup");
const bl = findBlender();
const blOk = !!bl && (bl.major > 4 || (bl.major === 4 && bl.minor >= 2));
row(
  blOk,
  `Blender ${BLENDER_WANT}.x`,
  !bl ? "not found (set BLENDER=/path/to/blender if it's somewhere unusual)" : bl.series === BLENDER_WANT ? `${bl.version} (${bl.path})` : `${bl.version} (${bl.path}): ${blOk ? `should work, but ${BLENDER_WANT}.x is the tested version: check the stills carefully` : "too old: the kit needs 4.2 or newer"}`,
  "blender",
  "builds and renders every frame (EEVEE), with no window",
);
if (plat === "darwin" && (!ff || !uv) && !which("brew")) row(false, "Homebrew", "not found", "brew", "the macOS install commands above use it");

// ---------- this folder (the agent builds these) ----------
const pkg = (name) => {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, "node_modules", name, "package.json"), "utf8")).version;
  } catch {
    return null;
  }
};
const fontFiles = ["ArchivoBlack-Regular.ttf", "Archivo-Bold.ttf", "Nunito-Black.ttf"];
const fontsMissing = fontFiles.filter((f) => !fs.existsSync(path.join(ROOT, "assets/fonts", f)));
if (fontsMissing.length) {
  const off = Object.keys(PINS).filter((k) => !pkg(k));
  row(!off.length, "npm packages (fonts)", off.length ? `${off.join(", ")} missing` : "installed", "npm", "the kit's three free fonts come from npm");
}
row(!fontsMissing.length, "fonts", fontsMissing.length ? `missing assets/fonts/${fontsMissing.join(", ")}` : "Archivo Black, Archivo Bold, Nunito Black (OFL) in assets/fonts/", "fonts", "signs, pages and floating words in the scenes, and the captions");
const faces = fs.existsSync(path.join(ROOT, "assets/faces")) ? fs.readdirSync(path.join(ROOT, "assets/faces")).filter((f) => f.endsWith(".png") && !f.startsWith("_")) : [];
row(faces.length >= 16, "faces", faces.length >= 16 ? `${faces.length} expressions in assets/faces/` : `${faces.length} of 16 in assets/faces/`, "faces", "every character's face is one of these drawings");
const sfx = fs.existsSync(path.join(ROOT, "assets/sfx")) ? fs.readdirSync(path.join(ROOT, "assets/sfx")).filter((f) => f.endsWith(".wav")) : [];
row(sfx.length >= 10, "sound effects", sfx.length >= 10 ? `${sfx.length} sounds in assets/sfx/` : `${sfx.length} in assets/sfx/`, "sounds", "the mix places these on narrated words");
const cfg = config();
row(!!cfg.version, "kit.config.json", cfg.version ? `version ${cfg.version} · set up ${cfg.setupDate ?? "?"}` : "missing", "config", "the setup writes it");

// ---------- the films (information) ----------
for (const slug of films()) {
  const d = path.join(ROOT, "films", slug);
  const hasWords = fs.existsSync(path.join(d, "words.json")), hasVo = fs.existsSync(path.join(d, "audio/vo.wav"));
  const detail = hasVo && hasWords ? "narration + word times" : hasWords ? "word times, no narration file (renders with music and effects only)" : "no narration yet (timing estimated from the script)";
  rows.push({ ok: true, soft: true, name: `film ${slug}`, detail, key: "", why: "", fix: "", who: "" });
}

const info = [
  `render: ${PROCESSES()} Blender process(es) at once (kit.config.json → render.processes), ${os.cpus().length} cores, ${Math.round(os.totalmem() / 2 ** 30)} GB memory`,
  "sandbox: Blender needs the GPU. If a still fails or comes out black inside Claude Code's sandbox, run it with the sandbox disabled, or in a normal terminal",
  `transcription: ${plat === "darwin" && process.arch === "arm64" ? "mlx-whisper (Apple Silicon) through uvx" : "faster-whisper through uv"}; the model (~1.6 GB) downloads on first use`,
];
const bad = rows.filter((r) => !r.ok && !r.soft);
if (asJson) {
  console.log(JSON.stringify({ ready: !bad.length, platform: `${plat} ${process.arch}`, checks: rows, info }, null, 2));
} else {
  const who = { user: "   ← the user installs this", folder: "   ← installs into this folder (ask first)", agent: "   ← a kit step" };
  console.log(`Block Story Kit: doctor (${plat} ${process.arch}, ${os.cpus()[0]?.model ?? "?"})\n`);
  for (const r of rows) console.log(`${r.ok ? "✓" : r.soft ? "·" : "✗"} ${r.name.padEnd(24)} ${r.detail}${r.ok ? "" : `\n    why: ${r.why}\n    fix: ${r.fix}${who[r.who] ?? ""}`}`);
  console.log(`\n  ${info.join("\n  ")}`);
  console.log(bad.length ? `\n✗ ${bad.length} missing. Fix them in order (system tools first), then run this again. Don't start a film until it says ready.` : "\n✓ ready.");
}
process.exit(bad.length ? 1 : 0);
