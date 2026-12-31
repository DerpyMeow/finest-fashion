# From an idea to an asset in the game

`A` stands for `python asset-library/engine/creation-engine/asset.py`, `C` for `python asset-library/engine/compatibility-engine/`, `W` for `python asset-library/engine/other-engine/wardrobe.py`. Several assets can go this way at the same time, each with its own ID.

| Step | Who | What |
|---|---|---|
| 1 | Owner, ChatGPT | References are discussed. ChatGPT decides what is possible and which type it is |
| 2 | ChatGPT | Writes a [specification](specification-template.md) and a prompt for Claude |
| 3 | Owner | Gives Claude the prompt, the specification and the pictures |
| 4 | Claude | Asks only what would change the result |
| 5 | Claude | Builds it in `pending` |
| 6 | Claude | Refines it until it stands beside the approved assets |
| 7 | Claude | Tests it with every other asset, in every movement, and repairs what is found |
| 8 | Owner | Looks at the pictures or plays the trial JAR, and says yes |
| 9 | Claude | Approves it. It leaves `pending`, gets version 1 and is in the salon with the next release |

## 5. Build

```
A new skirt "Moonlit Tulle Skirt"              takes the next ID, for example 5-2-57
A new skirt "Moonlit Tulle Skirt" --like 5-2-7   the same, but starts as a copy of another asset
```

There are two ways, and both end with the same files.

**With the generators.** Best for cloth, hair and everything with folds. All assets since the third outfit were made this way. Write a recipe with `pieces` and `materials`, like any `reproduce/recipe.json` in storage, and add functions to a module in `engine/creation-engine/generators` if the existing parts are not enough. Then

```
A recipe 5-2-57 my-recipe.json
```

The recipe is kept in `reproduce`, so the asset can be made again later. Never change a function that approved assets use, unless `A reproduce all` still says that all are the same again.

What a recipe can say beside `pieces` and `materials`:

* `"traits"`: what the game must know of a piece that belongs to no outfit. For shoes `flat`, `heel` (0.8 pixels) or `highheel` (1.2), which chooses the foot inside, and `closed` if no foot is seen in it. Without one of the first three the game takes it for a boot.
* A face needs its closed eyes as a second cloth `blink`. LoadCheck lets every single face blink.
* `"shift"`: `{panel: [out, down, back]}` carries a finished panel elsewhere, in pixels, on both sides alike. A fourth number is its size, seen from its top.
* `"recloth"`: `[[from, to, height]]` gives the quads of one cloth above a height another cloth of the same asset.
* `"base"`: `"4-1-2-1"` instead of `pieces` takes that approved version as it is. With `shift` and `recloth` an asset without a generator can be corrected this way and still made again.
* `"like"` inside a material: `["3-1-1", "silver"]` takes the picture of that cloth. A file holds sixteen cloths, and equal pictures share one place.

**With a 3D program.** `A export 5-2-57` writes `asset.obj`, `asset.mtl`, `panels.json` and pictures into the `work` folder. Every object in the OBJ is a panel, every material a cloth. `panels.json` says what OBJ cannot: the bone, the motion, whether a panel is see-through, and with which switches it is worn. `A import 5-2-57` reads the folder back and names the line if something is wrong.

```
A check 5-2-57
```

lists what is wrong and what differs from the approved assets of the type: bone, place, number of quads, faces that look inward.

Write into `reproduce/README.md` what the references show, what is your own addition and how it was made.

## 6. Refine

```
W build --pending --unchecked
C/look_at.py "rose skirt=5-2-57" "winter skirt=5-2-57 +grand" --views front,back,close
```

builds a trial JAR in a minute and takes pictures in the real game. Compare them with the pictures in `full-outfit-presets`. See [refining details](../reference-material/asset-detail-refinement/README.md).

## 7. Test

```
C/compat.py 5-2-57 --solve
```

puts the asset on every preset, moves, dyes and arms it, and names everything that stands out or vanishes. `--solve` also proposes the rule for `A fit`. See [compatibility](../reference-material/asset-compatibility/README.md) for what the numbers mean. Then the checks of the mod with the trial JAR:

```
W check RestCheck LookCheck WardrobeCheck ArmorCheck --jar asset-library/engine/build/candidate.jar
```

Look at what is left with `look_at.py`. A piece is ready when it looks right beside the widest and the narrowest neighbour, with both hairstyles, in day and grand length, under armor and in a crouch.

## 9. Approve

Only after the owner said yes.

```
A approve 5-2-57 --note "First version"
python asset-library/engine/other-engine/preset.py pages
python source/build.py
```

## A new version

```
A edit 5-2-7            opens a copy, the approved version stays in the game
A import 5-2-7          or A recipe, then steps 6 to 8
A approve 5-2-7 --note "Softer folds at the hem"
```

All presets and saved looks wear the new version from then on. Keep the names of the panels, because the plans in `other/assembly` name them. New panels are allowed. If two forms share a panel, for example the head of both hairstyles, change both together. The build says so if you forget. `A drop 5-2-7` closes the work without a new version.
