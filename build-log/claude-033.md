# claude / 033

2026-12-29T07:29:31.555769+00:00 UTC

Status — released as 2.7.1

## Request and approved scope

Release 2.7.1, the third of five of the roadmap of 2026-12-28: start the released 2.7.0 afresh, repeat the tests of the salon, rendering, hair, collar, neck and mixed looks, correct what is confirmed, change nothing else.

## Starting revision and references

Commit 564c413 (2.7.0). JAR of the release, SHA-256 6fd57bb032458888250661a4098863424ccae574a1bc745a0d31ba8b86a3431b.

## Design decisions and tradeoffs

**Dark patches.** The two faces of thin cloth were bent along different diagonals, 2,141 quads in all outfits. `Mesh.fold` begins every quad at its lowest corner. 81 are left, 66 of them in `nocturne`.

**Slit behind.** The flounce of the underskirts of `woodland` and `burgundy` did not meet itself. Both ends are led to the outer one (`winterwear.joined`). A first version led one end to the other and showed new dark spots at the hem, so it was replaced before the release.

**Layers.** The new `layers.py` found small places where a pleat came through a coat, a drape or a hem. The lower asset is laid closer to the body there, up to 1.2 px. The rows of the ivory front of `verdant` end flat under the gold hem. `royal`, `emerald`, `couturiere`, `celestial` and `promenade` stay as they are.

36 assets have a new version. IDs, dyes and forms are the same.

| ID | Name | Before | Now | Outfit |
| --- | --- | --- | --- | --- |
| 5-1-10 | Embroidered Ivory Front | 1 | 3 | `sapphire` |
| 5-1-11 | Grand Embroidered Ivory Front | 1 | 3 | `sapphire` |
| 5-1-14 | Rosé Embroidered Front | 1 | 2 | `rosempress` |
| 5-1-15 | Grand Rosé Embroidered Front | 1 | 2 | `rosempress` |
| 5-1-17 | Grand Reverie Lace Underskirt | 1 | 2 | `reverie` |
| 5-1-19 | Grand Rosarium Black Underskirt | 1 | 2 | `rosarium` |
| 5-1-22 | Pleated Ivory Estate Front | 1 | 3 | `verdant` |
| 5-1-23 | Grand Pleated Ivory Estate Front | 1 | 3 | `verdant` |
| 5-1-26 | Pinstriped Underskirt | 1 | 5 | `woodland` |
| 5-1-27 | Grand Pinstriped Underskirt | 1 | 5 | `woodland` |
| 5-1-28 | Patterned Burgundy Underskirt | 1 | 5 | `burgundy` |
| 5-1-29 | Grand Patterned Burgundy Underskirt | 1 | 5 | `burgundy` |
| 5-1-30 | Sovereign Dark Underskirt | 1 | 3 | `sovereign` |
| 5-1-31 | Grand Sovereign Dark Underskirt | 1 | 3 | `sovereign` |
| 5-1-32 | Pale Blue Pleated Underskirt | 1 | 2 | `frost` |
| 5-1-33 | Grand Pale Blue Pleated Underskirt | 1 | 3 | `frost` |
| 5-1-34 | Cream Blossom Underskirt | 1 | 2 | `blossom` |
| 5-1-35 | Grand Cream Blossom Underskirt | 1 | 3 | `blossom` |
| 5-2-21 | Plain Ivory Long Skirt | 1 | 2 | `porcelain` |
| 5-2-22 | Grand Plain Ivory Long Skirt | 1 | 2 | `porcelain` |
| 5-2-23 | Pink-Lined Ball Skirt | 1 | 2 | `rosempress` |
| 5-2-24 | Grand Pink-Lined Ball Skirt | 1 | 4 | `rosempress` |
| 5-2-25 | Powder Blue Satin Skirt | 1 | 3 | `reverie` |
| 5-2-26 | Grand Powder Blue Satin Skirt | 1 | 3 | `reverie` |
| 5-2-27 | Black Ruffled Skirt | 1 | 2 | `rosarium` |
| 5-2-28 | Grand Black Ruffled Skirt | 1 | 3 | `rosarium` |
| 5-2-29 | Pleated Damask Skirt | 1 | 3 | `nocturne` |
| 5-2-30 | Grand Pleated Damask Skirt | 1 | 3 | `nocturne` |
| 5-2-31 | Verdant Estate Skirt | 1 | 3 | `verdant` |
| 5-2-32 | Grand Verdant Estate Skirt | 1 | 2 | `verdant` |
| 5-2-33 | Blue-Black Panelled Skirt | 1 | 3 | `mourning` |
| 5-2-34 | Grand Blue-Black Panelled Skirt | 1 | 2 | `mourning` |
| 5-3-11 | Deep Teal Train | 1 | 2 | `rosarium` |
| 5-3-12 | Grand Deep Teal Train | 1 | 2 | `rosarium` |
| 5-3-13 | Nocturne Flounces and Train | 1 | 3 | `nocturne` |
| 5-3-14 | Grand Nocturne Flounces and Train | 1 | 3 | `nocturne` |

## Files and reusable components

`source/.../FinestFashion.java` (`Mesh.fold`), `creation-engine/asset.py` (`dents`), `generators/winterwear.py`, `generators/verdant.py`, `compatibility-engine/layers.py` (new), `Stress.java` (names the press after which frames were slow), `GaitCheck` (rule of the diagonal).

## Validation commands and results

* `python source/build.py`: exit 0, all checks.
* `asset.py reproduce all`: 513 of 513 made the same again. `library_check.py`: whole, 673 assets.
* `wardrobe.py test`: the first run failed, because the comparison went corner by corner and a quad begins at another corner now. `wardrobe.py` turns the quads back before it compares (`turned`). A mirrored or moved quad still fails. Second run: all 55 reference streams as before. This changes a test, not the JAR.
* `LookCheck`: 1,610 mixed looks and 3,895 panels.
* RTX 3050, pictures of the corrected gowns from all sides, standing, running, sitting, crouching: hems, coats and drapes clean.
* RTX 3050, the finished JAR: cold start, 700 random presses, every outfit chosen once, 120 mixed looks, two rounds through the outfits, back to the title. No exception, glError 0, memory falls to 650 MB at the title. Choosing 95 % of frames under 8.5 ms, mixed looks 8.4 ms, none over 50 ms. The first round after the cold start had 19 frames over 50 ms, the presses 17.

## Output name and SHA-256

`Finest-Fashion.jar`, `d93c1a89d7351c7d7c89b486f81f6c70696f0419726e96c144ff024fff25fe10`

## Limitations and next task

* The lace at the back hem of `mourning` in its day form still disappears in part under the flounce of its skirt. This is how the two were laid in 2.1 and needs a proper rework. On the list for 3.0.1.
* The grand form of `rosempress` keeps small places, up to 1 px, at the edge of the drape behind. A deeper dent would show the lining.
* 1,500 random presses had 175 frames over 50 ms in 2.7.0. Slow stretches came at unrelated controls and other programs draw on the same graphics card, so no fault of the mod was found in them.
* Not tested: two live players, a dedicated server with a client, shader packs other than BSL.
* Next: 3.0.0.
