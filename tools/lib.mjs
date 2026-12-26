// lib.mjs: shared helpers for the tools (the kit root, ffmpeg / ffprobe / uv / Blender lookup, running commands, the
// config, the films and their output folders).
import { execFileSync, spawn, spawnSync } from "child_process";
import fs from "fs";
import os from "os";
import path from "path";
import { fileURLToPath } from "url";

// fileURLToPath decodes "%20": folder names may contain spaces
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const IS_WIN = process.platform === "win32";
export const BLENDER_WANT = "5.2"; // the version the kit was built and checked with

/** a command on PATH, or in the usual install folders; null when missing */
export const which = (name) => {
  const exe = IS_WIN && !name.endsWith(".exe") ? `${name}.exe` : name;
  const dirs = [...(process.env.PATH || "").split(path.delimiter), path.join(os.homedir(), ".local/bin"), path.join(os.homedir(), ".cargo/bin"), "/opt/homebrew/bin", "/usr/local/bin"];
  for (const d of dirs) {
    const p = path.join(d, exe);
    try {
      if (d && fs.statSync(p).isFile()) return p;
    } catch {}
  }
  return null;
};
/** print an error and stop */
export const fail = (msg) => {
  console.error(`✗ ${msg}`);
  process.exit(1);
};
export const need = (name, hint) => which(name) ?? fail(`${name} not found. ${hint || "Run: node tools/doctor.mjs"}`);
export const FFMPEG = () => need("ffmpeg", "Install ffmpeg (node tools/doctor.mjs prints the command), then retry.");
export const FFPROBE = () => need("ffprobe", "Install ffmpeg (it includes ffprobe), then retry.");
export const UV = () => need("uv", "Install uv (node tools/doctor.mjs prints the command), then retry.");

/** run a command, stream its output; exit on failure */
export const run = (cmd, a, opts = {}) => {
  const r = spawnSync(cmd, a, { stdio: "inherit", cwd: ROOT, ...opts });
  if (r.status !== 0) fail(`failed (exit ${r.status ?? r.signal}): ${path.basename(cmd)} ${a.join(" ")}`);
};
/** run a command and return its stdout as text */
export const out = (cmd, a, opts = {}) => execFileSync(cmd, a, { cwd: ROOT, maxBuffer: 256 * 1024 * 1024, ...opts }).toString();
/** run a Python tool through uv with the packages it needs (nothing is installed permanently) */
export const py = (script, a = [], withPkgs = [], opts = {}) =>
  run(UV(), ["run", "--quiet", "--no-project", ...withPkgs.flatMap((p) => ["--with", p]), "python", path.join(ROOT, script), ...a], { env: { ...process.env, PYTHONPATH: path.join(ROOT, "engine") }, ...opts });

/** parse --flag value / --flag pairs; returns { _: [positionals], flag: value|true } */
export const args = (argv, booleans = []) => {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const k = a.slice(2);
      if (booleans.includes(k)) o[k] = true;
      else o[k] = argv[++i];
    } else o._.push(a);
  }
  return o;
};

/** kit.config.json (written at setup); {} when missing */
export const config = () => {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, "kit.config.json"), "utf8"));
  } catch {
    return {};
  }
};

/** "my-first-film" → "MyFirstFilm" */
export const pascal = (s) =>
  s
    .split(/[^a-zA-Z0-9]+/)
    .filter(Boolean)
    .map((w) => w[0].toUpperCase() + w.slice(1))
    .join("");

