# claude / 036

2026-12-29T16:32:49.579910+00:00 UTC

Status — finished

## Request and approved scope

Release 3.1.0, the first of the three releases asked for on 2026-12-29 ("Next Update Set": prompt, specifications and a text bundle with 17 reference pictures). It adds outfits only. The owner allowed the work, the artistic decisions, the approval of finished assets, and commit, push and release of every stage in advance. No new faces. Handbags and umbrellas are never part of a preset. The five preset changes, the front of Ivory Promenade and the jumping list of the editor belong to 3.2.0, the long tests to 3.3.0.

## Starting revision and references

Starts from 3.0.1 (963395b). All 17 pictures were opened and looked at. They are references for cut, layers, color and material. No person, face, logo or character in them was copied, and no picture became a texture.

## Design decisions and tradeoffs

All 17 pictures became an outfit of their own, no picture was left out and none is a recolored copy of another. The table picture by picture, with what each picture gave and what is our own, is in `instruct/design/outfits-3.1.md`.

* Every outfit wears an approved face that no preset had yet. No new face, no new figure, no new hairstyle. Hair is dyed in the preset itself, which is new (`dyes` in a preset). Shoes are approved ones too. `royalmasquerade` carries the approved fan 8-2-44. No handbag and no umbrella belongs to a preset.
* Reference 5 has real trousers: two legs of cloth, each going with the leg inside it, a seat that stays round the hips when she sits, leg armor left out where cloth covers it. Nothing is hidden to fake them.
* The mask of reference 17 is headwear (2-1-42) that comes off like a hat. It lies on the bone of the face, because pieces on the bone of the head are lifted onto the hair.
* Hanging sleeves (`pearlregalia`, `glacialprocession`, `gildedmeadow`) are part of the sleeves and are drawn without a stole. Hair is not laid over them.
* The long cape of `tealmedallion` stays at the back when the arms reach forward, but only so far that no hair sinks into it.
* The salon has 44 hooks instead of 26, twelve on a rail, and robes of a narrower cut on the rails.
* Water and gliding: the knees reach further forward than a narrow skirt stands off. `FinestFashion.drape` lets such a skirt out over them, all layers by the same measure. Wider gowns are not touched. Older outfits were compared point by point, see below.


## Files and reusable components

* `generators/season.py`: the shared kit of this season (layers, cowls, poufs, borders, frills, strung beads, trousers). One generator per outfit builds on it: `pearlregalia`, `antiquetaffeta`, `ravenrosette`, `winecascade`, `houndstooth`, `rosesoiree`, `evergreen`, `operarobe`, `violetpolonaise`, `cameltartan`, `gildedmeadow`, `moonwater`, `tealmedallion`, `sunsetcascade`, `midnightarcade`, `glacial`, `masquerade`. Recipes in `outfits/ga1`.
* Java: `Couturier`, `Composer`, `Wardrobe`, `Armory`, `Body`, `FinestFashion` (trousers, hanging sleeves, the long cape, knees in water), `Look` and `Salon` (dyes of a preset), `Catalog` (17 ladies), `Chamber` (racks, file format FFR2), `Ruff` (which collars stand, which capes flow), `Loom`, `Purse`.
* The network format is unchanged (`Mail.VERSION`), as only assets were added.


## New assets

182 in all, no 1-1, 1-2, 1-3, 8-x or 9-x among them, so no new figure, face, hairstyle, thing in the hand or shoe.

| Type | Numbers | Count |
| --- | --- | --- |
| Hats and mask | 2-1-34 to 2-1-42 | 9 |
| Veil | 2-2-6 | 1 |
| Earrings | 2-3-30 to 2-3-45 | 16 |
| Bodices | 3-1-37 to 3-1-53 | 17 |
| Collars | 3-2-17 to 3-2-24 | 8 |
| Necklaces | 3-3-16 to 3-3-24 | 9 |
| Waist | 3-4-11 | 1 |
| Sleeves | 4-1-34 to 4-1-48 | 15 |
| Gloves | 4-2-22 to 4-2-26 | 5 |
| Underskirts | 5-1-42 to 5-1-69 | 28 |
| Skirts and trousers | 5-2-64 to 5-2-95 | 32 |
| Overskirts | 5-3-32 to 5-3-59 | 28 |
| Drapery | 5-4-31 to 5-4-34 | 4 |
| Stoles, robe, cape | 6-1-17 to 6-1-19 | 3 |
| Jacket | 6-2-5 | 1 |
| Flourishes | 7-1-33 to 7-1-36 | 4 |
| Bow | 7-2-13 | 1 |

