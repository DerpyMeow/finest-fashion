# claude / 038

2026-12-30T00:06:44.416627+00:00 UTC

Status · finished

## Request and approved scope

Release 3.3.0, the last of the three asked for on 2026-12-29: many pairings of assets, tested for a long time, and what they showed corrected at its cause. No new function, no new outfit, no new asset. The owner allowed autonomous work, commit, push and release.


## Starting revision and references

Starts from 3.2.0 (446ebf0). No pictures were used. Left over from 3.2.0: the mask that changes with every blink, a skirt that comes through a sheer overskirt on a horse.


## Design decisions and tradeoffs

**How it was looked for.** `compat.py --cover 47` makes a plan of 4418 mixtures. In it every piece of one slot meets every piece of each other slot, over 43 outfits and the free pieces, in both forms. Each mixture is judged at rest as before (does a layer stand out more than in the approved presets), and new in nine movements by what can be seen: from eight sides, how many square pixels of an inner layer lie in front of an outer one. A measure of depth alone had pointed at places nobody can see. The worst of each run were photographed, corrected at the cause, and measured again.

**What was wrong, and why.** The first ten are faults of mixtures. They are corrected in the game code for all pieces, no asset has a rule of its own.

* **Hems in jags**, the largest fault. Below the bend of a train every layer was let out by the measure of the row above it. A hem that flares up to three pixels more came through the next one. It is let out in full now, and fades out for real trains.
* **Blotches in veils and between layers.** Only the corners of a face were measured. The middle counts now, and layers of different outfits lie .35 px apart, sheer ones .45.
* **Layers that lean differently.** The first gowns lean with the body a little higher up than later ones, so layers crossed over the knees. All skirts of a mixture share one measure.
* **Lap, saddle and crouch.** Every layer took the same way over a bent leg. Underskirt, skirt, overskirt and drapery each have more room than the one below.
* **A long underskirt on the lap of a short skirt.** Over two raised knees a short skirt follows the thighs now.
* **Linings of sheer overskirts** were pushed back into the skirt below. They stay with their cloth.
* **Panels of `rosempress` and `emerald`** counted as trims and rose through every other overskirt in the saddle. Long panels that go all round her together are cloth.
* **Necklaces** were let out by a wide collar and hung free in front of it. Only the part at the neck counts.
* **Lacing through jackets.** A bodice never moves as loose cloth.
* **The hand on a lap** goes up by as much as a mixture needs.
* **The mask of `royalmasquerade`** showed another part of its texture for a moment with every blink. What sits on the face counted as the face. Only the face itself changes its picture now.
* **`violet` and `crimson`**, two presets: the lilac ruffles of `violet` and the laces of `crimson` slid into the bodice while she ran. Same cause as the lacing.

**An outfit by itself stays as it was approved.** The added room first applied to presets as well. `GaitCheck` then found hands under cloth on a saddle (9 to 26 percent, 8 are allowed) and `HandbagCheck` two bags that could not be seen. The limits were not touched. The game knows now whether skirts come from more than one outfit (`Wardrobe.mixed`), and an outfit by itself gets three tenths of the room, and only while she sits, rides or swims.


## Files and reusable components

`Fit`, `FinestFashion`, `Composer`, `Wardrobe`, `Gait`. Tests: `CombineCheck` (what eight sides can see), `BlinkCheck` (new, in every release). `compat.py`: `--cover SIDE --part n/12` for a part of the plan, `--rows` puts parts together, `approved-seen.json` is what the approved presets show themselves. `look_at.py --cover 0,19,7` photographs one mixture of the plan. The rules are in troubleshooting/fit-and-motion.md, the way to work in workflow/qa.md. The network format and saved looks are unchanged.


## Validation commands and results

**The plan, everything with everything.** 4418 mixtures, about 33,800 measured layers, nine movements, 0 looks with a broken point. Seen from eight sides, a sixth of the plan (738 looks) with 3.2.0 and with 3.3.0:

| An inner layer in front of an outer one | 3.2.0, sq px | 3.3.0, sq px | places over 10 sq px |
|---|---|---|---|
| skirt through sheer overskirt | 33,561 | 361 | 543 / 12 |
| underskirt through skirt | 14,029 | 1,198 | 420 / 4 |
| skirt through overskirt | 9,859 | 1,910 | 194 / 26 |
| skirt through drapery | 1,787 | 936 | 25 / 7 |
| bodice through jacket | 224 | 60 | 1 / 0 |
| bodice through collar | 524 | 524 | 0 / 0 |
| all together | 60,126 | 5,099 | 1,183 / 49 |

The whole plan with 3.3.0: 28,080 square pixels, 200 places over 10, the largest 32 (`cover 0 18 9`, a skirt of Blush Rose under the lace of `antiquetaffeta` in a deep crouch). The older measure at rest and in a crouch: 2,053 of 33,795 layers stand out, 3,490 of 33,768 before the corrections (underskirt through skirt 723 to 202, skirt through overskirt 542 to 139).

