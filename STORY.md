# The story: how these shorts are written

The picture is simple on purpose. The script does the work: one impossible rule, taken completely seriously by a kid
who cares about one person. This file is the pattern behind the shorts in this style that travel furthest. Use it as
a way of thinking, and write your own world every time.

## The shape
| Part | Share | What happens |
|---|---|---|
| **1 · The hook** | line 1 | A hook that is NOT "In this town…" (user note 2026-12-29): a confession, a line of dialogue, a strange moment. The impossible rule or problem can come in line 2 or 3 |
| **2 · The mechanic** | line 2 | begins **"You see,"** and says how the rule works. After this line nobody needs anything explained |
| **3 · The world tour** | to about 30 % | a fast run of gags showing how people live with the rule. Usually three, usually family ("My uncle…", "My little brother…"), each closed by a deadpan aside ("It didn't even stop.", "He's four.") |
| **4 · The narrator and one person** | to about 45 % | first person, a kid. One friend, sibling or stranger they care about. A deadline arrives ("Tomorrow.") |
| **5 · The problem and the loophole** | to about 65 % | the rule makes the obvious fix impossible. The way out comes from **reading the world's own rule literally** ("A word is anything printed in the town dictionary.") |
| **6 · The doing** | to about 85 % | sentences shrink to one to three words. Sound words carry the beats: Stamp. Crack. Click. Splash |
| **7 · The world after** | to about 95 % | often begins "Now…" or shows the answer without words |
| **8 · The button** | last line | a callback to a detail planted in the first third, turned around ("I just made sure mine was long enough.") |

Most endings are warm. A creepy last line works when the whole short earns it.

## The lines
- **4 to 10 words a sentence.** Many fragments. One idea per line, because each line becomes one or two pictures.
- **Every line names something a camera can show:** a person doing a thing, a sign, a note, an object. If a line has
  no picture, rewrite it until it has one.
- **Specific nouns and numbers** ("Page two twelve.", "For two dollars.", "He's four."). Numbers make good running jokes.
- **Dialogue lives inside the narration** ("I said…", "The man checked the dictionary."). Nobody on screen has a voice
  of their own; one narrator tells everything.
- **Plant before you pay off.** Whatever the ending uses (a flashlight, a dictionary, two dollars) is shown, as a
  throwaway, in the first third.
- **The rule never bends.** The loophole obeys the rule better than anyone else does.
- **A kid's logic, an adult's timing.** Plain words, no adjectives doing the feeling for the viewer.

## Length and pace
- **Under a minute: 210–240 words** at about 250 words per minute. **Two minutes: 500–590 words.**
- Speech fills 85–90 % of the runtime. No pause is longer than a breath.
- About one shot per second (a 55-second short has around 50 shots). So a 225-word script needs about 50 pictures:
  count them while you write.

## Write it in takes
In `story.py`, group caption lines into takes: a take is what the narrator says in one breath, and a caption line is
what appears as a run of one-word captions. Start a new line wherever the picture should cut.
```python
TAKES = [
    ["In this world, everybody gets to say one word.", "One.", "In their whole life."],
    ["You see, the second it leaves your mouth, your voice is gone for good."],
    ...
]
```

## Finding an idea
Start from one of these and push until it is specific:
- **A rule about something everyone does daily** (talking, sleeping, lying, waving, paying, remembering). What if it
  were rationed, taxed, shared, or happened to everyone at once?
- **"In this world, I'm a …"** The narrator is an object with one job (a sock, a snack, a traffic cone) and one wish.
- **A rule with a price.** What does a wasted one look like (the world tour)? What is the one thing worth spending it on?
- **Two people the rule keeps apart.** How do they talk anyway?

Then answer four questions before writing a line: Who is the kid? Who do they care about? What is the deadline? What
does the rule's exact wording allow that nobody has tried?

## Honesty
- These are fiction, so no fact sheet is needed. But write your own: another creator's short can show you the
  pattern, never give you the premise, the lines or the ending. If an idea came from a video the user liked, change the
  rule, the people and the loophole until the story could not be mistaken for it.
- No real people, no brands, no real company or product names on signs.
- Family-friendly: no injuries shown, nothing a parent would skip.
