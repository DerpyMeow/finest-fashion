# claude / 005

2026-12-23T02:41:29.639906+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Fix the neck gap on Celestial Duchess. No other outfit changes.

## Starting revision and references

The claude-004 build, SHA-256 dd334c77dc4d5053f9000f6c6289043dbefd0c20469fc04ec44706c3e48cd4de. The owner's overhead view in reference/penelope/celestial/foundation shows the ground through the neck and dots on both shoulders. Both were reproduced.

## Design decisions and tradeoffs

* Cause: the neck and upper arm lathes had an open first ring. The earlier idea that the chest and shoulder caps were unbridged was wrong.
* Closed each with a low dome sharing the rim's positions and normals, instead of adding a full underbody. The existing skin, bodice and jewelry geometry is unchanged.
* The dome is an artistic extension. The reference panels do not show this area.

## Files and reusable components

core.seal (new helper), celestial.py, tests/pattern_test.py, body-foundation.md and current-state.md.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed, with 55 identical reference streams and a new test for seal.
* Against claude-004, only celestial.bin changed in the JAR. Peak without fan rose from 63225 to 63621 quads. The limit is 65000.
* Private renders: looking down, up and turned, walk, crouch, sprint, raised arms, and gloves, pin, pendant and curls toggled. No opening seen. Level front and back views looked unchanged.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 630b95e88a3b01700fb7c193fa007c4a57e513355fb7962564cdfdb1bc3eef60

## Limitations and next task

Not launched in Minecraft. The other outfits have the same opening hidden under long hair.
