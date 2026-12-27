# Couture gowns and winter coats (CW1)

Ten looks added in claude-019. They share `asset-library/engine/creation-engine/generators/tailor.py`, which builds on `atelier.py`, and the textiles in `needle.py`. Each gown has its own module (`reverie`, `rosarium`, `nocturne`, `verdant`, `mourning`). The five coats live in `winterwear.py` and are chosen with `first=<outfit id>`. Recipes are in `asset-library/engine/creation-engine/outfits/cw1`.

## Laying cloth on cloth

* `Cover(G, grand)` keeps a height map of everything sewn so far. `add` a sheet, then ask `rest`, `clear` or `on` for the next one. Nothing has to be placed by eye, and trims follow the folds.
* `ruffle`, `flounced`, `lacetier`, `hemlace`: gathers with uneven folds. Rings at one height look like a cake. Give the top line and the length as (degrees, height) points instead.
* `curtain` for a length that hangs between two anchors. `G.swag` for silk gathered at points. Run `soften` once after a swag, or slanting folds climb the grid in steps.
* `patterned` measures a woven pattern along the cloth. Use it for every damask panel. Ordinary cloth textures use y for the light of a fold, so they cannot carry a pattern in y.
* `bigbow(..., woven=scale)` does the same for bows. Loops are flat bands, never balls.
* `trail`, `garland`, `scatter` set flowers with leaves behind them on a `Cover`, so none floats.

## Coats

1. `Cut` (a `Coat`) is one cloth from the collar to the hem: fitted torso, waist, then a few deep flares. `open` and `shut` give the front opening in degrees by the share fallen. Without them the skirt is closed all round.
2. `coat.at(turn, y, off)` and `coat.place(degrees, y, off)` give a point on it at any height. Seams, buttons, cords and embroidery all use them, so they cross the waist without a step.
3. `closure` is the overlapping front: a straight inner edge, an outer edge cut in scallops, a cord and a button in each scallop. The line is given as (degrees, height). R3 starts beside the neck, swings to the middle at the waist and out again to the hem.
4. `yoke` and `capped` close the shoulders. Any high-necked bodice needs both or skin shows.
5. Fur: `fur` for a roll along a line, `furring` for a ring, `pelt` for a broad piece between two lines (lapels, capes), `muff` for the barrel. Fur sits only at edges. The texture is soft noise drawn out along the hair. Regular waves look like rope.
6. Underskirts emerge from inside the fur at the hem. If their gathers start higher, they poke through the coat.

What sets the five apart: Woodland is closed and plain, with a rolled stand collar. Burgundy has pointed lapels, frogs, velvet and a bustle. Sovereign is double-breasted, narrow, with a fur cape, one turned-back corner and the longest train. Frost has a round shawl collar and embroidery beside a center closing. Blossom has round lappets, gathered shoulders and a scalloped hem. Keep new coats as far apart as these.

## Hats

`Hat` gives directions on a tilted seat: `at(angle, radius, height)`. `Bonnet` adds a brim that rises round the face with a lined inside. Brimmed hats sit nearly level (`SEAT` in winterwear.py). Tilted forward, the fringe comes through the brim. Check a hat with both hairstyles, from the front quarter and from behind. A high bun and a hat cannot share a head, so hatted looks use `lowknot` hair (`isolde_low`, `penelope_low`, `seraphina_low`, `rosalie_winter`). A crown made for loose hair is open at the back. `winterwear.drawnback` closes it above a low knot.

## Switches

* For Rudbeckia, hair on is the style made for the outfit and hair off is her approved long waves. `Wardrobe.STYLED` lists these ids.
* The muff is a `rope` piece (slot 18) that requires OUTER, in an id listed in `Wardrobe.COATS`. It is one stiff piece centered between the hands. Muff and fan exclude each other in `Wardrobe.flip`. While she holds it she does not lift her skirt.
* `extra` (key Z, bit 128) is one more optional piece. Only the sash of the Sapphire Aristocrat uses it.

## Weight

Up to 70,000 quads for a gown in its heaviest state and about 44,000 to 58,000 for a coat. `lean` halves the rings of locks that are never seen alone. `see` the heaviest pieces before thinning flowers, since hair is usually the largest part.
