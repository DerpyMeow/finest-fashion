# The 2.1 collection

How body, close gowns, handbags, salon and fitting of 2.1 are built, with the repairs of 2.1.1. The systems of 2.0 are in [grand-atelier](grand-atelier.md). What the owner asked for and how each point was checked is in the ledgers of [2.1.0](../design/update-2.1.0.md) and [2.1.1](../design/update-2.1.1.md).

## One body under everything

`generators/figure.py` makes a connected figure: head with ears and scalp, neck, torso, arms, five-finger hands with nails, hips, legs, feet for flat shoes and two heights of heel, linen and stockings. `Body.kit` takes the skin of an outfit away and puts this body under it. `Body.wear` chooses what is needed: a glove or a stocking is the same limb, a little larger, on the cloth of the outfit. `Body.tuck` draws the body in where clothes lie on it. A mannequin wears the same body carved in wood (`Timber.carved`), so anything added to the body reaches it as well.

* Never add patches of skin to a new outfit. Leave the parts out.
* Facts the body has to know about a cut live in `Couturier`: close skirts, tights, heels, pearl-dotted hose, gowns that are cut for heels. Its tables are asked about pieces that are not worn, so they must take null.
* Skin color is one value of the look. Everything drawn from skin is dyed from it, never by hand.

## Two figures

Since 2.6 every figure is an asset with its own measures, see ../design/figures.md. Every garment is drawn, fitted and layered on the first figure, whose shoulders and waist suit a wide gown. Close skirts are worn by the second one: narrower shoulders, a high waist, round hips, longer legs. `Stature` holds the map between them.

* `Composer` finishes a look on the first figure and sends everything through the map at the very end, so generators, `Fit` and `Armory` never need to know about the second. Draw new pieces for the first figure.
* The map is smooth and monotone. Skin goes to skin, and what lies over it keeps its distance (`over`). Layers therefore stay in their order.
* For the resting outfits `Stature.slender` decides by the skirt, then the jacket, then the bodice. One look has one figure.
* `build` in `Dress` and `Gait` has the joints and girths of the figure that is worn. Never write 5.95, 11.5 or 17.4 into motion code again. `build.up` says how much higher the hips are: whatever rests on a lap has to rise with it.
* Before the camera the arm stays as it was made (`Part.near`).
* `Body.kit` closes every outfit with linen from below, `briefs`, `drawers`, `shorts` and `longshorts` in `figure.py`.

## Hands

`figure.hand(side, pose)` makes the hand at rest and the hand that holds, with the same corners, so one turns into the other. `HOLD` and `GRIP` say where a stick lies, `FinestFashion.GRIP_IN` and `GRIP_AT` repeat it for the game. `wield` turns forearm and wrist until the stick of the fan runs from the little finger to the thumb.

## Hair

`salonstyles.py` holds the styles of 2.1, `coiffure.py` those of Rudbeckia. The styles of 2.1.1 are built from the crowns, fringes and locks of approved styles, cut to a new length (`cut`, `lengths`, `shortened`). That is the way to a new style: begin with one that fits the head. Every style closes the whole head, so no scalp shows with or without a hat. A look has one hairstyle at a time, and hat variants sit low under the brim.

## Close skirts and trains

Wide gowns are bent by `giveWay` and `drape` in FinestFashion.java. Close gowns (`Couturier.SLENDER`) are bent by `follow`, which carries the cloth with both legs.

* Layers that lie close together must move by the same measure, otherwise the inner one comes through.
* Behind a leg that steps forward the cloth hangs. It is not drawn in under the hip.
* A lining has wider meshes than its cloth. It keeps a little further in wherever both bend (`Mesh.lining`, `Mesh.face`).
* A train is a curve. In water and in the air `Gait.Shape.stream` unrolls it along the legs, so its right side stays outside.
* In water and wind no skirt gets narrower than the legs and the stretched feet.
* `Trained` in `modern.py` measures the length of cloth past the floor, so patterns run on along the train.
* `Couturier.HEELS` is the height a gown is cut for. On flat shoes the whole length is taken up evenly.

