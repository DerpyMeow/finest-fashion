# Pattern cutting for the player rig

Begin at the narrow waist near y 9–10. The ground is around y 24 in the standing pose. Plot front radius, side width and back reach separately at the waist, high hip, knee and hem. Fit the garment closely at the bodice before widening it below the waist. Reserve hem clearance for shoes and the lifted pose.

## Draft a surface

For a ring, sample angle a from 0 to 2π with the endpoint included. Use x = width × sin(a), z = −depth × cos(a). Forward is at a = 0, back at π. Stack rows down the body. Use grid(points, closed=True) on the full ring. For an open panel use closed=False. Apply pleating as a radial displacement that grows towards the hem. Offset the second harmonic slightly to avoid an extruded bell. The structured upper edge should be much calmer than the free bottom edge.

A train should bias the rear. Start with a smooth rear mask based on max(0,−cos(a)), ramp by height and add positive Z. Ease the transition over the side panels. Sample the same surface for border cords and decoration. The G variant needs a complementary exclusion mask on the shorter cut. Keep a complete inner dress wherever the overlayer opens.

## Choose an existing shape

* Winter.skirt uses weight and broad folds to balance the fur cape. Check the center contrast panel against the bow.
* Rose.gown and skirt use the full-body reading as the outer contour and reserve dense details for the neckline and close views.
* Emerald.shape is the common surface for the underskirt, top layer and cascade. A cascade is a turned panel. Thin the returns or recess valley piping before shrinking the whole skirt.
* Celestial.silhouette, skirt and falls share one field for the three tiers and four back godets. The blue-to-violet progression, pale flipped edges and pulse inlays form an approved unit. Keep both lengths unchanged unless requested.

## Banked flounces

Empress.gown is one closed run of 21 overlapping strips over a plain envelope, in three banks: crimson, burgundy and near-black. `bands` builds them and also cuts the wrapped bodice.

* Every strip starts on the last row of the strip above it, swells outwards, turns a thin lip and rolls back in. Neighbours share exact edge points and one motion profile, so no pose can open a gap. Keep that when changing row counts.
* One wave field drives a whole bank. Its phase slips slightly at each level and its lobes vary in width and depth. Separate random waves per strip read as noise, and a regular wave reads as stacked discs.
* `diagonal` tilts all the strips together and lets them plunge in two places. This turns rings into a cascade. It is zero at the waist and hem.
* Lips leave the envelope at right angles, so they also stand up on the train.
* The flounce tiles hold 16 color steps, four to a tile. Texture x is the depth of the fold and y crosses the cloth. The shading therefore follows the geometry without any shader.
* The lining sits inside every strip and stays opaque. Grand and practical are separate cuts of the same function.
* The gown costs about 22,000 quads. With updo, headpiece and fan the outfit reaches 63,540 of 65,000, so add detail by moving columns, not by adding them.

## Draped cloth

Couturiere RC1 laid padded tubes on the skirt and read as cushions. RC1.1 pinned separate folded loops on the hip and read as petals with dark undersides. RC1.2 uses a few broad lengths of satin. Work in this order for any draped gown.

* `couturiere.swathe` makes one length of satin over a range of angles. `hips` lists its gathers as degrees, height and number of folds. Folds start in a gather and widen as they fall. A gather low on the cloth catches the edge up. Two lengths with different edges read as heavy drapery. Many equal swoops read as petals.
* `pleat` is the fold section: a broad ridge, then a narrow valley. Vary spacing and depth, or the skirt turns into a row of cylinders.
* `lined` gives every open edge a real inside. The game lights both faces of a sheet with the outer normal, so the underside of a single sheet looks like a dark hole. The edge turns under in a thin fold and runs back to the layer below. Keep the lining outside the foundation, which `land` measures.
* `tucked` holds a drape below the waist flounce. Two drapes under one flounce need different gaps, or they flicker through each other.
* `trimmed` takes needlework and stones from the edge row itself, and stops both where the cloth slips below its neighbour. Stones along a sheet's steep side wall stick out as rods.
* Do not cut away hidden quads. The cut leaves torn peaks that show from below.
* Let mesh rows follow a deep crease. A crease across the rows turns into a saw edge (`puff`).
* Find normals over a whole row before splitting it into pieces. Piece by piece they jump at each join and leave a dark patch (`tiers`).
* `generators/drape.py` settles a sheet over a `Body` with gravity, stretch limits, bending and pins, at design time only. It suits a sheet hung between two corners (`cowl`). `generators/rosecloth.py` holds that pattern for the back swag and writes `outfits/rc1/satin.npz`. Run `python -m generators.rosecloth` from library after changing it or `sweepskirt`, on which it rests. It takes a few seconds. `sag` adds the curved lines of a hung swag. Its ends sink flat in `swag` and the drape beside it overlaps them.
* Shape on the practical skirt. `surface` takes the train as a setting, and `grow` carries settled cloth to it.
* `shade` derives the light level from raised and hollow places. Texture y of `rc_cloth` is that level, so folds read under flat lighting. Embroidery is `stitched`: a thin cutout sheet that follows the same fold and is densest at the hem. A textile whose kind ends in `_vine` is drawn as cutout, not as sorted transparency.
* `tiers` give each row its own gathers. Texture x follows the phase of the modeled wave, so painted and modeled pleats agree. Upper rows end below the back swag.
* The two sides must differ in construction, not only in size: broad satin on the wearer's right, fine rows on the left, and one gathered fall between them.
* The outfit reaches 64,736 of 65,000 quads.
