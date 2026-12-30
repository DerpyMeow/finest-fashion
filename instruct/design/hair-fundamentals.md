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

## Sculpted locks, since 2.5.1

`generators/tresses.py` made the fifty single hairstyles again so that they can stand beside the hair of the outfits. The first fifty looked poorer for four reasons: locks were flat bands or plain tubes, the picture had hard stripes that ran against the lock, ends were open sleeves, and locks stood off the head in loops. What works:

* `strand` is one lock along finished points. Its section is a low vault with a groove or two and one higher shoulder. Its width breathes. It is closed at the end. `thin` gives it points only where it bends or changes its width, so a straight lock costs little.
* `even` lays the points of a way at equal distances. **A way that stalls or turns back for a moment folds the lock over itself.** It looks like a torn crease across the lock. This happened where the hair leaves the head, because the way on the head and the way in the air met there. Measure the bend from point to point: above about 15 degrees there is a fold.
* `textile` paints fine strands from root to tip with darker roots and margins and one gloss. `gloss` moves that gloss to where the lock turns from the crown to the side, or, on curls, to where it faces the light. The game lights the rest. Stripes, white streaks and a second painted light look like plastic.
* Lay three depths: `veil`, a closed mass; `layered` and `mass`, broad locks; `wisp`, a few narrow ones. No two neighbours share width, length or bend.
* `roots` and `napes` begin and end the hair in fine points along the hairline and the nape. No edge of a cap is ever seen.
* Cut ends (`HEM`, `SCALLOP`) thin out over the last bit. Pointed ends on a blunt bob look torn, a straight edge looks like cardboard.
* `spring`, `coil`, `cloud`, `rope`, `plait`, `chain`, `scroll`, `bun` are for curls, coils, afros, twists, braids, rolls and knots. A braid never gets curls, and a straight style no waves, only because the kit has them.
* A parted style shows its forehead. The base layer (`cap`) must not end in a straight strip there. `cap(brow=BROW)` ends it higher and `hairline` lets fine locks sweep from the parting to the temples (since 2.7).
* The crest of a high tail opens where it bends over (`tail(..., crest=)`). Closed, it stands up like an ear.
* The lengths bend over a span. For short hair it begins at y -3.8 and ends no higher than y 3.2, or there is a fold at the jaw.

In 3.4.0 all fifty were made once more with a second depth of detail, so that they do not look plain beside the outfits. Cut, parting, length and color stayed:

* `parted`: over a broad lock run one to three narrower ones, half sunk into it. Each begins and ends somewhere else and strays a little. This gives combed hair its strands without a uniform grid. More sides on the same lock add weight and no detail.
* `spring` carries a second, thinner strand beside the first and loosens towards its end, `rope` and `plait` got a finer surface, `veil` a ragged hem.
* `down` lays a few loose hairs before the ear. Use them where a style is put up, never on a blunt bob.
* Weight: 1.05 million quads for all fifty instead of 0.79, 29,900 at most (the powdered pompadour).

Look at each style from the front, the side, the back and close by, in the game, beside a hairstyle of an outfit. Fold and gap show close by, silhouette and gloss at walking distance.
