# claude / 011

2026-12-23T04:50:04.310317+00:00 UTC

Status â€” in progress

## Request and approved scope


## Starting revision and references


## Design decisions and tradeoffs


## Files and reusable components


## Validation commands and results


## Output name and SHA-256


## Limitations and next task

Status — complete, live game check pending

## Request and approved scope

Implement AV1, Obsidian Couture, in full from instruct/AV1-Implementation-Brief.txt. One new entry with id `obsidian` and one new character, Anok, a stylized likeness.

## Starting revision and references

The claude-010 build, kept in source/build/previous/Finest-Fashion-seven-outfits.jar. The reference photographs in reference/latest guide the face, finger waves, hood, ruching, train, gloves, jewelry and tears. The hem interior, heels, back of the hair under the hood, lowered hood and shorter trains are artistic extensions.

## Design decisions and tradeoffs

* Defaults: raised hood, practical train, gloves, necklace, earrings and gold tears on. Runway walk and hood pose off.
* Keys on this outfit: G train, Y hood, U gloves, H tears, I necklace, N earrings, V runway walk, B hood pose. K, J and O are unchanged. The seven older outfits keep their meanings.
* Settings use a separate eight-bit mask with 144 valid states. Reserved values fall back to the default. Settings last until the world is left, like the other outfits.
* The menu gained an Anok button and matching labels, only so the existing menu keeps working. Its design is unchanged.
* Standard height. No shader, emissive layer or transparency is used. Nothing changes speed, hitbox, reach or server state.
* The train has no terrain collision. It stays at floor level and hangs while airborne or riding.

## Files and reusable components

New: generators/anok.py, generators/obsidian.py, characters/anok.json, characters/anok_fingerwaves.json, outfits/av1/obsidian.json, tests/ObsidianCheck.java, geometry/obsidian.md, Couture.java, instruct/design/couture-construction.md. The last one explains the scalp waves, dual-anchor hood, ruched bodice and three-stage train.
Changed: FinestFashion.java, Wardrobe.java, Menu.java, en_us.json, generators/build.py, generators/materials.py, wardrobe.py, source/build.py, four older tests, three stubs and the manuals.
Test changes: WardrobeCheck skips its fan steps for this outfit, which has none. AccusedCheck no longer assumes it is last. ArmCheck restores three-way settings directly. MenuCheck checks every new button against its key.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical.
* ObsidianCheck: 144 states standing and crouched, exact panels per state, reserved values, blink, no foreign or transparent geometry, train lengths, floor limit, sharp turn, settling, sprint lift, both poses against 8 interruptions, hand choice, memory and isolation. It exposed the runway train dipping below the floor while sprinting, now fixed.
* Private still renders exposed pinholes at the shoulder tops and fingertips and a tone line at the jaw, now fixed.
* MenuCheck 88 item clicks. ArmCheck 256 first-person views.
* Budget: 55,318 generated quads at most. 56,098 drawn, counting both legs. The limit is 65,000. The JAR grew by about 5.3 MB.
* Against the previous JAR only obsidian.bin, obsidian.png and Couture.class were added. Changed entries are en_us.json, index.txt and mod classes. Every older mesh and texture is byte-identical.
* All sources compile against the installed Forge 1.20.1 client.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 1959df62f931effbf657d61db3dd03ee7c5c5ba9ef3f14b220769958c7780b91

## Limitations and next task

Not launched in Minecraft. FPS, shaders, live clipping and stairs or uneven ground are unverified. The runway train passes through blocks behind the player. Swimming, climbing and riding are tested for pose release, not for appearance in game, except riding, which was viewed in a still. First live check: the AV1 line in instruct/workflow/qa.md.
