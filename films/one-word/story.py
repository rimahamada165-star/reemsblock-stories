"""One Word: the script.

TAKES groups the caption lines into narration takes (a take is read as one breath). Shots, captions and sounds are
cued by caption LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["In this world, everybody gets to say one word.", "One.", "In their whole life."],
    ["You see, the second it leaves your mouth, your voice is gone for good."],
    ["My uncle used his on taxi.", "It didn't even stop."],
    ["My little brother sneezed.", "The Word Office ruled that achoo counts.", "He's four."],
    ["I'm eleven, and I've been saving mine."],
    ["My best friend Finn lives across the street."],
    ["Every night, we blink flashlights.", "Three blinks means best friends."],
    ["Then Finn's family got a boat ticket.", "Across the ocean.", "Tomorrow."],
    ["And I had one word to say goodbye."],
    ["Bye was too small.", "Stay wasn't fair."],
    ["So I did something nobody does.", "I read the rule book."],
    ["Page two twelve.", "A word is anything printed in the town dictionary."],
    ["Page two thirteen.", "Anyone can add one.", "For two dollars."],
    ["I had two dollars.", "And one night."],
    ["The next morning, on the dock, I took the biggest breath of my life."],
    ["And I said my word."],
    ["Finn you're my best friend I'll blink every night please don't forget me!"],
    ["The man from the Word Office checked the dictionary."],
    ["And there it was.", "Between finish and fire.", "Stamp."],
    ["Finn didn't say anything.", "He's saving his."],
    ["He just held up his flashlight.", "Blink. Blink. Blink."],
    ["I'll never talk again.", "I don't mind."],
    ["Everybody gets one word.", "I just made sure mine was long enough."],
]
SAY = {"achoo": "ah-choo"}                         # spelled this way for the voice only; the caption keeps "achoo"
KEEP = {"Finn", "Finn's", "Word", "Office"}        # captions are lower case except these (and "I")
WPM = 250                                          # pace used to estimate timing before there is a narration
LINES = [line for take in TAKES for line in take]


def caption(w, text):
    """Line 30 is the one long word: its captions run on with hyphens, and the last one shouts."""
    if w["line"] == 30:
        return text + ("!" if w["word"].endswith("!") else "-")
    return text


if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words")
