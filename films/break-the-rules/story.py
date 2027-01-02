"""Break the Rules: a music video to the user's song (audio/music.mp3: the clip at 1:44.5-2:01.3 of the track, 16.8 s,
chosen by the user). There is no narration: words.json holds the SUNG words' times (measured from the clip with
faster-whisper, misheard words respelled), so every cut is cued on a sung word with T(line, word). Captions are off
(the lyrics are the song's).
"""
TAKES = [
    ["I don't wanna go to school,", "I just wanna break the rules"],                 # lines 0, 1
    ["Boys and girls across the world,", "put it on our Johnson shoes"],             # lines 2, 3
    ["Going to the discotheque,", "getting high, getting wrecked"],                  # lines 4, 5 (as timed: 4 + 4 words)
    ["I don't wanna go to school,", "I just wanna break the rules"],                 # lines 6, 7
]
SAY = {}
KEEP = {"I"}
WPM = 250
TAIL = 0.34             # the clip ends 0.34 s after the last "rules"
LINES = [line for take in TAKES for line in take]
