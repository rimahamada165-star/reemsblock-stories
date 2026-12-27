"""Don't Look Up: the sound (read by tools/py/mix.py). T(line, word) is that word's start time in seconds."""
MUSIC = "warm"            # playful | warm | tense | sad (made in code), or None. audio/music.mp3 replaces it.
MUSIC_UNDER = 18          # dB under the voice


def cues(T):
    """(sound, time, peak dBFS). Sounds: assets/sfx/INDEX.md. Only on moments the picture shows; about one per 3 s."""
    return [
        ("pop", T(0, 7), -10),               # NO LOOKING UP appears on the sign
        ("pop", T(5, 2), -12),               # 400
        ("thud", T(6, 3), -9),               # BONK
        ("thud", T(6, 7), -8),               # BONK again
        ("buzz", T(11, 0) + 0.05, -13),      # caught: chin too high
        ("stamp", T(11, 4) + 0.15, -10),     # the fine ticket total
        ("sparkle", T(14, 4), -14),          # the sea sparkles
        ("pop", T(18, 1), -12),              # Friday circled
        ("coin", T(21, 3), -12),             # $450
        ("ding", T(22, 1), -12),             # the idea: Grandpa's sea
        ("pop", T(24, 4), -11),              # DOWN?
        ("click", T(28, 1), -8),             # flashlight off
        ("sparkle", T(33, 3), -10),          # there they were
        ("pop", T(40, 1), -12),              # FISH CAUGHT: 0
    ]
