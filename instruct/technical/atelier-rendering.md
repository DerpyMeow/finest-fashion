# Atelier rendering

The drawing path since 6.2, developed under the name Atelier. Outfits, meshes, atlases, faces, poses and keys are the same as before. Only the last step, from posed mesh to pixels, is new. A new outfit gets all of it without extra work.

## Path of a frame

1. `Dress.m_6494_` compares the moment (pose, options, tick, light) with the last one. A shader pack asks for the same frame again for its shadows. Then only step 4 runs.
2. `Dress.paint` is the old render method. It writes into `Loom`, a buffer source that stores panels ("bolts") instead of vertices. The pose at this point is an identity, so everything is in the space of the wearer.
3. Panels whose pose does not depend on another panel are put off with `Strand.later` and bent side by side by `Hands` (at most three helpers, five from 16 processor threads up, and the render thread works too). `Dress.hand` gives each its own scratch vectors. The skirt under a fur stole and twinkling stars stay on the render thread.
4. `Loom.draw` applies the real pose and writes whole panels into the game's buffer, one texture at a time, solid cloth before sheer cloth.

`Loom.Buffers` writes the bytes itself. This is faster, and it is the reason why outfits are smooth with Oculus: Oculus replaces the normals of every quad sent the usual way with one flat normal. If the buffer is not a plain `BufferBuilder` in a known layout, or OptiFine is installed, `Loom.plain` sends ordinary vertices. The glowing outline uses that route.

## What decides the look

| File | Task |
|---|---|
| Atelier.java | The switch, and per texture the fabric of its 64 cells |
| asset-library/engine/creation-engine/generators/surfaces.py | Material kind to fabric letter. The packager writes `wardrobe/surfaces.txt` |
| Weave.java, `shaders/core/fabric.*` | Texture filtering and fabric lighting |
| Shade.java | Contact shadows from the meshes worn together |

* **A new material kind must be named in surfaces.py**, otherwise the build stops. A recipe can override a material: `"surfaces": {"cloth": "velvet"}`. The names are linen, satin, velvet, silk, hair, metal, pearl, gem, skin, face, fur, sheer, lacquer and night.
* The order of the letters in `surfaces.py`, `Atelier.CLOTHS` and the constants in `fabric.fsh` must agree.
* Faces take the same directional light as skin does on every other creature, with their real normals. Version atelier.1 held them near one brightness, which looked pasted on. Do not bring a floor or flat normals back.
* `Atelier.veil` lists the lace textures of the two oldest outfits that are drawn see-through. The texture filter must not harden them as cut-outs, or color and thread vanish at a distance. That was the loss of the violet stole.
* The shader starts from the brightness every other creature gets. Highlights are added to it, so nobody looks pasted into the world. No bloom, no fullbright cloth.
* Never turn normals toward the viewer. Several approved panels are wound inside out on purpose, and the first attempt gave white trims dark patches.
* Shadows multiply with a bounce term that depends on the color. Without it, white lace turns to ash.
* Shadows are worked out once per combination on a background thread and fade in within a third of a second. The arms are separate, because they move.
* Smaller texture levels are built per atlas tile. Cut-out lace keeps its share of thread, sheer tiles keep their alpha.
* With a shader pack the pack lights everything. Fabric lighting is off then. Smooth normals, evened faces, contact shadows, filtering and speed remain.

## Motion

`Spring.at` follows a rounded path through the last three ticks. It cannot overshoot them, and its speed never jumps. It lags half a tick (25 ms). Springs that belong to the turning body (`tied`, set by `Motion.follow`) stay linear, as the body itself does.

## Switch and fallback

"Look" in the menu (O) changes between Atelier and Classic at once. `-Dfinest_fashion.classic=true` starts in Classic. Classic is the untouched previous path with the game's own textures. The choice is not saved. If the shader cannot be loaded, the game's own cloth lighting is used with everything else.

## Checks

* `AtelierCheck` draws every outfit after the first two in both paths, shared out over four runs, and requires the same corners, order, normals and texture positions. All older checks describe Classic and start with the property above.
* `asset-library/engine/compatibility-engine/forge_check.py` compiles against the installed Forge and requires every class of the JAR to be byte-identical. source/build.py runs it before publishing. Stand-ins in tests/stubs must therefore have the exact signatures, `final` flags and constant values of the originals. Without the game's libraries it says so and compares nothing.
