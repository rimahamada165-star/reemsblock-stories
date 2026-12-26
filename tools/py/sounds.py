#!/usr/bin/env python3
"""sounds.py: sound effects and music beds for narrated block-character story shorts, made in code.

Everything is synthesised with numpy + scipy: no samples, no downloads, nothing to license. Every sound and every bed
uses a fixed seed (crc32 of its name), so the same command writes byte-identical files on every run.
Output: 48 kHz stereo, 16-bit WAV. Internally every signal is a float array shaped (n, 2).

CLI (run with numpy + scipy available, e.g. `uv run --no-project --with numpy --with scipy python sounds.py ...`):

    python sounds.py sfx <out_dir>                                   # every sound → <out_dir>/<name>.wav + INDEX.md
    python sounds.py music <mood> <seconds> <out.wav> [--bpm N] [--seed N]   # one bed, exactly <seconds> long
    python sounds.py list                                            # the sounds and the moods

Python API (other tools import this file):

    SOUNDS[name] = (builder, "use it for ...")     sfx(name) -> float32 (n, 2), peak -1 dBFS, hit within 5 ms
    MOODS[mood]  = "description"                    music(mood, seconds, bpm=None, seed=0) -> float32 (n, 2)
    write_wav(path, stereo_float)

Sound effects are peak-normalised to -1 dBFS (the mixer scales each cue by its own peak dB). Music beds are levelled
to about -20 dBFS RMS with peaks under -3 dBFS, and are written to sit UNDER fast narration: chords and patterns in
the low-mid register, soft attacks, no lead melody, no cymbals or noise risers, a gentle dip around 2.5 kHz. The
chord loop is varied per bar by the seed, and the last bar cadences (V → I) onto a tonic chord that rings out and
fades to silence at exactly the requested length (5 to 180 s).

To add a sound: write `def s_<name>(rng) -> stereo` from the ingredients below (usually a mono signal passed through
`space()`), then add a row to SOUNDS. `sfx()` handles trimming, fades and the peak level.
To add a mood: write a `<mood>_bar(band, t0, nbeats, chord, rng)` that places one bar of notes and a
`<mood>_final(band, t0, chord, ring)` for the closing chord, then add a row to MOOD_SPECS (key progression, cadence
chord, bpm, room) and a line to MOODS.
"""
import argparse
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d

SR = 48000


# ── ingredients ──────────────────────────────────────────────────────────────────────────────────
def rng_for(key):
    return np.random.default_rng(zlib.crc32(key.encode()))  # fixed seed per name


def tt(dur):
    return np.arange(int(round(dur * SR))) / SR


def _sos(kind, f, order):
    return signal.butter(order, f, btype=kind, fs=SR, output="sos")


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos("bandpass", [lo, hi], order), x, axis=0)


def lp(x, f, order=4):
    return signal.sosfilt(_sos("lowpass", f, order), x, axis=0)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("highpass", f, order), x, axis=0)


def norm(x, target=1.0):
    m = np.max(np.abs(x))
    return x * (target / m) if m > 0 else x


def fade_out(x, dur):
    """cosine fade over the last `dur` seconds (works on mono or stereo)."""
    x = np.array(x, dtype=np.float64)
    n = min(len(x), max(1, int(dur * SR)))
    w = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n))
    x[len(x) - n :] *= w if x.ndim == 1 else w[:, None]
    return x


def place(buf, x, at, gain=1.0):
    i = int(round(at * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i : i + n] += gain * x[:n]
    return buf


def osc(f, t, phase=0.0):
    """sine with a (possibly time-varying) frequency in Hz."""
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR + phase)


def fm(fc, ratio, index, t):
    return np.sin(2 * np.pi * fc * t + index * np.sin(2 * np.pi * fc * ratio * t))


def env_ad(t, a, d):
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)


def burst(rng, dur, lo, hi, tau):
    """filtered noise burst with an exponential decay."""
    t = tt(dur)
    return norm(bp(rng.standard_normal(len(t)), lo, hi) * np.exp(-t / tau))


def sub_kick(t, f0=150, f1=45, tau_f=0.04, tau_a=0.35, attack=0.002):
    return osc(f1 + (f0 - f1) * np.exp(-t / tau_f), t) * (1 - np.exp(-t / attack)) * np.exp(-t / tau_a)


def modes(t, freqs, amps, taus, rng=None):
    """a struck object: a sum of decaying sine partials (random phases if rng is given)."""
    y = np.zeros(len(t))
    for f, a, d in zip(freqs, amps, taus):
        ph = rng.uniform(0, 2 * np.pi) if rng is not None else 0.0
        y += a * np.sin(2 * np.pi * f * t + ph) * np.exp(-t / d)
    return y


def band_sweep(x, fc, bw_oct=0.7):
    """time-varying band-pass in the STFT domain: fc(t) in Hz per frame, Gaussian band bw_oct octaves wide."""
    f, _, Z = signal.stft(x, SR, nperseg=1024, noverlap=768)
    centres = np.interp(np.linspace(0, 1, Z.shape[1]), np.linspace(0, 1, len(fc)), fc)
    octs = np.log2(np.maximum(f[:, None], 1.0) / centres[None, :])
    _, y = signal.istft(Z * np.exp(-0.5 * (octs / bw_oct) ** 2), SR, nperseg=1024, noverlap=768)
    return y[: len(x)]


def pan_gains(p):
    """constant-power pan, p in [-1, 1]."""
    a = (p + 1) * np.pi / 4
    return np.cos(a), np.sin(a)


