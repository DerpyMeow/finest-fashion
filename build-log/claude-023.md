# claude / 023

2026-12-25T01:03:37.549043+00:00 UTC

Status — done

## Request and approved scope

The complete 2.1.0 update: every fault of the owner's list on 2.0, the features asked for with it, ten new outfits, five handbags, and the release in the private repository. The two documents and every point in them are in instruct/design/update-2.1.0.md, each with its proof. Left out as asked: clothing as items, the comprehensive horse update.

## Starting revision and references

main, 04b4c9f. The owner's text bundle and supplement, both from the Downloads folder. They were read only, and none of their pictures is in the repository.

## Design decisions and tradeoffs

* Two sources sometimes disagreed. The later, explicit sentence won. The ledger notes it where that happened.
* The movement engine was rewritten rather than tuned: walk, runway run, turns, stairs, side saddle, astride, chair, water, air. The speed and rules of the game are untouched.
* Cloth on a horse or a chair is placed by a rule that never runs backwards (see technical/collection-2.1.md). Bows and flowers move as whole pieces, everything else bends.
* Handbags are not part of a preset and are chosen on a page of their own.
* Armor plates are measured on the worn gown while the game runs, so mixtures fit too.
* Long cloth is shared out among the cores in parts. No method may be longer than 7500 bytes, the build checks it.

## Files and reusable components

Java: Gait, Purse, Body, Armory, Stylist, Vitrine, Shade, Notice and the drawing in FinestFashion. Python: modern, tailor, suits, gala, soiree and bridal for the new outfits, handbags, figure, coiffure, salon, racks, finish, renewal. Tools: library/bytecode.py. Tests: KneeCheck, GaitCheck, HairCheck, HandbagCheck, ArmCheck, ModernCheck, LookCheck, TimberCheck, ServerCheck. Guide: instruct/technical/collection-2.1.md.

## Validation commands and results

* `python source/build.py`: all 69 check runs passed and all 1,221 outside references match the installed Forge. The attempt before it stopped at WinterWardrobeTest, which did not know that the crown of the new hairstyle shows only without the bonnet.
* `python library/wardrobe.py test`: 55 poses of the first two gowns are the same to the last bit as in the frozen JAR, except for the shoes, which stand and walk anew. The comparison now allows exactly that and nothing else.
* KneeCheck: at most 1.05 % of the cloth is turned over in the saddle and 1.56 % on a chair. HairCheck: 0.00 to 0.02 % of the hair lies in cloth. LookCheck: 2,042 mixtures. ArmCheck: 1,024 views. HandbagCheck: every bag on every outfit.
* GaitCheck measured seated hands outwards, where the knees are higher than the hand, and called free hands covered. It now asks for cloth above the hand, with a stricter limit of 8 %. Without the raised hands it reports 10 and 26 % and fails.
* In the real game with the release JAR: all 32 outfits, eight of them on a horse with a shader pack. Earlier with development builds: all wide gowns on horse and chair from several sides, armor, bags, salon, photography, mannequins, two players in one LAN world.
* Speed at 1600 by 1000 on this computer (one graphics card, median of a quiet run). One Reverie 305 frames a second, on a horse 250, seated 293. Twenty mannequins 256, from far away 289. With a shader pack 56 and 88. Memory 651 MB, with shaders 879 MB. 2.0 drew the single Reverie, a simpler model, at 359.
* Faults found on the way and fixed: Dress.pose was too long for the Java compiler (30 ms a frame), a mannequin could stay invisible after a slow start, hands and shoulder bags sank into laps, bows were pressed flat on a chair or a horse.
* Players with 2.0 and 2.1 cannot join each other. An older server would have replaced the new outfits in saved wardrobes.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar, 166,534,208 bytes
ae7788978f1b458ca2b6930d86f2783d81b8528cc8c528da962e7af91f939ad7

Published as v2.1.0 on 099c731 in the private repository. `Download Finest Fashion.bat`, unchanged, brought a fresh clone from the state of 2.0 to 2.1.0 and fetched the same JAR.

## Limitations and next task

* No live dedicated server. The files are not on this computer, and a server asks for the owner's consent to its terms. ServerCheck loads the server side without any client class, and two players shared a LAN world, where each saw the other's outfit, handbag and mannequin.
* Mixtures of 32 outfits are far more than can be looked at. LookCheck builds 2,042 of them, and a sample was seen in the game.
* One of about ten joins to the LAN world stopped in the handshake of Forge while the computer was fully loaded. It never came back, and no part of the mod was involved in the log.
* Seen on one computer (Windows 11, one graphics card, one shader pack). The owner has not judged 2.1 yet.
* Known and small: the celestial overskirt worn alone opens at the back, and on some mixtures a thin line shows at the waist.
