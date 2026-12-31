# claude / 043

2026-12-31T05:08:32.056386+00:00 UTC

Status — private release v3.4.4, published without a complete run of the release checks because the owner asked for it. One known fault is open, see the limitations

## Request and approved scope

The owner sent pictures and a written task for 3.4.4: Smooth Waves look chopped, two updos have a bump on the top back, the back of one opens under a clip, the newer hairstyles look like straw, the skirt still sticks out in the side saddle, and `winecascade` and `sunsetcascade` have too little detail. One review video of every hairstyle. Commit, push and private release without waiting for the approval of the video. No new outfit, no new hairstyle, no new function, no public release.

## Starting revision and references

3.4.3, commit 92c33e8d. The pictures of the owner are not part of the repository. R1 and R2 show two gowns; only the clothes were used, never the person.

## Design decisions and tradeoffs

| Point | Cause | Correction |
|---|---|---|
| Smooth Waves 1-3-2 | Sixty slim locks, each with an end of its own | Made by `manes`: ten broad locks in one slow bend, a soft hem, a full fringe |
| Bump on 1-3-22, 1-3-24, 1-3-13 | They were combed over the raised seat of scalp that 1-3-19 needs for its bun | `manes.closed`: a smooth back of the head that runs into the roll. 1-3-19 keeps the seat |
| Open back of 1-3-26, same rule on 1-3-27 and 1-3-3 | A panel of the back was switched off by any headwear | The closed back is always worn. Only the ornament made of hair goes away under headwear |
| Straw (1-3-41, 42, 44 to 91) | 3.4.0 added a second depth of thin strands | 22 made anew by `manes`, 19 back to the form of 2.7.0 (`"base": "1-3-61-2"`), 9 left as they are because their coils, locs and braids are the style |
| Side saddle | The skirt kept the bell of the standing figure and was only bent at the knees | `Dress.beside`: cloth hangs from the lap, the croup and the back of the saddle, and lies against the flank |
| Wine Cascade, Sunset Cascade | Plain cloth and hardly any jewelry | New versions of their pieces, plus 2-3-46, 3-3-25, 4-1-49, 2-1-43 |

`manes` in one sentence: few broad locks with one shared wave, three depths, tips that lean together, and the fine hair in the picture. The hair waits for the owner's review and is not called approved by the owner anywhere.

`1-3-3` needed three rules: the full crown without headwear, a flat low crown (`manes.lowcrown`) under any headwear, the closed back (`manes.behind`) always. The full crown came through the bonnet from above once it was always worn, and without any crown there is a hole under a small comb.

Headwear beside the new hair: every one of the 41 headpieces was measured beside all hairstyles it can be worn with (`compat.hidden` for one piece takes under a minute, all of them four at a time ten minutes, `--hidden --solve` in one go did not end in half an hour). Seven of them got 31 rules, because they sank into the hair: 2-1-3, 2-1-7, 2-1-10, 2-1-11, 2-1-12, 2-1-39, 2-1-43.

Front locks of the crown layer must not begin before 72 degrees. At 48 they ended on the brow like a badly cut fringe. Seen only from the front and close, not from behind.

Two faults were found by looking closer at the finished ride in the game. The pressed distance between layers had also pressed out which layer lies above which: `violet` and `emerald` came through themselves in blotches. `spaced` now keeps that part (`kept`) and `weighed` presses only the billow. And the ridge the cloth lies on is round while the croup of a horse has corners, so a corner of the horse came through some grand skirts. The ridge is squarer behind her now. Pushing the points out of the horse was tried and dropped: pointed tips, layers through each other.

Locks that cross at a low angle need short steps (`step=.12` in `closed`), or the seam between them gets teeth.

## Files and reusable components

New: `generators/manes.py`, `outfits/ga1/manes.json`, material `mn_hair`. `showcase.py --hair` films hairstyles, 20 seconds each. `assemble.py` lets a draft of a preset in `pending` stand in for the approved one, so a trial build shows it. `look_at.py` knows which of the two hairstyles a borrowed one is. In the game: `Dress.beside`, `Dress.leg`, `Dress.weighed`, `Loom.beside`, `Wardrobe.Part.low`.

## Validation commands and results

Pictures and films in the game, all on the RTX 3050:

* All 23 hairstyles made anew and all 5 closed ones from the front, back, side, quarter and above, in the salon and in daylight, beside their version of 2.7.0. All 22 of the newer ones are calmer and fuller than 2.7.0, so none of them went back.
* Twelve of them, light and dark, walking, running, jumping, crouching, swimming, with the head turned left, right, up and down, and in the saddle: nothing breaks.
* The five closed ones bare, with a comb, a clip, a hat and a bonnet.
* Side saddle on a real horse: all 43 outfits with the day and the grand skirt from both sides, the quarter behind and behind. The last change of the ridge was looked at again on 20 outfits, both skirts. Walking, galloping, turning and on a slope on a selection.
* `winecascade` and `sunsetcascade` before and after in the same light, and walking, running, jumping, crouching, swimming.

