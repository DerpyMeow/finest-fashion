# claude / 047

2027-01-01T03:22:16.135484+00:00 UTC

Status — build tools only. No new version, no release, nothing in the mod changed.

## Request and approved scope

"Make it faster": the full build with all checks, which took 23 min 17 s after claude-046, without checking less. Correct the wrong claim in the log of claude-046. Commit and push, no release.

## Starting revision and references

Commit c9d74a8c, mod 4.0.0. The 138 checks of that build needed 19947 seconds in 20 places. 74 percent of it are the walking (`GaitCheck`) and the handbag check (`HandbagCheck`).

## Design decisions and tradeoffs

* **Measuring.** Same points, same numbers, less repeated work. `HairCheck.cell` reads the degree from a table and asks the exact function only at the edge of a degree. `HairCheck.cloth` goes through a whole panel at once. `KneeCheck.paint` leaves triangles that touch no point of the picture, and `HandbagCheck.seen` paints only what lies round the bag. No frame, look, movement or limit was touched.
* **Memory.** A check takes half a GB instead of 1.1 (`-Xms256m`, it may still grow to 4 GB). Java takes a 64th of all memory otherwise. So all 20 places stay busy beside a program with 11 GB, where 14 were before.
* **Order.** Some gowns take five times as long as others when they walk or wear armor: `Armory.follow` and `Dress.skirted` have much more cloth to go through. Each of the 43 looks now has its own share there, and a computer without times of an earlier run has estimates to sort by.
* **20 at once is right.** The same check finished 54 times a minute with 12 side by side, 56 with 16, 64 with 20 and 64 with 24.
* Tried and dropped: eight settings of the Java compiler and collector, no gain.

## Files and reusable components

`compatibility-engine/tests/`: `HairCheck`, `GaitCheck`, `HandbagCheck`, `KneeCheck`. `other-engine/wardrobe.py`: `SHARES`, `ABOUT`, `ALONE`. source/README.md, step 4. Corrected: build-log/claude-046.md.

To compare two versions of a check, set `Avatar.self.gait.salt` to a fixed number in a copy of `WardrobeCheck.Scenario.step`. The mod draws it by chance for every figure, so two runs of the same check can differ in the last digit.

## Validation commands and results

`source/build.py` in one piece, 20 checks at once:

| | whole build | checks |
|---|---|---|
| claude-046 | 1397 s (23 min 17 s) | 136 of 138 passed |
| new measuring and memory, `GaitCheck` in 20 and `ArmorCheck` in 12 parts | 1188 s (19 min 48 s) | 138 of 140 passed |
| as it is now, 43 parts each, beside games and tests of another project that filled the memory | 2216 s (36 min 56 s) | 192 of 194 passed |

The last row says nothing about the speed: for long stretches only a few checks found room. It shows that all 194 parts run and find the same two faults. The checks filled 21097 seconds of places, which would be about 18 minutes with all 20 places busy. That is an estimate, not a measurement. Two `ArmorCheck` parts (222 and 311 s) ended last, because their length was not known yet. It is now.

* `HairCheck.cell` against the exact function: 60 million points, no difference.
* Old and new checks with the salt fixed: nine parts of `HairCheck`, `HandbagCheck`, `KneeCheck`, `UmbrellaCheck` and `GaitCheck` say the same to the last byte, among them every drawn point of 2 x 3368 walking frames (`-Dbits=true`).
* The same two faults as before are found, and no other: `LookCheck` and `GaitCheck` for `tealmedallion` with 6.54 to 6.58 px. 138088 walking frames and 1290 sets of armor in both builds.

## Output name and SHA-256

No JAR published, `latest-jar` untouched.

## Limitations and next task

* What is left is nearly all the drawing of the mod itself. `Dress.skirted` and `Armory.follow` are the two places to look at. Both are Java of the mod, so that belongs to an update.
* The two faults of 4.0.0 in claude-046 are still open. Until then `source/build.py` publishes no JAR.
* A game beside the checks takes their memory, then fewer run at once and the build takes longer.
