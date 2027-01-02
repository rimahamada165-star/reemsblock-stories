"""The film's sound (read by tools/py/mix.py). audio/music.mp3 is the user's song (the trend cut of the chorus)."""
MUSIC = None              # the song file in audio/music.mp3 is used
MUSIC_UNDER = 0           # no narration: the song is the sound


def cues(T):
    """(sound, time, peak dBFS). Only two hits, under the song, on the two "break"s."""
    return [
        ("boom", T(1, 3), -16),
        ("boom", T(3, 3), -14),
    ]
