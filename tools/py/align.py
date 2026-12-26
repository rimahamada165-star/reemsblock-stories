"""Give every script word its start and end time, from the words a speech recogniser heard in the narration.

    python tools/py/align.py <film folder> <heard.json>        heard.json = [{"word", "start", "end"}, ...]
    -> <film>/words.json   [{"word", "line", "take", "start", "end"}, ...]   (seconds)

The caption text always comes from the script, never from the recogniser. Script words the recogniser heard
differently (a number as digits, a made-up name) get their times spread between their matched neighbours.
"""
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
import timing  # noqa: E402

film, heard_path = Path(sys.argv[1]).resolve(), sys.argv[2]
story = timing.load_story(film)
heard = json.load(open(heard_path))
SAY = getattr(story, "SAY", {})
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "")
script = timing.script_words(story)
a = [norm(SAY.get(s["word"].strip(".,!?;:"), s["word"])) for s in script]
b = [norm(h["word"]) for h in heard]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
matched, diffs = 0, []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            script[i1 + k]["start"], script[i1 + k]["end"] = heard[j1 + k]["start"], heard[j1 + k]["end"]
            matched += 1
        continue
    sw, hw = " ".join(s["word"] for s in script[i1:i2]), " ".join(h["word"] for h in heard[j1:j2])
    diffs.append(f'  script "{sw}"  heard "{hw}"' if sw and hw else f'  not heard: "{sw}"' if sw else f'  extra in the voice: "{hw}"')
    if tag == "replace" and j2 > j1:                 # spread the heard span over the script words
        t0, t1 = heard[j1]["start"], heard[j2 - 1]["end"]
        n = i2 - i1
        for k in range(n):
            script[i1 + k]["start"] = t0 + (t1 - t0) * k / n
            script[i1 + k]["end"] = t0 + (t1 - t0) * (k + 1) / n
# anything still missing: spread between the nearest timed neighbours
total = heard[-1]["end"] if heard else 0.0
i = 0
while i < len(script):
    if "start" in script[i]:
        i += 1
        continue
    j = i
    while j < len(script) and "start" not in script[j]:
        j += 1
    prev = script[i - 1]["end"] if i > 0 else 0.0
    nxt = script[j]["start"] if j < len(script) else max(total, prev + 0.25 * (j - i))
    for n, q in enumerate(range(i, j)):
        script[q]["start"] = prev + (nxt - prev) * n / (j - i)
        script[q]["end"] = prev + (nxt - prev) * (n + 1) / (j - i)
    i = j
for i in range(1, len(script)):                      # keep times rising
    script[i]["start"] = max(script[i]["start"], script[i - 1]["start"] + 0.02)
    script[i]["end"] = max(script[i]["end"], script[i]["start"] + 0.04)
for s in script:
    s["start"], s["end"] = round(s["start"], 3), round(s["end"], 3)
json.dump(script, open(film / "words.json", "w"), indent=0)
print(f"{matched}/{len(script)} script words matched exactly; the narration ends at {script[-1]['end']:.2f} s")
if diffs:
    print(f"{len(diffs)} difference(s) between the script and what was heard:")
    print("\n".join(diffs[:40]))
    print("  (a number heard as digits or a name spelled differently is harmless; a missing or extra phrase means the voice doesn't match the script: fix the take or the script, then run this again)")
else:
    print("the voice matches the script word for word")
print(f"wrote {film / 'words.json'}")
