# claude / 035

2026-12-29T13:18:19.582828+00:00 UTC

Status — finished

## Request and approved scope

Release 3.0.1, the last of five of the roadmap of 2026-12-28: test the published 3.0.0 as a whole and in combination, correct what is found, no new content. The owner allowed approving checked assets for this run without asking.

## Starting revision and references

Commit bfbd5be, the published 3.0.0 (SHA-256 d3be109f…0c45). Work in a worktree of its own on the branch `roadmap-3.0.1`, which was never pushed.

## Design decisions and tradeoffs

**Found and corrected**

* `sapphire`: a dark blue patch in the ivory front below the waist, standing and walking. It came with 2.7.1: a press mark .98 px deep laid the front below the open edge of the navy skirt. The mark is gone (5-1-10, 5-1-11). `layers.py --dents` now names every place where a mark shows another cloth than before.
* `mourning`: the flounce of the skirt, the hem of the overskirt and its lace went through each other behind, and the flounce had a slit in the middle. The flounce is closed now and lies flat where the overskirt covers it, and the lace measures from it (5-2-33, 5-2-34, 5-3-17, 5-3-18). The pink ribbons did not count the lace below them, which showed on a rider (7-2-8, 7-2-9).
* `verdant`: small white spots of the lining in the gold hem on a rider. The lining lies .46 px further in, in the grand form .94 px (5-1-22, 5-1-23). In the grand form one spot of the four is left, seen from behind and below at close range.
* `Mail.VERSION`: its comment asked to raise it with every piece, the guide only if messages change. The guide is right, since players with different numbers cannot meet. Only the comment changed.

**No outfit left to chance.** After `sapphire`, all 26 outfits in both forms were compared from six sides with 2.7.0, picture by picture. Outfits without press marks are the same, apart from `violet`, where inner cloth shows through its frills in fewer places. In every other outfit with marks the new version is the cleaner one.

**Memory.** Leaving a world and coming back makes the process about 660 MB larger each time, outside the Java heap. The same plan in the same game without the mod costs the same (659 MB a change without it, 662 MB with it), so it is not ours and nothing was changed. The heap, direct buffers and graphics memory go back to where they were. `stress.py` lists these parts one by one now.

**A login that stalls.** The first connection of a freshly started game sometimes loses the first message of Forge and gives up after 30 seconds. It happened with the mod and without it. Thread dumps show no thread that waits for another. A second attempt has always worked, 8 of 8 returns from a running game took 1.4 to 1.9 s. The test tries twice, as a player would.

**Two players.** `duet.py` starts two test games. One opens its world to this computer only, the other joins. Each compares the look it shows of the other with the look that was put on. The guest leaves and comes back.

## Files and reusable components

`compatibility-engine/duet.py` (new). `Stress.java`: `host`, `say`, `await`, `put`, `gesture`, `expect`, `people`, `again`, `worn`, `swing`. `stress.py --looks-of`. `layers.py`: names what a mark uncovers. Generators `mourning` and `verdant`.

## Validation commands and results

RTX 3050 (driver 621.47) on the Dell monitor only. Several games ran side by side for tests that do not measure time.

* All 26 outfits in both forms from six sides against 2.7.0, by computer and by eye.
* Movement in a real world with a bag, umbrella, fan and hat from other outfits: stairs, four strokes of a sword, sprinting under water. Mourning, Sapphire, Scarlet Regent (Stately) and Verdant.
* Changes of the world: a mixed look with dyes, walk, bag and umbrella, a preset, and no outfit at all were kept through five returns and two reloads of all resources.
* `duet.py`: passed. Both see each other's look with dyes, bag, umbrella and slow walk within .6 s, further changes within .2 s, undressing, a curtsy, leaving, and coming back dressed.
* `compat.py --random 200`: no broken point, 105 of 1199 measured layers stand out (112 of 1198 in 3.0.0).
* `compat.py` with the ten changed assets on every preset: 260 looks, no broken point, 41 of 1203 layers stand out (37 in 3.0.0, the same at the head of the list).
* `duet.py` with a host on 3.0.1 and a guest on the published 3.0.0: passed.
* The whole salon: 2400 random presses in three window sizes, every page visited twice, no exception, `glError` 0.
* BSL v8.4 with twelve mannequins, umbrella and bag: no exception, `glError` 0, pictures good.
* `reproduce all`: 555 of 555 the same. Library whole (715 assets), pages up to date.
* `source/build.py`: exit 0, every check passed, 23 minutes.

With the finished JAR, one game at a time and no other build running, 3.0.0 against 3.0.1 with the same looks:

| Plan | median ms | 95 % ms | 99 % ms | slowest ms |
| --- | --- | --- | --- | --- |
| standing | 3.90, 3.93 | 4.81, 5.01 | 5.29, 6.05 | 6.4, 6.7 |
| choosing outfits | 11.60, 11.57 | 26.8, 27.2 | 46.2, 47.8 | 66, 71 |
| 250 mixed looks in a row | 15.46, 15.07 | 38.1, 35.4 | 57.6, 51.0 | 65, 64 |
| standing after it | 4.01, 3.90 | 4.95, 4.86 | 5.47, 5.39 | 7.0, 7.5 |

One run each, so small differences mean nothing. 500 random presses in the salon: median 6.6 ms, slowest 43 ms. A frame of 1.5 s was seen once before, with four other programs of these tests on the same processor, and did not come back.

Eight rounds of trying on: the process stays at 5.10 to 5.12 GB from the third round on, the heap at 1.10 to 1.14 GB, graphics memory level. No exception, `glError` 0.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar, version 3.0.1
`fe0f556a0317889b7306f329ca01bb21b5d79d58dcb896b4ac3635ad9a659daa`

## Limitations and next task

* `verdant` (grand form), riding, from behind and below: one small light spot in the gold hem.
* From before: small spots on `rosempress` (grand) and `rosarium`, a slightly untidy opening of the train of `nocturne`, very full curls pressed flat under deep bonnets, the short skirt of `mayfaircheck` lifts at a raised thigh, a long train shows below a boat.
* Memory of the game itself after many changes of the world, see above.
* Not tested: a dedicated server with a client (its terms have to be accepted by the owner), players on two computers, shader packs other than BSL.
* Next: nothing is open from the roadmap of 2026-12-28.
