# Figures

Every garment is made for the **Classic Court Figure** 1-1-1. Other figures are assets of type 1-1 as well, and each is a smooth map from the first one. The mod carries everything she wears through that map (`Stature.java`), so any piece of any outfit fits any figure.

| ID | Name | Who wears it |
|---|---|---|
| 1-1-1 | Classic Court Figure | every preset that names no other |
| 1-1-2 | the slender figure of 2.1 | rests in `asset-library/unintegrated`, only for the ten outfits there |
| 1-1-3 | Promenade Figure | Mayfair Check, and any look whose skirt shows the legs |
| 1-1-4 | Regent Figure | Scarlet Regent, Stately |

## Which one a look gets

1. The one chosen by hand in the salon (*Character, Figure*). It is saved as `"figure":"1-1-3"`.
2. Otherwise the one its preset wears.
3. If that is the first figure and the skirt has the trait `mini`, the figure with the trait `legs`.

A look saved before 2.6 names no figure and follows 2 and 3. An unknown figure falls back the same way, with a note.

## Measures

They stand in `reproduce/recipe.json` of the asset and reach the JAR as `wardrobe/figures.txt`.

* `axis`, `limb`: how far an arm stands from the middle, how long the arms are against the first figure.
* `head`, `neck`: size of head, hair and hats, and how much higher they sit.
* `out`, `foot`: how far leg and ankle stand from the middle.
* `tall`: how much larger all of her is drawn, from the ground up. In a saddle or on a chair she grows from the seat (`Gait.grow`). Her hitbox, reach and speed never change.
* `body`: height on the first figure, height on this one, then half width, front and back of both.
* `arm`, `leg`: height, radius on the first, radius on this one. A fourth number places the legs apart from the skirts. That is how a short hem ends higher on the longer legs of 1-1-3 while a long gown still reaches the floor.

## A new figure

`asset.py new 1-1 "Name" --like 1-1-1`, write a recipe with `figure`, `traits` and `measures`, then `asset.py recipe ID FILE`. `generators/figures.py` makes the body with the same map as the mod, so the two must be changed together. Rows must rise in height, or cloth folds over. Then `FigureCheck` dresses every preset on it, and `GaitCheck -Dfigure=ID -Dlook=rose -Dscene=curtsy,ride` moves them. Look at it from the front and side, in a crouch, on a chair and with the longest train.

## Poses on another figure

* `build.up` is how much higher the waist sits than on the first figure, in pixels. Every fixed height in the drapery (the waist at 10.2 px, the lap, the saddle, the lanes of a crouch) is counted from there. New code must do the same. On the first figure it is zero, so nothing changes there.
* Seated, a leg keeps the directions of the approved pose and uses the bone lengths of the figure (`reseat`). Do not aim at the foot places of the first figure: longer legs push the knees up through the skirt.
* `Gait.Shape` measures skirt and body from the waist of the figure. Look at a figure standing, crouching, sitting, riding side saddle and leaping before it is approved, and run GaitCheck with `-Dfigure=ID` for a gown, a short skirt and the widest skirt.
