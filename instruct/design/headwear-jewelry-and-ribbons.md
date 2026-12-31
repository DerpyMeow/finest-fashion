# Finishing pieces

* Fit a bonnet from crown, opening, brim and lining in that order. Anchor to the same head frame as the fixed roots. Use winter.bonnet for section curves, then place fur on sampled edges. Check Y off before masking any roots. For a possible straw bonnet, propose a two-direction weave and a gathered inner strip, with a quiet plaid bow. Straw is future design work.
* Rose.flowers builds a support cord and mirrored blossom positions with individual orientations and phases. First establish the contour of the spray against hair. Stagger petals, avoid identical front-facing discs, then thread pearls along a separate curve. Keep the veil attach points hidden at the sides. Test veil off.
* For jewelry start with a fine curve that dips under gravity, set endpoints on the actual collar, then sample pearls along it. Celestial.chain starts around .027 for wire radius and .063 for beads. Place one slightly larger faceted focal stone. The pointed chain should remain distinct from the corset seam. Heavy black stones and broad metal bands were specifically rejected.
* Earrings hang from the lobe of the ear, at about x 4.15, y -1.7, z -0.4. Until 3.4.2 all of them hung 1.5 to 3.3 pixels in front of it on the cheek. A pair longer than 1.8 pixels reaches into the shoulder.
* Mount rigid pins, combs and earrings on head. Keep the necklace and front brooch on body so looking around does not drag them. Put a bow knot on its stationary anchor and trails in their own moving panel. Compare rose.knot/tails, winter.ties and celestial.tails. A streamer effect is specialized for the moving wrist. Do not assign it to a neck tie without new anchor logic.
* Couturiere.hat is the first straw piece. `onhat(angle, radius, height)` gives a tilted frame for brim, band, flowers and tails. The coils are painted along the radius, so they follow crown and brim. Underside and brim edge are separate surfaces, because both show from behind.

## Deep hats over full hair (3.0)

`Fit.settle` asks from five sides whether a crown closes above a point of the hair. If at least four say so, the hair under it is laid flat by up to 5.5 pixels, otherwise by 1.7 as before. So buns no longer come through a hood or a calash, and wreaths, tiaras and combs do not press the hair. Very full curls look flat under a deep bonnet. That is the price.
