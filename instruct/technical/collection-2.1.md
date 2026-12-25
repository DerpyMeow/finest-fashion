# The 2.1 collection

How body, close gowns, handbags, salon and fitting of 2.1 are built. The systems of 2.0 are in [grand-atelier](grand-atelier.md). What the owner asked for and how each point was checked is in the [ledger](../design/update-2.1.0.md).

## One body under everything

`generators/figure.py` makes a connected figure: head with ears and scalp, neck, torso, arms, five-finger hands with nails, hips, legs, feet for flat shoes and two heights of heel, linen and stockings. `Body.kit` takes the skin of an outfit away and puts this body under it. `Body.wear` chooses what is needed: a glove or a stocking is the same limb, a little larger, on the cloth of the outfit. `Body.tuck` draws the body in where clothes lie on it. A mannequin wears the same body carved in wood (`Timber.carved`), so anything added to the body reaches it as well.

* Never add patches of skin to a new outfit. Leave the parts out.
* Facts the body has to know about a cut live in `Couturier`: close skirts, tights, heels, pearl-dotted hose, gowns that are cut for heels. Its tables are asked about pieces that are not worn, so they must take null.
* Skin color is one value of the look. Everything drawn from skin is dyed from it, never by hand.

## Hair

`salonstyles.py` holds the styles of 2.1, `coiffure.py` those of Rudbeckia. Every style closes the whole head, so no scalp shows with or without a hat. A look has one hairstyle at a time, and hat variants sit low under the brim.

## Close skirts and trains

Wide gowns are bent by `giveWay` and `drape` in FinestFashion.java. Close gowns (`Couturier.SLENDER`) are bent by `follow`, which carries the cloth with both legs.

* Layers that lie close together must move by the same measure, otherwise the inner one comes through.
* Behind a leg that steps forward the cloth hangs. It is not drawn in under the hip.
* A lining has wider meshes than its cloth. It keeps a little further in wherever both bend (`Mesh.lining`, `Mesh.face`).
* A train is a curve. In water and in the air `Gait.Shape.stream` unrolls it along the legs, so its right side stays outside.
* In water and wind no skirt gets narrower than the legs and the stretched feet.
* `Trained` in `modern.py` measures the length of cloth past the floor, so patterns run on along the train.
* `Couturier.HEELS` is the height a gown is cut for. On flat shoes the whole length is taken up evenly.

`KneeCheck` looks at every outfit from the front, both sides and behind, in every movement, and measures legs, shoes and linings that come through.

## Cloth in the generators

`modern.py` is the workroom of the collection: `Sheath`, `Profile` and `Trained` surfaces, `cloth()` for weaves at true size, `hang`, `gathered`, `drape_`, `ruffled`, `openwork`, `pumps`, `knotbow`, `wirebow`, pearls, chains, veils and bouquets. `suits.py`, `soiree.py` and `bridal.py` are the outfits. `finish.py` is dressmaker's work for every outfit, `renewal.py` sews new pieces onto the two oldest gowns.

The recipes in `outfits/ad1` are written by `library/collection.py`. Change them there. A recipe with a character holds 11 materials, one without holds 16. The budget is 80,000 quads for the worst state.

* What lies under another layer has to lie lower than the hollows of that layer, not only lower than its crests.
* Folds have steep sides. `Gown.lined` runs the lining behind the lowest fold near by.

## Mixing layers

`Fit.adapt` lets out each skirt layer that comes from another outfit until it lies over what is below it. The push is a smooth sheet over all peaks (`Field.cover`). Below the bend of a train the measure from above the bend goes on, because there distances from the body say nothing. A train cut for heels is taken up on a wide gown (`Fit.level`). `measured` in a look adds the thorough pass of *Measure to Fit*. The same look always gives the same fit, a locked piece is never moved, and no source is changed.

## Handbags

`generators/handbags.py` makes five bags with one atlas. Each has a space of its own with the origin at the middle of its upper edge. The strap is a straight mesh that the game bends. `Purse` decides in every frame which hand, elbow or shoulder has the bag, where the strap runs and how the bag swings.

* A bag is the component `handbag` of a look and `"bag":{"carry","arm","strap","strike"}`. No preset has one, and `HandbagCheck` fails if that changes.
* A real item, a fan, a muff or a bouquet comes first. The bag then changes the arm or goes to the elbow.
* The swing replaces only the pose of an empty-handed blow. Damage, reach and cooldown belong to the game.
* Another bag needs its meshes in `handbags.py`, a line in `Purse.KINDS`, its words, and its id in `Catalog.OPTIONS`.

## The salon and its stylist

`generators/salon.py` builds and lights the room, `racks.py` makes light copies of all gowns for the racks (about a thousand quads each). `Chamber` draws the room and the mirror, `Stylist` lets Odette walk, fetch, measure and arrange. She is a wish, not a gate: every change is on the figure at once, a second wish interrupts the first, and `Taste.stylist` sends her away. `Notice` is the toast that names an outfit.

## Many figures

`Vitrine` draws mannequins from the graphics card. Equal figures share one cast. Farther away a figure uses fewer and coarser parts. Casts that nobody has seen for 40 seconds are released. Speed was measured with 20 figures in different gowns, see the build log.

## Elytra, saddle, chair

`Gait.Shape.fold` measures the back of the gown and turns the wings of the game just far enough to clear it. The wings keep their picture. `Gait.side` is the side saddle, the default for skirts and a choice in every look, `ride` is astride, `chair` is everything else one sits on. `lap` lays wide skirts and their armor plates over both knees.
