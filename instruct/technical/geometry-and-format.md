# Reading geometry and building an asset

All coordinates in a recipe are model pixels. Y increases down. Negative Z is forward. Positive X is the wearer's left. One block is 16 pixels. See asset-library/engine/creation-engine/presets/anchors.json. A named anchor gives a slot and origin. A bone explicitly specified on the piece can override the slot. build.make applies positive resize, yaw about Y, then anchor plus offset. Normals use the inverse scale before rotation and normalization. Do not apply the anchor twice to absolute coordinates.

## From controls to quads

core.path uses cubic Hermite interpolation with tangents from adjacent samples. Parameter spacing follows control indices, not arc length. Insert intermediate points if one section spans much more distance. core.grid accepts an H by W by 3 array. It generates (H−1)(W−1) quads, normals from row derivative crossed with column derivative and rectangular UVs. Passing closed=True adjusts derivatives at a repeated seam. It does not append the missing seam column. Check reverse when mirroring. A closed circle should repeat its first vertex at the final column. A pointed tip should keep a tiny radius to avoid a collapsed face.

Mesh.vertices stores X Y Z U V Nx Ny Nz. Mesh.faces stores four vertex indices per face. A triangle may repeat its last corner when importing OBJ. There is no automatic rigging on OBJ import. Provide a single material and UVs and attach it to an explicit bone. Local OBJ paths must stay beneath the recipe directory. Use examples/pin.json as a fixture.

## RW02, the packed copy inside the JAR

`generators/pack.py` stores each RW01 file more tightly when the JAR is made. Headers are the same except for the name. The eight vertex channels (as 32 bit patterns) and then the four corners of the faces (16 bit) follow one channel after another, as steps from one entry to the next with wrap-round, all high bytes first. `Mesh.unpack` reverses it. Every mesh is unpacked and compared while packing, so nothing is rounded. Large PNGs are filtered again without changing a pixel. The game reads RW01 and RW02. Exports and all tools stay RW01.

## RW01 layout

All multibyte numbers are big-endian. asset-library/engine/creation-engine/generators/build.py writes and Wardrobe.java reads this exact layout.

| Block | Fields |
|---|---|
| Header (12 bytes) | ASCII RW01, uint32 slot replacement bitset, uint8 defaults, uint8 style (0 plain, 1 fur grip, 2 couture), uint16 part count |
| Part flags (4 bytes) | uint8 slot OR effect bits, uint8 required, uint8 excluded, uint8 alpha |
| Motion (28 bytes) | Seven float32 values for mass, stiffness, damping multiplier, flex, flutter, span start and end |
| Mesh counts (8 bytes) | int32 vertex count N, int32 face count F |
| Mesh data | 32N bytes of float32 vertex data then 8F bytes of uint16 quad indices |

The first three coordinates are divided by 16 before writing. UVs already point inside the packed atlas. Bits 0–5 select slot, 64 marks a streamer, 128 marks twinkle. Flag masks are a separate namespace. They use grand 1, hair 2, gloves 4, outer 8, hat 16 and veil 32. Runtime FAN 64 is independent. Style 2 uses its own eight-bit mask, described in design/couture-construction.md. Build masks for it only through `controls: couture`. A required bit must be on and an excluded bit off. Replacement bits use 1 shifted left by the slot index.

Vespers and Crimson predate this header. Vespers uses 16 mesh blocks in ordinal order. Crimson uses 21 blocks in the explicit order from Mesh.wardrobe. Both carry a special post-index block of three float32 weights per vertex on their wrap, indices 11 and 18 respectively. Use asset-library/engine/creation-engine/inspect_mesh.py for exact parsing. Never splice a RW01 header into these formats.
