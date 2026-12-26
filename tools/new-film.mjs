#!/usr/bin/env node
// new-film.mjs: start a film from the starter, in one command.
//   node tools/new-film.mjs <slug>          slug = lower-case words joined by "-" (e.g. the-last-umbrella)
// Writes films/<slug>/ (a copy of films/_template: story.py, shots.py, sound.py, film.py, sets/town.py) and
// films/<slug>/PLAN.md (the film's log: idea, script versions, voice, what was approved). It never overwrites: an
// existing film stops it. The starter itself is never edited for a film.
import fs from "fs";
import path from "path";
import { fail, ROOT } from "./lib.mjs";

const [slug] = process.argv.slice(2);
if (!slug) fail("usage: node tools/new-film.mjs <slug>   (e.g. the-last-umbrella)");
if (!/^[a-z0-9][a-z0-9-]*$/.test(slug)) fail(`"${slug}": use lower-case letters, digits and "-" (e.g. the-last-umbrella)`);
const src = path.join(ROOT, "films/_template");
const dst = path.join(ROOT, "films", slug);
if (!fs.existsSync(src)) fail(`the starter is missing (${src})`);
if (fs.existsSync(dst)) fail(`films/${slug} already exists: pick another slug, or keep working on that film`);
fs.cpSync(src, dst, { recursive: true, filter: (f) => !/(__pycache__|audio|words\.json)$/.test(f) });
const today = new Date().toISOString().slice(0, 10);
fs.writeFileSync(
  path.join(dst, "PLAN.md"),
  `# ${slug}\n\nStarted ${today}.\n\n## Idea\n(one impossible rule, the narrator, the person they care about, the loophole, the last line)\n\n## Script\n(version, word count, length; what the user said)\n\n## Cast and sets\n(who, where; which views each set needs)\n\n## Voice\n(source, voice name, speed factor, measured pace and pitch)\n\n## Log\n- ${today}: created from the starter\n`,
);
console.log(`✓ films/${slug}/ created
  story.py   write the script here first (TAKES)        sets/      one module per location (town.py is the starter)
  shots.py   SETS, CAST and the shot list               sound.py   music mood and sound cues
  film.py    this film's own props and effects          PLAN.md    the film's log
next: write story.py, then  node tools/sheet.mjs ${slug}  to look at the shots (timing is estimated until there is a voice)`);
