"""The script of the starter film (10 seconds). Copy this folder with:  node tools/new-film.mjs <your-film>

TAKES groups the caption lines into narration takes (a take is one breath of the read). Everything else in the film
is cued by caption LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["In this town, you have to shout your name to cross the road."],        # line 0
    ["You see, the cars can't see us.", "They can only hear."],              # lines 1, 2
    ["My name is Sam.", "Easy."],                                            # lines 3, 4
    ["My neighbour's name is Bartholomew Featherstonehaugh.", "He's still on that side."],   # lines 5, 6
]
SAY = {"Featherstonehaugh": "Fanshaw"}     # how the voice should say a word; the caption keeps the script's spelling
KEEP = {"Sam", "Bartholomew", "Featherstonehaugh"}       # captions are lower case except these (and "I")
WPM = 250                                  # pace used to estimate timing until there is a narration
LINES = [line for take in TAKES for line in take]

if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words, about", round(len(words) / WPM * 60, 1), "s")
