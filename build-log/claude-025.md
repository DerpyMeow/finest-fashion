# claude / 025

2026-12-26T23:16:32.848387+00:00 UTC

Status — done

## Request and approved scope

Photos and one 360 film of the 22 original outfits, then to keep the method in the instruct folder for promotion and as the way every new outfit is previewed.

## Starting revision and references

main, b319606, and the released 2.1.1 JAR. No change to the mod.

## Design decisions and tradeoffs

The first set was made with loose scripts. They were rewritten as one command. How it works and why is in instruct/showcase/README.md.

## Files and reusable components

instruct/showcase: README.md, showcase.py, Camera.java, Label.java, Film.java. The rule is in AGENTS.md, instruct/INDEX.md, instruct/workflow/new-outfit.md and instruct/history/preferences.md. `reference/showcase` is in .gitignore.

## Validation commands and results

* First set, loose scripts: 88 photos and a film of 99.4 seconds. All photos looked at, and frames of all 22 turns and two dissolves.
* `showcase.py swan glacier`: 8 photos and a film of 9.4 seconds in 51 seconds, looked at. `showcase.py violet --no-photos`: a film of 4.9 seconds in 40 seconds. An unknown id is refused with the list of known ones.

## Output name and SHA-256

No new JAR.

## Limitations and next task

The new command has been run with one and two outfits, not yet with all 22 at once. It has only been used on this computer.
