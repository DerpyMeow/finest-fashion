# claude / 007

2026-12-23T02:58:20.000159+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

A very basic, functional character menu with a toggle for each item. Visual design comes later.

## Starting revision and references

The claude-006 build, SHA-256 76a2c76fe4a2c859c377bc17212253c9477bc449c5b106df866fc8ad1cbd7630.

## Design decisions and tradeoffs

* O opens plain vanilla buttons on the left with no dimming, so changes show in third person. The game is not paused.
* Items an outfit does not have are greyed out. Settings are per outfit and last for the session, as before.
* Wardrobe.wear jumps straight to an outfit. J, the item keys and the menu now share the same methods.
* No preview, saving or mixing pieces between outfits.

## Files and reusable components

Menu.java (new), Wardrobe.java, FinestFashion.java, en_us.json, wardrobe.py, tests/MenuCheck.java (new), GUI stubs, README.md, source/README.md, VALIDATION.md and current-state.md.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed, with 55 identical reference streams.
* MenuCheck clicks every item on every outfit and compares it with its key, jumps between every pair of outfits, cycles fan poses and checks the buttons fit a 320 by 240 GUI.
* The sources also compile against the installed Forge 1.20.1-47.4.0 client. Eight of ten classes match the JAR byte for byte. FinestFashion$Dress and Wardrobe have identical instructions and references and differ only in file bookkeeping.
* No mesh or texture changed.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 02857d0144ee46e3f395241605d5a20565b20dbdc8a39a5011bdc324a3cacd1e

## Limitations and next task

Not launched in Minecraft.
