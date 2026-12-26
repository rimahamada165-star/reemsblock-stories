"""Shape a narration take into the fast, bright voice of this style, and measure it.

    uv run --no-project --with numpy --with librosa python tools/py/voice.py <film folder> <raw take> [options]
      --speed auto|<factor>   auto (default): the factor that lands on --wpm, never above --max-speed. 1 = keep the speed
      --wpm 250               target words per minute for auto
      --max-speed 1.35        the ceiling for auto (faster than this sounds like a chipmunk)
      --pause 0.26 --keep 0.18   pauses longer than --pause seconds are shortened to --keep seconds
      --polish                also a low cut (80 Hz) and light compression (for a boomy or uneven take)

What it does, in this order:
  1. cuts long pauses (no spoken sound is touched);
  2. speeds the take up the "tape" way, so the pitch rises with the speed (ffmpeg asetrate). That one step is the
     sound of the style: a normal adult read becomes younger, brighter and energetic;
  3. writes <film>/audio/vo.wav (48 kHz mono) and prints what it measured.
The reference range (measured on popular shorts in this style): about 240-265 words per minute, median pitch about
180-215 Hz for a male narrator. Nothing here can listen: judge the result by the numbers, then by the user's ears.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
import audio_io as A  # noqa: E402
import timing  # noqa: E402

SR = 48000


def tighten(x, sr, max_pause, keep):
    """Trim leading/trailing silence and shorten long internal pauses."""
    win = int(sr * 0.01)
    n = len(x) // win
    rms = np.sqrt((x[: n * win].reshape(n, win) ** 2).mean(axis=1))
    loud = rms > max(0.01, rms.max() * 0.03)
    idx = np.where(loud)[0]
    if len(idx) == 0:
        return x
    a, b = idx[0], idx[-1] + 1
    keepm = np.zeros(n, bool)
    i = a
    while i < b:
        if loud[i]:
            keepm[i] = True
            i += 1
            continue
        j = i
        while j < b and not loud[j]:
            j += 1
        if j - i > int(max_pause / 0.01):
            k = int(keep / 0.01)
            keepm[i:i + k // 2] = True
            keepm[j - (k - k // 2):j] = True
        else:
            keepm[i:j] = True
        i = j
    keepm[max(0, a - 3):a] = True
    keepm[b:min(n, b + 3)] = True
    return x[: n * win].reshape(n, win)[keepm].reshape(-1)


def pitch(y, sr):
    """Median pitch and its 10th-90th percentile range, in Hz."""
    import librosa
    z = librosa.resample(y, orig_sr=sr, target_sr=16000)
    f0, vf, _ = librosa.pyin(z, fmin=70, fmax=450, sr=16000, frame_length=1024, hop_length=256)
    v = f0[vf]
    if len(v) == 0:
        return 0.0, 0.0, 0.0
    return float(np.nanmedian(v)), float(np.nanpercentile(v, 10)), float(np.nanpercentile(v, 90))


ap = argparse.ArgumentParser()
ap.add_argument("film")
ap.add_argument("take")
ap.add_argument("--speed", default="auto")
ap.add_argument("--wpm", type=float, default=250)
ap.add_argument("--max-speed", type=float, default=1.35)
ap.add_argument("--pause", type=float, default=0.26)
ap.add_argument("--keep", type=float, default=0.18)
ap.add_argument("--polish", action="store_true")
a = ap.parse_args()

film = Path(a.film).resolve()
story = timing.load_story(film)
nwords = len(timing.script_words(story))
raw = A.read(a.take, SR)
if len(raw) < SR:
    sys.exit(f"{a.take} is shorter than a second: is it the right file?")
raw_dur = len(raw) / SR
tight = tighten(raw, SR, a.pause, a.keep)
tight_dur = len(tight) / SR
factor = min(a.max_speed, max(1.0, tight_dur / (nwords / a.wpm * 60))) if a.speed == "auto" else float(a.speed)
(film / "audio").mkdir(exist_ok=True)
out = film / "audio" / "vo.wav"
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp) / "tight.wav"
    A.write(t, tight / max(1e-6, np.abs(tight).max()) * 0.9, SR)
    chain = [f"asetrate={int(round(SR * factor))}", f"aresample={SR}"]
    if a.polish:
        chain += ["highpass=f=80", "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80:makeup=2"]
    subprocess.run([A.FFMPEG, "-nostdin", "-v", "error", "-y", "-i", str(t), "-af", ",".join(chain), "-ac", "1", "-ar", str(SR), str(out)], check=True)
final = A.read(out, SR)
final_dur = len(final) / SR
p0 = pitch(raw, SR)
p1 = pitch(final, SR)
wpm0, wpm1 = nwords / raw_dur * 60, nwords / final_dur * 60
print(f"script   {nwords} words")
print(f"raw      {raw_dur:6.1f} s   {wpm0:4.0f} wpm   pitch {p0[0]:4.0f} Hz")
print(f"pauses   {tight_dur:6.1f} s   (pauses over {a.pause:.2f} s cut to {a.keep:.2f} s)")
print(f"speed    x{factor:.2f}{'  (auto)' if a.speed == 'auto' else ''}{'  + low cut and light compression' if a.polish else ''}")
print(f"final    {final_dur:6.1f} s   {wpm1:4.0f} wpm   pitch {p1[0]:4.0f} Hz ({p1[1]:.0f}-{p1[2]:.0f})")
notes = []
if not 235 <= wpm1 <= 270:
    notes.append(f"pace {wpm1:.0f} wpm is outside 240-265: {'the take is slow even at the speed ceiling; pick a faster voice or raise --max-speed a little' if wpm1 < 235 else 'lower --speed'}")
if p1[0] and not 175 <= p1[0] <= 220:
    notes.append(f"pitch {p1[0]:.0f} Hz is outside 180-215 (male narrator): {'a deeper voice than the style; try a lighter voice' if p1[0] < 175 else 'higher than the style; try a deeper voice or a lower --speed'}")
print("VOICE " + ("in range" if not notes else "check: " + " | ".join(notes)))
print(f"wrote {out}")
print("measured, not listened to: ask the user to hear it before rendering the film")
