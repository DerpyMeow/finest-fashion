# claude / 034

2026-12-29T11:07:59.961505+00:00 UTC

Status — released as 3.0.0

## Request and approved scope

Release 3.0.0, the fourth of five of the roadmap of 2026-12-28: cloth that follows, a runway without fists, a slow walk, new versions of all umbrellas, and about 42 new accessories. The owner allowed approving checked assets for this run without asking.

## Starting revision and references

Commit 857665a (2.7.1). Developed beside it in a worktree of its own, on the branch `roadmap-3.0.0`, which was never pushed.

The twelve photos of the plan of 2026-12-28, one for each handbag. The number of the photo is in design/collection-3.0.md. Taken from them: kind, proportions, closing, way of carrying. Invented: clasps, emblems, patterns and names. No logo, monogram or print was copied.

## Design decisions and tradeoffs

**Cloth.** `Sway` is a net of sixteen places at three heights round the skirt, advanced once a tick. It only adds to the pose, so a resting gown is the approved one. A net for every point of a gown would have been far too slow, and layers would have come through each other. Now all of them read the same net. There is no simpler form for wearers further away, because the net is 48 places a tick for each of them.

**Walking.** The runway has long arms from quiet shoulders, bent elbows and open hands. `stately` is a third choice for walking. Old looks keep theirs. The speed of the game is untouched.

**Umbrellas.** 8-4-1 to 8-4-3 were made again from new generators. ID, name, silhouette and the order of the first cloths stay, so dyes of old saves fit. The fit measures the real lower edge with its fringe, and the head as a block.

**Bags.** Seated, they sank two to three pixels into wide skirts. They stand on the cloth now, also with busy hands. Two old bags under wide sleeves were nearly hidden in the saddle and in the water. Their place was changed, not the limit of the test.

**Hats.** Hair under a closed crown is laid flat further than before. Full curls look flat under a deep bonnet.

42 new assets: handbags 8-3-6 to 8-3-17, umbrellas 8-4-4 to 8-4-13, fans 8-2-42 to 8-2-51, hats 2-1-24 to 2-1-33. New versions: 8-4-1, 8-4-2, 8-4-3. Names, cloths and photos: design/collection-3.0.md. No preset brings any of them.

## Files and reusable components

`source/.../Sway.java` (new), `Gait`, `FinestFashion`, `Parasol`, `Purse`, `Fit`, `Look`, `Catalog`, `Salon`. Generators `purses`, `canopies`, `heirlooms`, `zephyrs`, `milliner` with their recipes in `outfits/ga1`. Test `SwayCheck` (new), `UmbrellaCheck -Dkind`, scene `stately` in `GaitCheck`. `stress.py`: `orbit`, `keys`, `spin`, `reel`, `command`, `--shots`.

## Validation commands and results

* `source/build.py`: whole, exit 0. All checks passed, 1294 outside references and all classes match Forge.
* `asset.py reproduce all`: 555 of 555 assets with a recipe come out the same. `library_check.py`: whole, 715 assets. `preset.py check`: up to date. `wardrobe.py test`: passed, 55 reference streams identical apart from the parts meant to change.
* `SwayCheck`: at most 2.90 px outwards, .76 inwards, 2.32 along; at rest after 52 to 64 ticks. `GaitCheck`, `KneeCheck`, `HairCheck`, `LookCheck`, `RestCheck`, `ServerCheck`, `WardrobeCheck` passed.
* `HandbagCheck`: six shares, about 45,000 frames each, least seen 3.6 square px, limits as in 2.7.1. `UmbrellaCheck`: all 13 umbrellas, 25,920 frames each, no problem.
* `compat.py`: 260 looks with hats, 260 with fans, 338 with umbrellas, 312 with handbags and 200 random mixes. No broken point. 15, 15, 19 and 18 views and 112 of 1198 of the mixes were marked for a look by eye. The marks seen belong to the gowns and are the same whatever is carried.
* Filmed in the game on the RTX 3050 (DELL 1905FP): gliding with a real elytra, sitting in a boat, stoles, the tall figure, umbrellas and handbags walking and running, the salon pages of the new pieces.

**Speed, RTX 3050.** Another program was compiling during much of the night. Such runs were repeated or are named as disturbed.

* Quiet, one run each, median ms a frame, 2.7.1 and 3.0.0: standing 4.22 and 4.22, walking 3.68 and 3.75 (rose), 5.88 and 5.94 (regent), 4.30 and 4.35 (reverie), running 3.86 and 3.79, 6.38 and 6.56, 4.64 and 4.96, turning 3.56 and 3.53, 5.26 and 5.40, 4.15 and 4.78.
* Quiet, order 2.7.1, 3.0.0, 3.0.0, 2.7.1, the same looks in both (`--looks-of`). Choosing: 20.7 and 17.2 against 19.2 and 16.4. **250 mixed outfits in 11 seconds: 24.1 and 25.0 against 27.3 and 25.2, slowest twentieth 52.3 and 54.7 against 59.7 and 61.0, frames over 50 ms 23 and 24 against 44 and 37.** So 3.0.0 is somewhat slower in this hardest case. Afterwards: 5.0 and 5.6 against 5.2 and 5.2.
* Twenty dressed figures, disturbed: 10.3 in both. Looks full of new accessories: 6.8 to 8.1.
* Final JAR, the whole plan and once more with BSL: no exception, glError 0. With BSL standing 12.1, mixed outfits 46.7. Files were read beside the plain run.
* One disturbed pair showed 3.0.0 at twice the time of 2.7.1 with mixed outfits (32.4 and 16.0). It did not come back in the quiet series.

## Output name and SHA-256

`Finest-Fashion.jar`, `d3be109f0490a36c9fd0a1ba292a38b27124bd98099a8ee618ec5eca07e50c45`

## Limitations and next task

* The lace at the back hem of the mourning gown disappears in part under the flounce, in both forms. Corrected next in 3.0.1.
* The hardest mixing test is somewhat slower than in 2.7.1, see above.
* Very full curls look flat under deep bonnets. Small spots at the hems of verdant, rosempress and sapphire in single movements. Parts of a long train show below a boat.
* Not tested: two live players, a dedicated server with a client, shader packs other than BSL.
