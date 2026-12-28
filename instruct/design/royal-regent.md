# The royal finish of Scarlet Regent (2.4)

The owner found the crimson gown plain beside Porcelain Reverie, above all from behind, and asked for the same richness in the language of a court: gold, garnet, roses and pearls. The specification fixes the silhouette. So nothing was cut anew. Every trimming is sewn onto the finished cloth of `regent.py`.

| Place | New asset | What was added | Stays as it was |
|---|---|---|---|
| Headdress | 2-1-23 | Gold scrolls on the red fields, garnets on the gold bands, a crest of cast leaves round a large garnet, an embroidered and beaded border on the cap | Padded roll, cap, net |
| Collar | 3-2-16 | Gold lace on the rim, pearls in the scallops, a lily in every second pleat, inside and outside | Pleats, ribs, height |
| Necklace | 3-3-15 | A string of pearls, pearls between the leaves, a garnet drop | Leaves and chain |
| Bodice | 3-1-36 | Scrolls beside the ivory front, on the dark panels and along the back, an embroidered upper edge, pearl buttons, gold lacing between the old buttons | Seams, insert, clasps, buttons |
| Sleeves | 4-1-33 | Lace edge, lily and stone on the petals, a strand of pearls, three embroidered bands | Petals, sleeve, cuff |
| Skirt | 5-2-62, 5-2-63 | Embroidered lace hem, garnets and a rosette on the gold bands, a lily on the ruby panel | Bands, chevrons, wine folds |
| Overskirt | 5-3-30, 5-3-31 | Woven court pattern, a broad gold hem all round, a second lace hung in swags | Folds, train, striped revers |
| Drapes | 5-4-29, 5-4-30 | Hanging gold lace, lilies above the border, gold brocade, pearls from the clasps to the hips | Cut, gold border, clasps |
| Roses | 7-1-31, 7-1-32 | A bunch at all four gathering points, sprays beside the stripes, a vine down each side of the back | New |
| Bow | 7-2-11, 7-2-12 | Garnet satin bound in gold, a brooch, two embroidered tails | New |

Generator `royal.py`, recipe `ga1/royal.json`. The plain pieces 2-1-22, 3-1-35, 3-2-15, 3-3-14, 4-1-32, 5-2-60, 5-2-61, 5-3-28, 5-3-29, 5-4-27 and 5-4-28 stay approved and unchanged. A player can still choose them in the salon.

## Decisions

* **New IDs instead of new versions.** A version replaces the piece in every saved look. The specification forbids that, so the royal pieces are assets of their own.
* **One family of ornament.** Lily, rosette, scroll and leaf come from one set of functions in `needle.py` (`lily`, `relief`) and five cloths: `nd_guipure_vine`, `nd_scroll_vine`, `nd_crest_vine`, `nd_orphrey` and `nd_ogee_vine`. They are drawn, not taken from a picture.
* **A border asks the cloth for its points.** `onto(sheet, distances, offset)` measures from the hem up along each fold. The border therefore has the folds of the cloth and moves with it, on the train too.
* **A pattern on cloth needs every row of that cloth.** With every second row the woven pattern broke up in a run. Lifted higher it came through the gold bands. Now it has the same points as the cloth, 0.045 pixels above it, and ends where the embroidery of the hem begins.
* **A pattern on a wide skirt is set at one height.** Measured anew in every row it shears over the folds. `woven(at=row)` narrows it towards the waist like the cloth itself.
* **The bow is darker than the skirt.** In the wine of the front it vanished in the light of the salon. It is near-black garnet with a gold lining.
* **Plain red remains.** The sides of the back bodice, the upper arms and the field between the woven pattern and the hem carry little, so the gown still reads as red from afar.

## Cost

| Preset | Quads, day skirt | Quads, grand skirt |
|---|---|---|
| Scarlet Regent in 2.3.0 | 99,030 | 99,030 |
| Scarlet Regent now | 125,139 | 125,263 |
| Porcelain Reverie, the benchmark | 100,810 | 101,481 |

