# claude / 032

2026-12-29T03:58:15.888481+00:00 UTC

Status — released as 2.7.0

## Request and approved scope

Release 2.7.0, the second of five of the roadmap of 2026-12-28: faults of 2.6.0, measured smoothness on the RTX 3050, a review of the 50 newer hairstyles and a pass over known glitches. The 47 other assets of 2.5 stay untouched.



## Starting revision and references

Commit e1efb3c (2.6.0).



## Design decisions and tradeoffs

**Smoothness**

* `stress.py --spikes` and `-XX:+PrintCompilation` (`--jvm`, `--log`, all new) showed what slow frames did. `Dress.pose` had 6,350 bytes of code for every kind of cloth. When a look needed a branch for the first time, Java threw the fast version away and took 2 to 2.5 seconds to make it again. In a run of 250 mixed looks this happened again and again, for about 7 of 11 seconds in all.
* The work on one point lies in five methods now (`shaped`, `skirted`, `hanging`, `front`, `loose`). The arithmetic is the same. `GaitCheck -Dbits=true` makes a fingerprint of every drawn point: 26 outfits in 14 movements, with and without fan, equal to 2.6.0 to the last bit.
* Large pictures go to the graphics card in rows, four megabytes a frame. `stress.py` step `pictures` reads them back: 68 of 68 equal to their files in every size, also after a change of resources.
* The largest filter of the graphics card is asked once, not at every picture.



**Hair.** Table with every ID, old and new version and why: `claude-032-hair.md`. 21 changed, 29 not. The common fault was a straight lower edge of the base layer over the forehead of parted styles.

**Glitches**

* Crouch: patches of the inner skirt over both knees (`winter`, `emerald`, `rose`, `woodland`, `couturiere`, `burgundy`, `sapphire`, `sovereign`) and the dark band at the waist of `scarletregent`. All were in 2.6.0 as well. Found by dyeing the inner skirt and printing the points of both layers: the strength of `giveWay` depended on the height of the point alone, but an outer layer lies over a point that is sewn on lower down. Guide: instruct/troubleshooting/fit-and-motion.md.
* Collar 3-2-16: its tip cut the cheek when she turned and looked down. `Ruff` presses it out of the head now.
* Hats: hair of another outfit came through every deep crown. `Fit.under` is new. The hair a hat was made for is not touched.
* Hands on figures 1-1-3 and 1-1-4: `GaitCheck -Dfigure` failed for `rosarium`, `verdant`, `mourning` and `porcelain`, in 2.6.0 just the same. That release had only tested the presets of those figures. Hands rise with the cloth now, and two of these cases run in every build.
* Flounces 7-1-1 to 7-1-4 and other pieces of the hem lay round the feet under a mini skirt. They are left out there.

**Looked at and left:** dark openings under the flounces of `reverie` in a crouch are the shadow inside a ruffle.

## Files and reusable components

* `Dress`: `shaped`, `skirted`, `hanging`, `front`, `loose`, `giveWay`, `reach`. `Fit.under`. `Composer.hems`. `Ruff.tip`. `Gait.Shape.lined`.
* `tresses.hairline`, `cap(brow=)`, `tail(crest=)`.
* `stress.py --jvm --log`, step `pictures`. `GaitCheck -Dbits=true`.


## Validation commands and results

* `python source/build.py`, second full run: exit 0, all checks. `asset.py reproduce all`: 513 of 513. `wardrobe.py test`: all offline checks passed.
* RTX 3050, plan `planq`, 2.6.0 then 2.7.0, both with the compiler log on: choosing all outfits for the first time, 95 % of frames under 43.0 then 21.7 ms, frames over 50 ms 13 then 0. 250 mixed looks: 89 then 32 ms, frames over 50 ms 83 then 7, longest 139 then 61 ms. Steady frames are the same as before.
* The finished build against 2.6.0, run one after the other: choosing 41.8 then 22.6 ms (95 %), over 50 ms 10 then 0. 250 mixed looks 84.2 then 33.5 ms, 99 % 107 then 48 ms, over 50 ms 81 then 5, longest 134 then 57 ms. All portraits: 31.6 then 35.7 ms, over 50 ms 0 then 2. Standing before a figure: 3.48 then 3.58 ms and 5.37 then 5.55 ms, so about 3 % slower. Memory of the card is the same, no errors of the card.
* The same pair with three outfits, eight new hairstyles and a crowd (`planh`), with and without BSL. Without: first round of all outfits 15.2 then 10.7 ms (95 %), 250 mixed looks 87 then 35 ms and over 50 ms 77 then 6. With BSL: first round 29.0 then 22.8 ms, 250 mixed looks 100 then 47 ms, over 50 ms 93 then 12, longest 151 then 80 ms. Standing: 4.61 then 4.80 ms, with BSL 12.85 then 12.80 ms. Portraits with BSL: over 50 ms 6 then 18 of the frames in which 66 pictures are made.
* Sustained run on 2.7.0 (`plans`): 63 places with 543 controls visited, then 66 with 592, 2,400 presses in three window sizes. No press failed to answer, no error of the card, no frame over 50 ms while pressing. Back at the title the memory falls to 618 MB and the card gives back all but 40 MB.
* First full build: `RuffCheck` stopped it. The collar was also pressed while she looked far up in a crouch, with the hair between head and lace: 336 crossings where 2.6.0 had 207. The pressing fades from 20 degrees now. 207 again, and 0 while she stands, walks or rides.
* GaitCheck with every movement: 26 outfits on 1-1-1 and 1-1-2 pass. On 1-1-3 and 1-1-4 the six cases that failed pass.



## Output name and SHA-256

latest-jar/Finest-Fashion.jar, 2.7.0, 202.6 MB
6fd57bb032458888250661a4098863424ccae574a1bc745a0d31ba8b86a3431b

## Limitations and next task

* Standing still costs about 0.1 ms more a frame than in 2.6.0, and the picture gallery has a few longer frames while it fills.
* Very full curls are pressed quite flat under a deep bonnet. A low tail can touch the standing collar when she looks far up. Thin wisps at 1-3-46 and 1-3-55 and one stiff strand at 1-3-45 were left.
* Not tested: two live players, a dedicated server with a client, shader packs other than BSL.
* Next: 2.7.1, the same tests on a fresh start of the released file.

