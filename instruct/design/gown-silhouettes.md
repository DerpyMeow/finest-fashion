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

Couturiere RC1 laid padded tubes on the skirt. The owner rejected them as cushions and petals. RC1.1 cuts flat cloth and lets it fold. Work in this order for any draped gown.

* `generators/drape.py` settles a sheet over a `Body` with gravity, stretch limits, bending and pins. It runs only at design time. `generators/rosecloth.py` holds the patterns and writes `outfits/rc1/satin.npz`. The recipe reads that file, so builds stay fast and repeatable. After editing a pattern run `python -m generators.rosecloth [layers pouf left right]` from library. This takes about 15 seconds.
* Use the solver where cloth is gathered: sleeves, the lower skirt, the waist flounce and sheets hung between two corners (`cowl`). Give the cloth more width than the space and few pins. The `stiff` term keeps creases few and broad. Without it satin wrinkles like paper.
* Draw pressed folds instead (`flap`). The solver rounds a sharp crease into a pillow. Hold the face straight from fold to fold, let creases fan out from one pinched point, and close the sides against the hip.
* `sag` adds the curved lines of a hung swag, deepest near the corners. It must be flat where the edge slips below a neighbour, or the ridges cut through it as shreds.
* Settle on the practical shape. `grow` then carries every point by the difference between the practical and the grand envelope, so all layers keep their order on the train.
* Layer overlapping loops by lift. Settling one on another prints the lower outline through the upper one.
* `shade` derives the light level from raised and hollow places. Texture y of `rc_cloth` is that level, so folds read under flat lighting. Embroidery is `stitched`: a thin cutout sheet that follows the same fold and is densest at the hem. A textile whose kind ends in `_vine` is drawn as cutout, not as sorted transparency.
* `tiers` give each row its own gathers. Texture x follows the phase of the modeled wave, so painted and modeled pleats agree. Upper rows end below the back swag.
* `buried` drops quads that lie well below another layer.
* The two sides must differ in construction, not only in size: broad satin on the wearer's right, fine rows on the left, and one gathered fall between them.
* The outfit reaches 64,117 of 65,000 quads.