A quarter more than before, and the heaviest gown of the wardrobe. Of the 26,000 new quads the overskirt has 5,971, the roses 5,926, the bow 3,124, the drapes 3,010, the sleeves 2,078 and the headdress 1,930. If it must become lighter, begin with the pearls (they are solid) and the rows of the woven pattern, never with the lace. The frame time was not measured.

## Colors

Every cloth of the gown can be dyed by itself: `cloth_of` in `asset.py` now also lists the quarters of a sheet whose four quarters are the same fabric. Before, one dye reached a whole sheet and changed only what matched its main color. The numbers of the cloths moved with this. `Look.recolor` brings the dyes of 2.3 to the right cloth by its name, on this gown and on its plain pieces. Looks saved since 2.4 carry the mark `cloths`, so old numbers are never guessed from the numbers themselves. Another preset that is dressed anew needs the same, or its players lose their colors.

Look at it again after every change: `look_at.py scarletregent "scarletregent +grand" --act 2 --views flank,hip,seat`.

# The refinement of 2.5

The owner wanted the same gown deeper, longer behind and grander at the shoulders, and the stone in the middle of the back bow left exactly as it is. It was compared point by point: its 488 points and its painted picture are the same in 7-2-11 and 7-2-12, and it did not move by more than 0.0005 pixels. Only the cloth of the bow is darker. All pieces keep their IDs and became version 2. Two are new: 5-1-40 and 5-1-41, a dark underskirt for the day and the grand skirt.

| What | In 2.4 | In 2.5 |
|---|---|---|
| Red | `#9c1b28` velvet | Maroon `#85162F`, lit `#A91F36`, shadow `#410C1C`, dark cloth `#241019`, gold `#C6A052` |
| Grand train, furthest point behind | z 21.9 | z 30.4 |
| Train beyond the hem of the day skirt | 9.1 pixels | 17.6 pixels, 94 percent more |
| Width and front of the grand skirt | x 14.4 | x 14.6 |
| Shoulders | Soft petals with a lace edge | Three stiff tiers, each with a gold edge |
| Headdress | | 9.5 percent wider |
| Dark cloth | In the stripes | Also between the folds of the train and in the underskirt |

* `regent.py` has a class `Court` for the long train. It is used only for `grand` = 2, so the plain pieces of 2.3 are made as before.
* The day skirt keeps its cut. Only its colors changed.
* The cloths of the gown have the same numbers as in 2.4, so dyes in saved looks stay where they were. RestCheck has a look of 2.4 that proves it. A trial preset beside `scarletregent` that wears the same pieces moves them to files of their own with other numbers, and RestCheck fails until it is gone.

## Hair and the standing collar, since 2.5.1

The collar 3-2-16 is sewn to the neckline and belongs to the body. Hair belongs to the head. When the head tipped back, or long hair fell, one went through the other. Four things work together now, and all of them only while a collar of `Ruff.STANDING` is worn:

| Hair | What happens | Where |
|---|---|---|
| Any | The rim leans back with the head, the seam stays where it is. The nape is pressed in a little | `Ruff` |
| Loose and long | Rises a little above the rim, is laid over it and falls outside of it. All layers move by the same amount, or lower locks come through the upper ones | `Fit.Comb.drape` |
| Short or gathered | Is taken in behind the collar, never into the head. Less when the head tips back | `Fit.Comb.tuck` |
| In a crouch | Both work in the place of the upper body, which stands lower and leans | `Fit.Comb.seat` |

The collar is measured again only when it moved against the body, and every row of the fields knows its highest value, so most points of the hair are passed over at once. Sharing this short work among the helpers was faster on average but gave single long frames, so the thread that dresses her does it alone. It costs 0.2 to 1.4 ms for each frame, only with this collar.

Neither the collar nor any hairstyle was made smaller. A new collar that stands behind the head only has to be named in `Ruff.STANDING`. `RuffCheck` counts the edges of the hair that cross the collar, for the own hair in 70 poses and for all hairstyles with the head upright.
