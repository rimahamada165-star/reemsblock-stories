"""Grandma's Secret: the script, as approved by the user on 2026-12-29.
Told with dialogue. The narrator is Reem's little brother (never named aloud, a guy's voice). Reem is the white-hijab
girl. Grandma is Huda. The baker has one line.

TAKES groups the caption lines into takes; every take has ONE speaker (SPEAKERS, same order). Shots, effects and
sounds are cued by caption LINE number (counting every line of every take from 0) and word number within that line.
"""
TAKES = [
    ["My grandma has been lying to us for eleven years."],                                    # 0  narrator
    ["Her cookies come from a box."],                                                          # 1  reem
    ["Reem found the proof in the recycling."],                                                # 2  narrator
    ["\"Granny Bea's Bakery.\"", "Our grandma's name is Huda."],                               # 3, 4  reem
    ["So we planned a stakeout."],                                                             # 5  narrator
    ["Walkie-talkies?"],                                                                       # 6  reem
    ["Check."],                                                                                # 7  narrator
    ["Fake mustaches?"],                                                                       # 8  reem
    ["Why?"],                                                                                  # 9  narrator
    ["Check."],                                                                                # 10 reem
    ["Sunday.", "Cookie day.", "Grandma said she was going out for flour."],                   # 11, 12, 13 narrator
    ["We followed her.", "Behind a bush.", "Behind a mailbox.", "Behind a very confused dog."],  # 14-17 narrator
    ["She walked straight into the bakery."],                                                  # 18 narrator
    ["Gotcha!"],                                                                               # 19 reem
    ["Ahh!", "Who are you?"],                                                                  # 20, 21 grandma
    ["It's us.", "Mustaches."],                                                                # 22, 23 reem
    ["Same as always, Huda?"],                                                                 # 24 baker
    ["Grandma sat down on the bench outside."],                                                # 25 narrator
    ["I can't cook.", "I never could.", "I once burned water."],                               # 26, 27, 28 grandma
    ["But you two loved those cookies so much.", "And I loved watching you love them."],      # 29, 30 grandma
    ["Reem took off her mustache."],                                                           # 31 narrator
    ["Then let's make our own."],                                                              # 32 reem
    ["It took four tries."],                                                                   # 33 narrator
    ["The first batch was black.", "The second batch was soup.",                              # 34, 35
     "The third batch set off the fire alarm."],                                               # 36 narrator
    ["The fourth batch was...", "still pretty bad."],                                          # 37, 38 narrator
    ["Best cookies I ever ate."],                                                              # 39 grandma
    ["Now it really is a secret family recipe."],                                              # 40 narrator
    ["Step one:", "buy the box.", "Just in case."],                                            # 41, 42, 43 reem
]
SPEAKERS = ["narrator", "reem", "narrator", "reem", "narrator", "reem", "narrator", "reem", "narrator", "reem",
            "narrator", "narrator", "narrator", "reem", "grandma", "reem", "baker", "narrator", "grandma", "grandma",
            "narrator", "reem", "narrator", "narrator", "narrator", "grandma", "narrator", "reem"]
# who says each caption LINE (flattened), for talking mouths and caption colours
LINE_SPEAKER = [s for take, s in zip(TAKES, SPEAKERS) for _ in take]
# Kokoro voices (free, local). The narrator is a guy's voice (user note 2026-12-29).
# Grandma: af_heart (Reem's voice) a little lower and slower; the narrator (Sami): am_fenrir. Both chosen by the user
# from samples on 2026-12-30 (af_sarah and am_eric sounded robotic). Grandma's gasp is spoken "Oh!" (picked from six
# samples; the caption stays "Ahh!"), her take 14 generated at speed 1.1. Their takes were spliced into vo.wav on
# their own; Reem's and the baker's audio is unchanged.
VOICES = {"narrator": "am_fenrir", "reem": "af_heart", "grandma": "af_heart", "baker": "am_michael"}
# tape speed-up per speaker (raises pitch with speed; below 1 lowers it) and Kokoro generation speed
TAPE = {"narrator": 1.2, "reem": 1.12, "grandma": 1.0, "baker": 1.06}
GEN = {"narrator": 0.95, "reem": 1.05, "grandma": 1.0, "baker": 1.02}
SAY = {"Huda": "Hooda", "Ahh": "Oh"}
KEEP = {"Reem", "Huda", "Bea's"}
WPM = 230
LINES = [line for take in TAKES for line in take]
assert len(SPEAKERS) == len(TAKES), (len(SPEAKERS), len(TAKES))

if __name__ == "__main__":
    words = " ".join(LINES).split()
    print(len(LINES), "lines,", len(words), "words, about", round(len(words) / WPM * 60, 1), "s")
    for i, (l, s) in enumerate(zip(LINES, LINE_SPEAKER)):
        print(f"{i:2} {s:9} {l}")
