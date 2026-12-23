# claude / 003

2026-12-23T02:31:21.079207+00:00 UTC

Status — complete

## Request and approved scope

Rename the main class Rudbeckia to FinestFashion. No cosmetic or behavior changes.

## Starting revision and references

The claude-002 build, SHA-256 1c6d387a98787804acc291ff8fe12c640639a054c385c459801e810dd4b4db7d.

## Design decisions and tradeoffs

* The frozen VV1.4 JAR still contains the class Rudbeckia, and the regression tests run against it. wardrobe.py now compiles a second copy of the tests using the old name. It deletes its own Rudbeckia classes from that copy, so the baseline JAR must supply the code under test.
* The package stays dev.rubydress. Frozen records keep the old name. The pack.mcmeta description still reads Rudbeckia | Vespers.

## Files and reusable components

FinestFashion.java (moved), Wardrobe.java, the Java tests, wardrobe.py, source/README.md, current-state.md, VALIDATION.md, fans.md and runtime-and-motion.md.

## Validation commands and results

`python source/build.py` and `python library/wardrobe.py test` passed, with 55 reference streams identical to the baseline JAR. Compared entry by entry with claude-002, the only differences are the class file names and the class name text inside them.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — ed7e766c5056f92ab4a25cdd7a0ab450e8d0a9724f32aba78f9a0d7d61dc0ab4

## Limitations and next task

Not launched in Minecraft.
