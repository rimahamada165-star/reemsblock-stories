"""This film's own props and effects. Optional: delete this file when a film needs none.

engine/director.py calls these hooks when they exist (D is the director: D.k = the kit, D.CAST = the avatars by
name, D.SETS = the built sets, D.set_visible(obj, on, scale), D.mouth(name), D.make_word(key, text, size, color)):

    def build(D):                        once, after the sets and cast exist: make props, attach them to hands
        g = D.k.group("sam_bag", (0, 0, 0.2), parent=D.CAST["sam"].hand_r)
        D.k.add("bag", D.k.box(0.9, 0.5, 1.1), D.k.mat("bag", "#c0392b"), (0, 0, -0.6), parent=g, bevel=0.06)

    def begin(D, sh, t):                 every frame, before the cast is posed: hide or reset your props

    def char(D, sh, who, cs, av, t):     every frame, per character in the shot: read your own keys from cs
        if cs.get("bag"): D.set_visible(BAG, True)

    FX = {"rain": fx_rain}               your own effect kinds: def fx_rain(D, sh, fx, t): ...

films/one-word/film.py is a full example (flashlights that blink, a book in a hand, a word typed letter by letter).
"""
