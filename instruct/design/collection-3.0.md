# The pieces of 3.0

Forty-two designs that belong to no outfit, and new versions of the three older umbrellas. No preset brings any of them. All motifs are our own: no logo, monogram or printed pattern of a real house was copied, and the houses of the bags are invented.

A cloth of an asset can be dyed by itself. The lists name every cloth in the order in which its dye is saved. Never change that order. A new cloth goes to the end.

## Handbags, 8-3-6 to 8-3-17

`generators/purses.py`, `outfits/ga1/purses.json`. Each answers one photo of the owner's plan of 2026-12-28, by number. Taken from the photo: the kind of bag, its proportions, how it closes and how it is carried. Invented: clasp, emblem, pattern and name.

| ID | Name | Photo | Cloths |
|---|---|---|---|
| 8-3-6 | The Polestar Velvet | 1 | velvet, side, edge, thread, lining, dark, gold, stone |
| 8-3-7 | The Acorn Crescent | 2 | canvas, leather, edge, thread, gold |
| 8-3-8 | The Harbour Denim | 3 | denim, denimdark, thread, coral, dark, gold |
| 8-3-9 | The Lyre Baguette | 4 | patent, patentside, edge, thread, lining, gold, stone |
| 8-3-10 | The Palatine Croco | 5 | croc, leather, edge, thread, lining, gold |
| 8-3-11 | The Lavender Matelassé | 6 | quilt, leather, thread, lining, dark, gold, stone |
| 8-3-12 | The Night Owl Tote | 7 | quilt, leather, thread, lining, dark, gold, stone |
| 8-3-13 | The Regatta | 8 | quilt, cream, navy, thread, lining, gold |
| 8-3-14 | The Folding Screen | 9 | leather, edge, thread, lining, dark, gold, pearl |
| 8-3-15 | The Rose Palace Duet | 10 | rose, cream, thread, lining, gold |
| 8-3-16 | The Admiral | 11 | navy, smooth, edge, thread, lining, gold, stone |
| 8-3-17 | The Sealed Letter | 12 | quilt, leather, thread, wax, lining, dark, gold |

Every bag has a front, a back, a base, gussets, an edge with thickness, a lining where it opens, seams with stitches, and cast hardware. The later bags are files of their own, unlike the first five. `Purse.single` gives each its size, the eyelets of its strap, its grip and the ways it can be carried. A tote with two short handles has no shoulder strap, so *shoulder* and *across the body* are not offered for it.

## Umbrellas, 8-4-4 to 8-4-13

`generators/canopies.py`, `outfits/ga1/canopies.json`.

| ID | Name | Cloths |
|---|---|---|
| 8-4-4 | Rose Arbour Parasol | canopy, lining, sprigs, frill, piping, petal, bead, shaft, porcelain, metal, ribbon |
| 8-4-5 | Black Chantilly Parasol | canopy, lining, lace, flounce, cord, jet, ribbon, shaft, handle, metal |
| 8-4-6 | Swan Lake Parasol | canopy, lining, beading, feather, cord, pearl, shaft, handle, beak, jet, metal, ribbon |
| 8-4-7 | Two-Tier Court Umbrella | canopy, lining, brocade, border, fringe, fringe_silk, cord, stone, shaft, handle, metal |
| 8-4-8 | Malacca Walking Umbrella | canopy, lining, check, piping, thread, leather, shaft, handle, metal |
| 8-4-9 | Papillon Parasol | canopy, lining, wing, binding, wings, crystal, shaft, handle, metal, ribbon |
| 8-4-10 | Celestial Atlas Umbrella | canopy, lining, stars, zodiac, cord, crystal, shaft, handle, metal, ribbon |
| 8-4-11 | Birdcage Dome Parasol | canopy, lining, net, hem, edging, ribbon, piping, pearl, bird, shaft, handle, metal |
| 8-4-12 | Sugar Ruffle Parasol | canopy, lining, frill, ruffle, edging, ribbon, pearl, shaft, handle, metal |
| 8-4-13 | Maple Bough Umbrella | canopy, lining, veins, cord, leafa, leafb, berry, shaft, handle, metal |

`Canopy` describes one place on the cloth, open or shut, and everything sewn to it asks for that place. So lace, ribs, fringe and pearls fold with the silk.

The older three (`generators/heirlooms.py`, `outfits/ga1/heirlooms.json`) keep ID, name, silhouette, and the order of their first cloths, so a dyed one from an old save looks as it did. New are a lining, embroidery, piping, ferrules, carved shafts and jewels, each a cloth of its own.

## Fans, 8-2-42 to 8-2-51

`generators/zephyrs.py`, `outfits/ga1/zephyrs.json`. The heart and the luna moth are stiff, the others fold.

| ID | Name | Cloths |
|---|---|---|
| 8-2-42 | Dragonfly Wing Fan | wing, vein, silver, stone |
| 8-2-43 | Cranes over the Sea Fan | painting, lacquer, gold, sun, cord |
| 8-2-44 | Masquerade Fan | silk, lozenge, mask, plume, band, ebony, gold, pearl |
| 8-2-45 | Velvet Heart Screen | velvet, silk, lace, ribbon, cord, ebony, gold, stone, pearl |
| 8-2-46 | Clockmaker's Fan | dial, face, brass, steel, ruby |
| 8-2-47 | Conservatory Fern Fan | fern, frond, orchid, lip, stem, gold, dew |
| 8-2-48 | Woven Ribbon Fan | ribbona, ribbonb, ribbonc, lacebraid, ivory, gold, pearl |
| 8-2-49 | Luna Moth Screen | wing, edge, fur, handle, gold, pearl, stone |
| 8-2-50 | Hoarfrost Fan | frost, silver, ice |
| 8-2-51 | Gilded Lacquer Fan | picture, lacquer, gold, coral, cord |

## Hats and headpieces, 2-1-24 to 2-1-33

`generators/milliner.py`, `outfits/ga1/milliner.json`.

| ID | Name | Cloths |
|---|---|---|
| 2-1-24 | Poppy Field Cartwheel | crin, satin, silk, wire, poppy, corn, daisy, seed, gold, wheat |
| 2-1-25 | Ribboned Silk Calash | silk, lining, cane, ribbon, gold, pearl |
| 2-1-26 | Marigold Tricorne | velvet, galloon, down, ribbon, feather, quill, gold, pearl, stone |
| 2-1-27 | Comet Cocktail Hat | velvet, silk, silver, feather, stone, pearl, net |
| 2-1-28 | Harvest Diadem | gold, crystal, pearl, stone |
| 2-1-29 | Pearled Heart Attifet | velvet, silk, lace, gold, pearl, stone |
| 2-1-30 | Lace Dormeuse Cap | lawn, lace, insert, ribbon, rose, gold |
| 2-1-31 | Slashed Velvet Beret | velvet, silk, band, feather, quill, gold, pearl, stone |
| 2-1-32 | Grand Salon Headbow | satin, lining, sheer, gold, pearl, stone |
| 2-1-33 | Midsummer Rose Wreath | stem, leaf, sage, rose, cream, sky, berry, gold, ribbon, silk |

They are made for a head without much hair. `Fit.hat` lifts each to the hair that is worn and turns it with the crown. `Fit.under` lays hair under the deep ones.

## Making more of them

* A leaf or a stone needs three axes at right angles. `orbat` with a direction that only nearly fits gives normals that are not of length one, and the build refuses them.
* A closed tube round a sharp corner collapses. Give the corner two points.
* Every new paint needs a fabric in `surfaces.py`, or a letter in `surfaces` of the recipe.
