"""Make a film's dialogue take with the free Kokoro voices: one voice per speaker, one generation per take.

    <kokoro venv python> tools/py/dialogue_tts.py films/<slug>        -> films/<slug>/audio/take_dialogue.wav

story.py must have TAKES, SPEAKERS (one per take) and VOICES (speaker -> Kokoro voice). Optional TAPE (speaker ->
tape speed-up, which raises the pitch with the speed, as voice.mjs does for the narrator) and GEN (speaker -> Kokoro
generation speed). Then run  node tools/voice.mjs <slug> films/<slug>/audio/take_dialogue.wav --speed 1
(it cuts long pauses and measures) and  node tools/words.mjs <slug>.
Needs kokoro-onnx and its model files in ~/.kokoro or KOKORO_DIR (kokoro-v1.0.onnx, voices-v1.0.bin).
"""
import os, re, sys
import numpy as np, soundfile as sf

film = os.path.abspath(sys.argv[1])
sys.path.insert(0, film)
import story  # noqa: E402
from kokoro_onnx import Kokoro  # noqa: E402

kdir = os.environ.get("KOKORO_DIR") or os.path.join(os.path.expanduser("~"), ".kokoro")
if not os.path.exists(os.path.join(kdir, "kokoro-v1.0.onnx")):
    kdir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".kokoro")
k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))

TAPE = {"narrator": 1.28, **getattr(story, "TAPE", {})}
GEN = {"narrator": 0.78, **getattr(story, "GEN", {})}
SAY = getattr(story, "SAY", {})
GAP_SAME, GAP_SWITCH = 0.10, 0.16  # seconds of silence after a take (same speaker next / another speaker next)


def spoken(text):
    for a, b in SAY.items():
        text = re.sub(r"\b%s\b" % re.escape(a), b, text)
    return text


def tape(x, f):
    if abs(f - 1) < 1e-3:
        return x
    n = int(len(x) / f)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def trim(x, sr, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    a, b = max(0, idx[0] - int(0.02 * sr)), min(len(x), idx[-1] + int(0.06 * sr))
    return x[a:b]


out, sr0, log = [], None, []
for i, (take, who) in enumerate(zip(story.TAKES, story.SPEAKERS)):
    v = story.VOICES[who]
    lang = "en-gb" if v.startswith("b") else "en-us"
    x, sr = k.create(spoken(" ".join(take)), voice=v, speed=GEN.get(who, 1.0), lang=lang)
    sr0 = sr0 or sr
    x = tape(trim(np.asarray(x, np.float32), sr), TAPE.get(who, 1.0))
    peak = np.max(np.abs(x)) or 1
    x = x / peak * 0.85
    nxt = story.SPEAKERS[i + 1] if i + 1 < len(story.SPEAKERS) else None
    out += [x, np.zeros(int(sr * (GAP_SAME if nxt == who else GAP_SWITCH)), np.float32)]
    log.append(f"{i:2} {who:9} {len(x)/sr:5.2f}s  {' '.join(take)}")

y = np.concatenate(out)
os.makedirs(os.path.join(film, "audio"), exist_ok=True)
dst = os.path.join(film, "audio", "take_dialogue.wav")
sf.write(dst, y, sr0)
print("\n".join(log))
print(f"wrote {dst}  {len(y)/sr0:.1f} s")