# ── stereo space ─────────────────────────────────────────────────────────────────────────────────
def room_ir(rng, dur=1.0, tau=0.28, bright=5000):
    """two decorrelated impulse responses: decaying noise that darkens as it decays, 12 ms pre-delay."""
    t = tt(dur)
    irs = []
    for _ in range(2):
        n = rng.standard_normal(len(t)) * np.exp(-t / tau)
        mix = np.exp(-t / (tau * 0.6))
        ir = fade_out(lp(n, bright) * mix + lp(n, 1800) * (1 - mix), dur * 0.35)
        irs.append(np.concatenate([np.zeros(int(0.012 * SR)), ir]) / np.sqrt(np.sum(ir**2)))
    return irs


def space(rng, dry, wet=0.18, dur=1.0, tau=0.28, bright=5000, pan=0.0, pingpong=None):
    """mono dry → stereo: panned dry + decorrelated room (+ optional ping-pong echoes (delay_s, feedback, level))."""
    irL, irR = room_ir(rng, dur, tau, bright)
    n = len(dry) + len(irL)
    gl, gr = pan_gains(pan)
    st = np.zeros((n, 2))
    st[: len(dry), 0] += gl * dry * np.sqrt(2)
    st[: len(dry), 1] += gr * dry * np.sqrt(2)
    place(st[:, 0], signal.fftconvolve(dry, irL), 0, wet)
    place(st[:, 1], signal.fftconvolve(dry, irR), 0, wet)
    if pingpong:
        d, fb, lvl = pingpong
        st = np.pad(st, ((0, int(5 * d * SR)), (0, 0)))
        for i in range(1, 6):
            place(st[:, i % 2], lp(dry, 7000 - 800 * i), i * d, lvl * fb ** (i - 1))
    return st


# ── sound effects ────────────────────────────────────────────────────────────────────────────────
def s_boom(rng):
    """deep sub drop + low rumble + a soft mid knock, saturated, long dark room."""
    t = tt(1.2)
    y = sub_kick(t, 120, 36, 0.06, 0.45, attack=0.003)
    rumble = lp(rng.standard_normal(len(t)), 160) * env_ad(t, 0.01, 0.35)
    knock = modes(t, [180, 290], [1.0, 0.5], [0.05, 0.03])
    y = y + 0.6 * norm(rumble) + 0.25 * knock
    y = np.tanh(2.0 * norm(y)) / np.tanh(2.0)
    return space(rng, fade_out(y, 0.25), wet=0.25, dur=1.4, tau=0.4, bright=2500)


def s_stamp(rng):
    """rubber stamp onto paper on a desk: body thump, paper slap, short wooden desk resonance."""
    t = tt(0.35)
    thump = sub_kick(t, 200, 95, 0.015, 0.05)
    slap = np.zeros(len(t))
    slap[: int(0.04 * SR)] = burst(rng, 0.04, 700, 3200, 0.007)
    desk = modes(t, [165, 410, 690], [1.0, 0.6, 0.3], [0.07, 0.04, 0.025], rng)
    y = thump + 0.55 * slap + 0.35 * desk
    return space(rng, fade_out(norm(y), 0.1), wet=0.12, dur=0.5, tau=0.07, bright=4000)


def s_click(rng):
    """small switch / flashlight button: press click + a quieter release click 35 ms later."""
    t = tt(0.06)
    y = np.zeros(len(t))
    for at, g in ((0.0, 1.0), (0.034, 0.55)):
        c = burst(rng, 0.008, 2500, 11000, 0.0012) + 0.4 * modes(tt(0.008), [3100], [1], [0.0015])
        place(y, c, at, g)
    return space(rng, y, wet=0.06, dur=0.25, tau=0.03, bright=9000)


