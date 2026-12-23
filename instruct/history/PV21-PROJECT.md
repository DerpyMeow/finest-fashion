# Project handoff

## Stable base

The working Minecraft Java 1.20.1 client mod uses Forge 47 and the mod ID rudbeckia. The frozen VV1.4 build is in baseline alongside its Java source. Its SHA-256 is `7b87a6ebb50a1e9671de2ce42e1f1cacb8f47703d5866cfb162bfc9044dff0f9`. The generator reuses the actual approved binary meshes and textures in that JAR. It does not need any earlier project folders. The archived Java source is for reference. The runtime source used for builds lives in src.

Manhwa Wardrobe PV2.1 uses mod version 6.1.1. Running python wardrobe.py build includes the winter, rose, emerald and celestial configurations by default. The export target is one cumulative mod. Appending an outfit means rebuilding with every desired production configuration in order. The CLI reads the two original outfits from the baseline each time. Replacing an installed JAR with a build that omits a previous JSON removes that entry from the cycle. Maintain the production JSON files, original custom mesh sources and the kit alongside each release.

## Style and behavior

The avatar uses a Minecraft rig with detailed meshes. Preserve the face, elegant neutral expression and proportions. Hair must transition smoothly into the scalp, with fine layering near the face and free movement at the ends. Avoid bulky shoulders, heavy jewelry, rigid skirt shapes, detached accessories and large gaps between layers. Use depth and silhouette before extra ornament. Include shoes or boots under lifted skirts. Each outfit needs a recognizable profile from the back in F5 as well as from the front.

The model is purely cosmetic. Preserve game inputs, held items and a smooth third-person view. No powers or gameplay changes. Compare outfit-off and outfit-on frame times with the same camera, location and shaders. Prioritize consistent movement and the look of the approved VV1.4 model over raw mesh counts. Save useful checkpoints. Do not generate videos or previews unless requested.

## Approved development sequence

1. Preserve Original and VV1 as accepted. Review outfits/existing.json.
2. Preserve VV2 Winter Duchess in all subsequent builds. Keep the original white winter hat as a future option. The adapted bonnet is the default.
3. Keep VV3 Rose Princess after VV2. The bridal concept remains deferred.
4. Keep Penelope Eckhart as the second character. PE1 follows the VV3.2 fringe correction.
5. Keep PV2.1 Celestial Duchess after PE1.1 Emerald Heiress. Both share the same portrait.
6. Reconsider a menu, persistent loadouts, inter-outfit accessory compatibility and equipment animations after the collection is established.

The briefs and reference panels are design inputs only. Winter Duchess, Rose Princess and Emerald Heiress are implemented. Piece IDs, anchors and condition masks support future work. The player cannot yet combine arbitrary accessories from different outfits.

## Source map

| File | Responsibility |
|---|---|
| wardrobe.py | CLI, JAR assembly, class allowlist and pose comparison |
| generators/core.py | Quad meshes, splines, swept profiles, UVs, normals, OBJ |
| generators/couture.py | Rounded fur, draped neckline bands, gathered sleeves and satin loops |
| generators/penelope.py | Portrait, blink, swept fringe and back curls |
| generators/celestial.py | PV2.1 cut, embroidery, galaxy textures, wrist streamers and twinkle inlays |
| generators/court.py | Swept fringe, loose and pinned tendrils, high knot and directional hair texture |
| generators/emerald.py | Chapter 173 gown, continuous flounces, shoulder lace and accessories |
| generators/rose.py | VV3 two-tier gown, flowers, veil, waves, fan and floral repeats |
| generators/winter.py | VV2 geometry, acanthus repeats, pale fur, fan and hair finishes |
| generators/patterns.py | Parametric garment, hair, ornament and prop patterns |
| generators/materials.py | Seeded procedural material tiles and PNG atlas packing |
| generators/build.py | Config compilation, inherited mesh extraction, export and visibility checks |
| presets | Default anchors and motion coefficients |
| src/Rudbeckia.java | Existing renderer, pose selection, fabric deformation, leg, fan and fur integration |
| src/Wardrobe.java | Registration, per-entry state, independent motion and panel dispatch |
| tests | Offline API fixtures, geometry checks and pose replay |

## Extending the kit

Add a pattern function with the pattern decorator. Yield material name and Mesh pairs. Use grid or tube to build surfaces. Add a representative invocation to tests/pattern_test.py. Use OBJ for individual sculpted parts when the procedural profile is too regular. Runtime Java edits are needed only for new behavior, attachment types or controls. Keep all mod classes under Rudbeckia or Wardrobe unless updating the packager's class allowlist. Keep the original baseline untouched so the comparisons stay meaningful.