Reused: figure 1-1-1 (1-1-3 for `cameltartan`), 17 faces 1-2-9 to 1-2-19, 1-2-21 and 1-2-23 to 1-2-27, 20 hairstyles, 6 pairs of shoes, the fan 8-2-44.

## Validation commands and results

RTX 3050 on the Dell monitor DEL400D only.

* Every point of the 26 older outfits in 13 movements, both forms, with and without fan, was compared with 3.0.1: 676 of 676 the same to the last bit. A first version let every gown out over the knees in water and changed them. That is why the trait `narrow` exists.
* Every release check. New in them: swimming and gliding seen from the front in `KneeCheck`, which found a knee through narrow new skirts. The ten older gowns measured with it were clean before and after.
* Limits that changed, each with its reason in the test: the feet in water may reach 25.4 instead of 25.3 (there is no floor), hands gathered under a flowing cape are covered, the ruffles of `sunsetcascade` show their own undersides, shoes under trousers are no knees, a foot seen under a rear hem that swings up, before the inside of the front, goes through nothing (a leg through the rear cloth still counts), wooden arms are turned without sleeves of their own.
* In the game: all 17 in both forms standing, running, jumping, crouching, riding, swimming and gliding, in armor, with the head up and down behind standing collars, at the waist from three sides, and with pieces taken off. Walking and sprinting in a real world.
* A look of each of the 17 put on, with six returns into the world and three reloads of all resources between them: every look was kept (`worn`).
* The whole salon visited twice, 1700 random presses in two window sizes: no exception, `glError` 0.
* `duet.py`: two players see each other's looks, passed.
* BSL v8.4: all 17 and twelve mannequins, no exception, `glError` 0.
* `compat.py --random 300 --seed 31`: 300 looks with pieces of all outfits, no broken point. 148 of 1793 measured layers stand out (8.3 %, 105 of 1199 or 8.8 % in 3.0.1).
* `reproduce all`: 737 of 737 the same. Library whole (897 assets), pages up to date.
* `python source/build.py` from a clean copy of the commit: all checks passed, no Forge reference unresolved, published.

3.0.1 against 3.1.0 with the same looks, one game at a time and nothing else working, two runs each:

| Plan | median ms | 95 % ms | 99 % ms | slowest ms |
| --- | --- | --- | --- | --- |
| Reverie, standing | 4.31, 3.90 / 4.13, 4.62 | 5.69, 4.94 / 5.47, 6.08 | 6.31, 5.45 / 6.34, 6.88 | 8.0, 6.6 / 11.7, 9.1 |
| Scarlet Regent, standing | 5.38, 5.53 / 5.12, 5.19 | 6.68, 7.49 / 6.44, 6.27 | 7.09, 8.78 / 7.18, 7.01 | 8.4, 10.0 / 11.3, 9.2 |
| salon open | 9.53, 8.82 / 8.92, 9.66 | 10.98, 10.89 / 10.55, 11.53 | 11.49, 12.62 / 11.56, 12.58 | 14.5, 15.8 / 18.0, 13.4 |
| choosing every outfit (26 / 43) | 11.37, 10.51 / 12.34, 13.14 | 26.0, 25.0 / 28.4, 29.1 | 46.3, 46.7 / 41.9, 45.7 | 72, 71 / 69, 80 |
| mixed looks every 250 ms | 16.36, 15.42 / 16.42, 16.28 | 37.1, 36.1 / 35.0, 38.1 | 51.4, 51.1 / 51.0, 51.4 | 64, 63 / 66, 65 |

The differences are no larger than between two runs of the same version. The heap after the whole plan is 1.33 GB instead of 1.15 GB, as there are 17 more outfits to hold. The richest new gowns, standing: Evergreen Winter Ball 8.45 ms, Midnight Arcade 7.41, Glacial Procession 6.46. The trousers: 3.37. Twenty dressed mannequins: 5.13.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, version 3.1.0, 330.7 MB, SHA-256 `210e489e52cb2234535826e5ffa2932afce8cddd9e5959e1995cb6c042c86bfe`.


## Limitations and next task

* While she walks, the edge of the petticoat shows below the rear hem of `pearlregalia`, `crimsonoperarobe` and `royalmasquerade`. It is cloth that hangs there and was left.
* The leftovers of 3.0.1 (small spots on `verdant`, `rosempress`, `rosarium`, the train of `nocturne`, very full curls under deep bonnets, the raised thigh of `mayfaircheck`, a long train below a boat) are work for 3.2.0.
* Not tested: a dedicated server with a client (its terms have to be accepted by the owner), players on two computers, shader packs other than BSL.
* Next: 3.2.0, five changes of presets, Ivory Promenade, lists that jump, corrections.
