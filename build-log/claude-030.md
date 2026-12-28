# claude / 030

2026-12-27T21:59:46.542204+00:00 UTC
Status — finished and released as 2.5.1

## Request and approved scope

The owner attached a prompt and a specification ("Hair Refinement and Geometry Fixes") and two pictures: refine all 50 single hairstyles of 2.5 so that they stand beside the hair of the outfits, end the hair that goes through the standing collar of Scarlet Regent, and close the neck one could look into when she looks straight up. The owner asked for commit, push and release when done. The 47 other single pieces of 2.5 must not be touched. No photo packages, no video.

## Starting revision and references

`ad95dd5` on main, release 2.5.0 (SHA-256 `23027a8aec7a09f39d5989c59527ff15be3db168e6ab9b9fb444d6767ce3981e`). The first picture shows the hair in the collar, the second the open neck. The measure for the hair was the approved hair of the outfits, looked at in the game beside the new versions. No picture became a texture.

## Design decisions and tradeoffs

### The 50 hairstyles

All 50 have a new version. `claude-030-hair.md` lists every ID with old and new version, quads, what it is made of and what became better. In general:

| Before | Now |
|---|---|
| Flat bands and plain tubes | Locks with a low vault, a groove or two, one higher shoulder and a width that breathes |
| Hard stripes, white streaks and a painted light | Fine strands from root to tip, deeper roots and margins, one gloss where the lock turns |
| Open or torn ends | Every lock is closed, blunt hems have thickness, points taper |
| The hair begins at the edge of a cap | Fine roots along hairline, parting and nape |
| Braids, coils and locs differed by their picture | They differ by their shape |

Identity, cut, parting, length, name, ID, dye channels and bones are the old ones. 1-3-49, 1-3-73 and 1-3-75 keep the close fit of their version 2. The new generator is a module of its own. `styles.py` is unchanged and the recipes of 2.5.0 still give the old versions, 50 of 50.

**A fault of the first new versions, found close by in the game:** creases across locks at the back. The path of a lock stalled for a moment where it leaves the head, and the lock folded over itself. `even` lays the points at equal distances (sharpest bend 26.8 degrees before, 4.5 after). All fifty were made and looked at again afterwards.

### Hair through the standing collar

**Cause.** The collar 3-2-16 is sewn to the body and hair hangs on the head. A tipped head pushed the nape through the collar, and nothing told falling hair that a collar stands in its way.

**Repair.** The rim leans back with the head and its seam stays (`Ruff`). Long loose hair is laid over the rim, short and gathered hair is taken in behind it, never into the head (`Fit.Comb`). In a crouch both work in the place of the upper body, which stands lower and leans. This happens only while such a collar is worn. Neither collar, embroidery nor hair became smaller, and nothing is hidden.

| Edges of the hair that cross the collar | 2.5.0 | 2.5.1 |
|---|---|---|
| Own hair, 70 poses together | 27,755 | 1,538 |
| Own hair, worst pose | 1,167 | 207, head thrown back in a crouch |
| Own hair, head less than 45 degrees back | up to 1,161 | 0 |
| The 50 hairstyles, 35 poses each, together | 714,468 | 98,124 |
| All 80 hairstyles, head upright, worst of five movements | not measured | 71 |

**Cost.** The first version made this gown with single hair 0.8 to 1.6 ms slower for each frame. Now the collar is measured only when it moved, each row of the fields knows its highest value, and the angle is found without branches. A version shared among the helpers was quicker on average but gave single long frames beside other programs, so it was not kept.

**A stutter found while measuring, and removed before the release.** Some runs of the candidate had ten to twenty frames of 45 to 60 ms in this gown, 2.5.0 had none there. Java compiles `Dress.pose` for the ways that were taken so far. The question for a leaning collar stood inside of it, was answered with yes for the first time when the head tipped back, and Java threw the compiled method away for everyone. `Dress.source` now bends such pieces before they are posed, and the loops of the collar work in small portions. In a cold test the first tip of the head cost 10 to 11 frames of about 44 ms before and none after, twice each. **The same thing still happens once for each game when a gown of the crimson family is worn for the first time, and for the first figure at all. That is as in 2.5.0 and was left alone here.**

### The open neck

**Cause.** The skin of the torso was open at its highest ring, `Body.under` cut away the skin of the neck beneath high collars, and the underside of the head had a pinhole. **Repair.** Asset 1-1-1 version 2 closes the throat with skin that carries on the slope and the normals of the neck, and the skin above the collar bones stays. No disc, no black plug, no restriction of the camera, no garment covers more than before.

### Headwear beside the new hair

The 118 fitting rules of 2.5 beside these hairstyles were taken out and measured again: 158 rules for nine combs, clips, sprays and headdresses and the tulle of a hat, and 26 for the winter bonnet, which is now cut roomier beside full hair. It covers an afro and curly shags instead of sinking into them. Rules only, no geometry. While doing this a fault of `compat.py --hidden` was repaired: after its first proposal for a piece it had forgotten the other rules of that piece.

## Files and reusable components

* New: `generators/tresses.py`, `outfits/ga1/tresses.json`, `Ruff.java`, `tests/RuffCheck.java` (runs in every release).
* Changed: `figure.py`, `materials.py`, `surfaces.py`, `Body`, `Composer`, `Wardrobe`, `Loom`, `Fit`, `FinestFashion`, `Portraits` (edition, so old portraits are made again), `CombineCheck`.
* `look_at.py --gaze side,down` turns the head, `Camera.java` knows `gaze`.
* Guides: hair fundamentals, collection of 2.5, royal regent, body foundation, qa.

## Validation commands and results

