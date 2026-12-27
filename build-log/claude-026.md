# claude / 026

2026-12-27T01:01:32.160467+00:00 UTC

Status — complete, released as 2.2.0

## Request and approved scope

The owner asked for the asset library described in `asset-library/asset-library-formatting`: every garment a reusable asset with a permanent ID, the 22 approved outfits migrated without a visible change, the ten outfits of 2.1 set aside, tools, guides, tests, then commit, push and a release without a further question.

Decided by the owner on 26 December 2026:

* Every form has its own ID (day, grand, each hairstyle, with and without gloves).
* Pieces of the ten outfits in saved looks are replaced for good.
* All extras of 2.1 are kept: five handbags, stockings, nails.
* The order of sliders and automatic fit stays as it was. This departs from the specification, which wants the fit first.

Assumed and announced: everything that only the ten wore rests with them (three jackets, bouquets, slender figure, three characters), and so does the archived Obsidian Couture.

## Starting revision and references

`de8ab4e` on main, release 2.1.1 (SHA-256 `2ebae3427f4a0ba76021c930ba2b5c8357fb835300ce49331b40116d4aebfd0e`). References were the photos in reference/showcase and the 2.1.1 JAR itself.

## Design decisions and tradeoffs

* **Finished assets, not recipes, are the source of the build.** The library stores geometry and pictures. An approved asset can't change because a generator, NumPy or a shared function did. The recipes stay beside the assets as their reproduction.
* **The JAR keeps one mesh file and one picture for each outfit.** `other/assembly` says which panel of which asset comes where, so drawing, memory and speed are as before. Assets without a plan get files of their own.
* **Same means the same.** Panels were merged into one asset if no point is further apart than 0.0005 pixels and the cloth is identical pixel for pixel. 519 IDs were given, 403 approved and 116 resting.
* **IDs in saved looks are additional.** A look still names its source and since now also its asset. Older versions ignore that.
* **A general fix before single rules.** Bows and drapes sank into the overskirt of their own outfit when it was let out over a foreign skirt. `Fit.adapt` now remembers how far each outfit was let out, and what lies on it goes along. Ten rules in `specific-fittings` remain, all for two combs.
* The stylist's racks and dress stands no longer show the ten outfits. They carry second copies of approved gowns.

## Files and reusable components

* `asset-library/engine/other-engine`: assetlib, assemble, wardrobe, preset
* `asset-library/engine/creation-engine`: asset.py, generators and recipes from the old library
* `asset-library/engine/compatibility-engine`: library_check, compat, look_at, forge_check, tests. New tests: RestCheck, CombineCheck, library_test
* `instruct/showcase`: `--presets` for six pictures of each preset, `look` for any combination
* Java: Catalog, Look, Trunk, Mail, Chronicle, Closet, Composer, Wardrobe, Couturier, Salon, Armory, Body, Fit
* `/library` moved to `asset-library/old-library`

## Validation commands and results

Against 2.1.1:

| Check | Result |
|---|---|
| `assemble.py compare` with the 2.1.1 JAR | 48 files identical. Seven mesh files differ by at most 0.0005 pixels, in 23 panels that now share one asset |
| 88 photos in the game beside the 88 of 2.1.1 | The outfits match. Differences are idle sway, one arm pose and the gown on the salon's stand |
| `wardrobe.py test` | 55 reference streams of VV1.4 identical except shoes, fan and the hand that holds it, as in 2.1.1. An asset of each stored type survives OBJ export and import |
| `asset.py reproduce all` | 360 of 360 assets with a recipe are made the same again. 43 have none: the two oldest gowns, body, handbags, hosiery, nails |

Offline, on the release JAR:

| Check | Result |
|---|---|
| `source/build.py`, every check of the mod | Passed: each outfit in 64 settings, 1,276 mixed looks, movements, hair, armor in every material, handbags, mannequins, server messages, salon |
| RestCheck | 250 looks of 2.1.1, also with pieces of the ten outfits, are read and drawn. 2,576 places named by asset ID |
| `compat.py --random 300` | No broken point. 125 of 1,643 measured layers stand out more than in the presets, mostly full underskirts in a crouch and high collars |
| `compat.py --hidden` | 3,265 pairs. Four pieces fall just below 45 percent (41 to 45), named in the compatibility guide. Before the fix in Fit and the ten rules it also found two combs, six bows and flourishes and one drape |
| `forge_check.py` | All outside references and classes match the installed Forge 47 |

In the real game (Minecraft 1.20.1, Forge 47, hidden window, world of its own): six pictures of each of the 22 presets, about twenty mixed looks, a trial skirt and jacket that went through the whole pipeline and were removed again, and an old wardrobe with the Swan Vow, which became its heir with the backup beside it.

Faults found and corrected on the way: OBJ and recipe materials with fewer than five cloths lost their fabric pattern, the scalloped fur hem of Winter Blossom could not be made alone, the converted wardrobe was not written in single player, a plain robe with loose sleeves stood in the salon.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 128.0 MB, SHA-256 `66bf05c3d187fa00e5a5b9871749e8517c03a2e9a5589ea0874ce8fc4c6406a5`. Published as release v2.2.0 in the private repository.


## Limitations and next task

Not tested: two live players on one server, the change of saved looks on a dedicated server, shader packs, a long session. The owner has not judged this version.

Known and left as they are, because 2.1.1 had them too: the dark red line at the hem of the grand Rose Princess train, two handbag poses in which the Minou Bow is mostly covered, pieces that exist only for the grand skirt. See the compatibility guide.

Next: the first new asset through the pipeline, from a specification by ChatGPT. The type Jacket is empty and free for it.
