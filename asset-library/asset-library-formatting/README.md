# IDs, files and versions

## The ID

`group-type-number-version`, for example `5-2-7-1`: lower body, skirt, the seventh skirt, first version. Without the last number it means the latest approved version. Numbers count up from 1 and are never given twice, not even after an asset was retired. `registry.json` knows every ID that was ever given and the next free one. `asset.py` keeps it, nobody edits it by hand.

IDs never appear in the game. Players read the friendly name.

| Group | Types |
|---|---|
| 1 Character | 1 base model shape, 2 face, 3 hair |
| 2 Headwear | 1 hats, 2 veils, 3 earrings |
| 3 Upper body | 1 bodice, 2 collar, 3 necklace, 4 waist, 5 ornament |
| 4 Arms | 1 sleeves, 2 gloves |
| 5 Lower body | 1 underskirt, 2 skirt, 3 overskirt, 4 drapery |
| 6 Outerwear | 1 stole, 2 jacket |
| 7 Decorations | 1 flourish, 2 bow, 3 ribbons |
| 8 Handheld | 1 handpiece, 2 fan, 3 handbag, 4 umbrella |
| 9 Finishing | 1 shoes, 2 hosiery, 3 nails |

A figure wears at most one asset of each type. Many types may stay empty.

**Every form has its own ID.** The day skirt and the grand skirt of one gown are two assets, and so are both hairstyles and the sleeves with and without gloves. A preset says which form is worn when.

## The folder of an asset

```
asset-storage/lower-body/skirt/5-2-7/
  5-2-7.json               name, panels, bones, motion, cloths
  5-2-7.npz                geometry: for each panel vertices, faces and the cloth of every vertex
  5-2-7_blush.png          one picture for each cloth
  versions/5-2-7-1/        the same files, named with the version. Every version stays, also the latest
  reproduce/               README.md, and recipe.json if generators made it
  specific-fittings/       fittings.json: changes beside certain other assets
```

The `.npz` is NumPy's own format. `asset.py export` turns it into OBJ, MTL and PNG for 3D programs, and `asset.py import` reads them back without loss.

A vertex has eight numbers: x, y, z in model pixels (16 to a block), u and v from 0 to 1 on its own cloth, and the normal. Faces are quads. A triangle repeats its last corner.

## States

| State | Folder | In the JAR |
|---|---|---|
| pending | `pending/pending-assets` | only with `wardrobe.py build --pending`, for looking at it |
| approved | `asset-storage` | always the latest version, and only that |
| unintegrated | `unintegrated/assets` | never |

`asset.py approve` writes the next version and never overwrites one. An approved asset is changed with `asset.py edit`, which opens a copy in `pending` while the approved version stays in the game. Every preset and every saved look that names the ID gets the new version with the next release.

`asset.py retire ID --heir OTHER` takes an asset out of the game. Saved looks get the heir. No preset may still wear it.

## What the build adds

The game loads one mesh file and one picture for each preset, as before 2.2. `other/assembly` says which panel of which asset comes where in them, so the files of the first 22 presets are the same as in 2.1.1. Assets that belong to no such file, and presets made only from IDs, need no plan: they get files of their own or point at the ones that exist. A preset that mixes new assets with pieces of older presets, such as Mayfair Check, has only its new pieces in its own file. The game takes the others from where they already are.

`library_check.py` runs before every build. It compares each asset with the registry, with its latest version and with the limits of the mesh format.
