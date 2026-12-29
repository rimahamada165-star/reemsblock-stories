"""The film's sound (read by tools/py/mix.py). T(line, word) is that word's start time in seconds."""
MUSIC = "playful"         # playful | warm | tense | sad (made in code), or None. audio/music.mp3 replaces it.
MUSIC_UNDER = 18          # dB under the voice


def cues(T):
    """(sound, time, peak dBFS). Sounds: assets/sfx/INDEX.md. Only on moments the picture shows; about one per 3 s."""
    return [
        ("pop", T(0, 6), -10),              # the rule appears on the sign
        ("whoosh", T(1, 3) - 0.1, -9),      # the car passes
        ("boing", T(4, 0) - 0.05, -13),     # "Easy."
        ("thud", T(6, 0) + 0.35, -9),       # the long name falls
    ]
