# The single pieces of 2.5

Ninety-seven designs that belong to no outfit. They stand in the salon beside the pieces of the outfits. The numbered list with every ID and its test results is `build-log/claude-029-assets.md`.

| Type | Number | Generator | Recipes |
|---|---|---|---|
| Hair | 50 | `generators/tresses.py`, before 2.5.1 `generators/styles.py` | `outfits/ga1/tresses.json`, `outfits/ga1/styles.json` |
| Faces | 20 | `generators/faces.py` | `outfits/ga1/faces.json` |
| Shoes | 15 | `generators/footwear.py` | `outfits/ga1/footwear.json` |
| Fans | 10 | `generators/fans.py` | `outfits/ga1/fans.json` |
| Umbrellas | 2 | `generators/umbrellas.py` | `outfits/ga1/umbrellas.json` |

They share kits, never a design. A color is no reason for a new asset, because every cloth can be dyed.

## Hair

Since 2.5.1 all fifty are sculpted anew under their old IDs. Cut, parting, length, name and cloths are the old ones. How a lock is made now is told in [hair fundamentals](hair-fundamentals.md), last section. `styles.py` stays as it is, because the older versions must come out the same again. What follows is true for both.

* `cap` (now `veil` and `roots`) lays the hair on the scalp from a parting or a hairline. Its value `brow` keeps the line over the forehead clean.
* What lies on the scalp is on the bone `head`, long lengths on `hair`. Curls, coils, locs and braids are meshes of their own and no picture on a smooth cap.
* Very full or tall styles (1-3-64, 1-3-84, 1-3-85) carry the hat higher than any before. `Fit.hat` does it.

## Faces

* One brush, twenty people. Width, tilt and lid of the eyes, brows, nose, lips, cheeks, freckles and skin are parameters. No face copies a real person.
* The skin of the body follows the face, also when it is dark. `Catalog.complexion` and `Face` know the shades.

## Shoes

* `h` is the height of the heel and must agree with the trait: 0 flat, 0.8 heel, 1.2 highheel. LoadCheck compares the sole with it.
* Shoes of an outfit lose what reaches above the ankle, because the old ones had stockings sewn in. Single pieces keep it (`Body.bared`, own). So a new boot shaft or a laced ribbon may go up to the knee.

## Fans and umbrellas

See [fans](fans.md) and [umbrellas](umbrellas.md).
