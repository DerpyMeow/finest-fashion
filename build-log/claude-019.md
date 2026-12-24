# claude / 019

2026-12-24T05:30:10.388125+00:00 UTC

Status — released as 6.3.0-atelier.2

## Request and approved scope

Finest-Fashion-Couture-and-Winter-Specification.txt with nine references: four corrections, five couture gowns, five winter coats, the shared tools they need, no loss of speed.

## Starting revision and references

0788675 on branch atelier. JAR bc44f184cfa1765c6eefecced3f571a7f029197ce56e433b40a1126fde5ee2a1, kept in other/couture-baseline.

## Corrections

| Problem | Cause | Change |
|---|---|---|
| Flat, bright faces | The fabric shader held faces near 0.90 brightness and Loom flattened their normals | Faces take the normal directional light with their own normals. The fast path is unchanged |
| Violet lace stole lost purple and brown | The texture filter treated sheer lace as a cut-out | `Atelier.veil` draws those textures as sheer cloth. The original asset is unchanged, nothing was redrawn |
| Isolde's long curls open at the temple | No hair under the swept front | Close hair and tapered locks along the hairline |
| Isolde's rear sash | Did not exist | Powder blue sash, bow and two tails, on by default, key Z or menu |

## New looks

| Id | Wearer | Peak quads | Median frame ms, one run |
|---|---|---|---|
| reverie | Rudbeckia | 67,664 | 2.79 |
| rosarium | Penelope | 69,961 | 2.61 |
| nocturne | Seraphina | 69,288 | 2.36 |
| verdant | Rudbeckia | 69,752 | 2.85 |
| mourning | Isolde | 69,954 | 3.04 |
| woodland | Rudbeckia | 43,998 | 1.81 |
| burgundy | Penelope | 58,035 | 2.21 |
| sovereign | Seraphina | 52,871 | 1.61 |
| frost | Isolde | 47,681 | 2.04 |
| blossom | Rosalie | 51,792 | 2.34 |

## Design decisions and tradeoffs

* See instruct/design/couture-and-winter.md. Trims are placed on a height map of the cloth below them.
* Muff and fan exclude each other. She keeps the muff while running.
* For Rudbeckia, H gives the outfit's own style or her approved long waves.
* Choices are saved in config/finest_fashion-wardrobe.txt (Keep.java). It holds outfit ids and numbers only.
* The JAR would have been over GitHub's 100 MiB limit. pack.py stores meshes and pictures losslessly smaller. The ten new meshes are also rounded to 1/32768 block. Older meshes are bit for bit the same.

## Files and reusable components

New: generators tailor, needle, reverie, rosarium, nocturne, verdant, mourning, winterwear, pack. Six hair profiles. Keep.java, KeepCheck.java. Ten recipes in library/outfits/cw1.

## Validation commands and results

* `python source/build.py`: all checks passed, 205 outside references and all classes match Forge.
* `python library/wardrobe.py test`: 55 reference streams identical.
* Compared with the previous JAR after unpacking: 44 files identical. Of the older outfits only sapphire changed.
* Real Minecraft 1.20.1 with Forge, test world: all 22 outfits seen front and back. New ones also running, crouched, with fan or muff, every hairstyle from behind and above. Ten new looks with Complementary Reimagined, Oculus and Embeddium. First person for woodland and verdant. Menu opens. Save and restart tested. Published file run for movement and menu.
* Speed, released code against the previous release, no shaders, alternating runs. Sum of the median frame times of the twelve older outfits: 24.3 ms now, 25.2 ms before. GPU time equal, sapphire +0.05 ms from the sash. One of the two old runs was disturbed by other load and is left out. Hats and back hair of three coats were adjusted after this test.

Faults found in the game and fixed before release: wrong hair as second style on three looks, hats cut by the fringe or floating, open back of the hair on sovereign and blossom, bonnet bow inside the knot.

## Output name and SHA-256

latest-jar/Finest-Fashion-Atelier.jar, 100,608,609 bytes
d44c312ae30388e6845d7951998cbad70f1765d0206245d1cc2a6c8452ec1503

## Limitations and next task

* Not tried in the game: riding, swimming, elytra, items in hand and maps with the new looks, multiplayer servers, other shader packs, OptiFine, the menu buttons with a real mouse. The offline checks cover menu buttons and most fallbacks.
* No speed numbers with shaders for this release.
* With the head turned and lowered as far as it goes, a little collar fur can show by Rudbeckia's chin on Woodland Heiress.
* The JAR is 96 MiB. The next outfits need smaller pictures or another way to publish.
* The owner has not judged the looks yet.
