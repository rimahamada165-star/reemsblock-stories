"""Find frames that flicker: a picture area that jumps for one frame and comes back (the mark of two surfaces
lying on the same plane, or of a prop that pops). Measures a finished MP4, shot by shot.

    uv run --no-project --with numpy python tools/py/flicker.py <video.mp4> <fps> <start:end> [<start:end> ...]
      each start:end is a shot in seconds; the caption band is ignored.
Prints one line per shot: the count of 16x9 cells whose brightness differs by more than 4 (of 255) from the mean of
the frames before and after. 0 is clean. A static shot with any count is worth looking at; a shot with fast action,
blinking lights or a camera shake scores high for good reasons.
"""
import os
import subprocess
import sys

import numpy as np

vid, fps = sys.argv[1], float(sys.argv[2])
W, H = 180, 320
FFMPEG = os.environ.get("KIT_FFMPEG", "ffmpeg")
for k, rng in enumerate(sys.argv[3:], 1):
    a, b = map(float, rng.split(":"))
    nfr = max(3, int(round((b - a) * fps)) - 2)          # stay one frame inside the cuts
    raw = subprocess.run([FFMPEG, "-nostdin", "-v", "error", "-ss", f"{a + 1 / fps:.4f}", "-i", vid, "-frames:v", str(nfr),
                          "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    if len(f) < 3:
        print(f"FLICKER shot {k:02d} too short to measure")
        continue
    f[:, int(H * 0.60):int(H * 0.76), :] = 0             # the caption band
    g = f.reshape(len(f), 16, H // 16, 9, W // 9).mean(axis=(2, 4))
    res = np.abs(g[1:-1] - (g[:-2] + g[2:]) / 2)
    bad = int((res > 4).sum())
    worst = int(np.argmax(res.max(axis=(1, 2)))) + 1
    print(f"FLICKER shot {k:02d} {a:6.2f}-{b:6.2f}s  cells>4: {bad:4d}  max {res.max():5.1f}" + (f"  worst near {a + (worst + 1) / fps:.2f}s" if bad else ""))
