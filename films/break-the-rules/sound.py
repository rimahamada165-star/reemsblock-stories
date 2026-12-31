"""The film's sound (read by tools/py/mix.py). The user's song goes in audio/music.mp3 and replaces the mood."""
MUSIC = "tense"           # placeholder bed for the test until the song arrives
MUSIC_UNDER = 6           # no narration: the music is the main sound


def cues(T):
    """(sound, time, peak dBFS), in seconds for this test."""
    return [
        ("boom", 0.02, -6),        # the standoff
        ("thud", 0.85, -9),        # the squad stomps
        ("thud", 1.15, -10),
        ("pop", 1.86, -10),        # the anger mark
        ("sparkle", 2.2, -12),     # star eyes
        ("gulp", 2.95, -10),       # the commander sweats
        ("whoosh", 3.2, -8),       # the charge
        ("boom", 3.25, -7),
    ]
