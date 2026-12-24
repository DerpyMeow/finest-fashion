# claude / 018

2026-12-24T03:01:19.524042+00:00 UTC

Status — complete, awaiting the owner's judgment in game

## Request and approved scope

Atelier brief: inspect the project, choose the improvements independently, build one experimental edition that is clearly better, keep every character, outfit, option and the original release. No new outfit.

## Baseline

Branch `atelier`, created from main at 0d7c056. Nothing is committed. Baseline JAR SHA-256 d8cf086b748e6f4a8eec9cc7d0040af4e92545791503e6c3f39d7167e899473c, copied to other/atelier-baseline/Finest-Fashion-TO1-baseline.jar and also in Git at 0d7c056 as latest-jar/Finest-Fashion.jar.

## Audit

For the first time the mod was run in the real game: Forge 47.4.0, a separate instance with a throwaway world, never the owner's saves or mods. A small test-only mod placed the camera, dressed the player and took pictures.

1. With Oculus and a shader pack every outfit looked faceted. Oculus replaces the normals of all quads with one flat normal each. Blonde hair turned silver.
2. With the pack, ten of the twelve outfits ran at 18 to 23 fps where the empty scene ran at 220. Every frame was bent twice, because the pack also draws shadows.
3. Without a pack an outfit cost 1.6 to 6.2 ms per frame, nearly all on one processor core.
4. All fabrics were equally matte. Chins and lower faces were gray. Nothing cast a contact shadow.
5. Lace and hems flickered at a distance, because textures had no smaller levels.
6. Cloth changed speed abruptly at every game tick.

## Priorities

Smooth shading and speed first, since both affect all outfits and everyone with a shader pack. Then fabric lighting, faces, contact shadows and filtering, which decide the look without a pack. Then motion. No asset had to change, so approved designs stay exactly as they are.

## Changes, all for all twelve outfits

| Change | Files |
|---|---|
| One capture per frame, reused for shadow passes, written straight into the game's buffer | Loom.java |
| Panels bent on up to four threads | Hands.java, FinestFashion.java |
| Fabric lighting for 14 materials | Weave.java, shaders/core/fabric |
| Material table made from the recipes | surfaces.py, build.py, wardrobe.py |
| Contact shadows worked out in the background | Shade.java |
| Smaller texture levels per atlas tile, anisotropic filtering | Weave.java |
| Evenly lit faces | Loom.java, fabric.fsh |
| Rounded spring motion | FinestFashion.java |
| Look: Atelier or Classic | Menu.java, Atelier.java |
| Release compared with the real Forge | library/forge_check.py, source/build.py |

New techniques are described in instruct/technical/atelier-rendering.md.

## Rejected

* Lighting the back of a cloth with a flipped normal. It darkened white trims, Rosé's neckline and Seraphina's comb, since some panels are wound inside out.
* Plain multiplied shadows. White lace turned gray. Replaced by a color-dependent bounce.
* The first satin and feather highlights were too strong and were reduced.
* Bending on the graphics card. Too many special motions per outfit, and shader packs replace the program.
* Smaller asset files. Not needed for the goal.

## Validation

Offline
* All previous checks pass, 55 reference streams identical in Classic.
* New AtelierCheck: 144 scenes, 31,338,516 corners. Largest difference from Classic 0.0000055.
* 31 entries of the JAR, among them every mesh, atlas and face, are byte-identical to the baseline. Of the old entries only classes and mods.toml changed, and the shader files, new classes and surfaces.txt were added.

In the real game, with the published JAR
* All twelve outfits from four cameras, without mods and with Embeddium, Oculus and Complementary Reimagined r5.10.
* Without a pack: first person, inventory, menu, night, glowing, invisibility, 48 quick outfit changes, resource reload in Classic and Atelier, a missing shader. No errors, no graphics errors, steady memory. First person, inventory and menu ran with Embeddium and Oculus installed.
* With the pack: turning, sprinting, jumping, crouching, three fan poses, reload.
* All toggles off and all on for each outfit were viewed in a development build shortly before the release.

