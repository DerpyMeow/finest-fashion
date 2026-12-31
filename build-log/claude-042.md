# claude / 042

2026-12-31T02:06:34.927295+00:00 UTC

Status — complete, private release v3.4.3

## Request and approved scope

The owner reviewed six outfits of 3.4.2 (`violet`, `crimson`, `winter`, `rose`, `emerald`, `celestial`) and asked for 3.4.3: fix what the reviews name, and find the same faults in the other outfits. The reviews lie in `reference/saved-opinions-3.4.2`, which belongs to the owner and is not part of the repository.

## Starting revision and references

3.4.2, commit a60d1f6e. No new pictures.

## Design decisions and tradeoffs

| Named in the review | Cause | Correction |
|---|---|---|
| Smooth waves flat, through the shoulders | An early style of single sheets | 1-3-2 made anew: fringe, slim locks at the face, three depths of waves behind the shoulders. The band of gold comes off under a hat |
| Earrings on the face | All earrings hung 1.5 to 3.3 px in front of the lobe | 36 pairs moved to the lobe. Nine long ones are shorter, or they would reach into the shoulder |
| No fabric on top of the shoulders | The cap was cut from the skin cloth | 4-1-2, 4-1-3, 4-1-6, 4-1-7: the cap has the cloth of the sleeve |
| Second hairstyle of Crimson blonde and out of place | It was borrowed from Violet | High Curly Puff 1-3-84 in her own brown |
| Arms missing after the hands | The arm was cut away under any sleeve, also a wide one | `Body.under` keeps it up to where cloth lies close |
| Boats and entities vanish through a veil | Sheer cloth was drawn before them and filled the depth buffer | `Haze` |
| Back of the head disappears in a boat | Long hair was held at the back only while the head turned 100 degrees | `Gait.falls` |
| Curtsy | Knees bent too deep, upper body thrown forward | Upright, skirt held out, head bowed |
| Side saddle | A bell of cloth without legs | She is turned to her legs, shoes are seen, the gown falls over the croup |
| Hair in a crouch and from behind | Ends spread with the skirt | Ends drawn in by a quarter; the new waves move as one |
| Hair caught (Celestial, swimming) | The note breaks off. Taken as: curls at the face went through shoulder and arm | `Dress.overShoulders` |

The first release build found two things. The hand with the fan of `porcelain` lay under the gown beside a horse, so fan hands rest .7 px higher there for each pixel of the crest of the gown. `OwnerCheck` expected that an old look with a name of its own follows the preset to the new second hairstyle of `crimson`. It now expects the golden waves there, and the new hairstyle for looks saved from 3.4.3 on and for the plain preset.

All 43 outfits were then looked at in the side saddle. The long hanging sleeves of `glacialprocession`, `gildedmeadow` and `pearlregalia` came through the lap, and `Dress.laid` bends them back over the gown. The folded edges behind on `celestial` and `crimson` are the lining and look as in 3.4.2. A small light patch in the front pleats of `couturiere` on a seat is older than this version and stays.

The sleeves of `winecascade` are open at the shoulder with a black edge on purpose and stay.

## Files and reusable components

`Haze.java` is new. `asset.py` knows `shift`, `recloth`, `base` and `like` in recipes. `assemble.py` gives the place of a cloth nobody has any more to a new one. `stress.py` plans know `tilt`. Two functions were added to the stand-ins of the tests (`Matrix4f.set`, `Matrix3f.set`).

## Validation commands and results

* `asset.py check` and `approve` for all 41 changed assets, `library_check.py`: whole, 897 assets. `preset.py check`: up to date.
* `asset.py reproduce all`: 412 of 412 the same again.
* Pictures of all 43 outfits, both ears, front and shoulders from above: earrings on the lobe, no other open shoulder.
* Filmed in the world: walking, running, jumping, crouch, curtsy, side saddle, swimming, boat and head turned far, veil on a player and on a mannequin before a boat and behind stained glass, first-person hands of `violet`, `rose`, `crimson`, the second hairstyle of `crimson`.
* `GaitCheck` for the side saddle of all 43 outfits, then `source/build.py`: every check passed, 1406 outside references match Forge.
* `wardrobe.py test`: passed.
* The finished JAR in the game: `duet.py` and `duet.py --tour` passed, both outfit keys reach 43 of 43, a new outfit is ready after 238 ms (half of them) and 463 ms at most with no frame over 60 ms, the update notice comes and its switch keeps it off after a restart. Side saddle, swimming and veils filmed again.
* `compat.py` for nine of the changed assets on every preset: 387 looks without a broken point, no piece vanishes. Rows of `rose` in a crouch stand out (skirt through drapery, 4 square px at most). They change from run to run and stand out in 3.4.2 as well (3.5).

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 345,129,256 bytes
`8a3261a60919bec3b8ed8e2efa4c0ac83f38fad87f429f03fbc1008ed2e34027`

## Limitations and next task

* The other 37 outfits were searched for the faults of the six reviews, not reviewed as a whole. The owner has not judged 3.4.3 yet.
* The review of `celestial` breaks off after "Hair gets caught on". Ask if more was meant.
* Not tested with a shader pack or on a separate server in this version. With shaders sheer cloth is drawn as before, so a veil can still hide things there.
* Open decisions of the owner: license, 4.0.0 and a public release.