def s_whoosh(rng):
    """something passes fast: noise band sweeping down (2.8 kHz → 450 Hz), swelling then gone, panning L → R."""
    t = tt(0.55)
    sw = np.sin(np.pi * np.minimum(1, t / 0.55)) ** 1.5 * (0.15 + 0.85 * np.minimum(1, t / 0.2))
    sw[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    fc = 450 + 2350 * np.exp(-np.linspace(0, 1, 64) * 2.6)
    air = band_sweep(rng.standard_normal(len(t)), fc, 0.55)
    body = band_sweep(rng.standard_normal(len(t)), fc * 0.35, 0.4)
    y = norm(air + 0.6 * body) * sw
    pan = np.linspace(-0.8, 0.8, len(t))
    gl, gr = pan_gains(pan)
    dry = np.stack([gl * y, gr * y], axis=1)
    wet = np.stack([signal.fftconvolve(y, ir) for ir in room_ir(rng, 0.6, 0.12, 5000)], axis=1)
    return np.pad(dry, ((0, len(wet) - len(dry)), (0, 0))) + 0.12 * wet


def s_pop(rng):
    """object pops into view: quick upward sine chirp (280 → 900 Hz) with a tiny lip click."""
    t = tt(0.12)
    f = 280 + 620 * (1 - np.exp(-t / 0.018))
    y = osc(f, t) * env_ad(t, 0.0015, 0.03)
    place(y, burst(rng, 0.003, 1500, 7000, 0.0008), 0, 0.25)
    return space(rng, fade_out(y, 0.03), wet=0.12, dur=0.35, tau=0.06, bright=7000)


def s_ding(rng):
    """bright bell: inharmonic partials over 1320 Hz with a shimmering FM edge, long ring."""
    t = tt(0.9)
    f0 = 1320
    y = modes(t, f0 * np.array([1, 2.0, 2.76, 4.07, 5.4]), [1, 0.45, 0.35, 0.18, 0.08], [0.45, 0.25, 0.18, 0.1, 0.06], rng)
    y += 0.15 * fm(f0, 3.5, 1.2 * np.exp(-t / 0.05), t) * np.exp(-t / 0.08)
    y *= 1 - np.exp(-t / 0.0008)
    return space(rng, fade_out(y, 0.2), wet=0.2, dur=1.0, tau=0.3, bright=9000)


def s_thud(rng):
    """body / object lands: dull low thump (75 → 48 Hz), muffled floor noise, no highs."""
    t = tt(0.3)
    y = sub_kick(t, 75, 48, 0.02, 0.09, attack=0.0015)
    y += 0.5 * norm(lp(rng.standard_normal(len(t)), 380) * np.exp(-t / 0.025))
    y = lp(y, 900)
    return space(rng, fade_out(y, 0.08), wet=0.1, dur=0.4, tau=0.06, bright=2000)


def s_crack(rng):
    """ice / wood cracks: a sharp snap, then a splintering train of crackles that thins out."""
    t = tt(0.4)
    y = np.zeros(len(t))
    place(y, burst(rng, 0.03, 1200, 9000, 0.004), 0, 1.0)
    place(y, modes(tt(0.12), [620, 1340, 2210], [1, 0.6, 0.4], [0.03, 0.02, 0.012], rng), 0, 0.5)
    at = 0.012
    while at < 0.33:
        g = 0.8 * np.exp(-at / 0.12) * rng.uniform(0.4, 1)
        place(y, burst(rng, 0.006, 1800, 10000, rng.uniform(0.0006, 0.002)), at, g)
        at += rng.exponential(0.012) + 0.003
    return space(rng, fade_out(y, 0.05), wet=0.14, dur=0.6, tau=0.1, bright=7000)


def s_splash(rng):
    """splash: a low plop, a spray of filtered noise, then bubbly droplets that scatter wide."""
    t = tt(0.9)
    plop = osc(150 + 450 * np.exp(-t / 0.02), t) * env_ad(t, 0.002, 0.05)
    spray = bp(rng.standard_normal(len(t)), 900, 7000) * env_ad(t, 0.01, 0.16)
    y = 0.8 * plop + 0.7 * norm(spray)
    drops = np.zeros(len(t))
    for _ in range(26):
        at = rng.uniform(0.04, 0.7)
        d = tt(rng.uniform(0.02, 0.05))
        f = rng.uniform(700, 2200) * (1 + 1.2 * d / d[-1])
        place(drops, osc(f, d) * env_ad(d, 0.002, 0.012), at, 0.35 * np.exp(-at / 0.35))
    st = space(rng, fade_out(y, 0.2), wet=0.2, dur=0.8, tau=0.18, bright=6000)
    dl = space(rng, drops, wet=0.25, dur=0.8, tau=0.18, bright=6000, pan=0.0)
    dl[:, 0] *= 1.0 + 0.35 * np.sin(np.arange(len(dl)) / SR * 23)  # droplets wander across the image
    dl[:, 1] *= 1.0 - 0.35 * np.sin(np.arange(len(dl)) / SR * 23)
    n = max(len(st), len(dl))
    return np.pad(st, ((0, n - len(st)), (0, 0))) + np.pad(dl, ((0, n - len(dl)), (0, 0)))


def s_rip(rng):
    """paper tears: rough, sputtering mid noise made of fast irregular grains, ending abruptly."""
    t = tt(0.45)
    grains = np.zeros(len(t))
    at = 0.0
    while at < 0.42:
        grains[int(at * SR)] += rng.uniform(0.3, 1.0)
        at += rng.uniform(0.0015, 0.007)
    rough = signal.fftconvolve(grains, np.exp(-tt(0.004) / 0.0008))[: len(t)]
    y = bp(rng.standard_normal(len(t)), 1000, 6500) * rough
    y += 0.3 * bp(rng.standard_normal(len(t)), 300, 1200) * rough
    shape = np.minimum(1, t / 0.03) * (0.7 + 0.3 * t / 0.45) * (t < 0.42)
    y = lp(y * shape, 9000)
    return space(rng, fade_out(norm(y), 0.03), wet=0.1, dur=0.4, tau=0.06, bright=7000, pan=0.15)


def s_tick(rng):
    """one clock tick: a tiny hard-wood/brass knock, 2.2 kHz modes, very short."""
    t = tt(0.05)
    y = modes(t, [2200, 4650, 7100], [1, 0.5, 0.25], [0.006, 0.004, 0.002], rng)
    place(y, burst(rng, 0.002, 3000, 12000, 0.0005), 0, 0.3)
    return space(rng, fade_out(y, 0.01), wet=0.08, dur=0.3, tau=0.05, bright=9000)


def s_buzz(rng):
    """wrong-answer buzzer: two detuned square-ish tones (~110 Hz), flat sustain, abrupt stop."""
    t = tt(0.45)
    y = np.zeros(len(t))
    for f in (110, 116.5):
        ph = 2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)
        for k in range(1, 30, 2):
            y += np.sin(k * ph) / k
    y = lp(np.tanh(1.4 * norm(y)), 2600)
    y *= np.minimum(1, t / 0.006) * (1 - 0.15 * t / 0.45)
    return space(rng, fade_out(y, 0.02), wet=0.08, dur=0.3, tau=0.05, bright=4000)


