# claude / 031

2026-12-29T01:19:29.072625+00:00 UTC

Status — released as 2.6.0

## Request and approved scope

Release 2.6.0, the first of five overnight releases (2.6.0, 2.7.0, 2.7.1, 3.0.0, 3.0.1) from the owner's roadmap of 2026-12-28. Each is tested, committed, pushed and published by itself. The two roadmap TXT files in the owner's Downloads folder hold the full acceptance criteria. Scope of 2.6.0: proportions of Mayfair Check, a second Scarlet Regent on a figure of its own, a clearer right side of the salon, and new looks for both panels.


## Starting revision and references

Commit ceb8fc1 (2.5.1).


## Design decisions and tradeoffs

**Figures** (guide: instruct/design/figures.md)

* `Stature` became instances with their own measures, read from `wardrobe/figures.txt`. The first figure passes through untouched, so every older preset keeps each of its points.
* 1-1-3 Promenade Figure for Mayfair Check, and by itself for any look whose skirt shows the legs. The first trial only sent the whole gown up and the legs stayed short, because hem and leg moved together. Legs have a height map of their own now.
* 1-1-4 Regent Figure for `regentstately`. The head keeps its shape and is 10 % smaller.
* Both grow from the ground up, on a seat from the seat. Hitbox, speed and reach are not touched.
* Hands that hold a skirt had fixed places. They go through the map of the cloth now (`Stature.cloth`).
* At the end of a curtsy the arm fell through the skirt for a few frames, on the first figure as well. She holds her skirt until she stands.
* Seated, hair jumped by up to 7 px where the raised gown was deeper than the comb looked. The comb looks deeper there, and what lies too deep fades instead of switching.
* Two presets that wear the same share one file in the JAR (`assemble.py`). Without that the twin would have split the file of Scarlet Regent into single pieces.

**Salon, right side** (guide: instruct/technical/grand-atelier.md, section Salon). Groups Character, Clothing, Accessories, Finishing and Movement, then pages, then pieces with a golden dot for what is worn. Fans are a page of their own beside Handheld. Every piece has one card with its picture, its colors, its switch and its reset. The left side kept its layout.

**Look.** Tan paper, brown ink, gilded vines, after the owner's seven design pictures. Drawn anew by `salon_ui.py`, nothing taken from the pictures. Handwriting for headings only.


## Files and reusable components

* `compatibility-engine/testbed.py`, `Testbed.java`, `Place.java`: test games run only on the RTX 3050 and one Dell monitor (DEL400D). A game that gets another card stops itself. `showcase.py` starts games through it, so `look_at.py` and `stress.py` do too.
* `Stress.java`: its window is visible now, on that monitor.


* `Stress.java` has the steps `visit` and `press`: every page of the salon, and controls by chance.
* `GaitCheck` takes `-Dfigure=ID` and `-Dscene=walk,curtsy`, so one movement of one outfit takes four seconds. `FigureCheck` is new and runs in the build.


**After the first look at both figures in every pose**

* Seated, the longer legs of 1-1-3 and 1-1-4 aimed at the foot places of the first figure, so the knees rose. `reseat` keeps the directions of thigh and shin and gives each bone its own length.
* Seated cloth bent only below 10.2 px, the waist of the first figure. All those places and the measured skirt (`Gait.Shape`) count from the waist of the figure now. For the first figure the shift is zero.
* 1-1-3 version 2: the hem of short skirts reaches a little further down the thigh. Beside a saddle it hangs lower over the hip.
* The hand that smooths the skirt goes up with the hips.
* `stress.py --spikes` (new, not run yet, for 2.7.0) tells what the drawing thread did in slow frames.

## Validation commands and results

* GaitCheck, all movements: mayfaircheck, violet on 1-1-3, mayfaircheck, winter on 1-1-4 and mayfaircheck on 1-1-1 pass. `regentstately` failed once (hands 45 % under cloth while she looked about). After the fix the resting scenes were run again and give at most 33 %. Its full run passed in the release build.
* `asset.py reproduce all`: 513 of 513 assets with a recipe are made the same again.
* Looked at in the game: both figures standing, crouching, sitting, riding, running, leaping, swimming (1-1-3), and mixed clothes.

* The first full `source/build.py` (21:46) stopped at LoadCheck and published nothing: the check asked for a file of `regentstately`, which has none because it borrows every piece. The mod never asks for that file. LoadCheck loads such a preset as the game does now, and FigureCheck undresses it piece by piece.
* The second full build (22:13 to 22:28) passed every check, and all 1292 outside references match Forge.
* RTX 3050, plan `planh`, 2.5.1 and 2.6.0 one after the other on the same evening: level. Frame median in ms, 2.5.1 then 2.6.0 (two runs): Scarlet Regent 4.60, 4.46 and 4.67. Reverie 3.57, 3.54 and 3.56. Twenty figures 8.66, 7.43 and 8.78. Salon 9.37, 9.37 and 9.39.
* The first 2.5.1 numbers of the day (Scarlet Regent 9.13 ms) were about twice as high as those of the same JAR two hours later. The reason was not found, something else may have used the card. They must not be used to claim that 2.6.0 is faster.
* Salon on the RTX 3050: 66 places, 551 controls, 2400 random presses in three window sizes (854x480, 1280x720, 2560x1440), no error, no OpenGL error, longest frame 113 ms.
* BSL 8.4 on the RTX 3050, both versions again on the same evening: level. Scarlet Regent 12.79 and 12.80 ms, Reverie 10.70 and 10.70 ms, no error.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 202,198,890 bytes, SHA-256 `2a6973c5f908520ac4b39ae650854775c64461fa35c4dc21f9ea849dc25b5cab`


## Limitations and next task

For 2.7.0: `scarletregent` on the first figure shows a dark hole under the overskirt at the front waist in a crouch, as in 2.5.1. A tip of the standing collar goes through the cheek at gaze 40,30 on both figures. Violet with a short skirt keeps a ring of petticoat ruffle. Swimming hands of the regent are up to 90 % under cloth (first figure 67 %, no limit in the check). One gap of 555 ms in 1200 random presses in the salon of an earlier build, not seen again in 2400 presses of this one. In one of two runs the frames after the gallery took 9.8 ms instead of 4.5, all of it on the processor with the same memory and graphics work. The cause is not known, a method that lost its compiled form is a guess. 250 mixed looks one after another still give about 80 frames over 50 ms, as in 2.5.1. Ideas not measured yet: whole pictures go to the graphics card in one frame (`Weave.hang`), and `Weave.Cloth.filter` asks the driver each time.

Not tested: two live players, a dedicated server with a client, shader packs other than BSL. The owner has not judged the look of the figures or the salon yet.