| Check | Result |
|---|---|
| Random looks, `compat.py --random 300` | seeds 31, 32, 33, 34: 0 broken, 81 of 1785, 87 of 1787, 83 of 1736 and 93 of 1724 layers stand out. Seed 31 with 3.1.0: 148 of 1793 |
| Presets | 43 in both forms, all release checks passed. The older reference values (`approved-presets.json`) were left as they were. In 3.2.0 and 3.3.0 every point was compared in 13 movements: on land 32 of 43 are the same, the others differ by the corrected bodices, room over a longer underskirt and sheer linings. With a fan the same holds, as far as it was tried (two outfits on their own): in one long run the cloth still swings from the saddle scene before it. On a seat, on a saddle and in water all but one differ a little, there the layers have more room |
| `BlinkCheck` | 159 looks, 155 change the picture of the face, no piece beside it does |
| Lists of the salon at 1000 by 640, 760 by 520 and 1240 by 900 | moved 0.0 |
| `duet.py`, two clients in one world, the guest leaves and comes back | passed in 131 s |
| `duet.py --tour`: all outfits, special looks and mixtures in both directions, a reload on both sides | passed in 145 s |
| 3.2.0 with 3.3.0 as host and as guest, 3.3.0 with a guest of 3.0.1 | all three passed |
| The 17 newest outfits in a real world, walking, sprinting, standing still; under BSL 8.4 with a crowd | looked at, clean, no graphics error |
| World saved, left and opened again, 1100 random presses in the salon, 69 pages with 577 controls | nothing failed to open, slowest frame 79 ms, graphics errors 0 |
| About 40 mixtures photographed, among them the worst of the plan | see the end of this log for what is left |
| `asset.py reproduce all`, `library_check.py`, `preset.py check` | 737 of 737 made the same again, whole (897 assets), up to date |
| `python source/build.py` from a clean copy of the commit | exit 0 after 37 minutes, every check passed, all 1293 outside references match Forge |

Speed on the RTX 3050, one game at a time and nothing else working, two runs each, milliseconds. The random mixtures are the same for all three:

| Plan | | 3.0.1 | 3.2.0 | 3.3.0 |
|---|---|---|---|---|
| Reverie, standing | median, 95 %, 99 % | 3.91, 4.48 / 5.0, 5.9 / 5.6, 7.1 | 4.03, 3.98 / 5.2, 5.0 / 5.8, 5.6 | 3.92, 4.26 / 5.0, 5.8 / 5.5, 6.9 |
| Scarlet Regent, standing | median, 95 %, 99 % | 5.08, 5.77 / 6.4, 7.3 / 7.6, 8.6 | 5.15, 5.39 / 6.3, 6.9 / 6.9, 8.1 | 5.14, 5.80 / 6.2, 7.6 / 6.7, 8.4 |
| salon open | median, 95 %, slowest | 9.55, 9.53 / 11.0, 11.0 / 15.4, 15.6 | 10.14, 10.10 / 11.9, 11.6 / 15.4, 14.9 | 10.22, 10.43 / 12.6, 12.7 / 17.3, 16.5 |
| choosing every outfit (26, 43, 43) | median, 99 %, over 50 ms | 11.15, 11.51 / 45.7, 48.7 / 5, 5 | 13.61, 12.99 / 52.0, 46.6 / 10, 6 | 13.30, 14.12 / 47.7, 57.3 / 7, 9 |
| mixed looks every 250 ms | median, 95 %, 99 %, over 50 ms | 14.70, 15.33 / 36.6, 37.0 / 54.9, 59.3 / 9, 8 | 16.70, 16.19 / 35.4, 38.0 / 53.1, 55.7 / 8, 8 | 16.99, 17.24 / 41.1, 40.9 / 63.4, 60.9 / 15, 11 |
| Evergreen Winter Ball, standing | median, 95 % | not in it | 8.53, 8.68 / 10.0, 10.1 | 8.58, 8.67 / 10.1, 10.2 |
| twenty mannequins | median, 95 % | not measured | 8.77, 8.55 / 14.9, 10.4 | 8.47, 8.49 / 10.1, 9.8 |

What is worn costs the same as in 3.2.0. A new random mixture four times a second was a little slower in the first two runs (95 % 41 instead of 37 ms). A third run of both gave 42.2 and 41.8, so it lies within what two runs of one version differ. Since 3.0.1 the salon is about 0.6 ms slower and choosing about 2 ms, with 17 more outfits in it. After the whole plan the heap holds 1.8 to 2.0 GB, as in 3.2.0 (1.7 to 1.9), and 1.3 GB in 3.0.1. Graphics memory free afterwards: 4.7 GB in all three.


## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 332,334,799 bytes, SHA-256 `314df34306cb11e357a86283f367321660de8e172a4c59ed7d6d501deef5dcd1`. `duet.py` was run once more with the finished file on the RTX 3050.


## Limitations and next task

* What is left in mixtures: an underskirt can be seen through a slit or behind her on a saddle, a train longer than the skirt above it shows below it, a thin strip of the Blush Rose skirt lies over the lap in a deep crouch, single flecks under sheer cloth. The plan pairs everything with everything, but not every three pieces with each other.
* Not tested: a dedicated server with a client (its terms have to be accepted by the owner), players on two computers, shader packs other than BSL.
* Nothing further is planned. The ten outfits in `unintegrated` stay where they are.