def s_sparkle(rng):
    """magic twinkle: a rising run of glassy tinks (pentatonic, ~1.5 → 5 kHz) with ping-pong echoes."""
    t = tt(0.9)
    y = np.zeros(len(t))
    scale = [0, 2, 4, 7, 9]
    for i in range(12):
        m = 90 + 12 * (i // 5) + scale[i % 5] + (0 if i < 10 else 3)
        f = 440 * 2 ** ((m - 69) / 12)
        d = tt(0.35)
        place(y, modes(d, [f, f * 2.01, f * 3.03], [1, 0.3, 0.1], [0.12, 0.06, 0.03], rng) * (1 - np.exp(-d / 0.001)),
              i * 0.045 + rng.uniform(0, 0.01), 0.55 + 0.45 * i / 11)
    y += 0.05 * hp(rng.standard_normal(len(t)), 7000) * env_ad(t, 0.3, 0.2)
    return space(rng, fade_out(y, 0.2), wet=0.25, dur=0.8, tau=0.25, bright=11000, pingpong=(0.09, 0.45, 0.25))


def s_boing(rng):
    """cartoon spring: a twangy tone (FM) whose pitch wobbles fast and settles upward."""
    t = tt(0.5)
    wob = 1 + 0.45 * np.exp(-t / 0.14) * np.sin(2 * np.pi * 13 * t)
    f = (180 + 70 * (1 - np.exp(-t / 0.15))) * wob
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph + 1.6 * np.exp(-t / 0.2) * np.sin(2 * ph)) * env_ad(t, 0.003, 0.22)
    return space(rng, fade_out(lp(y, 4000), 0.08), wet=0.12, dur=0.4, tau=0.08, bright=5000)


def s_knock(rng):
    """two knocks on a wooden door: low door-panel modes + a knuckle transient, 0.18 s apart."""
    y = np.zeros(int(0.45 * SR))
    for at, g in ((0.0, 1.0), (0.18, 0.85)):
        d = tt(0.22)
        k = modes(d, [115, 238, 395, 610], [1, 0.7, 0.4, 0.2], [0.06, 0.04, 0.025, 0.015], rng)
        k += 0.5 * norm(lp(rng.standard_normal(len(d)), 2500) * np.exp(-d / 0.004))
        place(y, k * (1 - np.exp(-d / 0.0005)), at, g)
    return space(rng, fade_out(norm(y), 0.06), wet=0.16, dur=0.5, tau=0.09, bright=3500)


def s_ring(rng):
    """small hand bell rung twice: brass partials (~1850 Hz) with a clapper rattle and a slight wobble."""
    y = np.zeros(int(0.8 * SR))
    f0 = 1850
    for at, g in ((0.0, 1.0), (0.3, 0.8)):
        d = tt(0.5)
        b = modes(d, f0 * np.array([1, 1.51, 2.36, 3.3]), [1, 0.5, 0.35, 0.15], [0.22, 0.14, 0.09, 0.05], rng)
        b *= (1 + 0.12 * np.sin(2 * np.pi * 7 * d)) * (1 - np.exp(-d / 0.0005))
        place(y, b, at, g)
        place(y, burst(rng, 0.004, 4000, 12000, 0.001), at + 0.035, 0.3 * g)  # clapper bounce
    return space(rng, fade_out(y, 0.15), wet=0.18, dur=0.7, tau=0.2, bright=9000, pan=0.1)


def s_coin(rng):
    """a coin lands and bounces: metallic inharmonic hits that get quicker and quieter."""
    y = np.zeros(int(0.5 * SR))
    for at, g in ((0.0, 1.0), (0.12, 0.6), (0.2, 0.42), (0.25, 0.3), (0.285, 0.2), (0.31, 0.12)):
        d = tt(0.25)
        c = modes(d, [3200, 5150, 7350, 9400], [1, 0.7, 0.45, 0.2], [0.09, 0.06, 0.04, 0.025], rng)
        place(y, c * (1 - np.exp(-d / 0.0004)), at, g)
    return space(rng, fade_out(y, 0.08), wet=0.15, dur=0.5, tau=0.12, bright=11000, pan=-0.1)


def s_gulp(rng):
    """comic swallow: a low rounded 'bloop' (pitch up 110 → 340 Hz) and a smaller second bloop."""
    y = np.zeros(int(0.25 * SR))
    for at, g, f0, f1, dur in ((0.0, 1.0, 110, 340, 0.12), (0.13, 0.5, 140, 300, 0.09)):
        d = tt(dur)
        f = f0 + (f1 - f0) * (d / dur) ** 0.7
        place(y, (osc(f, d) + 0.2 * osc(2 * f, d)) * np.sin(np.pi * d / dur) ** 0.8, at, g)
    return space(rng, fade_out(lp(y, 1500), 0.02), wet=0.08, dur=0.3, tau=0.05, bright=3000)


SOUNDS = {
    "boom": (s_boom, "big low hit under a title or rule reveal"),
    "stamp": (s_stamp, "a rubber stamp thumps onto paper on a desk (verdicts, 'approved', labels)"),
    "click": (s_click, "a small switch or flashlight button"),
    "whoosh": (s_whoosh, "something passes fast: a car, a throw, a fast exit"),
    "pop": (s_pop, "an object pops into view"),
    "ding": (s_ding, "an idea, a right answer, a success"),
    "thud": (s_thud, "a body or object lands on the ground"),
    "crack": (s_crack, "ice or wood cracks, something breaks"),
    "splash": (s_splash, "something falls into water"),
    "rip": (s_rip, "paper tears"),
    "tick": (s_tick, "one clock tick (repeat it for a countdown)"),
    "buzz": (s_buzz, "wrong answer, denied, fail"),
    "sparkle": (s_sparkle, "magic, a transformation, something shiny appears"),
    "boing": (s_boing, "a cartoon spring, a bounce, a jump"),
    "knock": (s_knock, "two knocks on a wooden door"),
    "ring": (s_ring, "a small hand bell rung twice (school, service, attention)"),
    "coin": (s_coin, "a coin lands, money, a reward"),
    "gulp": (s_gulp, "a comic nervous swallow"),
}


