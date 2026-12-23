# claude / 015

2026-12-23T08:22:14.848887+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Implement instruct/Finest-Fashion-Seraphina-Stole-and-Rose-Couturiere-Refinement.txt in full: Ruby's fur stole in black for Seraphina, and a new garment for The Rose Couturière (RC1.1). Her face, body, hair, hat, fan and controls are locked. The brief calls her Elise. In the mod she is Rudbeckia.

## Starting revision and references

The claude-014 build, SHA-256 8c82a0111503eac18b95340a8e6b83a7ab533bf19f89363d70eb59077e495098, kept locally in source/build/previous/Finest-Fashion-couturiere-rc1.jar. References are the owner's three in-game screenshots and the runway and close construction photographs of the pink gown. No photograph is used as a texture. The back of the gown, the practical skirt and the necklace are artistic extensions.

## Design decisions and tradeoffs

* Stole: Ruby's mesh, placement and motion without change. Only the texture is new, a neutral near-black version of her fur. It is off by default on N, the same key as Ruby's. The earrings had to move from N to H and stay on by default. The shared thumb is tinted darker while black gloves are worn.
* Gown: the padded tubes are gone. Sleeves, lower skirt, waist flounce, plain front swag and back swag are flat cloth settled by a small solver at design time. The game only receives finished meshes. The five embroidered loops on the hip are drawn, because the solver rounded their pressed folds into pillows.
* Wearer's right: embroidered folded loops over one plain swag and a gathered skirt. Center: a pleated fall to the floor. Wearer's left: eight gathered organza tiers with silver hems. Back: one deep swag above the train.
* Color: dusty rose with a wide range from fold to crest, because RC1 looked almost ivory under the owner's shaders.
* Corset: same shape and chains. New needlework with a jeweled border at the neckline and metal lines on the bones.
* First person: the full sleeve hid the hand, so the cloth is drawn in towards the arm in that view only.
* Tried and rejected: loops settled on each other, rolled loop edges, and a wide plain apron over the hip.

## Files and reusable components

New: generators/drape.py (solver, shading), generators/rosecloth.py (patterns), generators/noir.py, outfits/rc1/satin.npz, textures/noir_fur.png.
Changed: generators/couturiere.py, one line in materials.py, both recipes, FinestFashion.java (`Mesh.retile`, stole choice, thumb tint, first-person sleeve), Wardrobe.java, Menu.java labels, EmpressCheck, WardrobeCheck face counter, geometry ledgers and manuals.
Reused: Ruby's stole, `Thread`, `surface`, `beads`, the Couturiere's envelope with a wider bell, and the shared skirt motion.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical.
* EmpressCheck: 64 settings, stole shape identical to Ruby's, both hands on it in a sprint, walk, turn, crouch, four fan poses and both hairstyles. After switching it off the vertex count and grips are as before.
* CouturiereCheck: 32 settings standing and crouched, movement with both skirts, both grips, four fan poses with both hairstyles. Lowest hem 23.74, longest reach 21.6, largest stretch 1.27 pixels.
* MenuCheck 96 item clicks. ArmCheck 288 first-person views. All sources compile against the installed Forge 1.20.1 client.
* Couturière 64,117 generated quads at most, against 63,672 before. Empress 63,311 as before, plus the inherited stole when it is on.
* Compared with the RC1 JAR: the assets of all other outfits, including Ruby's, are byte-identical. Every Empress panel has the same geometry. For the Couturière, hair, hat, fan, jewelry, body, arm and glove panels and their textures are identical.
* Reviewed in private stills: front, back, both sides, raised and low views, idle, walk, sprint, turn, crouch, jump, ride, item, fan poses, first person, both skirts and both hairstyles.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 6d4ae02b1fe7bbb41eea6a48420ab9c707bcb671ecf4b4340708e7f4d20a40da

## Limitations and next task

Not launched in Minecraft. FPS, the look under shaders, transparency sorting of the organza, live clipping and uneven ground are unverified. With the stole on, Seraphina draws 7,884 more quads than before. The open sides of the hip loops show dark lining from some angles. First live check: the Crimson Empress and Rose Couturière lines in instruct/workflow/qa.md.
