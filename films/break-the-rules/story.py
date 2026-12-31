"""Break the Rules: a music video (the user's own song goes in audio/music.mp3). No narration.

This 4-second test has no words: one placeholder line gives the timing module a start, and TAIL makes the film
exactly 4 seconds long. Shots are cued in seconds in shots.py.
"""
TAKES = [["Go"]]
SAY = {}
KEEP = set()
WPM = 250
TAIL = 3.5              # 0.5 s (the placeholder word) + 3.5 s = 4.0 s
LINES = [line for take in TAKES for line in take]