Two faults were found this way and fixed. The glowing outline was missing. And the first published JAR passed every offline check but crashed in the game, because a stand-in class had a wrong parameter type. It was withdrawn within minutes, latest-jar was restored, and forge_check.py now blocks such a release. It also found that anisotropic filtering had been compiled out.

## Performance

RTX 3050, i7-13700K, 1600x1000, same flat world, camera and time, no frame limit, three seconds per outfit after a short warm-up, game run alone. Mean / 99th percentile frame time in ms.

| | Before | After | Before, shader pack | After, shader pack |
|---|---|---|---|---|
| none | 0.334 / 1.260 | 0.344 / 1.269 | 4.549 / 8.149 | 4.625 / 8.099 |
| violet | 1.885 / 3.027 | 0.795 / 1.784 | 16.867 / 17.990 | 5.705 / 9.029 |
| crimson | 3.488 / 4.702 | 1.365 / 2.291 | 29.718 / 30.883 | 6.406 / 10.103 |
| winter | 5.504 / 6.552 | 2.424 / 10.267 | 50.465 / 51.644 | 8.572 / 15.694 |
| rose | 6.199 / 7.371 | 2.319 / 3.227 | 56.280 / 57.474 | 8.268 / 11.188 |
| emerald | 5.634 / 6.679 | 1.879 / 2.772 | 48.349 / 49.646 | 7.717 / 11.365 |
| celestial | 6.054 / 7.130 | 2.030 / 2.960 | 53.093 / 55.858 | 7.878 / 11.287 |
| accused | 4.627 / 5.688 | 1.625 / 2.500 | 43.150 / 44.791 | 7.336 / 10.843 |
| empress | 6.467 / 7.607 | 3.345 / 4.416 | 53.079 / 54.392 | 7.842 / 11.578 |
| couturiere | 6.566 / 7.749 | 2.417 / 3.272 | 54.579 / 57.664 | 8.226 / 11.375 |
| sapphire | 6.046 / 7.102 | 2.191 / 3.218 | 52.343 / 54.486 | 8.011 / 11.839 |
| porcelain | 6.045 / 7.140 | 1.914 / 2.724 | 46.615 / 47.541 | 7.560 / 11.137 |
| rosempress | 6.485 / 7.657 | 2.020 / 2.835 | 52.259 / 53.904 | 8.057 / 11.469 |

Standing still on one computer. Other machines, busy worlds and long sessions were not measured. Winter is the first large outfit of the run and includes Java's own warm-up. In a separate warmed-up run with a development build it had 2.07 / 3.04 ms (before 5.49 / 6.63). The pause when an outfit is worn for the first time is about 110 ms in total (before about 160).

## Remaining issues

* The first wearing of an outfit still causes a short pause.
* For up to a second after a new kind of outfit appears, frames can take about 14 ms while Java warms up.
* With the fur stole the skirt is bent on one thread, so Seraphina gains least.
* The Look choice is not saved between sessions.
* Not tested: OptiFine (it gets the slower ordinary route), other shader packs, other graphics cards, riding, swimming and gliding in the new path, long play sessions, and motion judged by eye. Pictures show single moments only.
* The test mod and its launcher are not in the repository.

## Build

`python source/build.py`, with WARDROBE_JAVA pointing to a JDK if needed.

latest-jar/Finest-Fashion-Atelier.jar, version 6.2.0-atelier.1
SHA-256 bc44f184cfa1765c6eefecced3f571a7f029197ce56e433b40a1126fde5ee2a1

## Return to the baseline

* In game: menu, Look, Classic. Or start with `-Dfinest_fashion.classic=true`.
* Whole mod: remove Finest-Fashion-Atelier.jar from the mods folder and put in other/atelier-baseline/Finest-Fashion-TO1-baseline.jar. Never both.
* Source: main is untouched. `git switch main` after committing or stashing this branch.
