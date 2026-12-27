# The Grand Atelier (2.0)

How the systems of 2.0 fit together and what to change where. Drawing, light and cloth shading are in [atelier-rendering](atelier-rendering.md).

## One description of an appearance

`Look` is the only form in which an appearance travels: worn by a player, edited in the salon, displayed on a mannequin, saved, shared or sent. It names a preset and stores only what differs from it. An untouched preset is drawn through the path it always had, so it stays the same to the last vertex.

```json
{"finest_fashion":1,"name":"Garden evening","base":"celestial","switches":54,
 "components":{"hair":{"from":"verdant"},"skirt":{"dye":{"3":"#204060"}},"headwear":{"move":[0,0.5,0],"size":1.1}},
 "sprint":"gathered","expression":"smile"}
```

* Component slots are in `Look.SLOTS`. `asset-library/engine/creation-engine/components.py` sorts every recipe piece into one of them while baking, and stops the build if it can't.
* `Look.parse` is also the guard. It limits length, values and names, ignores unknown fields, and never runs anything. Raise `Look.VERSION` when the meaning of a field changes, and keep reading the old one.
* `Trunk` is one player's wardrobe (worn, own looks, adjusted presets, rotation, favorites). `Closet` holds it on the player's side, `Chronicle` with the world. Both can restore the other.
* `Composer` builds the meshes of a changed look from parts of several outfits. `Dye` recolours atlas tiles. `Fit` keeps hair, mixed layers and armor clear of each other. All of this happens away from the frame, once per change.

## The drawing table

The fields of `Events` and `Wardrobe` describe one figure at a time. `Avatar` puts a figure on the table and takes it off again (`with`, `load`). This keeps the older drawing code and its reference checks valid for any number of figures. Never keep a value in a static field of these classes across figures.

Another player farther away than 5, 10 or 20 blocks (by quality) gets fewer new poses a second: 60 at full quality and 30 beyond 48 blocks, down to 15 at the lightest setting. Position and direction still follow every frame. Your own figure is never limited.

## Armor

`Gear` reads what is really worn and never changes it. `Armory` shapes the plates round the gown, from the measured bodice, sleeves, skirt and boots. `armor/styles.json` is the cut of each outfit: helmet, visor, crest, chest, shoulders, cuffs, skirt plates, boots, accent and motif. `asset-library/engine/creation-engine/generators/armory.py` draws the materials and trims. Unknown materials use netherite. Elytra and block heads are left to the game.

## Movement

`Gait` mixes ten states into one pose and tells the gown how to answer (`Dress.billow`). `motion/styles.json` tunes weight, spread, lift, ruffle, train, lean, stride, arms, clasp, sway and hair for each outfit. Rules that prevented visible faults:

* The same place moves the same way in every skirt layer. Moving one layer alone brings linings through the outer cloth.
* Lifted cloth never climbs faster than it is long.
* Feet and hem belong to the ground, the upper body to the hips.
* Nothing here may change speed, reach or the hit box.

## Salon

`Salon` is the page and the draft. `Chamber` is the room, with light baked by `asset-library/engine/creation-engine/generators/salon.py`. `Portraits` makes the small pictures once and keeps them in the game folder. `Quill` draws letters with a serif font of the computer. Controls are functions that draw and answer in one call, so a control can't exist without doing something. Every edit goes through the draft and its history. `Vitrine.Stand` is the same salon with a mannequin as its guest.

## Mannequin

`Mannequin` holds entity, item and every rule of the server. `Timber` turns the wooden figure. `Vitrine` draws it: posed once by the normal code, kept on the graphics card, shared by equal figures, released after 40 unseen seconds. A new property needs a place in `Mannequin.Setup` (checked text), in `Mannequin.edit` (who may change it) and in the key of `Vitrine.Cast`.

## Network

`Mail` has one channel and two messages. Clients ask, the server decides. It sends a look only when it changes, never meshes and never per frame. A look is limited to 12,000 characters, a wardrobe is sent in portions, and too many messages are ignored.

* The own wardrobe and the looks of others are sent when the player's side asks for them. Sent at the login event, they arrive before the client clears its lists for the new world and are lost.
* `Mail`, `Mannequin`, `Look`, `Trunk`, `Chronicle` and `Catalog` run on dedicated servers. They must not touch a client class, which `ServerCheck` tests.

## Another outfit

Besides the steps in [new-outfit](../workflow/new-outfit.md), add rules in `components.py` for unusual piece names, a line in `armor/styles.json` and `motion/styles.json`, a card in `Catalog`, and its id in `source/build.py`. Then run HairCheck, ArmorCheck, GaitCheck, LookCheck and TimberCheck, which go through the catalog by themselves.

## Editing with readable names

`python asset-library/engine/other-engine/names.py readable` writes the sources with official names to asset-library/engine/build/readable. Edit there, then `python asset-library/engine/other-engine/names.py srg` checks them and writes them back. `python asset-library/engine/other-engine/names.py api` refreshes tests/api.jar after the mod uses a new part of the game. All three need an installed Forge 1.20.1. A normal build doesn't.
