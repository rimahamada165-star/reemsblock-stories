"""Read and write audio through ffmpeg (any format in, WAV out), so the tools need only numpy."""
import os
import subprocess
import wave

import numpy as np

FFMPEG = os.environ.get("KIT_FFMPEG", "ffmpeg")


def read(path, sr=48000, mono=True):
    """Any audio file -> float32 array: (n,) when mono, else (n, 2)."""
    ch = 1 if mono else 2
    raw = subprocess.run([FFMPEG, "-nostdin", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    return x.copy() if mono else x.reshape(-1, 2).copy()


def write(path, x, sr=48000):
    """float array (n,) or (n, 2) -> 16-bit WAV."""
    x = np.asarray(x, np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    pcm = (np.clip(x, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def db(x):
    return 10 ** (x / 20)


def rms_db(y):
    """Level of the active part of a signal (ignores silence), in dBFS."""
    y = np.asarray(y, np.float32)
    if y.ndim > 1:
        y = y.mean(axis=1)
    pk = np.abs(y).max() if len(y) else 0.0
    if pk <= 0:
        return -120.0
    act = y[np.abs(y) > 0.02 * pk]
    return float(20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-9))
