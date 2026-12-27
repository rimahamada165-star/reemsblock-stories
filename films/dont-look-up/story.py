"""Don't Look Up: the script, as approved by the user on 2026-12-26 (217 words, about 52 s).

TAKES groups the caption lines into narration takes (one breath each). Shots, effects and sounds are cued by caption
LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["In this town, nobody is allowed to look up."],                                        # 0
    ["You see, the sky belongs to the mayor.", "Only he gets to look at it.",              # 1, 2
     "All day, from his gold balcony."],                                                    # 3
    ["My uncle has never seen a bird.", "He's heard four hundred."],                       # 4, 5
    ["My cousin walked into the same lamppost twice.", "Same day."],                       # 6, 7
    ["Grandma checks for rain with a bucket.", "It's never wrong."],                       # 8, 9
    ["Guards in yellow hats check every chin.", "Too high, and it's a fine.",              # 10, 11
     "Five dollars a degree."],                                                             # 12
    ["Grandpa fishes at night.", "He says the sea sparkles.", "Nobody asks why."],         # 13, 14, 15
    ["My little sister Mia wants one thing.", "To wish on a real star."],                  # 16, 17
    ["On Friday, she goes into hospital.", "Mia says wishes have to come first."],         # 18, 19
    ["But you can't wish on a star you can't see.",                                         # 20
     "And one look costs more than our house."],                                            # 21
    ["Then I remembered Grandpa's sea."],                                                   # 22
    ["The rule says no looking up.", "It says nothing about down."],                       # 23, 24
    ["Thursday night.", "Blanket.", "Pier.", "Flashlight off."],                           # 25, 26, 27, 28
    ["We lay on our bellies.", "Chins down.", "Way down."],                                # 29, 30, 31
    ["The water went flat.", "And there they were.", "Millions."],                         # 32, 33, 34
    ["Mia picked one.", "Squeezed her eyes shut.", "Wished.", "She won't tell me what."],  # 35, 36, 37, 38
    ["Now the whole town fishes at night.", "Nobody catches anything.",                    # 39, 40
     "Nobody's trying to."],                                                                # 41
    ["Friday went fine."],                                                                  # 42
    ["And the mayor?", "He still looks up all day.", "He's never once looked down."],      # 43, 44, 45
]
SAY = {}
KEEP = {"Mia", "Friday", "Thursday", "Grandma", "Grandpa"}
WPM = 250
LINES = [line for take in TAKES for line in take]

if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words, about", round(len(words) / WPM * 60, 1), "s")
