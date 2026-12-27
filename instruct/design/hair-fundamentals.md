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
