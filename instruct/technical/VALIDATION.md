# Validation and release notes

## PV2.1 release checks

The candidate JAR runs the full catalog probe followed by checks for Winter, Rose, Emerald and Celestial. CelestialCheck covers 32 combinations of G, H, U, Y and I, upright and crouched. It verifies the blink and outfit atlas, moving star intensity, single and double sprint grips, all four fan poses, accessory restoration and the absence of a stole. The largest visible PV2.1 combination contains 63,803 quads including the fan. The offline renderer and API fixtures cannot measure live FPS, shader behavior or every game pose.

## PE1.1 release checks

The default build runs PenelopeCheck with the two earlier wardrobe tests and the common movement probe. It checks the portrait and blink atlas coordinates, detects inherited Ruby materials, checks the 16 length, hair, capelet and glove settings standing and crouched, exercises running with and without the fan and checks restoration after a full cycle. Emerald Heiress has 25 mesh panels and at most 63,230 generated quads. Its default pose uses 57,505 quads. These checks run on Java fixtures. Live shader blending, camera angles, actual pose matrices and frame time still need Minecraft.

## VV3.1 Rose Princess checks

The production build includes both Winter and Rose tests. Rose uses 18 panels and an atlas of 2048 × 2048. Its default pose emits 65,485 quads including the inherited meshes. The test checks the 16 combinations of veil, hairstyle, length and gloves standing and crouched. It also checks the dress lift, fan handoff, settling and settings after a complete wardrobe cycle. The common probe exercises four fan poses and item use. These checks use offline API fixtures. Inspect transparency, performance and fit in the game, especially with shaders.

## VV3.1 Winter Duchess checks

Running python wardrobe.py build compiles 18 winter panels and a 2048 × 2048 atlas. It runs the movement probe and WinterWardrobeTest against the assembled candidate before writing the release. The default pose emits 59,609 quads including inherited parts. The generator limits refer to authored pieces alone.

The winter test exercises 32 combinations of length, hair, glove, cape and hat settings standing and crouched, both sprint grips, the combined fan and skirt pose, and outfit switching with state restoration. The generic movement probe exercises all four fan poses and held items. These checks passed offline. Inspect the fit and frame times in Minecraft before treating it as game-tested.

## Framework regression suite

Tested with Python 3.12, NumPy 2.3.5 and a JDK 21 compiler targeting Java 17 class files. A full JDK with the compiler module is required for the build. No external Python dependency beyond NumPy is needed. The Java compilation uses the recovered VV1.4 API fixtures in tests/stubs. Only FinestFashion, Wardrobe and Menu runtime classes ship in the mod. Game, Forge and test classes are excluded.

| Check | Outcome |
|---|---|
| 45 registered pattern names and 14 material finishes | Passed geometry and texture smoke tests. Some names share implementations |
| Repeat generation of fitting sample | Identical packed geometry and PNG |
| Invalid IDs, conflicting masks, missing materials, invalid sizes, collapsed faces and excess budgets | Rejected by the sample checks |
| Fitting entry | 16 compiled panels, up to 15,917 generated quads. Default pose with inherited parts yielded 22,850 quads |
| Accessory entry | 3 compiled panels, 81 added quads, 41,296 total default quads with the fur wrap |
| Catalog switching | Test build switched across the originals and both fixtures and restored their settings |
| Original and Crimson regression | 55 captured pose outputs were byte-identical in the stock and empty-catalog builds. Since 2.1 the shoes may differ, see collection-2.1.md |
| Movement | Offline tests exercised walking, sprint, crouch, turning, settling, switching hands, items, fan, glove, teleport and reset |
| Packaging | JAR archive integrity and Java class version checked. Startup probe renders each supplied entry |

The automated checks compare emitted geometry and exercise selected state combinations. They do not establish visual equivalence at all angles. The test API uses simplified transforms and does not launch Minecraft or run its GPU pipeline. FPS, actual Forge loading, rendering order with shaders, arm collision with arbitrary custom layers, transparent sorting and live key conflicts need client testing. The most likely areas for manual fitting are scalp transitions, elbows, cuffs, long hair against a cape, and translucent mesh overlap. The generator supplies adjustable controls rather than a universal collision solver.

## Release routine

1. Run `python wardrobe.py test`. Use `python wardrobe.py validate examples/fit.json` for a quicker authoring check.
2. Build a fresh JAR with every intended entry in order. Exclude examples from a production release.
3. Back up the current installed JAR. Put only the new Rudbeckia JAR in a separate test profile on Forge 47 for Minecraft Java 1.20.1. Confirm K begins off and J cycles the intended entries.
4. Check both base outfits before trying new pieces. For new entries inspect front, side, back, rear three-quarter and top views. Repeat in each gown length, hat, hair and outerwear configuration.
5. Exercise both fan hands, all fan poses, held items, two occupied hands, running with and without accessories, looking up, crouching, turning in place, jumping and abrupt stops. Test both standard and slim player types.
6. Compare frame times with the cosmetic off and on in the same world and with the same shaders. Check memory after selecting each entry. Start with fewer high-density fur tufts and less layered translucency if a scene becomes expensive.
7. Save the build, kit, JSON and custom input assets together. To roll back, remove the replacement JAR and restore the untouched baseline.