// ── films ────────────────────────────────────────────────────────────────────────────────────────────────────────
/** a film by slug or folder → { slug, dir, name, audio, out, words, vo, mix } */
export const film = (nameOrDir) => {
  if (!nameOrDir) fail(`which film? Films here: ${films().join(", ") || "none"}`);
  let dir = path.resolve(ROOT, "films", nameOrDir);
  if (!fs.existsSync(dir)) dir = path.resolve(nameOrDir);
  if (!fs.existsSync(path.join(dir, "story.py")) || !fs.existsSync(path.join(dir, "shots.py"))) fail(`no film "${nameOrDir}" (a film is a folder in films/ with story.py and shots.py). Films here: ${films().join(", ") || "none"}`);
  const slug = path.basename(dir);
  const audio = path.join(dir, "audio");
  return { slug, dir, name: pascal(slug), audio, out: path.join(ROOT, "out", slug), words: path.join(dir, "words.json"), vo: path.join(audio, "vo.wav"), mix: path.join(audio, "mix.wav") };
};
/** every film folder */
export const films = () => {
  const d = path.join(ROOT, "films");
  return fs.existsSync(d) ? fs.readdirSync(d).filter((n) => fs.existsSync(path.join(d, n, "shots.py"))) : [];
};
/** a path shown relative to the kit folder when it is inside it */
export const shown = (f) => {
  const r = path.relative(ROOT, path.resolve(f));
  return r && !r.startsWith("..") && !path.isAbsolute(r) ? r : path.resolve(f);
};

// ── measuring ────────────────────────────────────────────────────────────────────────────────────────────────────
/** ffprobe → { width, height, fps, frames, duration, vcodec, pix, hasAudio, sampleRate } */
export const probe = (file) => {
  const j = JSON.parse(out(FFPROBE(), ["-v", "error", "-show_streams", "-show_format", "-of", "json", file]));
  const v = j.streams.find((s) => s.codec_type === "video");
  const a = j.streams.find((s) => s.codec_type === "audio");
  const rate = (r) => {
    const [n, d] = String(r || "0/1").split("/").map(Number);
    return d ? n / d : 0;
  };
  return {
    width: v?.width ?? 0,
    height: v?.height ?? 0,
    fps: rate(v?.avg_frame_rate) || rate(v?.r_frame_rate),
    frames: Number(v?.nb_frames ?? 0),
    duration: Number(j.format?.duration ?? 0),
    vcodec: v?.codec_name,
    pix: v?.pix_fmt,
    hasAudio: !!a,
    sampleRate: Number(a?.sample_rate ?? 48000),
  };
};

