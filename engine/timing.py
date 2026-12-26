"""Word times for a film: every shot, caption and sound cue is placed on a narrated word.

    from timing import load
    TL = load(__file__)            # in films/<slug>/shots.py
    T, END = TL.T, TL.END          # T(line, word) -> seconds; END = film length in seconds

Times come from films/<slug>/words.json (made from the finished narration by tools/words.mjs). Until that file
exists they are ESTIMATED from story.py at story.WPM words per minute (default 250), so stills, set previews and
silent drafts work before there is a voice. The estimate is replaced, never mixed, once words.json exists.

Pure Python (no bpy, no extra packages): Blender and the uv-run tools both import it.
"""
import importlib.util
import json
from pathlib import Path

PAUSE_END = 0.18      # estimated pause after . ! ?
PAUSE_MID = 0.08      # estimated pause after , ; :
TAIL = 1.1            # seconds held after the last word


def load_story(film_dir):
    """Import films/<slug>/story.py by path (so two films never share a cached module)."""
    p = Path(film_dir) / "story.py"
    spec = importlib.util.spec_from_file_location("story_" + Path(film_dir).name.replace("-", "_"), p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def script_words(story):
    """[{word, line, take}] in script order. A take is a list of caption lines."""
    out, li = [], 0
    for ti, take in enumerate(story.TAKES):
        for line in take:
            for w in line.split():
                out.append({"word": w, "line": li, "take": ti})
            li += 1
    return out


def estimate(story):
    """Spread the script's words over time at story.WPM, longer words taking longer."""
    words = script_words(story)
    wpm = float(getattr(story, "WPM", 250))
    n = len(words)
    pauses = sum(PAUSE_END if w["word"][-1:] in ".!?" else PAUSE_MID if w["word"][-1:] in ",;:" else 0 for w in words)
    speak = max(0.5, n / wpm * 60 - pauses)
    units = [len(w["word"].strip(".,!?;:")) + 2 for w in words]
    per = speak / max(1, sum(units))
    t = 0.0
    for w, u in zip(words, units):
        w["start"], w["end"] = round(t, 3), round(t + per * u, 3)
        t += per * u + (PAUSE_END if w["word"][-1:] in ".!?" else PAUSE_MID if w["word"][-1:] in ",;:" else 0)
    return words


class Timeline:
    def __init__(self, film_dir):
        self.dir = Path(film_dir)
        self.story = load_story(self.dir)
        wj = self.dir / "words.json"
        self.estimated = not wj.exists()
        self.WORDS = estimate(self.story) if self.estimated else json.load(open(wj))
        self.TAIL = float(getattr(self.story, "TAIL", TAIL))
        self.END = round(self.WORDS[-1]["end"] + self.TAIL, 3)
        self._by_line = {}
        for w in self.WORDS:
            self._by_line.setdefault(w["line"], []).append(w)

    def T(self, line, word=0):
        """Start time of a word of the script: T(line index, word index in that line)."""
        ws = self._by_line[line]
        return ws[min(word, len(ws) - 1)]["start"]

    def line_end(self, line):
        return self._by_line[line][-1]["end"]


def load(file_or_dir):
    p = Path(file_or_dir).resolve()
    return Timeline(p if p.is_dir() else p.parent)