`KneeCheck` looks at every outfit from the front, both sides and behind, in every movement, and measures legs, shoes and linings that come through, and cloth that is turned over on a seat or a horse. With `-Dlook=id` it also says at which hour of the clock round her and at which height.

## Cloth in the generators

`modern.py` is the workroom of the collection: `Sheath`, `Profile` and `Trained` surfaces, `cloth()` for weaves at true size, `hang`, `gathered`, `drape_`, `ruffled`, `openwork`, `pumps`, `knotbow`, `wirebow`, pearls, chains, veils and bouquets. `suits.py`, `soiree.py` and `bridal.py` are the outfits. `finish.py` is dressmaker's work for every outfit, `renewal.py` sews new pieces onto the two oldest gowns.

The recipes in `outfits/ad1` are written by `asset-library/unintegrated/creation-engine/collection.py`. Change them there. A recipe with a character holds 11 materials, one without holds 16. The budget is 80,000 quads for the worst state.

* What lies under another layer has to lie lower than the hollows of that layer, not only lower than its crests.
* Folds have steep sides. `Gown.lined` runs the lining behind the lowest fold near by.

## Mixing layers

`Fit.adapt` lets out each skirt layer that comes from another outfit until it lies over what is below it. The push is a smooth sheet over all peaks (`Field.cover`). Below the bend of a train the measure from above the bend goes on, because there distances from the body say nothing. A train cut for heels is taken up on a wide gown (`Fit.level`). `measured` in a look adds the thorough pass of *Measure to Fit*. A jacket takes foreign bodices, ornaments, collars and gloves under itself (`Fit.cover`, `Fit.sleeve`). On top of a shoulder a push from the middle of the body leads nowhere, so it ends there (`Fit.flat`). The same look always gives the same fit, a locked piece is never moved, and no source is changed.

## Handbags

`generators/handbags.py` makes five bags with one atlas. Each has a space of its own with the origin at the middle of its upper edge. The strap is a straight mesh that the game bends. `Purse` decides in every frame which hand, elbow or shoulder has the bag, where the strap runs and how the bag swings.

* A bag is the component `handbag` of a look and `"bag":{"carry","arm","strap","strike"}`. No preset has one, and `HandbagCheck` fails if that changes.
* Seated, a bag stands on the cloth. `Purse.puff` adds how far a full skirt bulges over the knees. With a muff, a fan or a tool in the hands the way is `ASIDE`: it stands beside them on the lap and no hand is led to it. A bag under the arm goes up when the skirt rises round her hips, and in the water it hangs below a wide sleeve (`Purse.raised`).
* Hair gives way in `Purse.Fence`: a lock goes before or behind the bag as a whole, decided by its middle, and hair on the back lies over the strap. `Purse.lap` and `knees` lift a bag over the legs of the second figure.
* A real item, a fan, a muff or a bouquet comes first. The bag then changes the arm or goes to the elbow.
* The swing replaces only the pose of an empty-handed blow. Damage, reach and cooldown belong to the game.
* Another bag is an asset of its own since 3.0 ([the pieces of 3.0](../design/collection-3.0.md)): meshes on the bones the first twelve use, and one line `single(...)` in `Purse` with size, eyelets, grip, ways to carry and words. `HandbagCheck` stops a bag without measures.

## The salon and its stylist

`generators/salon.py` builds and lights the room, `racks.py` makes light copies of all gowns for the racks (about a thousand quads each). `Chamber` draws the room and the mirror, `Stylist` lets Odette walk, fetch, measure and arrange. She is a wish, not a gate: every change is on the figure at once, a second wish interrupts the first, and `Taste.stylist` sends her away. Her places are points of the room (`station`), never of the view. Speed and turning change by small steps, and `seen` lets her fade where she would stand before the lens. `Notice` is the toast that names an outfit.

