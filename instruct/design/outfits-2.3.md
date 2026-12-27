# Promenade, town and court: the three outfits of 2.3

Made from the owner's specification and six pictures. The pictures decided silhouette and cloth. Faces, persons, brands and the character in the red gown were not copied. All three stand on the Classic Court Figure 1-1-1 and wear approved faces.

| Preset | Generator and recipe | New assets | Approved pieces it wears |
|---|---|---|---|
| Ivory Promenade `ivorypromenade` | `promenade.py`, `ga1/promenade.json` | 1-3-38, 2-1-21, 2-2-5, 3-1-33, 3-2-14, 3-5-16, 3-4-10, 4-1-30, 5-1-36, 5-1-37, 5-2-57, 5-2-58, 5-4-25, 5-4-26 | 1-1-1, 1-2-4, 2-3-7, 4-2-16, 8-2-13, 9-1-16 |
| Mayfair Check `mayfaircheck` | `city.py`, `ga1/city.json` | 1-3-39, 2-3-28, 6-2-4, 3-1-34, 4-1-31, 5-2-59, 9-1-33 | 1-1-1, 1-2-4 |
| Scarlet Regent `scarletregent` | `regent.py`, `ga1/regent.json` | 1-3-40, 2-1-22, 2-3-29, 3-1-35, 3-2-15, 3-3-14, 4-1-32, 5-1-38, 5-1-39, 5-2-60, 5-2-61, 5-3-28, 5-3-29, 5-4-27, 5-4-28 | 1-1-1, 1-2-3, 1-3-25, 4-2-13, 8-2-8, 9-1-8 |

## Decisions

* **A modern skirt on the same body.** The short silhouette comes from the cut alone: jacket to the hip, skirt from 9.5 to above the knee. The trait `mini` tells the mod that the legs carry the skirt as they do a close one, but on the first figure.
* **The specification names a small brown bag.** Handbags are never part of a preset, by an older decision of the owner. Any of the five can be added and dyed brown.
* **The pattern of a check must meet at the seams.** The cloth of the jacket is laid out by distance on the body, not by the panel, so lines go round the side seams and over the closing.
* **Stripes run down the revers.** The angle on the body is not the angle of the gown on a wide skirt. Strips are measured along the arc of the cloth, otherwise the outer ones grow wider.
* **A collar leaves room for shoulders.** The first petals touched the fan collar when she folded her arms. They are 2.0 pixels wide now instead of 2.6.
  The round of the sleeve touched its foot too, so its inner side is drawn in (4-1-32, version 2).
* **A hat sits on the hair, not in it.** The straw hat first lay 1.4 pixels lower and the front hair came through its brim. The close-up of the showcase showed it, the tests did not: `compat.py` compares pieces of different outfits, not a hat with its own hair. Look at the close-up of every new hat (2-1-21 and 2-2-5, version 2).
* **White lace of a glove looks like a gap at a red cuff.** The regent wears 4-2-13, whose lace is black.
* **A short skirt that sits.** On a chair and in the saddle its front lies on the thighs and its back hangs from the hips. Which side is the front follows the thighs, so a side saddle works too. `brief` in `Dress.follow`, FinestFashion.java. Look at it with `look_at.py --act 10 --views lap,seat,hip` and act 11.
* **A small heading above a flounce has no second sheet.** The inner sheet of thin cloth came through as dark flecks while she ran. The top edge is rolled inwards instead.
* **A skirt over a skirt needs 0.36 pixels.** With 0.12 the wine satin came through the ruby velvet in a run.
* **A second hairstyle is the other approved one.** The regent has the black low updo of Winter Sovereign, whose fringe leaves the headdress free.

A preset made of new and older assets is a mixed preset. Its switches come from what it wears, and it needs no code.