# designed length of each sound (seconds): the room tail is faded out so the file is at most ~1.2x this
LENGTHS = {"boom": 1.2, "stamp": 0.35, "click": 0.06, "whoosh": 0.55, "pop": 0.12, "ding": 0.9, "thud": 0.3,
           "crack": 0.4, "splash": 0.9, "rip": 0.45, "tick": 0.05, "buzz": 0.45, "sparkle": 0.9, "boing": 0.5,
           "knock": 0.45, "ring": 0.8, "coin": 0.5, "gulp": 0.25}


def sfx(name):
    """build one sound: high-pass 25 Hz, trim leading silence (hit at ~1 ms), cap the tail, fade, peak -1 dBFS."""
    if name not in SOUNDS:
        raise KeyError(f"unknown sound {name!r}; have {', '.join(SOUNDS)}")
    st = hp(np.asarray(SOUNDS[name][0](rng_for("sfx/" + name)), dtype=np.float64), 25)
    st = norm(st, 10 ** (-1 / 20))
    lvl = np.max(np.abs(st), axis=1)
    start = max(0, np.nonzero(lvl > 10 ** (-40 / 20))[0][0] - int(0.001 * SR))
    end = np.nonzero(lvl > 10 ** (-60 / 20))[0][-1] + 1
    nominal = LENGTHS.get(name, 1.0)
    st = st[start : min(end, start + int(1.2 * nominal * SR))]
    st[: int(0.0005 * SR)] *= np.linspace(0, 1, int(0.0005 * SR))[:, None]
    st = fade_out(st, 0.25 * len(st) / SR)
    return norm(st, 10 ** (-1 / 20)).astype(np.float32)


# ── music: instruments (mono note generators) ────────────────────────────────────────────────────
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def i_pizz(f, vel, rng, bright=1.0, decay=0.32):
    """plucked string: harmonics that die faster the higher they are."""
    t = tt(decay * 4)
    y = np.zeros(len(t))
    for k in range(1, 9):
        if k * f > 5000:
            break
        y += np.sin(2 * np.pi * k * f * t + rng.uniform(0, 6.28)) / k**1.4 * np.exp(-t / (decay / (1 + 0.8 * (k - 1) / bright)))
    return vel * y * (1 - np.exp(-t / 0.0025))


def i_marimba(f, vel, rng):
    """soft mallet bar: fundamental + 3.93x and 9.2x partials, quick upper decay."""
    t = tt(1.2)
    s = (220 / f) ** 0.3
    y = modes(t, [f, 3.93 * f, 9.2 * f], [1, 0.2, 0.04], [0.45 * s, 0.09 * s, 0.025 * s], rng)
    return vel * y * (1 - np.exp(-t / 0.002))


def i_felt(f, vel, rng, dur=2.0):
    """felt piano: muted harmonics, two slightly detuned strings, damped after `dur` seconds."""
    t = tt(dur + 0.6)
    y = np.zeros(len(t))
    for k in range(1, 7):
        if k * f > 4500:
            break
        tau = 2.0 * (262 / f) ** 0.4 / k**0.8
        for det in (-0.0005, 0.0005):
            y += np.sin(2 * np.pi * k * f * (1 + det) * t + rng.uniform(0, 6.28)) / k ** (2.2 - vel) * np.exp(-t / tau)
    damp = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.18))
    return vel * 0.5 * y * damp * (1 - np.exp(-t / 0.006))


def i_pad(f, vel, dur, rng):
    """soft pad: two detuned voices of a few harmonics, slow swell and release."""
    t = tt(dur + 1.0)
    y = np.zeros(len(t))
    for det in (-0.0035, 0.0035):
        for k, a in ((1, 1.0), (2, 0.3), (3, 0.1)):
            y += a * np.sin(2 * np.pi * k * f * (1 + det) * t + rng.uniform(0, 6.28))
    e = np.minimum(1, t / min(0.7, dur * 0.4)) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.35))
    return vel * 0.4 * y * e


def i_bass(f, vel, dur, rng, staccato=False):
    """round bass: sine + a little 2nd/3rd harmonic, soft attack."""
    t = tt(dur + 0.25)
    y = osc(f, t) + 0.3 * osc(2 * f, t) + 0.08 * osc(3 * f, t)
    e = (1 - np.exp(-t / 0.006)) * np.exp(-t / (0.22 if staccato else max(0.5, dur)))
    return vel * y * e * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.05))


def i_pulse(f, vel, rng):
    """low pulse for tension: odd harmonics, short soft decay."""
    t = tt(0.4)
    y = osc(f, t) + osc(3 * f, t) / 9 + osc(5 * f, t) / 25
    return vel * y * (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.11)


def i_softkick(vel, rng):
    t = tt(0.3)
    return vel * sub_kick(t, 100, 48, 0.025, 0.12, attack=0.004)


# ── music: arrangement ───────────────────────────────────────────────────────────────────────────
INTERVALS = {"maj": (0, 4, 7), "min": (0, 3, 7), "sus": (0, 5, 7)}