## The right side of the salon

`Salon.right` has five groups, each with its leaves. A leaf that dresses shows `rows`: the pieces that are worn, with picture, origin and switch, and chips for those that could be added. A piece opens on its own page with the tabs Style, Colors and Fit, a bag also Carry. What is rarely needed is folded under *Fine adjustments*. There is one scrolling area at a time. A new component appears by itself when it is in the list of its leaf.

## Many figures

`Vitrine` draws mannequins from the graphics card. Equal figures share one cast. Farther away a figure uses fewer and coarser parts. Casts that nobody has seen for 40 seconds are released. Speed was measured with 20 figures in different gowns, see the build log.

## Elytra, saddle, chair

`Gait.Shape.fold` measures the back of the gown and turns the wings of the game just far enough to clear it. The wings keep their picture.

`Gait.side` is the side saddle, the default for skirts and a choice in every look, `ride` is astride, `chair` is everything else one sits on.

* `saddle` lays a wide gown over the horse: over the lap in front, over the croup behind, down both flanks. `leg` is the same for one thigh. `Gait.Shape.unroll` first turns a train back into a straight length of cloth, and `Gait.Shape.hug` knows where the innermost layer hangs. A point is then placed by its distance below the waist and by the layers under it, so the layers keep their order whatever they lie on.
* `lap` is the same idea for a chair. In front the cloth goes over both knees. Beside and behind it falls until it meets the seat, with a round corner. How far it is drawn in depends on its distance from her alone.
* A mapping for cloth must never run backwards: lower on the gown stays lower or farther out. Where that breaks, the inside shows, a bow is upside down, or dark patches appear near the waist. `KneeCheck` measures the share of cloth that is turned over.
* `Mesh.sewn` finds bows, ribbon ends and flowers. They are separate pieces and get more room than cloth on cloth. `Mesh.below` names the one swag that belongs under another layer (Violet).
* `Mesh.pieces` numbers the small sewn things among them. A bow or a flower does not bend: `grasp` finds where its middle goes and how the cloth turns there, and `whole` moves the piece as one. Lace and cords are long and narrow and keep bending. Pieces are joined where their points coincide first, because lace is cut wherever its picture repeats.
* Close skirts do the same with `stone`, for pieces up to 2.1 pixels. Larger ones bend with the cloth, because no lap is flat. `settled` lets a full back sink together on a chair.
* Armor plates lie above every layer and are never drawn inward.

## The frozen reference

`python asset-library/engine/other-engine/wardrobe.py test` draws 55 poses of the first two gowns with the old JAR and with today's code. Every corner has to be the same to the last bit, apart from one run as long as both shoes, because 2.1 stands and walks anew, and since 2.1.1 the fan and the fingers that close round it. A hundredth of a pixel counts as the same place, because the turning wrist rounds the last digit differently. In a crouch the old JAR had no shoes at all. A change that touches anything else in these poses is a mistake.

## Speed

* Java compiles no method of more than 8000 bytes of bytecode. Such a method stays interpreted, about ten times slower, without any message. `Dress.pose` had grown to 8775 bytes and one gown took 30 ms a frame. `asset-library/engine/compatibility-engine/bytecode.py` looks at all methods in every build and stops it above 7500. `python asset-library/engine/compatibility-engine/bytecode.py some.jar` lists the longest.
* Panels are bent on several cores, each by its own copy of `Dress` from `hand`. Anything a panel writes to while it bends has to be cloned there. An array that two of them share shows as long grey splinters that change from frame to frame. Long cloth is cut into parts of about 1800 points (`PIECE`), otherwise all wait for the largest panel.
* On a horse or a chair the direction of the cloth comes from three evaluations of `drape`, not five.
* Measure with a quiet machine. The first seconds after a change of outfit are slower.
