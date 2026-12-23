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
Couturiere is built from one envelope and one tool. `surface(turn, height, lift)` places any point at right angles to the gown, so every drape, tier and drop shares the shape and the motion of the skirt.

* `swag` lays a long folded loop along a path of angle, height and lift. Narrow both ends and end them below a neighbour, or the loop reads as a crescent stuck on the dress. Let the upper and lower edges wander separately. Folds across the loop look like segments, so slant them.
* `fringe` reads the finished loop and hangs drops on its lowest line. Drops placed by angle alone float in the air.
* `tiers` run one pleat wave through nine rows between the front fall and the back. The front fall and the bustle hide both ends. The gown below is opaque.
* The two sides must differ in construction, not only in size: large quiet satin and needlework on the wearer's right, fine rows on the left.
