# Editing the first two designs

These designs are inherited from the VV1.4 milestone. The editable runtime and packed arrays are available. They do not have modern one-file JSON recipes. The historical files are retained as construction records. Some use relative file loads, embedded source rewriting, or intermediate files. Do not run them from the active source folder. The current build does not require them.

## Violet
Find the early primitives and atlas layout in other/legacy/work/ruby/gown.py. Follow ruby2 for polish, ruby3 for sleeves and pose work and ruby31 for new shoes, head, cuff and stole changes. Inspect ruby4 and ruby41 for the rear drape. In ruby42/train.py, point evaluates an individual train surface, finish builds its edge and stone constructs trim. Review ruby421 and ruby422 patches for crouch fixes. The current Java implementation overrides historical snippets.

Use vespers.bin and textures/vespers.png, aubergine.png and grand.png as the comparison set. Read the mesh switch logic before assigning material maps. Slots 9/10 are the folding fan and handle, 11 carries the wrap channels, and 12 is a shoe. An alternate hairstyle can come from Crimson, so compare H both ways when modifying these two looks.

## Crimson
Follow vv1 through vv14. The vv14a, b and c folders record intermediate wrap iterations. vv14/crimson.py defines the original grid, lathe, jewel, lock, torso and skirt functions. The current fur roll is easiest to understand by reading vv14/wrap.py together with Dress.crimsonWrap. The separate bare arms, train, fan and alternate original hair explain the nonsequential blocks in crimson.bin. Test the red and original styles after touching shared geometry.

## Safe modernization
Work on a branch. Use inspect_mesh.py to check counts and bounds, then preserve original UVs, weights and draw order. A newly authored JSON recipe may mimic one garment, but is not an exact recovery of the old construction history. Do a lossless round trip before making fashion changes. For a direct fixed resource edit change source/src/main/resources, and compare every unchanged resource with the previous installed build. The baseline template source remains frozen. Baseline pose regressions may fail on deliberate changes. Review the difference and record it instead of modifying the expected data invisibly.

The shipped vespers.bin and crimson.bin are the VV1.4 meshes plus neck and shoulder closures appended by asset-library/engine/creation-engine/foundation.py. See troubleshooting/body-foundation.md.