class Band:
    """a stereo buffer with humanised note placement."""

    def __init__(self, seconds, beat, rng):
        self.buf = np.zeros((int(round(seconds * SR)) + SR * 4, 2))
        self.beat, self.rng = beat, rng

    def add(self, x, at, pan=0.0, gain=1.0, jitter=0.004):
        at = max(0.0, at + self.rng.normal(0, jitter))
        g = gain * (1 + self.rng.normal(0, 0.06))
        gl, gr = pan_gains(np.clip(pan + self.rng.normal(0, 0.05), -1, 1))
        place(self.buf[:, 0], x, at, g * gl)
        place(self.buf[:, 1], x, at, g * gr)


def voice(chord, lo, n):
    """the n lowest chord tones at or above MIDI note `lo` (close voicing)."""
    root, q = chord
    return [m for m in range(lo, lo + 36) if (m - root) % 12 in INTERVALS[q]][:n]


def roll(band, inst, notes, at, spread, pans, gain):
    for i, m in enumerate(notes):
        band.add(inst(hz(m)), at + i * spread, pans[i % len(pans)], gain)


# playful: bouncy marimba arpeggios, pizz off-beat stabs, staccato bass, soft kick
def playful_bar(b, t0, nb, ch, rng):
    tones, root = voice(ch, 55, 4), voice(ch, 36, 1)[0]
    pats = [[0, 2, 1, 3, 0, 2, 1, 3], [0, 1, 2, 1, 3, 2, 1, 2], [0, -1, 2, 1, -1, 3, 2, 1], [0, 2, -1, 2, 1, 3, -1, 3]]
    pat = pats[rng.integers(len(pats))]
    e = b.beat / 2
    for i, s in enumerate(pat[: nb * 2]):
        if s >= 0:
            b.add(i_marimba(hz(tones[s]), 1.0, rng), t0 + i * e, 0.35 if i % 2 else -0.15, 0.55 if i % 4 == 0 else 0.42)
    for beat in (1.5, 3.5):
        if beat < nb:
            for m in tones[1:3]:
                b.add(i_pizz(hz(m), 1.0, rng, bright=0.8, decay=0.12), t0 + beat * b.beat, -0.4, 0.22)
    for beat, m in ((0, root), (2, root), (2.5, root + 7)):
        if beat < nb and (beat != 2.5 or rng.random() < 0.5):
            b.add(i_bass(hz(m), 0.8, b.beat * 0.9, rng, staccato=True), t0 + beat * b.beat, 0.0, 0.5)
    for beat in (0, 2):
        if beat < nb:
            b.add(i_softkick(1.0, rng), t0 + beat * b.beat, 0.0, 0.32, jitter=0.0)


def playful_final(b, t0, ch, ring):
    roll(b, lambda f: i_marimba(f, 1.0, b.rng), voice(ch, 55, 4) + [voice(ch, 67, 1)[0]], t0, 0.03, [-0.3, 0.3], 0.5)
    b.add(i_bass(hz(voice(ch, 36, 1)[0]), 0.8, ring * 0.8, b.rng), t0, 0.0, 0.55)
    for m in voice(ch, 52, 3):
        b.add(i_pad(hz(m), 0.6, ring * 0.5, b.rng), t0, 0.0, 0.18)
    b.add(i_softkick(1.0, b.rng), t0, 0.0, 0.32, jitter=0.0)


# warm: felt-piano chords, gentle broken figures, soft pad, legato bass
def warm_bar(b, t0, nb, ch, rng):
    tones, root = voice(ch, 53, 4), voice(ch, 38, 1)[0]
    dur = nb * b.beat
    roll(b, lambda f: i_felt(f, 0.5, rng, dur=min(2.0, dur)), tones, t0, 0.022, [-0.25, 0.1, 0.3], 0.5)
    v = rng.integers(3)
    figs = [[(2, tones[2]), (2, tones[3])], [(1, tones[1]), (2, tones[2]), (3, tones[3])], [(2.5, tones[1]), (3, tones[2]), (3.5, tones[3])]]
    for beat, m in figs[v]:
        if beat < nb:
            b.add(i_felt(hz(m), 0.35, rng, dur=b.beat * 1.5), t0 + beat * b.beat, 0.35, 0.3)
    for m in voice(ch, 50, 3):
        b.add(i_pad(hz(m), 0.6, dur, rng), t0, -0.2, 0.15)
    b.add(i_bass(hz(root), 0.7, min(2, nb) * b.beat * 0.95, rng), t0, 0.0, 0.45)
    if nb > 2:
        b.add(i_bass(hz(root + (7 if rng.random() < 0.4 else 0)), 0.7, (nb - 2) * b.beat * 0.95, rng), t0 + 2 * b.beat, 0.0, 0.42)


def warm_final(b, t0, ch, ring):
    roll(b, lambda f: i_felt(f, 0.5, b.rng, dur=ring), voice(ch, 53, 4) + [voice(ch, 65, 1)[0]], t0, 0.035, [-0.3, 0.3], 0.5)
    for m in voice(ch, 50, 3):
        b.add(i_pad(hz(m), 0.6, ring * 0.5, b.rng), t0, 0.0, 0.16)
    b.add(i_bass(hz(voice(ch, 38, 1)[0]), 0.7, ring * 0.8, b.rng), t0, 0.0, 0.5)


