# claude / 010

2026-12-23T04:28:39.428201+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

The first-person hand matches the third-person hand on all outfits.

## Starting revision and references

The claude-009 build, kept in source/build/previous/Finest-Fashion-before-first-person.jar.

## Design decisions and tradeoffs

The outfit's own arm panels replace the skin arm at vanilla's position. Gloves, cuffs, ribbons and rope wraps follow the current settings. The fan is not drawn in first person. As in vanilla, a normal held item hides the arm.

## Files and reusable components

FinestFashion.java, wardrobe.py, tests/ArmCheck.java (new), stubs, README.md, source/README.md, runtime-and-motion.md and qa.md.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference streams are identical.
* ArmCheck: 224 views over both hands, all outfits and 16 settings each. The panels match third person, the skin arm stays when no outfit is worn, and the third-person output is unchanged afterwards.
* The sources compile against Forge 1.20.1-47.4.0. No mesh or texture changed.
* Every outfit was reviewed in private stills using vanilla's first-person transform.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 5e500de13fa4e9c0d5a9e16ddf6a966b398b52fbd95e8ae9234149b7e83d7a67

## Limitations and next task

Not launched in Minecraft. Shaders and other mods that draw first-person arms are unverified.
