# claude / 017

2026-12-23T09:12:18.017236+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Three complete, independently selectable outfits from the Three-Outfit Production Brief and three illustrations, with hairstyles, fans, headpieces, optional wraps and toggles. All earlier outfits, controls and settings stay. The owner gave creative discretion for details the references do not show.

## Starting revision and references

RC1.2, SHA-256 79bdaca77555d039832697391199cada18bb76c926a0eec470e82adeb3abdc3a, kept locally in source/build/previous/Finest-Fashion-couturiere-rc1.2.jar. The illustrations are in reference/latest (ignored by Git until accepted): to1-sapphire-aristocrat.png, to1-porcelain-duchess.png, to1-rose-empress.png.

## Outfits

| | Sapphire Aristocrat | Porcelain Duchess | Rosé Empress |
|---|---|---|---|
| Id, position | sapphire, 10th | porcelain, 11th | rosempress, 12th |
| Character | Isolde (new) | Rudbeckia, called Elise in the brief | Rosalie (new) |
| From the reference | Navy open gown, ivory front, blue bows, gold braid, elbow lace, gloves, spiral curls, tilted flowered and plumed hat | Blue bodice band, brocade corset, puffs, black gloves and choker, temple clip, hip drapes, white flowers, long fading ribbons | Heart emblem, off-shoulder ruffles, crossing ivory lengths, blush skirt, hip bows, trimmed panels, scroll ornaments, side ponytail, heart lock, bow |
| Inferred | Back, inside of the hat, long curls | Back drape and back panel, updo | Back, inside of the train, long waves |
| H on / off | Court curls / long curls | Approved long waves / Couturière updo | Side ponytail / long waves |
| Y | Hat | Clip, fitted to each hairstyle | Bow, fitted to each hairstyle |
| N, off by default | Ivory lace wrap | Pale blue lace wrap | Blush lace wrap |
| U | On | On | Off |

G, I, V and B work on all three.

## Component reuse

| Component | Reused | New |
|---|---|---|
| Body, neck, arms | empress.skin, shoulder, bare, ARM | none |
| Faces | penelope.face mesh, brushwork copied from empress.portrait. Porcelain uses the original face | faces.portrait with parameters |
| Hair | court.scalp and bangs, couturiere updo, accused.strand, penelope.head | ringlet, fringe, drawn, scalped, sweeps |
| Skirts | couturiere's method: pleat, lined edges, needlework | Gown class, tuck, on_cloth |
| Trim | couturiere.Thread painter, winter.boot | plume, flower, bow and loop, curl, sheets of four cloths |
| Wrap | capelet slot and its arm binding | atelier.wrap |
| Fan | existing slots, poses and grip | leaf, ribs and handle for each gown |

## Design decisions and tradeoffs

* Lace wraps replace the optional stoles, so no fur asset is touched.
* Hair and headwear are independent on all three.
* The hip bows of the Rosé Empress sit behind the arms, further back than drawn. At the side they pass through the resting hands.
* Sapphire and Rosé start narrower at the hip than drawn, for the same reason.
* Isolde and Rosalie are working names in the menu.
* The menu has a second row of characters, because five no longer fit a small screen.

## Files

New: generators/atelier.py, faces.py, gala.py, sapphire.py, porcelain.py, rosempress.py, outfits/to1/*.json, characters/isolde.json and rosalie.json, tests/GalaCheck.java, instruct/design/gala-gowns.md.
Changed: generators/build.py and materials.py (dispatch), wardrobe.py and source/build.py (catalog), Wardrobe.java, Menu.java and FinestFashion.java (names, Porcelain's hair, hand rest, crouch clearance and first-person cuff for the new gowns only), CouturiereCheck.java (no longer requires last place), manuals and ledgers.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical. All sources compile against the installed Forge 1.20.1 client.
* GalaCheck on each gown: 64 settings standing and crouched, 8 movements with both skirts, both grips, four fan poses with each hairstyle and wrap, settings kept through all outfits. MenuCheck 138 clicks, ArmCheck 384 views. All older outfit checks passed.
* Compared with RC1.2, 33 entries are identical, including every older mesh and texture. Changed: index.txt, Wardrobe, Menu and FinestFashion$Dress classes. Added: six files for the new gowns.
* A second generation of the three gowns matched the JAR byte for byte.

| | Sapphire | Porcelain | Rosé | Limit |
|---|---|---|---|---|
| Peak quads in any setting | 63,828 | 64,373 | 64,944 | 65,000 |
| Lowest hem (floor 24) | 23.74 | 23.74 | 23.74 | |
| Longest reach behind | 20.3 | 20.2 | 24.0 | 32 |
| Largest stretch of an edge | 1.43 | 0.75 | 0.81 | |
| Materials | 16 | 14 | 16 | 16 |

* Private stills reviewed: front, sides, back, overhead, low, face, idle, walk, sprint, crouch, jump, turn, raised and turned head, item use, fan, wrap, both hairstyles and skirts, first person.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — d8cf086b748e6f4a8eec9cc7d0040af4e92545791503e6c3f39d7167e899473c. 80.5 MB, before 61.0 MB.

## Limitations and next task

Not launched in Minecraft. FPS, shader look, texture memory and live clipping are unverified. Resting hands touch the upper folds of the wide skirts. In a crouch the longest curls and waves lie on the skirt and may dip into it. First live check: the TO1 line in instruct/workflow/qa.md.