# tense: low 8th-note pulse, minor plucked ostinato, dark pad
def tense_bar(b, t0, nb, ch, rng):
    tones, root = voice(ch, 57, 4), voice(ch, 40, 1)[0]
    e = b.beat / 2
    for i in range(nb * 2):
        b.add(i_pulse(hz(root), 1.0, rng), t0 + i * e, 0.0, 0.6 if i % 4 == 0 else 0.42)
    if nb == 4 and rng.random() < 0.35:  # a pair of 16th pickups into the next bar
        b.add(i_pulse(hz(root), 1.0, rng), t0 + 3.75 * b.beat, 0.0, 0.36)
    pats = [[0, 1, 2, 1, 0, 1, 2, 1], [0, 2, 1, 2, 0, 2, 3, 2], [0, 1, 2, 3, 2, 1, 0, 1]]
    pat = pats[rng.integers(len(pats))]
    for i, s in enumerate(pat[: nb * 2]):
        b.add(i_pizz(hz(tones[s]), 1.0, rng, bright=0.5, decay=0.2), t0 + i * e, 0.4 if i % 2 else -0.4, 0.3)
    for m in voice(ch, 45, 3):
        b.add(i_pad(hz(m), 0.6, nb * b.beat, rng), t0, 0.0, 0.12)


def tense_final(b, t0, ch, ring):
    root = voice(ch, 40, 1)[0]
    b.add(i_bass(hz(root), 0.8, ring * 0.7, b.rng), t0, 0.0, 0.55)
    roll(b, lambda f: i_felt(f, 0.45, b.rng, dur=ring), voice(ch, 50, 4), t0, 0.03, [-0.3, 0.3], 0.45)
    for m in voice(ch, 45, 3):
        b.add(i_pad(hz(m), 0.6, ring * 0.5, b.rng), t0, 0.0, 0.14)


# sad: slow, sparse rolled minor chords, one answering note, very soft pad, long bass
def sad_bar(b, t0, nb, ch, rng):
    tones, root = voice(ch, 50, 4), voice(ch, 38, 1)[0]
    dur = nb * b.beat
    roll(b, lambda f: i_felt(f, 0.42, rng, dur=dur), tones, t0, 0.06, [-0.3, 0.0, 0.3], 0.48)
    if nb > 2 and rng.random() < 0.55:
        beat = 2 if rng.random() < 0.5 else 2.5
        b.add(i_felt(hz(voice(ch, tones[-1] + 1, 1)[0]), 0.3, rng, dur=b.beat * 1.5), t0 + beat * b.beat, 0.35, 0.26)
    for m in voice(ch, 45, 3):
        b.add(i_pad(hz(m), 0.6, dur, rng), t0, -0.2, 0.12)
    b.add(i_bass(hz(root), 0.6, dur * 0.95, rng), t0, 0.0, 0.42)


def sad_final(b, t0, ch, ring):
    roll(b, lambda f: i_felt(f, 0.4, b.rng, dur=ring), voice(ch, 50, 4), t0, 0.09, [-0.3, 0.0, 0.3], 0.48)
    for m in voice(ch, 45, 3):
        b.add(i_pad(hz(m), 0.6, ring * 0.5, b.rng), t0, 0.0, 0.12)
    b.add(i_bass(hz(voice(ch, 38, 1)[0]), 0.6, ring * 0.8, b.rng), t0, 0.0, 0.45)


# chords are (root pitch class 0-11, quality); progression bars loop; cadence = the chord of the last bar before the end
MOOD_SPECS = {
    "playful": dict(bpm=112, bar=playful_bar, final=playful_final, room=(0.16, 1.2, 0.3),  # C major
                    prog=[(0, "maj"), (7, "maj"), (9, "min"), (5, "maj"), (0, "maj"), (4, "min"), (5, "maj"), (7, "maj")],
                    cadence=(7, "maj"), tonic=(0, "maj")),
    "warm": dict(bpm=84, bar=warm_bar, final=warm_final, room=(0.22, 1.8, 0.5),  # F major
                 prog=[(5, "maj"), (9, "min"), (10, "maj"), (5, "maj"), (2, "min"), (10, "maj"), (0, "sus"), (0, "maj")],
                 cadence=(0, "maj"), tonic=(5, "maj")),
    "tense": dict(bpm=100, bar=tense_bar, final=tense_final, room=(0.18, 1.5, 0.4),  # A minor
                  prog=[(9, "min"), (5, "maj"), (2, "min"), (4, "maj")],
                  cadence=(4, "maj"), tonic=(9, "min")),
    "sad": dict(bpm=66, bar=sad_bar, final=sad_final, room=(0.26, 2.2, 0.6),  # D minor
                prog=[(2, "min"), (10, "maj"), (5, "maj"), (0, "maj"), (7, "min"), (2, "min"), (10, "maj"), (9, "maj")],
                cadence=(9, "maj"), tonic=(2, "min")),
}

MOODS = {
    "playful": "bouncy marimba arpeggios + pizzicato stabs + soft staccato bass, C major, ~112 bpm",
    "warm": "gentle felt-piano chords + soft pad + light legato bass, F major, ~84 bpm",
    "tense": "low 8th-note pulse + minor plucked ostinato + dark pad, A minor, ~100 bpm",
    "sad": "slow, sparse rolled minor chords + very soft pad + long bass, D minor, ~66 bpm",
}


