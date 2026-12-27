# Creating assets: geometry, cloth, places and movement

## Coordinates

Model pixels, 16 to a block. The origin is between the shoulders. x grows to her left, y downward, z to her back, so her face looks to negative z.

| Height | y |
|---|---|
| Top of the head | -8 |
| Chin and shoulders | 0 |
| Bust | 3 to 4 |
| Waist, where bodice and skirt meet | 9.5 to 10 |
| Fingertips | 13 |
| Ground | 24. Hems end at 23.7 or higher |

The body is 8 wide and 4 deep, the smooth body under the clothes reaches about 4.7 to the sides and 3.0 to the front. The arms hang round the lines x 5.95 and -5.95. [measures.md](measures.md) has the room of every type, from the approved assets themselves.

## Bones

An asset hangs on bones. Its points are given in the standing pose, and the bone moves them.

| Bone | For | Moves with |
|---|---|---|
| `face`, `head` | face, hair at the scalp, hats, earrings | the head |
| `fringe` | locks beside the face | the head, tips swing |
| `hair` | long hair and veils | the head above, the back below |
| `body` | bodice, collar, necklace, waist, ornament | the torso |
| `left`, `right` | sleeves, gloves, nails, ribbons | the arm, bends at the elbow |
| `skirt` | skirts and underskirts | the hips, swings and is lifted by the hands |
| `overskirt` | everything on top of a skirt: overskirt, drapery, flourish, bow | the hips, a little later than the skirt |
| `capelet` | stoles | shoulders and arms |
| `boots` | shoes and hosiery. Give one shoe, the game draws two | the feet |
| `fan`, `handle` | the fan and its handle, round the hand as origin | the hand |
| `rope` | muffs and what both hands hold | both hands |
| `handbag` | handbags | hand, elbow or shoulder |

## Motion

Seven numbers for each panel: mass, stiffness, drag, flex, flutter, start and end. `flex` 0 means it does not swing. Between the heights `start` and `end` the swing grows from nothing to all, so put `start` at the seam. Proven sets have names in `engine/creation-engine/presets/motion.json`, and a recipe can use the name:

| Name | For |
|---|---|
| `fixed` | pins, bodices, hats |
| `silk`, `wool`, `train` | light skirts, coats, long trains |
| `hair` | long hair |
| `organza`, `ribbon` | sheer layers, loose tails |

Layers that lie on each other need the same numbers. With different ones the lower comes through the upper in a run.

## Geometry

* Only quads. A triangle repeats its last corner. All faces look outward, and so do the normals. Shader packs light by the order of the corners.
* A cloth needs an inside where it can be seen: hems, open sleeves, collars, bows. Turn the edge over by 0.05 to 0.2 pixels and lead the lining back under the cloth. An edge without thickness looks like paper.
* A layer lies 0.12 to 0.25 pixels over the one below. Less flickers, more floats.
* A skirt covers all sides from the waist to y 23.6 and has cloth under every opening.
* Common sizes: a hat 3,600 quads, a bodice 6,600, a skirt 5,300, a pair of gloves 1,400, earrings 240, hair 20,000. All forms of an outfit together have 96,000 to 167,000. measures.md has the middle and the most of every type. The format allows 65,535 points in one panel.
* Folds, seams, edges and flowers are geometry. Weave, lace, embroidery and small beads are painted.
* Never a face for each leaf or hair. Tufts of fur, tips of lace and lashes are strips with a picture that has holes.

## Cloths

One picture of 512 by 512 pixels for each cloth, up to sixteen cloths in an asset. Up to four small ones can share one picture as quarters, each with its own letter and dye. The outer four pixels repeat the edge, so that nothing bleeds in from the neighbour in the game: keep u and v between 0.01 and 0.99.

The letter says how light falls on it: `s` satin, `v` velvet, `t` silk, `o` organza and other sheer cloth, `u` fur, `h` hair, `m` metal, `p` pearl, `g` gem, `l` lacquer and leather, `c` night silk, `k` skin, `f` face, `.` linen, lace and everything dull.

* Paint a cloth evenly lit. Light, shadow and shine come from the game. Darkness in deep folds may be painted, softly.
* Dyes keep the painted light and dark and change the color. A pattern that must keep its own color needs its own cloth.
* Holes: a cloth with holes is cut at half transparency, without a flag. `see_through` is only for cloth that lets light pass, like organza. It costs more and does not hide what is behind it.
* Fur, lace and brocade look right at 6 to 8 model pixels for one repeat of the picture.

## Faces

All faces are painted on one shape, 1-2-1. A face has two cloths, open and closed eyes, with everything else in exactly the same place. The mod moves the eyes and smiles by itself.

## Longer guides

[All fields of a recipe](../../../instruct/technical/AUTHORING.md), [mesh format](../../../instruct/technical/geometry-and-format.md), [pictures and budget](../../../instruct/technical/materials-and-performance.md), [movement](../../../instruct/technical/runtime-and-motion.md), [parts and functions of the generators](geometry/README.md).

By type: [skirts](../../../instruct/design/gown-silhouettes.md), [bodices and sleeves](../../../instruct/design/bodice-and-sleeves.md), [layers of cloth](../../../instruct/design/fabric-layering.md), [hair](../../../instruct/design/hair-fundamentals.md), [updos](../../../instruct/design/hair-updos.md), [fringe](../../../instruct/design/seamless-bangs.md), [fur and stoles](../../../instruct/design/fur-and-stoles.md), [hats, jewelry, ribbons](../../../instruct/design/headwear-jewelry-and-ribbons.md), [lace](../../../instruct/design/lace-and-transparency.md), [fans](../../../instruct/design/fans.md), [coats, muffs, tailoring](../../../instruct/design/couture-and-winter.md).
