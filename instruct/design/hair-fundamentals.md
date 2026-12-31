# Build a hairstyle from the part outward

Start with three silhouettes. Draw the hairline and the amount of forehead to preserve from the front. From the side, mark the temple, top of ear, high point, nape and shoulder. From the back, decide whether the closure is a bun, ribbon or mass of loose waves. Keep a quiet space around pins, earrings and the fan. Borrow construction from a successful shape, not the exact same outline for every character.

## Making a lock

Read penelope.lock in asset-library/engine/creation-engine/generators. The first input is a sequence of 3D control points in pixels. The second is a width envelope sampled along the length. The loop spans both sides of the spine, so nominal full width is twice the local width parameter. path() interpolates those points. The first direction is the lock's broad axis. The code projects it out of the tangent, normalizes it and carries it forward. The narrow axis is a cross product. The final angle ramps smoothly with twist.

* Choose an initial axis clearly different from the tangent. Otherwise the projection collapses. Leave a nonzero tip, even when it should visually disappear. Place the first two controls beneath the neighboring lock and run them along the same tangent.
* Use different widths for the main body, separating lock and flyaway. Vary the path first. Reducing every width produces stringy, identical curls. Use a flatter cross-section for forehead sweeps and rounder profiles where light hits both edges.
* A working starting point for a loose wisp is a 30-point path, 7 radial sides, flat near 0.5 and an envelope [0.12, 0.24, 0.18, 0.06, 0.005]. At this resolution the surface costs 203 quads. Raise samples only if the bend looks angular. A single frame flip is an axis problem.
* Use the head for fixed roots and fringe or hair for moving ends. Give the independent pieces a generous overlapping root near the zero-weight end of their span. The portrait is a separate surface. Moving it to hide a hair defect changes every expression.

For color, use deeper roots and narrow directional highlights aligned with the strand UVs. hair materials in Penelope's court profile override only wine and berry. A new tint in the shared profile would also affect Emerald. Inspect both sides with hard daylight and then with shaders. A bright line that follows the camera often indicates inconsistent normals or two coincident surfaces.

## Long parallel waves

`accused.waves` lays three depths of locks over one back curve. Neighbours share almost the same wave phase and drift slowly across the width. Equal short waves look like rows of scales, and widely different phases look woven. Start the wave at mid-head, widen it toward the hip, and turn only the last stretch into a curl. Long pieces that begin at the temples belong on the hair bone. On the head bone their ends swing out rigidly when the player looks down.

## One head of hair, since 3.4.4

**More strands do not make better hair.** The owner loved the single hairstyles of 2.7.0 and called those of 3.4.0 straw. 3.4.0 had laid one to three narrow locks over every broad one, so that "they do not look plain beside the outfits". That was wrong. It gave 1.05 million quads, many thin tubes, a line of shadow between all of them and teeth at the hem. The note that recommended it stood here and is gone. `generators/manes.py` makes everything that hangs or is combed:

* **Few broad locks.** Half a lock is one to two pixels wide. It wraps the head like cloth, overlaps its neighbours and shows no ground between them. Fine hair is in the picture (`textile`), where it runs on from lock to lock without a dark margin.
* **Neighbours move together.** One wave runs through all of the hair (`flow`), a little later from lock to lock. A wave of its own for each lock looks chopped.
* **Three sizes.** Broad locks that close the shape (`core` and the first row of `drop`), the locks one sees, a few slimmer ones on top.
* **Ends.** Two or three neighbours lean a little to one tip (`gathered`), tips are round (`HEM`, `FULL`), the shape below ends before them. Strong gathering makes teeth. A blunt cut (`cut=True`) ends in one full, slightly turned edge.
* **The crown is one shape.** Volume begins below the crown. Where a lower row kept its full height up there, it stood beside the head like a loose handle. The crown pieces end under the lengths (`under`), or one sees a step at the ear.
* **Roots lie along the parting, not in one point.** `hairline` has four broad locks on each side that leave the parting one behind the other.
* **No shine like plastic.** One wide, broken gloss, and a normal that follows the whole lock (`polish`).

Never shorten a style to hide a problem, and never call a style good without a picture from the game beside its version of 2.7.0. If it is not better, take the old version back with `"base": "1-3-61-2"` in the recipe.

An updo without a knot on the crown needs no raised seat there. The scalp of 1-3-19 has one for its bun. `closed` in `manes.py` closes the back of the head as one calm surface that runs into a low roll. **The hair that closes the head never depends on headwear.** A panel that was switched off by any headwear left a hole behind a small comb.

## Curls, coils, twists and braids, since 2.5.1

`generators/tresses.py` made the fifty single hairstyles so that they can stand beside the hair of the outfits. Its springs, coils, twists, braids and knots are still used:

* `even` lays the points of a way at equal distances. **A way that stalls or turns back for a moment folds the lock over itself.** It looks like a torn crease across the lock. This happened where the hair leaves the head, because the way on the head and the way in the air met there. Measure the bend from point to point: above about 15 degrees there is a fold.
* The game lights the hair. Stripes, white streaks and a second painted light look like plastic.
* `roots` and `napes` begin and end the hair in fine points along the hairline and the nape. No edge of a cap is ever seen.
* `spring`, `coil`, `cloud`, `rope`, `plait`, `chain`, `scroll`, `bun` are for curls, coils, afros, twists, braids, rolls and knots. A braid never gets curls, and a straight style no waves, only because the kit has them.
* A parted style shows its forehead. The base layer (`cap`) must not end in a straight strip there. `cap(brow=BROW)` ends it higher and `hairline` sweeps from the parting to the temples.
* The crest of a high tail opens where it bends over (`tail(..., crest=)`). Closed, it stands up like an ear.
* The lengths bend over a span. For short hair it begins at y -3.8 and ends no higher than y 3.2, or there is a fold at the jaw.

Look at each style from the front, the side, the back and close by, in the game, beside a hairstyle of an outfit. Fold and gap show close by, silhouette and gloss at walking distance.
