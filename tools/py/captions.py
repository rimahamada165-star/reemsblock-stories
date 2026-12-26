"""Write the captions: one word at a time, low in the frame, in step with the narration (an .ass subtitle file).

    python tools/py/captions.py <film folder> <out.ass> [--font "Nunito Black"] [--size 112] [--y 1306]

Words are shown in lower case without their punctuation, except "I" words and the names in story.KEEP. A film can
change single captions with a function in story.py:   def caption(w, text): ... return text
(w is the word's dict: word, line, take, start, end). Returning "" hides that word's caption.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
import timing  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("film")
ap.add_argument("out")
ap.add_argument("--font", default="Nunito Black")
ap.add_argument("--size", type=int, default=112)
ap.add_argument("--y", type=int, default=1306)
a = ap.parse_args()

TL = timing.load(Path(a.film))
story, words = TL.story, TL.WORDS
KEEP = {"I", "I'm", "I'll", "I've", "I'd"} | set(getattr(story, "KEEP", ()))
hook = getattr(story, "caption", None)


def ts(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,{a.font},{a.size},&H00FFFFFF,&H00FFFFFF,&H00241C1C,&H96000000,0,0,0,0,100,100,0,0,1,7,4,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
rows = []
for i, w in enumerate(words):
    core = w["word"].strip(".,!?;:\"")
    text = core if core in KEEP else core.lower()
    if hook:
        text = hook(w, text)
    if not text:
        continue
    nxt = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.5
    end = nxt if nxt - w["end"] < 0.4 else w["end"] + 0.2
    rows.append(f"Dialogue: 0,{ts(w['start'])},{ts(end)},W,,0,0,0,,{{\\pos(540,{a.y})}}{text}")
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text(head + "\n".join(rows) + "\n", encoding="utf-8")
print(f"{len(rows)} captions ({'estimated timing: no narration yet' if TL.estimated else 'timed to the narration'}) -> {a.out}")
