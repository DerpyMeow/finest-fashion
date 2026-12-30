# claude / 040

2026-12-30T18:36:06.712390+00:00 UTC

Status — finished, a candidate for the owner to check

## Request and approved scope

After 3.4.0 the owner said yes to one question (2026-12-30): repair the crouch of Pearl Regalia and publish the result as a private 3.4.1. Nothing else changes in the game.

## Starting revision and references

Starts from 3.4.0 (775b231, tag v3.4.0 on 6644e97).

## Design decisions and tradeoffs

**What was seen.** In a crouch two slivers of the ivory skirt showed at the front of the waist and a few flecks lower down. 3.3.0 and 3.4.0 both show it, earlier ones were not looked at.

**Three causes, found by reading out every point of the figure in the crouch.**

* The robe lay on the skirt with a gap that opened only slowly from the waistband. Where the hip folds, nothing of it was left.
* The skirt has a row of points every 1.1 pixels there, the robe every 0.65. In the bend the straight lines of the skirt cut in front of the finer robe by about a tenth of a pixel.
* When she bends, the bodice lifts away from the upper edge of the robe, and one looked down onto the ivory. A robe that only stood off more made this worse.

**What was done** in `generators/pearlregalia.py`: the robe starts at 9.25 instead of 9.7, so its upper edge stays under the bodice in every movement. The gap opens at once (`ease_=.10`) and is .42 instead of .34. At the hip it stands off .32 px more, above the knee .14 px. The skirt itself was not touched, because it is also worn under other robes in mixtures.

## Files and reusable components

* 5-3-32 and 5-3-33, both version 2 to 3, 25,496 and 27,491 quads (48 more each). Version 2 stays in the library.
* `wardrobe.py`: eight checks run side by side instead of four on a computer with sixteen threads or more, the longest first, and a new one waits while less than 9 GB of memory are free. The checks themselves are the same.
* `Portraits.EDITION`, so the small pictures are made again.

## Validation commands and results

* Point by point in the crouch, ten views, both lengths: nothing of the skirt before the robe at waist, hip and knee. In 3.4.0 it was up to .42 square pixels in a single field at the waist.
* In the game (RTX 3050, one Dell monitor): crouch, standing, running, jumping, on a chair, side saddle, both lengths, from close by.
* `compat.py 5-3-32 5-3-33`, the robe over all 43 outfits: something shows in 16 looks, 23 before. 5 of 409 measured layers stand out, as before.
* GaitCheck, KneeCheck and HairCheck for this outfit, `library_check.py`, `preset.py check`.
* `asset.py reproduce all`: 737 of 737. `compat.py --plain` was measured again.
* `wardrobe.py test`: passed after a correction in the test itself. Its stand-in for `TextureManager` had no method to give a picture back, the game has it. The test had not been run for 3.4.0, whose log does not say so.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 344,859,035 bytes, SHA-256 `8e07824740104359804d377533aa08e1b5ef3803ad272203453cfb19b61d463e`. Made by `source/build.py` in a clean worktree with every check, 1354 outside references match Forge. Against 3.4.0 five files differ: the outfit, the gowns on the racks of the salon (two files), the edition of the small pictures and the version. The finished file once more in the game: `duet.py` and `--tour` passed, 43 of 43 outfits on the keys both ways, the notice and its switch, the list of mods, and the crouch in both lengths.

## Limitations and next task

* What is listed in claude-039.md about license, update notice, mixtures and what was not tested stays true, apart from the crouch of Pearl Regalia.
* On a chair a narrow strip of the robe's own dark inner edge shows beside the ivory panel, as in 3.4.0. It is the turned edge, not a layer that comes through.
* Rose Soiree: the dark spot in the hem that is only seen from below the floor was not looked into.
