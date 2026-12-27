"""The Quiet Hour: the script, as approved by the user on 2026-12-27 (212 words, about 51 s).

TAKES groups the caption lines into narration takes (one breath each). Shots, effects and sounds are cued by caption
LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["In this town, from three to four, nobody makes a sound."],                            # 0
    ["You see, the clock on the town hall listens.",                                       # 1
     "One peep, and your voice is gone for a week."],                                      # 2
    ["My dad sneezed at three fifteen.", "He mimed until Tuesday.",                        # 3, 4
     "Now he claps with jazz hands."],                                                      # 5
    ["Grandma's cat wears tiny socks.", "For the tiles."],                                 # 6, 7
    ["The guards wear slippers.", "Fluffy ones."],                                         # 8, 9
    ["The ice cream truck still comes at three.", "It just can't play its song.",          # 10, 11
     "Nobody knows when to run."],                                                          # 12
    ["My big sister Noor has one dream.", "To win the town's Best Idea prize."],           # 13, 14
    ["The judge is the mayor.",                                                             # 15
     "And this year, he put the speeches at three thirty.", "Sharp."],                     # 16, 17
    ["Noor practised for a month.", "Out loud.", "In the bathroom."],                      # 18, 19, 20
    ["But you can't give a speech without a voice."],                                      # 21
    ["Then Noor read the rule again.", "It says no sound.",                                # 22, 23
     "Paper doesn't make a sound."],                                                        # 24
    ["Three thirty.", "Stage.", "Cards."],                                                 # 25, 26, 27
    ["Hello.", "My idea.", "Let the ice cream truck sing."],                               # 28, 29, 30
    ["The crowd laughed.", "Silently.", "Shoulders only."],                                # 31, 32, 33
    ["Thank you.", "Then a thousand jazz hands."],                                         # 34, 35
    ["The mayor read the cards twice.", "He held up one of his own.", "Winner."],          # 36, 37, 38
    ["Now the truck plays its song at one minute past four.",                              # 39
     "Every kid in town is already running."],                                             # 40
    ["And Dad?", "He still claps with jazz hands.", "He says it's louder."],               # 41, 42, 43
]
SAY = {}
KEEP = {"Noor", "Tuesday", "Grandma", "Dad"}
WPM = 250
LINES = [line for take in TAKES for line in take]

if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words, about", round(len(words) / WPM * 60, 1), "s")
