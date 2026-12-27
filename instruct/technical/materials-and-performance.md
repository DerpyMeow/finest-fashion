# Atlas, performance and budget

materials.atlas chooses side length 1, 2, 4 or 8 in tiles. It accepts resolutions 128, 256 or 512. Paint only res−8 pixels per side and extend the edge by four pixels. The UV origin is the tile corner plus 4.5 pixels. The usable span is res−9 pixels. Each UV stays on texel centers to avoid neighboring colors. Use the existing PNG encoder and preserve deterministic seeds.

Penelope reserves the first four tiles for portrait, skin, wine, berry and the last for blink. Eleven outfit tiles complete the 4 by 4. Blink shifts the UV by .75 on both axes. Keep material order and the face opaque. Rose and Winter have different material layouts. A texture may feed several pieces. Search all material uses before drawing embroidery, particularly on the glove texture shared by the shoes.

The build groups generated submeshes by alpha within each piece, then checks every mask combination. Default budget is 65,000 visible generated quads per look. A single panel may contain at most 65,535 vertices. Total generated vertices cannot exceed 520,000 and panel count cannot exceed 512. This excludes inherited drawing. The counters are geometry budgets, not FPS measurements. Consult asset-library/reference-material/asset-creation/geometry for costs.

Prefer a tile for tonal lace and bead embroidery. Reserve geometry for visible outlines and moving parts. Reduce redundant sampling on hidden undersurfaces before simplifying the face or hem. Reduce transparency overlap. Keep computations like texture synthesis out of the render loop. Precompute attachment weights and reuse arrays instead of allocating an object per vertex per frame.

Test matching F5 paths before and after a change, in the same world, render distance, weather, view and shader settings. Warm the scene first. Record frame time spikes on first switch separately from sustained walking performance. Compare idle, sprint, repeated turns and fan plus outerwear. Previous reports of smooth play are observations from one machine.
