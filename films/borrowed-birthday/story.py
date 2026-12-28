"""Borrowed Birthday: the script, as approved by the user on 2026-12-28 (202 words, about 49 s).
The narrator is Reem, Noor's little sister (never named aloud). Lina is the cousin.

TAKES groups the caption lines into narration takes (one breath each). Shots, effects and sounds are cued by caption
LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["In this town, you only get a birthday every four years."],                            # 0
    ["You see, the whole town has one cake oven.", "And it's very, very small."],          # 1, 2
    ["My dad turned forty last year.", "Officially, he's ten."],                           # 3, 4
    ["Grandma's candles are counted by the mayor.",                                        # 5
     "One candle.", "One wish.", "No blowing twice."],                                     # 6, 7, 8
    ["Singing needs a permit.", "Balloons need two."],                                     # 9, 10
    ["My little cousin Lina turns six today.", "But it isn't her year.",                   # 11, 12
     "Her next birthday is when she's eight."],                                            # 13
    ["She already wrote her wish list.", "It has one line.", "A party."],                  # 14, 15, 16
    ["Then Noor read the rule book again.",                                                # 17
     "It says you get one birthday every four years.",                                     # 18
     "It says nothing about keeping it."],                                                 # 19
    ["So we borrowed."],                                                                    # 20
    ["Dad gave his candle.", "Grandma gave hers, and her song.",                           # 21, 22
     "Noor gave hers, and her balloon.", "I gave mine, and my cake."],                     # 23, 24
    ["The guards gave theirs.", "And their party hats."],                                  # 25, 26
    ["Then the mayor showed up.", "He looked at the cake.", "He looked at Lina."],         # 27, 28, 29
    ["He took out his own candle."],                                                        # 30
    ["Six candles.", "And one to grow on."],                                               # 31, 32
    ["Lina wished on every one.", "She still won't tell me what for."],                    # 33, 34
    ["Now nobody in town waits four years.", "We just borrow."],                           # 35, 36
    ["And Dad?", "He gave his birthday away.", "So officially, he's still ten."],          # 37, 38, 39
]
SAY = {}
KEEP = {"Noor", "Lina", "Grandma", "Dad"}
WPM = 250
LINES = [line for take in TAKES for line in take]

if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words, about", round(len(words) / WPM * 60, 1), "s")
