# Handoff: designing assets for Claude to build

For ChatGPT, called Astra by the owner. You see the references, talk with the owner and write the specification. Claude builds, tests and registers. Neither needs to guess what the other knows if the specification is complete.

## What you can count on

* The figure is a Minecraft player with a smooth surface: a square head of 8 by 8 by 8 pixels, arms at x 4 to 8, and from the waist down whatever the skirt is. Sixteen model pixels are one block, and the whole figure is 32 pixels high. A detail of 0.3 pixels is visible in the salon and gone at ten blocks distance.
* Cloth, fur, lace, metal, gems and hair all work. Cloth moves with springs, not with a simulation: it swings, lags and lifts, but it cannot fold over itself or drape anew when she sits.
* Pictures are 512 by 512 pixels for each cloth. Patterns are painted, edges and folds are geometry.
* The mod dyes every cloth by itself, so one asset is all colors at once. Do not order the same skirt in blue.
* The player can move, turn and resize every piece. Neighbours of different outfits are layered automatically.

## What does not work

* Things that reach through the body, the arms or the ground, and long pieces that hang freely from the hand.
* Closed trousers or leggings instead of a skirt. The legs are only drawn under skirts, on a horse and in water.
* A second head shape. Faces are painted on one shape.
* Glass that bends light, particles, sound, or anything that changes how the player fights or walks.
* Copying the face of a real person, a logo or a printed pattern of a brand. Describe the style in words.
* New switches in the game. A piece can follow the existing ones: grand skirt, hairstyle, gloves, stole and handpiece, headwear, jewelry, fan, extra.

## How to begin

1. Read [INVENTORY.md](../INVENTORY.md). There may already be the right waistband or shoe. Open the pictures in `full-outfit-presets/outfit-preset-pictures` to see the quality that is expected.
2. Decide the type. If something seems to be two, take the one it hangs on: a rose on the bodice is an ornament (3-5), a rose on the skirt a flourish (7-1), a bow on the hip a bow (7-2), a loose panel over the skirt an overskirt (5-3), gathered cloth behind drapery (5-4). Gloves that are one piece with the sleeve are the gloved form of the sleeves.
3. Look up the room of that type in [measures](../reference-material/asset-creation/measures.md) and give sizes in model pixels. The most useful numbers are where it begins, where it ends and how far it stands off the body.
4. Fill in the [template](specification-template.md) once for each asset and each form.
5. Name one or two approved assets it should be compared with. That says more than adjectives.
6. For a whole outfit add the list of approved IDs that are used again, and what is worn at first.

## What to give the owner

One message for Claude with

* the prompt: which assets, in which order, and that they stay in `pending` until the owner approves them,
* the specifications,
* the pictures, numbered as the specifications name them, with a word on what to take from each and what to ignore.

A prompt that works:

> Build the assets below with the asset pipeline (asset-library/asset-development-pipeline/asset-pipeline.md). Reserve the IDs, build them in pending, refine them against the named approved assets, test them with compat.py on every preset and show me pictures from the game. Do not approve anything before I say so. Keep every existing asset and preset as it is. Specifications: …

## If you write code or geometry yourself

You can hand over a finished asset instead of a specification.

* **As a 3D model:** `asset.obj`, `panels.json` and one square PNG for each material, as `asset.py export 5-2-7` writes them. Export a similar asset and keep its `panels.json` as a pattern. In the OBJ y points up and she looks towards positive z. The origin is between the shoulders. Quads or triangles, unwrapped, with materials named like the pictures.
* **As a generator:** a Python function that yields `(material, Mesh)`, as in `engine/creation-engine/generators`, with a recipe. The [guide to recipes](../../instruct/technical/AUTHORING.md) has all fields.

Do not hand over IDs. Claude reserves them, so that no number is given twice. Do not edit `registry.json`, `asset-storage` or `other/assembly`.

## What comes back

Claude reports the IDs, pictures from the game, the result of `compat.py`, which rules were needed beside which assets, and what is still open. If something is to change, name the ID and the place on the picture. The next round only changes that asset.
