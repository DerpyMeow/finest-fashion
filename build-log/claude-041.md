# claude / 041

2026-12-30T22:11:49.481407+00:00 UTC

Status — finished, a candidate for the owner to check

## Request and approved scope

2026-12-30: "fix rose soiree in 3.4.2, along with more issue scanning, and even scan for under detailed assets", and shortly after "scratch that, just rose soiree". So only the dark spot in the hem of Rose Soiree, published privately as 3.4.2 like the versions before. The scans were not done.

## Starting revision and references

Starts from 3.4.1 (7df3a6bb, tag v3.4.1).

## Design decisions and tradeoffs

**What was seen.** Dark patches with hard edges in the hem of the chiffon, from below the floor.

**The cause.** They are the lining. In flat pleats the chiffon lies .03 px off the gown and the lining .01 px behind it. Cloth and lining are one sheet, but the lining crosses in one straight piece of .8 px what the cloth crosses in two, and the gown flares there. In the rest shape that just fits. When she stands, the game lets the hem down a little, and the middle of the straight piece comes out. It was not one spot but about nine, in both lengths. She hardly shows it when she walks. From above the floor hides that edge.

**What was done** in `generators/rosesoiree.py`: where the cloth lies closer than .16 px to the gown, the fold of the lining moves in by up to .05 px and its upper edge by up to .11 px. That is still in front of the slip. No point of the outer cloth moved. The shared `Gown.lined` was left alone, 70 places use it.

## Files and reusable components

* 5-2-73 and 5-2-74, both version 2 to 3, 20,708 and 21,347 quads as before. Version 2 stays in the library.
* `Portraits.EDITION`, so the small pictures are made again.

## Validation commands and results

* Every point of the figure read out as the game poses it, rays from 360 directions at four slopes. Rays that meet the lining although the chiffon lies less than .3 px behind it:

| | level and from above (-20°, 0°) | from below (20°) |
| --- | --- | --- |
| standing, short, before / after | 253 / 0 | 83 / 0 |
| standing, long, before / after | 386 / 0 | 104 / 0 |

  Walking (both lengths) 0 and turning (short) 0 after the change. Steeply from below (40°) one looks into the folds, where the inside may be seen: never more than before. In a long crouch 3 rays at 20°, as before.
* In the game (RTX 3050, one Dell monitor): standing in both lengths from below the floor and from outside, walking, crouch and on a chair in the long one.
* `compat.py 5-2-73 5-2-74`, both skirts over all 43 outfits: 6 of 385 measured layers stand out, as before. One new line, skin through the bodice of Moonwater Satin beside 5-2-74, is not there: eight views of that mixture in the old and the new file differ by ten pixels of grain, and no skin shows.
* GaitCheck, KneeCheck and HairCheck for this outfit, `library_check.py`, `preset.py check`. Both pieces come out of their recipe the same.
* `compat.py --plain` was measured again. The numbers for standing and turning differ from run to run in outfits nobody touched (Winter Duchess 1.31, 3.06, 1.31), so only the rows of this outfit were taken over into `approved-seen.json`.
* `asset.py reproduce all`: 737 of 737. `wardrobe.py test`: passed.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 344,858,833 bytes, SHA-256 `7e6fd0dfc6ea357f74f9c3bc18d14a40b2348da548614efc0e0440229c823557`. Made by `source/build.py` in a clean worktree with every check, 1354 outside references match Forge. Against 3.4.1 five files differ: the outfit, the gowns on the racks of the salon (two files), the edition of the small pictures and the version. The finished file in the game: `duet.py` passed. The rest of the last run was stopped before it began (`duet.py --tour`, the outfit keys, the notice, the list of mods and the pictures of the hem), and the owner said to publish without it. The hem was seen in a trial file with the same two skirts, the other points passed with 3.4.1.

## Limitations and next task

* What is listed in claude-039.md about license, update notice, mixtures and what was not tested stays true, apart from the hem of Rose Soiree.
* Other outfits were not searched for the same thing. `Gown.lined` is used in many of them.
* The faint grey shade in the feathers at the back is the soft shadow below the hip. It has no edge, moves with the pose and was left.
