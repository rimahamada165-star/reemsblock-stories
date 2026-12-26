"""Mix a film's sound: narration + a music bed under it + sound effects on narrated words -> <film>/audio/mix.wav

    uv run --no-project --with numpy --with scipy python tools/py/mix.py <film folder>

Reads <film>/sound.py:
    MUSIC = "warm"            a mood made in code (playful | warm | tense | sad), or None for no music.
                              A file <film>/audio/music.mp3 (or .wav) always wins: that is where your own track goes.
    MUSIC_UNDER = 18          how many dB the music sits under the voice (13 was "a bit too loud" for the author)
    def cues(T): return [("boom", T(1, 0) - 0.03, -7), ...]      (sound name, time in seconds, peak level in dBFS)
A sound name is looked up as <film>/audio/sfx/<name>.wav|.mp3 (your own), then assets/sfx/<name>.wav (the kit's,
made in code). With no narration yet (<film>/audio/vo.wav missing) the mix is music + effects only, for silent drafts.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "engine"))
import audio_io as A  # noqa: E402
import timing  # noqa: E402

SR = 48000
film = Path(sys.argv[1]).resolve()
TL = timing.load(film)
TOTAL = TL.END
n = int(TOTAL * SR)

spec = importlib.util.spec_from_file_location("sound_" + film.name.replace("-", "_"), film / "sound.py")
SND = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SND)
MUSIC = getattr(SND, "MUSIC", None)
MUSIC_UNDER = float(getattr(SND, "MUSIC_UNDER", 18))
CUES = SND.cues(TL.T) if hasattr(SND, "cues") else []


def fit(y):
    y = y[:n]
    return np.pad(y, ((0, n - len(y)), (0, 0)))


def find(name):
    for p in (film / "audio" / "sfx" / f"{name}.wav", film / "audio" / "sfx" / f"{name}.mp3", ROOT / "assets" / "sfx" / f"{name}.wav"):
        if p.exists():
            return p
    have = sorted(p.stem for p in (ROOT / "assets" / "sfx").glob("*.wav"))
    sys.exit(f'sound "{name}" not found (looked in {film.name}/audio/sfx/ and assets/sfx/). The kit\'s sounds: {", ".join(have) or "none: run node tools/sounds.mjs"}')


def trimmed(y, top_db=35):
    """Cut leading silence so the hit lands on its cue."""
    env = np.abs(y).max(axis=1)
    idx = np.where(env > env.max() * 10 ** (-top_db / 20))[0]
    return y[idx[0]:] if len(idx) else y


# ---- voice
vo_path = film / "audio" / "vo.wav"
bus = np.zeros((n, 2), np.float32)
if vo_path.exists():
    v = A.read(vo_path, SR)
    v = v / max(1e-6, np.abs(v).max()) * A.db(-3)
    voice = fit(np.stack([v, v], axis=1))
    bus += voice
    ref = A.rms_db(voice)
else:
    voice, ref = None, -21.0          # a typical voice level, so the bed sits where it will sit later
    print("no narration yet (audio/vo.wav): mixing music and effects only")

# ---- music
music_file = next((p for p in (film / "audio" / "music.mp3", film / "audio" / "music.wav", film / "audio" / "music.m4a") if p.exists()), None)
if music_file:
    music = A.read(music_file, SR, mono=False)
    src = music_file.name
elif MUSIC:
    import sounds
    music = sounds.music(MUSIC, TOTAL)
    src = f'"{MUSIC}" (made in code)'
else:
    music, src = None, "none"
if music is not None:
    music = fit(music.astype(np.float32))
    gain = A.db((ref - MUSIC_UNDER) - A.rms_db(music))
    music = music * gain
    fi, fo = int(0.4 * SR), int(min(1.6, TOTAL / 4) * SR)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    music[-fo:] *= np.linspace(1, 0, fo)[:, None]
    bus += music
    print(f"music  {src}: {MUSIC_UNDER:.0f} dB under the voice (gain {20 * np.log10(gain):+.1f} dB)")

# ---- effects
cache = {}
for name, t, peak in CUES:
    if name not in cache:
        y = trimmed(A.read(find(name), SR, mono=False))
        cache[name] = y / max(1e-6, np.abs(y).max())
    y = cache[name] * A.db(peak)
    i = max(0, int(t * SR))
    j = min(n, i + len(y))
    if j > i:
        bus[i:j] += y[: j - i]
print(f"effects {len(CUES)} cue(s): " + (", ".join(f"{name}@{t:.2f}s" for name, t, _ in CUES) or "none"))

bus = bus / max(1.0, np.abs(bus).max() / A.db(-1))
(film / "audio").mkdir(exist_ok=True)
A.write(film / "audio" / "mix.wav", bus, SR)
print(f"wrote {film / 'audio' / 'mix.wav'}  {TOTAL:.2f} s" + (f"  voice {ref:.1f} dB rms" if voice is not None else ""))
