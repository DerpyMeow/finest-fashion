# claude / 008

2026-12-23T03:45:09.456917+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Implement PV3, The Accused Duchess, from instruct/PV3-Implementation-Brief.txt and reference/latest. One new Penelope entry with id `accused`.

## Starting revision and references

The claude-007 build, SHA-256 02857d0144ee46e3f395241605d5a20565b20dbdc8a39a5011bdc324a3cacd1e, kept in source/build/previous/Finest-Fashion-six-outfits.jar. The brief lists webp names. The folder holds 16 PNG files, matched by content.

* 8a556e32: collar, bow, jabot, blouse, waistcoat, sleeves and front hair.
* 86b8d573 and 64623485: whole figure, hands, white cuffs and hanging loop.
* 13706ee1 and 1image: rope across the wrists, side view, cuff bands.
* 635d4818, 7b1ddddb, 8762eb99, b7a26149: long back waves.
* Artistic extensions: hem embroidery, boots, G hem, tucked H style and the lace fan. The panels do not show them.

## Design decisions and tradeoffs

* The existing Penelope portrait and blink are reused. New hair only. H tucks the face locks back.
* G adds a slightly longer back and wider hem. The change is deliberately small.
* Defaults are loose locks, short hem, no rope and no fan. U, Y and I do nothing here, as no gloves, headwear or veil were requested.
* Selecting the rope hides the fan the whole time, including while sprinting, so it does not flash in and out.
* The paths and known neck gap in the brief predate claude-003 to claude-007. Current names were used, and the neck and shoulders are closed.
* Sprint hands and crouched hair are adjusted for this outfit only.
* Independent checks and recipe baking now run up to four at a time. No check was removed.

## Files and reusable components

New: generators/accused.py, outfits/pv3/accused.json, characters/accused_hair.json, tests/AccusedCheck.java, geometry/accused.md.
Changed: FinestFashion.java, Wardrobe.java, Menu.java, generators/build.py, generators/materials.py, wardrobe.py, component_index.py, source/build.py, tests/MenuCheck.java, the Entity stub, geometry ledgers and manuals.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical.
* AccusedCheck: blink, all 64 masks standing and crouched, rope ends within the wrist knots while walking, turning, strafing and reversing, release and return for sprint, crouch, ride, jump, item use and held item, fan memory, outfit cycling and re-equipping. It exposed a one-tick overlap of rope and fan, now fixed.
* `component_index.py --golden` stops at Emerald. It compares with the original handoff, and claude-005 and 006 changed those meshes on purpose for the neck fix. The previous JAR is the valid comparison.
* MenuCheck: 70 item clicks across seven outfits.
* Against the previous JAR only accused.bin and accused.png were added. Changed entries are index.txt and the mod classes. Every older mesh and texture is unchanged.
* Peak 54,740 generated quads. 54,233 measured without the fan.
* All sources compile against the installed Forge 1.20.1-47.4.0 client. Eight of ten classes match the JAR byte for byte. The other two have identical instructions.
* Private still renders were used for self-review from all sides, in motion, with head angles, all open fan poses and the rope.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 7fcbc9bdef719e23e39d6bf8af16e90687f1e987b06ce54e199ea1f85f1c091a

## Limitations and next task

Not launched in Minecraft. Swimming, gliding, attack and mining use the same release rule but have no separate rope test. The slim player model, shaders, FPS and clipping in the real animation are unverified. First live check: overall look, N with and without the fan, crouch, and hair at the shoulders.
