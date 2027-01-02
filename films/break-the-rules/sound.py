"""The film's sound (read by tools/py/mix.py). audio/music.mp3 is the user's song (16.8 s clip)."""
MUSIC = None              # the song file in audio/music.mp3 is used
MUSIC_UNDER = 0           # no narration: the song is the sound


def cues(T):
    """(sound, time, peak dBFS). A few hits under the song, on the impacts."""
    return [
        ("boom", T(1, 3), -16),     # break: Jay's anger
        ("boom", T(5, 2), -15),     # getting wrecked: the commander
        ("boom", T(6, 3), -16),     # the squad breaks
        ("boom", T(7, 3), -14),     # break: the last hit
    ]
