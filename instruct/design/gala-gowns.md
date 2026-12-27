# Gala gowns (TO1)

Three gowns share one workroom, `asset-library/engine/creation-engine/generators/atelier.py`. No earlier outfit imports it, so it may change without old look comparisons. `sapphire.py`, `porcelain.py` and `rosempress.py` own the garments, `faces.py` the two new portraits, `gala.py` the painted panels.

* `Gown(rows, tail, wide, slim)` is a skirt shape. `rows` give half width, front and back depth by height. All layers go through `surface`, so they move together. `land` measures how far a point lies outside the bare gown.
* `Gown.fall` hangs a gathered length with unequal folds. `lo` and `hi` may be functions of the share fallen, which gives an opening that widens, or a panel that starts narrow at a bow knot. Raise `rise` when another drape lies on top, or fold crests poke through its lower edge.
* `Gown.swag` gathers cloth at a few points. `tuck` rolls the lower edge back to the skirt, at least `rest` pixels out. Use it for silk with air inside. Without it the edge stands off and shows a dark underside.
* An open overskirt must ride above the front below it. Sapphire and Rosé push the first degrees beyond the opening outward by `land`, otherwise the front shows beside the braid.
* `on_cloth(points, degrees, height)` sets flowers and scrolls on the finished folds. An average height leaves them floating or sunk.
* `bow` and `loop` are ribbons that leave the knot and return. Positive `lift` hangs down, negative stands up. A bow on a skirt needs an outward direction close to level, or it lies flat.
* `flower(rings)` builds roses, peonies, daisies and chrysanthemums from petal rings (`ROSE`, `PEONY`, `DAISY`, `MUM`, `BUD`). `curl` casts scrolls. `rosempress.bent` lays a flat ornament on a curved body.
* `plume` is a shaft with two vanes. The barbs come from the cutout texture.
* `ringlet` winds a lock round its own axis. One deep groove reads as a sausage curl, several as a screw.
* `drawn` leads broad locks along the head to a tie. `scalped` gives the hidden scalp the hair color for loose styles.
* `wrap` is the arm-bound lace stole on the capelet slot. `room` clears puffs and ruffles.
* `at_sheet_vine` packs four small cloths into one tile and `shared` points the names at it. That keeps each gown at 16 materials, or 14 for Porcelain.
* `at_cloth` reads texture y as the light level of the fold. With `to`, texture x fades from one color to another along a ribbon.
* The faces take parameters: eye, brow, lid and mouth curves plus colors. Isolde has level cool eyes and arched brows, Rosalie larger lilac eyes and softer brows. `empress.portrait` stays untouched.