/** integrated loudness + true peak of a media file (ffmpeg ebur128) → { lufs, tp } (numbers, or null) */
export const loudness = (file) => {
  const e = spawnSync(FFMPEG(), ["-hide_banner", "-nostats", "-i", file, "-af", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8" }).stderr || "";
  const sum = e.slice(e.lastIndexOf("Summary:"));
  const num = (re) => {
    const m = sum.match(re);
    return m ? Number(m[1]) : null;
  };
  return { lufs: num(/I:\s+(-?[\d.]+) LUFS/), tp: num(/Peak:\s+(-?[\d.]+) dBFS/) };
};

/** a contact sheet of images (ffmpeg xstack). Portrait tiles by default. */
export const contactSheet = (files, outFile, { cols, w = 270, h = 480 } = {}) => {
  if (!files.length) return null;
  const c = cols ?? Math.min(8, files.length);
  const pad = 4;
  const rows = Math.ceil(files.length / c);
  const layout = files.map((_, i) => `${(i % c) * (w + pad)}_${Math.floor(i / c) * (h + pad)}`).join("|");
  const scale = files.map((_, i) => `[${i}:v]scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2[s${i}]`).join(";");
  const filter = files.length === 1 ? `[0:v]scale=${w}:${h}[o]` : `${scale};${files.map((_, i) => `[s${i}]`).join("")}xstack=inputs=${files.length}:layout=${layout}:fill=black[o]`;
  run(FFMPEG(), ["-v", "error", "-y", ...files.flatMap((f) => ["-i", f]), "-filter_complex", filter, "-map", "[o]", "-frames:v", "1", "-q:v", "3", outFile]);
  return { file: outFile, cols: c, rows };
};

// ── Blender ──────────────────────────────────────────────────────────────────────────────────────────────────────
const blenderCandidates = () => {
  const c = [];
  if (process.env.BLENDER) c.push(process.env.BLENDER);
  if (config().blender) c.push(config().blender);
  if (process.platform === "darwin") c.push("/Applications/Blender.app/Contents/MacOS/Blender", path.join(os.homedir(), "Applications/Blender.app/Contents/MacOS/Blender"));
  if (IS_WIN) {
    for (const base of [process.env.ProgramFiles, process.env["ProgramFiles(x86)"], "C:\\Program Files"].filter(Boolean)) {
      const bf = path.join(base, "Blender Foundation");
      try {
        // newest first: "Blender 5.2" before "Blender 4.2"
        const ds = fs.readdirSync(bf).filter((d) => /^Blender/i.test(d)).sort((a, b) => b.localeCompare(a, undefined, { numeric: true }));
        for (const d of ds) c.push(path.join(bf, d, "blender.exe"));
      } catch {}
    }
    if (process.env.LOCALAPPDATA) c.push(path.join(process.env.LOCALAPPDATA, "Programs", "Blender Foundation", "Blender", "blender.exe"));
  }
  if (process.platform === "linux") {
    c.push("/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender", "/var/lib/flatpak/exports/bin/org.blender.Blender");
    for (const base of ["/opt", os.homedir()]) {
      try {
        const ds = fs.readdirSync(base).filter((d) => /^blender/i.test(d)).sort((a, b) => b.localeCompare(a, undefined, { numeric: true }));
        for (const d of ds) c.push(path.join(base, d, "blender"));
      } catch {}
    }
  }
  const onPath = which("blender");
  if (onPath) c.push(onPath);
  return c;
};

/** Blender → { path, version: "5.2.3", series: "5.2", major, minor } or null. BLENDER (env) or kit.config.json "blender" win. */
export const findBlender = () => {
  for (const p of blenderCandidates()) {
    try {
      if (!fs.statSync(p).isFile()) continue;
    } catch {
      continue;
    }
    const r = spawnSync(p, ["--version"], { encoding: "utf8", timeout: 60000 });
    const m = (r.stdout || "").match(/Blender\s+(\d+)\.(\d+)(?:\.(\d+))?/);
    if (m) return { path: p, version: `${m[1]}.${m[2]}.${m[3] ?? 0}`, series: `${m[1]}.${m[2]}`, major: Number(m[1]), minor: Number(m[2]) };
  }
  return null;
};
export const BLENDER = () => findBlender()?.path ?? fail("Blender not found. Install Blender 5.2 LTS (node tools/doctor.mjs prints how), or set BLENDER=/path/to/blender.");

/** arguments that run one of the kit's Blender scripts with no window: [-b, --factory-startup, --python, script, --, …] */
export const blenderArgs = (script, a) => ["-b", "--factory-startup", "--python", path.join(ROOT, script), "--", ...a.map(String)];

/** run a Blender script and wait. Lines that start with one of `keep` are printed; the rest goes to a log file.
 *  → the kept lines. Fails with the end of the log when Blender exits with an error or prints a Python traceback. */
export const blender = (script, a, { keep = [], log, quiet = false } = {}) =>
  new Promise((resolve) => {
    const exe = BLENDER();
    if (log) fs.mkdirSync(path.dirname(log), { recursive: true });
    const sink = log ? fs.createWriteStream(log) : null;
    const child = spawn(exe, blenderArgs(script, a), { cwd: ROOT });
    const kept = [];
    let tail = [], buf = "", trace = false;
    const onLine = (line) => {
      sink?.write(line + "\n");
      tail.push(line);
      if (tail.length > 40) tail.shift();
      if (/^Traceback \(most recent call last\)|^Error: Python:/.test(line)) trace = true;
      if (keep.some((k) => line.startsWith(k))) {
        kept.push(line);
        if (!quiet) console.log(line);
      }
    };
    const feed = (d) => {
      buf += d.toString();
      const parts = buf.split(/\r?\n/);
      buf = parts.pop();
      parts.forEach(onLine);
    };
    child.stdout.on("data", feed);
    child.stderr.on("data", feed);
    child.on("close", (code) => {
      if (buf) onLine(buf);
      sink?.end();
      if (code !== 0 || trace) fail(`Blender stopped with an error (exit ${code}) while running ${script}.${log ? ` Full log: ${shown(log)}` : ""}\n${tail.slice(-25).join("\n")}`);
      resolve(kept);
    });
  });

/** how many Blender processes to render with (kit.config.json → render.processes; default 3, fewer on small machines) */
export const PROCESSES = () => Number(config().render?.processes) || Math.max(1, Math.min(3, Math.floor(os.cpus().length / 3)));
