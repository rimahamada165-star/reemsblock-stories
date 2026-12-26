"""One Word: the sound (read by tools/py/mix.py).

The author's version used a generated music track; drop your own as films/one-word/audio/music.mp3 and it replaces
the code-made bed. Effects sit on narrated words: T(line, word) is that word's start time in seconds.
"""
MUSIC = "warm"            # playful | warm | tense | sad (made in code), or None
MUSIC_UNDER = 18          # dB under the voice. 13 was a bit too loud.


def cues(T):
    c = [
        ("boom", T(1, 0) - 0.03, -7),        # "One." the rule lands
        ("whoosh", T(4, 5) - 0.35, -9),      # the taxi passes
        ("stamp", T(7, 3) + 0.1, -6),        # the Word Office stamps "counts"
        ("stamp", T(34, 0) + 0.03, -6),      # "Stamp." on the dictionary page
    ]
    # flashlight clicks in the early street scene only; the closing blink sequence stays clean
    c += [("click", t, -12) for t in (T(11, 0) + 0.15, T(11, 0) + 0.85)]
    a, b = T(12, 0), T(12, 3)
    c += [("click", a + (b - a) * i / 3 + 0.03, -12) for i in range(3)]
    return c
