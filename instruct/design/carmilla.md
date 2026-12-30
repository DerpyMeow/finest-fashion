# Carmilla, the vampire queen

A preset of her own on the `carmilla` branch, begun from Scarlet Regent, which stays as it is. Everything is in work: preset `carmilla` in `asset-library/pending/pending-outfit-presets`, thirteen assets in `pending-assets`. Nothing is approved.

## Where things are

| What | Where |
|---|---|
| Generators | `generators/vesper.py`, face style `vesper` in `generators/faces.py` |
| Recipe and IDs | `outfits/vq1/recipe.py` writes `vesper.json`; `ids.json`; `publish.py [TYPE ...]` bakes into pending |
| Figure | `outfits/vq1/figure.json`, with the measures `long`, `slim` and `jaw` for the head |
| Preview without the game | `compatibility-engine/preview.py OUT.png front,quarter,back,torso,tail vesper` |
| Regal walk | `Regal.java`, pose in `Gait.java`, key I (the Vampire mod takes off with G) |
| Train | `Train.java`, check `TrainCheck` |

## Shape

* A supernatural ceremonial ensemble, not a Victorian gown. No choker, lacing, sleeve ribbons, tabard or floral embroidery. Gold only where something is held, joined or edged.
* The face is Seraphina's own drawing with small steps towards cold and mature: upper lid a little lower, brows closer, fuller and deeper lips. Narrow slanted eyes, tiny lips and violet shading were tried and turned down by the owner.
* Head narrower and longer, neck longer, waist lower. The measures are in `figure.json`.
* The hair of each side is one closed form (`sculpted`) that leaves the head along `ROOT` and flares high into a wing. Ribbed ropes at the height of the brow looked like a hat. Fine strands of low relief look like hair.
* Crimson has to keep the large areas. Linings in antique gold cut the front into stripes, so the mantle is black inside and the turned edges are deep crimson. Black behind the waist makes it look slender.
* Shoulders are smooth shells with ribbed gold underneath. They get their width from geometry, the arm below stays slim.
* The skirt is a column to below the knee and only spreads near the floor. A cone from hip to hem reads as a ballgown at once.
* The mantle belongs to the shoulder (`capelet`). On the arm bone it crossed in front of her as soon as she folded her hands.

## Train

* The check `TrainCheck` runs in three shares, one for each length.
* A panel that reaches more than 64 pixels behind her is a ceremonial train. Nothing else in the library comes near (31). `library_check.py` allows it only for a panel named `train`, and only backwards.
* A net of 20 by 5 points in the world, pinned to the hem. Ground, stairs and her own skirt push it. All points of the panel are laid on it by their place in the cloth, so lining, borders and stones cannot part.
* Cloth under her is moved aside by whole rows. Point by point it was torn round her when she landed or stood up on it.
* The lining needs a fifth of a pixel below the satin on the floor, or it shows through between two rows.
* Walls stop it and it slides along them. A row that is stretched at a corner by more than 30 % comes free, or she would tear her own train.
* On a seat with something solid behind it the train is swept out from under her to one side and lies before the steps (`aside`). It glides there at most 0.3 blocks a tick. Without a back the train stays behind her. The side is her right, or her left when only that is free.
* Length 75 to 120 %, in the salon under Movement and saved with the look. `Taste.quality` sets the passes, liveliness how much it swings.

## With the Vampire mod

* Nothing had to be connected. Its shadow form bends every point Finest Fashion draws, the train included, and its wounds take away and give back the cloth of every type named `finest_fashion`. Its adapter reads `Avatar.of`, `Avatar.dressed` and `Avatar.palms`. Those three have to keep their names.
* It uses V, B, N, G, R, H, Y, U and the left Alt key. New keys here should not.

## In the test world

* `stress.py --mods FOLDER` plays both mods together. `stroke V` presses a key of any mod, `regal 68` starts the walk.
* `command` speaks as the server, so a player is `@p` and never `@s`. `put LOOK` dresses her on the server too, `wear LOOK` only on this screen, where the regal walk has no effect.

## Regal walk

* 0.20 to 2.00 blocks a second, 0.68 at first. The server keeps switch and pace in the wardrobe and slows her with one modifier under its own UUID. Only that one is removed.
* A sprint ends it. Flying, gliding, swimming and riding pause it. A server without the mod cannot do it and says so.
* No sliding: a whole cycle of steps covers exactly what the feet reach forwards and back (`REACH`, `BACK`), and both grow with the pace.