| Check | Result |
|---|---|
| `source/build.py` | exit 0, every check of the release, all 1,291 outside references and all classes match Forge |
| `library_check.py`, `preset.py check` | whole, 671 assets, no faults |
| `asset.py reproduce all` | 511 of 511 (on the approved library, before the last fitting rules) |
| Recipes of 2.5.0 | give the old versions, 50 of 50 |
| `wardrobe.py test` | passed, and again inside the build |
| `RuffCheck` | 25 closed necks, own hair 1,559 edges in 70 poses in the build (the idle movement varies a little), 80 hairstyles at most 71 |
| `compat.py`, 50 hairstyles on every outfit | 1,250 looks without a broken point, 74 of 5,400 measured layers stand out |
| `compat.py --random 300 --seed 23` | 300 looks without a broken point, 184 of 1,763 layers stand out (2.5.0: 184 of 1,760) |
| `compat.py --hidden` | 30 of 5,987, then 10 rules were added. Beside the 50 hairstyles only the flower pins 2-1-9 are left |
| Contents of the JAR against 2.5.0 | 120 of 451 entries changed: 50 hairstyles, figure, fitting rules, `components.txt`, `mods.toml`, classes. Two classes are new, nothing is gone |
| The 47 other pieces of 2.5, `unintegrated` | no file changed, and their entries in the JAR are the same to the byte |

`compat.py` ran before the last two changes of the code (posing in `Dress.source`, portions). Those were checked by the whole build and by eye.

**Seen in the game** with `look_at.py`: all 50 final styles from the front, side and back, the collar standing, crouching and with the head back, riding, gliding and sitting, combs, clips, headdress and bonnet, the neck from below with four collars and light, medium and dark faces, the neck with BSL.

### Frame times, 2.5.0 and 2.5.1

The same computer (i7-13700K, RTX 5060 Ti), the same plan of `stress.py`, one game after the other on the same evening. Milliseconds, 2.5.0 / 2.5.1.

| Median of a frame while watching | Plain, 1st pair | Plain, 2nd pair | Owner's mods and BSL |
|---|---|---|---|
| Nobody dressed | 0.58 / 0.62 | 0.59 / 0.57 | 2.40 / 2.78 |
| Reverie, not changed | 3.75 / 4.08 | 3.96 / 3.63 | 11.29 / 12.78 |
| Scarlet Regent, own hair | 4.50 / 5.43 | 4.33 / 4.67 | 14.21 / 16.49 |
| with 1-3-41 | 4.54 / 5.66 | 4.43 / 4.88 | 14.21 / 17.39 |
| with 1-3-47 | 4.95 / 5.86 | 4.59 / 5.18 | 14.85 / 16.97 |
| with 1-3-49 | 5.24 / 5.83 | 4.83 / 5.22 | 16.42 / 17.62 |
| with 1-3-50 | 5.28 / 6.05 | 4.84 / 5.27 | 16.09 / 17.54 |
| with 1-3-64 | 5.05 / 5.26 | 4.59 / 4.95 | 16.42 / 17.68 |
| with 1-3-73 | 4.83 / 5.34 | 4.52 / 5.20 | 16.41 / 16.48 |
| with 1-3-85 | 4.90 / 5.68 | 4.97 / 6.23 | 16.33 / 18.54 |
| Reverie again | 4.14 / 3.73 | 3.81 / 3.84 | 10.99 / 11.06 |
| Frames above 50 ms, all of these together | 0 / 0 | 0 / 0 | 0 / 0 |

| Whole plan, plain | 2.5.0 | 2.5.1 |
|---|---|---|
| Changing through all outfits, worst, frames above 50 ms | 52.7, 1 | 50.5, 2 |
| Twenty dressed figures, median | 6.58 | 6.13 |
| Salon open, median | 8.30 | 8.42 |
| First time through the choices, worst, frames above 50 ms | 54.9, 6 | 55.3, 3 |
| Mixed looks every 250 ms, median, 99 of 100, frames above 50 ms | 15.9, 115.3, 88 | 32.7, 114.0, 92 |
| 65 portraits, median | 16.27 | 15.98 |
| Memory after leaving, MB | 648 | 650 |
| Free graphics memory after leaving, MB | 5,616 | 5,705 |

**Reading.** Scarlet Regent costs 0.2 to 1.4 ms more for each frame, most with much hair, because hair and collar are really worked out against each other now. In the third run of this plan it was 0.9 to 1.4 ms, but there Reverie, which did not change, was 0.7 ms slower as well. The same gown with BSL costs 0.1 to 3.2 ms more, with Reverie varying by 1.5 ms. Everything else is level. The median of the mixed looks jumps between about 16 and 56 ms in both versions from run to run, because it lies at the edge between loading and resting. It was higher for the new version in most runs, while the longest frames are the same. Another game of someone else was open on the computer during earlier runs, which are not in the tables, and perhaps still at the beginning of the first pair, where 2.5.1 went first.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 202,114,769 bytes, SHA-256 `1b98b50306b276f600f1efaa8e5eee4ec78a053dd1a86937f63d27efd828bf6a`

## Limitations and next task

* With the head thrown far back, hair that is gathered behind or stands high (1-3-80, 1-3-81, 1-3-85 most) still touches the standing collar.
* The Reverie Flower Pins (2-1-9) are made for long loose hair. Beside nine of the new versions more than half of them stays under the locks (2.5.0: five), and beside short cuts the lowest flowers hang free below the hem, as in 2.5.0. Rules that lifted them further were tried and taken out again. The bonnet lets a few tips through beside very full curls.
* Not tested: two live players, a dedicated server with a client, the owner's own worlds, shader packs other than BSL. Armor is covered by the automatic check, not by eye.
* Next: the owner looks at the 50 hairstyles in the game. Whatever they reject gets a new version.
