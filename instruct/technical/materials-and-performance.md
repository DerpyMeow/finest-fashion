# Atlas, performance and budget

materials.atlas chooses side length 1, 2, 4 or 8 in tiles. It accepts resolutions 128, 256 or 512. Paint only res−8 pixels per side and extend the edge by four pixels. The UV origin is the tile corner plus 4.5 pixels. The usable span is res−9 pixels. Each UV stays on texel centers to avoid neighboring colors. Use the existing PNG encoder and preserve deterministic seeds.

Penelope reserves the first four tiles for portrait, skin, wine, berry and the last for blink. Eleven outfit tiles complete the 4 by 4. Blink shifts the UV by .75 on both axes. Keep material order and the face opaque. Rose and Winter have different material layouts. A texture may feed several pieces. Search all material uses before drawing embroidery, particularly on the glove texture shared by the shoes.

The build groups generated submeshes by alpha within each piece, then checks every mask combination. Default budget is 65,000 visible generated quads per look. A single panel may contain at most 65,535 vertices. Total generated vertices cannot exceed 520,000 and panel count cannot exceed 512. This excludes inherited drawing. The counters are geometry budgets, not FPS measurements. Consult asset-library/reference-material/asset-creation/geometry for costs.

Prefer a tile for tonal lace and bead embroidery. Reserve geometry for visible outlines and moving parts. Reduce redundant sampling on hidden undersurfaces before simplifying the face or hem. Reduce transparency overlap. Keep computations like texture synthesis out of the render loop. Precompute attachment weights and reuse arrays instead of allocating an object per vertex per frame.

## Textures in the running game

Measured and changed in 2.5 with `stress.py`. Read this before touching `Atelier`, `Composer`, `Dye`, `Shade` or `Portraits`.

* Decoding, dyeing and mipmaps run beside the game. The render thread only hands finished rows to the graphics card. At most six sheets are prepared ahead (`AHEAD`).
* Sheets nobody drew for a while are given back once they fill more than 512 MB (`ROOM`). Everything is given back when the player leaves the world.
* A look, a shadow or a portrait that nobody waits for any longer is dropped instead of made. The 97 single pieces of 2.5 cost nothing until somebody looks at them.
* While the salon is open, the world behind it is not drawn a second time.
* `LoadCheck` guards this: 300 looks in a row, the size of every store, a look that cannot be made, an empty house after leaving.

`python asset-library/engine/compatibility-engine/stress.py --jar X.jar --plan short` plays a fixed plan in the real game with a hidden window and a world of its own: changing outfits, crowds, the salon, 250 mixed looks, portraits, leaving. It writes median, 95th and 99th percentile and worst frame, long frames, memory, stores and errors of the graphics card. `--mods` and `--shader` take the setup of an installed game, which is only read. Compare two JARs with the same plan, one after the other, with nothing else running.

Test matching F5 paths before and after a change, in the same world, render distance, weather, view and shader settings. Warm the scene first. Record frame time spikes on first switch separately from sustained walking performance. Compare idle, sprint, repeated turns and fan plus outerwear. Previous reports of smooth play are observations from one machine.
