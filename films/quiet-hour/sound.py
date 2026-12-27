"""The Quiet Hour: the sound (read by tools/py/mix.py). T(line, word) is that word's start time in seconds."""
MUSIC = "playful"         # playful | warm | tense | sad (made in code), or None. audio/music.mp3 replaces it.
MUSIC_UNDER = 18          # dB under the voice


def cues(T):
    """(sound, time, peak dBFS). Sounds: assets/sfx/INDEX.md. Only on moments the picture shows; about one per 3 s."""
    return [
        ("pop", T(0, 7) + 0.05, -10),        # QUIET HOUR appears on the sign
        ("tick", T(1, 3), -12),              # the clock
        ("pop", T(1, 8), -11),               # the ear
        ("stamp", T(2, 9), -9),              # 1 WEEK
        ("whoosh", T(3, 2), -10),            # the sneeze
        ("pop", T(4, 3), -12),               # Tuesday circled
        ("buzz", T(11, 3), -13),             # the speaker muted
        ("ding", T(15, 1), -12),             # judge: the mayor
        ("stamp", T(17, 0) + 0.05, -8),      # SHARP.
        ("tick", T(21, 5), -12),             # the clock again
        ("pop", T(23, 3), -11),              # SOUND circled
        ("ding", T(24, 2), -10),             # the idea: paper
        ("tick", T(25, 0), -10),             # 3:30
        ("pop", T(28, 0), -12),              # HELLO card
        ("pop", T(30, 0), -12),              # the truck card
        ("sparkle", T(38, 0), -9),           # WINNER
        ("ring", T(39, 3), -11),             # the truck sings again
    ]
