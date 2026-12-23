# Three approaches to outerwear

**Lace stole.** Violet's stole is a hand-responsive dark purple-black layer. Follow Dress.stole and legacy ruby31. Bias the rear towards contact beneath the hair. The shoulder and elbow sections follow different transforms. Look from below and behind to catch floating sections.

**Fur stole.** The Crimson stole is the principal identifying feature. Read other/legacy/work/vv14/wrap.py. A guide specifies position, width, depth and three response channels. The roll compresses around the elbow and flares below. Mesh index 18 carries extra triples after the index buffer. Keep these aligned with each vertex. In prepareArm, active fur suppresses skirt grip. A free palm supports the wrap, and a fan occupies the other hand. prepareFur, skirtPoint and crimsonWrap use the animated skirt outline and interpolated springs. On sprint the fur should gather in the available hand. A hands-down cloth cape will not reproduce this behavior.

**Trim and capes.** In couture.ermine an 18-sided tube supports rounded locks spread by arc length. A fixed seed, continuous direction field and dispersed angle prevent clumping. Avoid long isolated spikes. Winter uses different radii for the cuffs, cape and bonnet. A free shoulder cape uses outer and slot 9, with fur_grip false. Its cape should not commandeer the hand controls. Emerald's lace capelet is a different garment again.

Try N with both H states, all B poses and G in both styles. Inspect at eye level and overhead. If a tail cuts through the skirt, test the outline sample first. If it floats when idle, bring the base guide in before altering dynamic amplitudes.

**The same stole in another color.** The Crimson Empress reuses mesh 18 and all of its motion. Set `fur_grip` in the recipe. `Mesh.retile` moves the texture coordinates to a tile of their own and `generators/noir.py` bakes that tile from Ruby's fur. `Wardrobe.noir` picks both. Keep Ruby's texture and mesh untouched. The fur key must then be `outer`, so give any earlier item on N another key.
