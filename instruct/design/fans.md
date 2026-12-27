# Folding fans and grip geometry

Ten fans that belong to no outfit stand in `generators/fans.py` (8-2-32 to 8-2-41). Two rules were learned with them:

* Whatever lies further in front than z = −0.125 pixels is taken for an outer guard and moves aside when the fan shuts. Decoration on leaves and ribs stays behind −0.122. `folding()` sees to it.
* A fan that does not fold is made on the bone `handle` alone, with nothing but a small stone on the bone `fan`. The handle must be opaque. A cut-out picture needs a name that ends in `_vine`.

The folding fan has its own coordinate system. See winter.fan and handle, the palette adapters in rose and emerald, and FinestFashion.Dress.drawFan. Use a prior fan as a shape baseline and give it a new textile before rewriting the mechanism.

1. Split the spread into 16 leaves. For leaf i and across-leaf coordinate u, a = −1 + (i + u)/8. Store a as X, negative radial distance as Y and narrow corrugation as Z. Do not bake the world-space spread into the vertices. X is converted back to an angle at draw time.
2. The winter example starts the membrane at radius 1.4 and ends near 5.07 plus a .25 scallop. Set texture U to (a+1)/2 for continuity. Use 17 thin ribs on shared angular boundaries. Extend the guards slightly beyond the leaf edge. Orient a rigid pivot in slot 17. Check handle and wrist at both ends of travel.
3. For lace, keep a solid inner band and introduce openwork toward the perimeter. Rose uses the last 31% of the image for the lighter region. Match the 16-fold pattern frequency. The compiler merges solid fan chunks into the transparent group when needed, because a replacement fan must resolve to one visible panel. The handle is opaque.
4. Runtime spread is .09 + 1.117 × open. The fan bearer can change hands. Position comes from the actual wrist while carry interpolates. B cycles the closed, open, face-covering and waving poses. V controls visibility. Test with one occupied hand and both occupied, crouched with a stole, and sprinting. Use the actual animation matrix for placement. A fixed offset in world space will separate from the palm.
