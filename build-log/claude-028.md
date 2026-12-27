# claude / 028

2026-12-27T08:21:57.357891+00:00 UTC

Status — complete, released as 2.4.0

## Request and approved scope

The owner attached a prompt, a specification and seven pictures ("Crimson Royal Embellishment"): bring Scarlet Regent to the richness of the blue gown, Porcelain Reverie, by decoration alone, then "commit, push, release them when done".

The attached prompt also asks for a visual approval before anything is promoted or released. The owner's own message orders the release when done, so it was taken as that approval. This was announced at the start.

## Starting revision and references

`6abbb3f` on main, release 2.3.0 (SHA-256 `4721e24ce497439e8664440ad624e0b2ca8522612dc2280bda14f33ef50db9aa`). The pictures show the red gown of 2.3, the blue benchmark and ornament in gold on red. They decided where the gown was bare, the places of the trimming and the palette. No picture became a texture.

## Design decisions and tradeoffs

See `instruct/design/royal-regent.md`. In short:

* 15 new assets: 2-1-23, 3-1-36, 3-2-16, 3-3-15, 4-1-33, 5-2-62, 5-2-63, 5-3-30, 5-3-31, 5-4-29, 5-4-30, 7-1-31, 7-1-32, 7-2-11, 7-2-12. No new type and no new switch.
* Worn again unchanged: 1-1-1, 1-2-3, 1-3-25, 1-3-40, 2-3-29, 4-2-13, 5-1-38, 5-1-39, 8-2-8, 9-1-8.
* The 11 plain pieces of 2.3 stay approved and are now sources of their own in the salon.
* No fitting rule was needed. Everything is sewn to the finished cloth, so cut and silhouette are those of 2.3.

## Files and reusable components

* `royal.py` and `ga1/royal.json`. `needle.py` has five new cloths, `surfaces.py` knows their gloss. `regent.py` is untouched.
* `asset.py`: a sheet with four quarters of the same fabric lists each quarter for dyeing. Approved assets keep what is stored.
* `Look.recolor`: dyes of 2.3 on Scarlet Regent find their cloth again. New looks carry the mark `cloths`. Tested in RestCheck. The first release build stopped here: without the mark, LookCheck found a mixed look whose text changed when it was read.

## Validation commands and results

| Check | Result |
|---|---|
| `source/build.py`, every check of the mod on 25 outfits | Passed on the second run, and all 1,275 references match Forge |
| `wardrobe.py test` | 55 reference streams as in 2.3.0 |
| `asset.py reproduce all` | 412 of 412 assets with a recipe |
| `library_check.py`, `preset.py check` | 571 assets, whole and up to date |
| The JAR beside 2.3.0 | Of the outfits only `scarletregent` changed, and the salon racks that show it. New are the files of the 11 plain pieces |
| Knee, Gait, Armor and Hair checks on the gown | Passed. No leg through the skirt, no buried hair |
| `compat.py`, the 15 new assets on every outfit | No broken point. 56 measured layers stand out. For the collar, bodice and overskirt the plain pieces were measured beside them and score the same |
| `compat.py --random 300 --seed 23` | No broken point. 158 of 1,736 layers stand out (2.3.0: 162 of 1,749) |
| `compat.py --hidden` | 11 of 4,512 pairs under 45 percent, all of older pieces |

In the real game, in the salon: day and grand skirt from all sides, standing, walking, running, crouching, sitting, riding, swimming and gliding; with parasol, handbag and the second hairstyle; dyed; single pieces on Rose, Winter Duchess, Porcelain Duchess and Sapphire; dyed looks of 2.3 beside the same looks in 2.3.0.

Found by looking and corrected: a woven pattern that broke up in a run and came through the gold bands, lilies that bent over the tails, a bow that vanished in the skirt, roses that could not be dyed apart from their leaves, and lost dyes of 2.3.

Pictures: `asset-library/full-outfit-presets/outfit-preset-pictures/Scarlet Regent`, and `reference/showcase/scarlet-regent-2.4` with a film and `before-after-blue.png` (ignored by Git).

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 150.4 MB, release v2.4.0

SHA-256 `0142152d3381ceae61d68b353ffa626938217eacfca195ac183b1de54b52cefb`

## Limitations and next task

* The gown has 125,139 quads (grand 125,263), 26 percent more than before and 24 percent more than Porcelain Reverie. It is the heaviest of the wardrobe. The frame time was not measured.
* Not tested: two live players, a dedicated server, shader packs, long sessions. Armor was only checked by ArmorCheck and not looked at.
* The black updo 1-3-25 puts a few strands through the back of the collar in a run. 2.3.0 does the same.
* The new collar touches the bodices of a few other outfits, as the plain one does, most of all Rose and Sapphire Aristocrat.
