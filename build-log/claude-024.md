# claude / 024

2026-12-26T18:05:16.266683+00:00 UTC

Status — done

## Request and approved scope

The Comprehensive Quality Restoration Update: the owner's document on 2.1.0 with its pictures, the supplemental text and the master prompt. A quality pass over the ten outfits of 2.1, hands, hair, body, handbags, armor, movement, faces, the stylist and the right side of the salon. Push and private release included. No new outfits, bags or characters, no change of the downloader. Every point with its proof is in instruct/design/update-2.1.1.md.

## Starting revision and references

main, ba9c430 (2.1.0). The owner's documents were read in the Downloads folder. None of their pictures is in the repository.

## Design decisions and tradeoffs

* The ten outfits get a figure of their own instead of new meshes. `Stature` maps the finished clothes, so all pieces stay interchangeable and nothing has to be drawn twice. The wide gowns keep the figure they were approved on.
* The figure follows the skirt of a look. A jacket of 2.1 over a wide gown is therefore worn by the first figure.
* The hair of 2.1.0 was scrapped, as the owner allowed. Three outfits wear approved styles unchanged, the others are cut from the locks of approved styles.
* The version is 2.1.1. The network version stays, so players with 2.1.0 and 2.1.1 can share a world. Each sees the other as her own version draws it.
* The right side of the salon hides what is rarely needed but removes nothing.

## Files and reusable components

Java: Stature (new), changes in Composer, Body, Armory, Fit, Gait, Purse, Couturier, Face, Stylist, Chamber, Salon and the drawing in FinestFashion. Python: figure (hand, feet, linen), salonstyles, modern, suits, soiree, bridal, collection. Four characters removed (`isolde_knot`, `seraphina_pile`, `rosalie_roll`, `marcelle_flip`), one added (`marcelle_roll`). Guide: instruct/technical/collection-2.1.md.

## Validation commands and results

* `python source/build.py`: every check passed. 1,235 outside references and all classes match Forge.
* `python library/wardrobe.py test`: 55 poses of the first two gowns. Cloth, hair, face and body are where they were. Shoes, the fan and the fingers that close round it may differ, and the comparison allows exactly that. The largest other difference is a hundredth of a pixel, from rounding.
* Limits changed on purpose: ArmorCheck, plates under the cloth of a train in a crouch from 35 to 37 % (Organza has 36 and looks right in the game). KneeCheck, a leg behind its skirt from .5 to .6 square pixels (Organza from behind has .54). GaitCheck, hands in a curtsy beside a long gown from 95 to 99 % (Gobelin has 98, because her hands lie before her own full overskirt). TimberCheck, tiny wooden sides may turn under a shoulder plate, where they are pressed in and not seen.
* In the real game with development builds: all ten outfits from four sides, from below, seated, in the saddle and with shaders; ten older outfits beside 2.1.0; first-person hands of ten outfits beside 2.1.0, equal; six metals of armor; bags in all ways to carry, seated, crouched and swung in a blow; fans while standing, walking, running and seated; expressions of five persons; the salon at three window sizes and with larger letters.
* A wardrobe with a mixture of Olive, Camellia, Swan and a handbag was opened with the released 2.1.0 and then with 2.1.1. The same look is worn, and the file stays as it was. LookCheck reads old and damaged files.
* Stylist: with the camera turned by 38 degrees a tick her path does not change. At work at most 0.2 blocks a tick, its change at most 0.05, at most 17 degrees a tick.
* Speed at 1600 by 1000, frames a second, 2.1.0 and 2.1.1, one run each: Violet 908 and 903, Rosé Empress 440 and 434, Sovereign 679 and 672, Glacier 262 and 249, Swan 271 and 235. The two gowns of 2.1 cost up to 0.6 ms more a frame, for finer hands, linen and hair.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 167.2 MB, built from c1cb3cc, private release v2.1.1.

SHA-256 2ebae3427f4a0ba76021c930ba2b5c8357fb835300ce49331b40116d4aebfd0e

## Limitations and next task

* No live dedicated server, as before. ServerCheck loads the server side without client classes. Two players in one world were not repeated for 2.1.1, because nothing of the network has changed.
* A saved look that names a hairstyle of the ten outfits shows the new one, because the old one is gone.
* Mixtures of 32 outfits are far more than can be looked at. LookCheck builds 2,042, eleven difficult ones were seen.
* Seen on one computer with one graphics card and one shader pack. The owner has not judged 2.1.1 yet.
