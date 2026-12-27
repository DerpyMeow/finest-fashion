# claude / 027

2026-12-27T05:40:47.892519+00:00 UTC

Status — complete, released as 2.3.0

## Request and approved scope

The owner attached a prompt, a specification and six pictures, and asked for three outfits and a new umbrella system, then commit, push and a release of the JAR "when you are done, do not wait for confirmation".

The attached prompt also wants a separate approval of each asset and preset before promotion. The owner's own message is newer and says not to wait, so it was taken as that approval. This was announced at the start. The pictures for a later review are listed below.

## Starting revision and references

`830678b` on main, release 2.2.0 (SHA-256 `66bf05c3d187fa00e5a5b9871749e8517c03a2e9a5589ea0874ce8fc4c6406a5`). The pictures showed a crimson court gown (three), a parasol, an ivory Victorian walking dress and a checked jacket with a short skirt. They decided silhouette, layers and cloth. No face, brand, person or character was copied, and no picture became a texture.

## Design decisions and tradeoffs

See `instruct/design/outfits-2.3.md` and `instruct/design/umbrellas.md`. In short:

* Three presets, 37 new assets, and 11 approved assets that they wear again. The new type 8-4 Umbrella has one asset, 8-4-1.
* The parasol belongs to no preset. Old saves get none. It has three ways to be carried (shoulder, overhead, closed), a hand (auto, left, right), six materials to dye, and it is saved and sent with the look. It protects from nothing.
* The specification names a small brown bag for the checked outfit. Bags are never part of a preset, by an older decision of the owner.
* The trait `mini` tells the mod that the legs carry a short skirt. Concealed briefs and a lining are part of 5-2-59.
* Two approved combs, 2-1-3 and 2-1-11, got a fitting rule beside each of the three new hairstyles. Their geometry and version stay as they are.

## Files and reusable components

* Java: `Parasol.java` is new. Look, Composer, Wardrobe, Avatar, Gait, Purse, Portraits, Salon, Shade, FinestFashion, Body, Couturier and Catalog know the place `umbrella` or the short skirt.
* Generators `promenade`, `city`, `regent`, `parasol` and recipes in `outfits/ga1`.
* Tests: UmbrellaCheck is new, HandbagCheck covers the new outfits. KneeCheck no longer asks whether the cloth of a close skirt is turned over, because a close skirt does not use the code which that test is about. Its other limits hold for it, and no limit was raised.
* `look_at.py`: `bag=`, `parasol=`, `--act`, five more views. `Camera.java`: `page` and `act`.

## Validation commands and results

Offline:

| Check | Result |
|---|---|
| `source/build.py`, every check of the mod on 25 outfits | Passed, and all 1,275 references match Forge |
| UmbrellaCheck | 6 x 4,320 frames. Never in the head or the ground, never without a free place, largest step 2.0 pixels |
| `wardrobe.py test` | 55 reference streams as in 2.2.0 |
| `asset.py reproduce all` | 397 of 397 assets with a recipe |
| `library_check.py`, `preset.py check` | 556 assets, whole and up to date |
| The JAR beside 2.2.0 | No mesh and no picture of the 22 older outfits changed. New are three outfits, `a8_4_1` and their classes |
| `compat.py`, the 37 new assets on every outfit | 925 looks, no broken point. 152 of 4,138 measured layers stand out. The worst were looked at in the game. The pieces changed later were measured again |
| `compat.py --random 300 --seed 23` | No broken point. 162 of 1,749 layers stand out (2.2.0: 125 of 1,643, with another set of outfits) |
| `compat.py --hidden`, new assets | Five pairs under 45 percent, all 3-2-14 under a coat with a collar of its own (34 to 39, coats 3-1-18 to 3-1-22). The two combs are seen again beside the new hair |

In the real game, in the salon: the three outfits from all sides, standing, walking, running, on a chair and in the saddle. The parasol in its three ways on new and older outfits, on wooden mannequins, and the pages of Handheld.

Found by looking and corrected: a short skirt that stood up on a chair, wine satin through ruby velvet, dark flecks above a flounce, hair through the brim of the straw hat, a sleeve through the foot of the collar, boots 0.05 pixels too deep while swimming. The last three pieces that changed after their approval, 2-1-21, 2-2-5 and 4-1-32, are at version 2.

Pictures: `asset-library/full-outfit-presets/outfit-preset-pictures` (six of each outfit) and `reference/showcase/outfits-2.3` (four of each and a film, ignored by Git).

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 141.2 MB, release v2.3.0

SHA-256 `4721e24ce497439e8664440ad624e0b2ca8522612dc2280bda14f33ef50db9aa`

## Limitations and next task

* Not tested: two live players, a dedicated server, shader packs, long sessions. The sending of the parasol was checked with the messages alone.
* `compat.py`: some mixtures of new and old pieces touch while she crouches, most of all the short skirt 5-2-59 under a wide overskirt or drapery, and the two new collars on a few bodices. On open necklines the ivory collar 3-2-14 is a plain band. Under five winter coats 34 to 39 percent of it is seen, below the 45 percent of the check. A rule that made it larger looked worse on a low neck and was taken back.
* A fur muff hides the parasol, because both hands are in it.
* AtelierCheck fails if all outfits run in one process, at the first of them. 2.2.0 does the same. The release runs it in four parts, and these pass.
