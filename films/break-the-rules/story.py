"""Break the Rules: a music video to the chorus of the user's song (audio/music.mp3, the trend cut: the line sung
twice, 7.8 s). There is no narration: words.json holds the SUNG words' times (measured from the clip), so every cut
is cued on a sung word with T(line, word). Captions are off (the lyrics are the song's).
"""
TAKES = [
    ["I don't wanna go to school,", "I just wanna break the rules"],        # lines 0, 1
    ["I don't wanna go to school,", "I just wanna break the rules"],        # lines 2, 3
]
SAY = {}
KEEP = {"I"}
WPM = 250
TAIL = 0.06             # the clip ends 0.06 s after the last "rules"
LINES = [line for take in TAKES for line in take]