How far cloth stands out from the horse, 95th percentile, mean of all 86 forms, 3.4.3 and now, in model pixels: her side 4.2 and 4.2 (her legs are under it), far side 3.1 and 2.3, behind the croup 2.8 and 1.1. Largest value on her side 6.7 and 5.6. Five worst of 3.4.3, all three sides together: rosarium 14.8 and 10.8, tealmedallion 14.7 and 10.0, glacialprocession 14.6 and 10.2, royalmasquerade grand 14.4 and 10.7, crimsonoperarobe grand 14.4 and 10.7.

* `compat.py` for 18 of the changed assets on every preset: 774 looks without a broken point. 66 of 3423 layers stand out, nearly all in the crouch, and the same rows as the presets themselves (`rose`, `sunsetcascade`, `verdant`). Looked at in the game.
* `library_check.py`: whole, 901 assets. `asset.py reproduce all`: 745 of 745 assets with a recipe are made the same again.
* `wardrobe.py test`: all offline checks passed.
* The two gowns `winter` and `winecascade` with the final code on a horse that walks, gallops, turns and climbs a slope: the cloth stays on the horse.
* The moved combs, flowers and bands looked at in the game on six of the hairstyles: they sit on the hair and stay in place.
* The review video (`showcase.py --hair`): 56 hairstyles, 18 min 40 s, four frames of every clip looked at. The first filming cut off hair that is piled high; `hair_view` now measures the highest point too, and those eight were filmed again.
* Astride, three outfits against 3.4.3: the skirts are the same.
* The finished JAR in the game: `duet.py` passed (two players in one world, both outfit keys, coming back).
* The first full build failed in four checks, and nothing of it was released. All four were faults of this version, except the first, which was borderline before:
  * `GaitCheck`: the fan hand of `porcelain` lay 12 % under the skirt in the side saddle (limit 8 %; 3.4.3 shows the same number for that outfit alone). The fan hand is held 0.9 px higher there. Now at most 2 % on all 43 outfits.
  * `HairCheck`: the long hair 1-3-54 sank up to 2.5 % into the cape of `tealmedallion` while gliding (limit 1 %). The wind presses it 8 to 9 px deep, exactly where `Fit.Comb` begins to let hair go (`reach` 9). `reach` is 11 now, and the lift fades in over 2.5 px instead of 1.5. Filling the gaps between the few points of the broad locks was tried first and did not help.
  * `RuffCheck`: 1-3-59 went through the standing collar in a crouch with 327 edges (limit 90), 1-3-63 with 112 to 119. Both hung lower than their 2.7.0 form. Their ends are moved back up and both have a new version.
  * `WinterWardrobeTest` still counted the hair panels from before `band`, `lowcrown` and `back`. The number is 3 now, with and without the bonnet.
* Lesson: before the long build run `HairCheck`, `GaitCheck -Dscene=saddle`, `RuffCheck` and `WinterWardrobeTest` alone. Together they take three minutes.
* The second full build (`reach` 11, still the fade of 1.5) failed in one check and passed all others: `GaitCheck`, `tealmedallion` without a fan, a lock beside the cape moves 7.87 px in half a tick (`landing`) and 7.84 px (`act4`), limit 6.5.
* Then the owner asked for a JAR without tests and for its release. **The released JAR itself went through no release check and was not started in the game.** Only the archive and its version were looked at. Against the second full build it differs in the fade in `Fit.java` alone. That fade was measured on `tealmedallion` only: `HairCheck` passes (worst 0.7 %), `GaitCheck` still fails narrowly (6.58 px in `act1`).
* The frame rate was not measured on a quiet computer. Beside other work Wine Cascade took clearly longer than in 3.4.3 (graphics 3.6 to 6.1 ms a frame).

## Output name and SHA-256

Built with `wardrobe.py build --unchecked`. `latest-jar/Finest-Fashion.jar` on this computer is still the checked 3.4.3.

`latest-jar/3.4.4-untested/Finest-Fashion.jar`, 344,964,821 bytes
`714999adb09614865182db02a151cc6aa862cccb5640f9893a59d49e7c25f589`

## Limitations and next task

* **Open fault:** the long hair of `tealmedallion` (1-3-54) can jump beside her cape. Next: a deeper lift with a longer fade in `Fit.Comb` (`reach` 12 to 14, fade 3.5 to 5 were being compared), checked on all outfits, then a full `source/build.py`.
* The hair waits for the owner's review. The review video shows all 56 hairstyles of this version and is not part of the repository.
* On her own side the cloth still reaches as far out as her knees and shoes. That is where the legs are.
* `sunsetcascade` has two small dark slits at the hip in the side saddle, the underside of a ruffle. `winter` with the grand skirt has a small striped slit on the far side.
* `1-3-3` without the cape has small dark notches between the waves right under the crown, seen from above and behind. They are older than this version.
* `1-3-24` has 31,839 quads, more than the others, because its closed back has finer steps.
* The flower pins 2-1-9 are more than half covered beside fifteen of the loose hairstyles (ten in 3.4.3). To show them fully they would have to float.
* Not tested with a shader pack or on a separate server in this version.
* Open decisions of the owner: license, 4.0.0 and a public release.
