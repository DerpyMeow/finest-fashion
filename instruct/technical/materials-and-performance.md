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

## New ways through a hot method, since 2.5.1

`FinestFashion.Dress.pose` is one long loop over every point of every garment. Java compiles it for the ways it has seen. The first time a condition in it is answered differently, the compiled method is thrown away and all garments run uncompiled for ten to twenty frames of about 45 ms. A mean or a median hardly shows it, `over50` and `cpu99` of `stress.py` do.

* Do not add a rare condition to `pose`. Do the work before it, on a copy of the points, as `Dress.source` does for the standing collar.
* Give long loops of their own to small methods or work in portions, so they are called often and compiled soon.
* To find the line: `JAVA_TOOL_OPTIONS=-Xlog:deoptimization=debug:file=deopt.txt`, then `trap_bci` with `javap -c -l -p`.
* Still open: the first gown of the crimson family and the first figure of a game each cost such a moment, as in 2.5.0.

Since 2.7 the work on one point lies in five smaller methods: `shaped` for every garment, then `skirted`, `hanging`, `front` or `loose`. A new kind of cloth only makes its own method anew, not all of them. The arithmetic is the same to the last bit (`GaitCheck -Dbits=true` prints a fingerprint of every drawn point, compare two builds with the same option). A size of about 6,000 bytes of code in one hot method is too much. Keep new work out of `shaped`.

Large pictures reach the graphics card in rows, four megabytes a frame (`Weave.raise`, `LOAD`). An outfit is only shown once all its rows are there (`ready`). The step `pictures` of `stress.py` reads them back from the card and compares.

`stress.py --spikes` tells what the drawing thread did in slow frames. `--jvm` and `--log` pass options to Java, for example `-XX:+PrintCompilation`.

Movement is judged in the world, not in the salon. With `--shots FOLDER` a plan can film: `orbit YAW PITCH FAR HIGH` sets a camera that goes along beside her, `keys forward sprint` holds keys until the next `keys`, `spin DEGREES MS` turns her, `command …` runs a command of the game, and `reel NAME COUNT MS` keeps pictures in a row. `wear` takes a whole look as JSON. For real gliding she has to be in survival, wear elytra and jump while she falls. In creative she only flies.

## The first look at an outfit, since 3.4

The game stopped for a moment when an outfit was seen for the first time after a start. Measure this with a new process each time (`stress.py`, step `first next 600`). A second round in the same game shows nothing. Give the run four processors (`-XX:ActiveProcessorCount=4`) to see what a smaller computer would do, and never compare runs beside busy programs. What the pauses were made of:

* **Java threw its own work away.** It compiled the pose of a garment for the few kinds of cloth it had met, then a new kind came. `Rehearsal` poses a handful of made-up pieces of every kind on its own thread at the title screen. It loads no outfit and leaves the graphics card alone. `-Dfinest_fashion.unrehearsed=true` turns it off for a comparison. A new branch in `Dress` or `Sway` belongs into the rehearsal too.
* **Work in the frame that belongs before it.** Everything a mesh needs is made with the loading. A frame only draws.
* **Reading back from the card** (`Portraits.fetch`) waits a few frames. An immediate read stops everything until the card is done.
* **Threads with the lowest priority** hold everybody up when the computer is busy: Java can only pause all threads together, so one that gets no turn keeps the game waiting. The helpers run at normal priority (`Hands.CALM`), and there are few of them.
