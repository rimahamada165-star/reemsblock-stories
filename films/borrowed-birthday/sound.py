"""Borrowed Birthday: the sound (read by tools/py/mix.py). T(line, word) is that word's start time in seconds."""
MUSIC = "warm"            # playful | warm | tense | sad (made in code), or None. audio/music.mp3 replaces it.
MUSIC_UNDER = 18          # dB under the voice


def cues(T):
    """(sound, time, peak dBFS). Sounds: assets/sfx/INDEX.md. Only on moments the picture shows; about one per 3 s."""
    return [
        ("pop", T(0, 7) + 0.05, -10),        # BIRTHDAYS sign
        ("ding", T(1, 7), -12),              # the tiny oven
        ("stamp", T(4, 2), -9),              # OFFICIALLY: 10
        ("tick", T(6, 0), -12),              # one candle
        ("stamp", T(9, 3), -9),              # APPROVED
        ("stamp", T(12, 2), -9),             # NOT THIS YEAR
        ("pop", T(16, 0) + 0.05, -10),       # A PARTY.
        ("pop", T(19, 4), -11),              # GET circled
        ("ding", T(20, 0), -10),             # the idea
        ("pop", T(24, 5), -12),              # four candles
        ("pop", T(26, 0), -12),              # party hats
        ("whoosh", T(27, 3), -11),           # the mayor walks in
        ("pop", T(30, 3), -11),              # his candle
        ("sparkle", T(32, 3), -9),           # one to grow on
        ("stamp", T(39, 0) + 0.1, -11),      # officially 10, still
    ]
