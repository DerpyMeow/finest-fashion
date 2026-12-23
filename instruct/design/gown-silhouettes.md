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