def layout(seconds, beat):
    """plan the bars: returns (beat, [bar beat-counts], ring seconds) so bars + ring == seconds exactly.

    Prefer whole bars with a 2.4 s ring, stretching the tempo by at most 7 %; otherwise keep the tempo and end
    on a beat (the last bar may be short), with a ring of 1.8 s to 1.8 s + one beat."""
    bar = 4 * beat
    n = int(round((seconds - 2.4) / bar))
    if n >= 1 and 0.93 <= (seconds - 2.4) / (n * bar) <= 1.07:
        return beat * (seconds - 2.4) / (n * bar), [4] * n, 2.4
    nb = max(0, int((seconds - 1.8) / beat))
    bars = [4] * (nb // 4) + ([nb % 4] if nb % 4 else [])
    return beat, bars, seconds - nb * beat


def level_bed(st, rms_db=-20.0, peak_db=-3.0):
    """scale to the RMS target, then a smooth peak limiter so peaks stay under peak_db."""
    thr = 10 ** (peak_db / 20) * 0.97
    for _ in range(4):
        st = st * 10 ** (rms_db / 20) / np.sqrt(np.mean(st**2))
        env = maximum_filter1d(np.max(np.abs(st), axis=1), int(0.01 * SR))
        g = np.minimum(1.0, thr / np.maximum(env, 1e-9))
        g = np.minimum(g, lp(g, 30, order=1))  # smooth gain changes (never above the hard value)
        st = st * g[:, None]
    return st * min(1.0, thr / np.max(np.abs(st)))


def music(mood, seconds, bpm=None, seed=0):
    """a bed of exactly `seconds` length: seeded chord loop, cadence, ring-out and fade to silence."""
    if mood not in MOOD_SPECS:
        raise KeyError(f"unknown mood {mood!r}; have {', '.join(MOOD_SPECS)}")
    seconds = float(seconds)
    if not 3.0 <= seconds <= 600.0:
        raise ValueError("seconds must be between 3 and 600 (designed for 5 to 180)")
    spec = MOOD_SPECS[mood]
    rng = rng_for(f"music/{mood}/{int(seed)}")
    beat, bars, ring = layout(seconds, 60.0 / float(bpm or spec["bpm"]))
    band = Band(seconds, beat, rng)
    t, prog = 0.0, spec["prog"]
    for i, nb in enumerate(bars):
        last = i == len(bars) - 1 or (i == len(bars) - 2 and bars[-1] < 2)  # the cadence lasts at least 2 beats
        chord = spec["cadence"] if last else prog[i % len(prog)]
        spec["bar"](band, t, nb, chord, rng)
        t += nb * beat
    spec["final"](band, t, spec["tonic"], ring)
    # room, then a gentle presence dip (1.5–4 kHz) to leave space for the voice, then gentle top roll-off
    wet, ir_dur, tau = spec["room"]
    irL, irR = room_ir(rng, ir_dur, tau, 4500)
    dry = band.buf
    st = dry + wet * np.stack([signal.fftconvolve(dry[:, 0], irL)[: len(dry)], signal.fftconvolve(dry[:, 1], irR)[: len(dry)]], axis=1)
    st = hp(st, 35)
    st = lp(st - 0.3 * bp(st, 1500, 4000), 7000, order=2)
    st = st[: int(round(seconds * SR))]
    # the master fade ends 40 ms before the end; the final samples are silence
    fade = min(1.2, ring * 0.6)
    tv = np.arange(len(st)) / SR
    end = seconds - 0.04
    g = np.clip((end - tv) / fade, 0, 1)
    st = st * (0.5 - 0.5 * np.cos(np.pi * g))[:, None]
    return level_bed(st).astype(np.float32)


# ── io + CLI ─────────────────────────────────────────────────────────────────────────────────────
def write_wav(path, st):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(path), SR, np.round(np.clip(np.asarray(st, dtype=np.float64), -1, 1) * 32767).astype(np.int16))


def main(argv=None):
    ap = argparse.ArgumentParser(description="code-made sound effects and music beds")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("sfx", help="write every sound + INDEX.md")
    a.add_argument("out_dir")
    m = sub.add_parser("music", help="write one music bed")
    m.add_argument("mood", choices=list(MOODS))
    m.add_argument("seconds", type=float)
    m.add_argument("out")
    m.add_argument("--bpm", type=float, default=None)
    m.add_argument("--seed", type=int, default=0)
    sub.add_parser("list", help="print sounds and moods")
    args = ap.parse_args(argv)

    if args.cmd == "list":
        print("sounds:")
        for n, (_, use) in SOUNDS.items():
            print(f"  {n:<9} {use}")
        print("moods:")
        for n, d in MOODS.items():
            print(f"  {n:<9} {d}")
    elif args.cmd == "sfx":
        out = Path(args.out_dir)
        rows = []
        for n, (_, use) in SOUNDS.items():
            st = sfx(n)
            write_wav(out / f"{n}.wav", st)
            rows.append(f"| `{n}` | {len(st) / SR:.2f} s | {use} |")
        (out / "INDEX.md").write_text(
            "# Sound effects (generated by sounds.py, do not edit by hand)\n\n"
            "48 kHz stereo 16-bit, fixed seeds, peak -1 dBFS, hit within the first few ms.\n\n"
            "| name | length | use it for |\n|---|---|---|\n" + "\n".join(rows) + "\n"
        )
        print(f"wrote {len(rows)} sounds → {out}")
    elif args.cmd == "music":
        st = music(args.mood, args.seconds, bpm=args.bpm, seed=args.seed)
        write_wav(args.out, st)
        print(f"wrote {args.mood} bed, {len(st) / SR:.3f} s → {args.out}")


if __name__ == "__main__":
    main(sys.argv[1:])
