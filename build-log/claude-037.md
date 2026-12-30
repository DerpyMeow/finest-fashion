# claude / 037

2026-12-29T22:47:08.387545+00:00 UTC

Status · finished

## Request and approved scope

Release 3.2.0, the second of the three asked for on 2026-12-29: five exact changes of presets, the fault of Ivory Promenade on the owner's screenshot, lists in the salon that jump to the top, leftovers of 3.0.1 and faults of 3.1.0. The last release that may add a function. The owner allowed autonomous work, approval of tested assets, commit, push and release.


## Starting revision and references

Starts from 3.1.0. The five looks were given as saved texts, they stand word for word in `OwnerCheck.java`. The owner's screenshot of Ivory Promenade (text.md of the bundle, a Discord address) could be opened: 594 by 250 points, the right hip under the corset. No other picture was used.


## Design decisions and tradeoffs

* **Five presets.** `verdant`, `crimson`, `celestial`, `porcelain` and `regentstately` have the faces, hairstyles, dyes, switches and the fan of the saved looks. The second hairstyle of each stays. Titles and ids stay. No shared asset was touched.
* A preset with a model file of its own could not wear hair or a face from another file: unchanged, it was drawn with its own panels alone, so it would have looked as before. Such a preset is composed now (`Catalog.guests`), and `lent` in the preset file says in which outfit's file a borrowed asset lies (`preset.py wear PRESET ID:FORM@OUTFIT`).
* **Saved looks.** A look a player saved under a name of their own before 3.2 keeps the face, hairstyle and fan it showed (`Look.keep`). New texts of these five carry `since`, so both can be told apart. A preset that was only adjusted, without a name, takes the new face and hairstyle. That is intended: it is the preset. Colors that were chosen for the old hairstyle keep that hairstyle.
* **Ivory Promenade.** The two halves of the sage overskirt did not meet under the corset at the right hip: one ended at -66 degrees, the other began at 288, so six degrees were open. The second swag goes on to 304 now and lies under the first.
* **Lists that jumped.** While the next look was being made, the page showed one line of text instead of its list. The list was then shorter than the place it was scrolled to, and that place was cut back to 0. Lists of styles stay on the screen now while a look is made, and a page that waits never changes its place. A search has a place of its own, so the list is where it was when the search is cleared.
* **Leftovers of 3.0.1.** `rosempress`: dark patches beside the blush front near the hem. That was the lining. It had only two rows and went straight on where the cloth curves, and it was split along the other diagonal than the cloth, so it came through in twisted folds. It has more rows now, follows the cloth beside the open edge and has the same diagonal. The first release build failed on this gown: the denser lining came through the folds of the grand train in water (7.0 square pixels from behind, `KneeCheck` allows 2.4). Away from the edge it lies where it always lay again: 2.25, as in 3.1.0. `rosarium`: folds of the lower drape came through the upper one, it is laid over them once more after smoothing. `nocturne`: the tails of the bow went through the satin rows of the train, they lie on them now, and the black notches at the opening of the train are gone (next point). `verdant` on a saddle: a fold of the petticoat came through the gold hem, the petticoat of the grand form lies further in.
* **Linings bent like their cloth.** A quad is drawn as two triangles. Since 2.7.1 the game began every quad at its lowest corner, so that both faces of thin cloth are bent along the same diagonal. A lining whose corners are counted from the hem upwards still got the other one. Measured in all 675 garments and accessories: 1281 quads in twisted folds in 105 assets, 200 places where the inner face came out in front. The build now finds the cloth of every lining and gives both the same diagonal (`assetlib.bent`): 3 and 44 are left. No asset had to change for it. `Mesh.fold` is gone from the game, and `library_check.py` tests the rule.


## Files and reusable components

`Look`, `Catalog`, `Composer`, `Salon`; `preset.py` (`dye`, `wear …@OUTFIT`); generators `promenade`, `rosempress`, `rosarium`, `nocturne`, `verdant`; new test `OwnerCheck` in every release; new steps in `stress.py`: `taps` taps through a long list and reports how far it moved, `keeps` leaves a list, searches, chooses and takes it back, and compares the place. `duet.py --tour`: host and guest show each other every outfit and special looks. `CombineCheck -Dcover`: a plan in which everything meets everything. The network format is unchanged.


## Validation commands and results

| Check | Result |
|---|---|
| `OwnerCheck` (new, in every release) | the five presets and the five saved texts draw the same points and dyes: 720 frames, each switch turned, standing, walking, running. Old saved looks keep their old pieces |
| The older outfits against 3.0.1, point by point in 26 states, before the linings were bent anew | 17 of 26 are the same. The other nine are the five presets, `ivorypromenade`, `rosempress`, `rosarium` and `nocturne` |
| Lists, 3.0.1 | hair at 1500, 30 taps every 120 ms and every 30 ms: back to 0. Skirts 400 to 0. Headwear 500 to 0 |
| Lists, 3.2.0 | the same four: moved 0.0, no frame without the list. Another page and back, a search, the search cleared, a choice, undo, in hair, skirts and headwear: the same place each time |
| `duet.py` and `duet.py --tour` | passed, two clients in one world. The tour: 74 looks in both directions (43 outfits, 10 special ones with accessories, dyes, movements and names that do not exist, 21 mixtures), all seen exactly, a reload of all resources on both sides, half of the changes within 50 ms |
| `asset.py reproduce all`, `library_check.py`, `preset.py check` | 737 of 737 made the same again, whole (897 assets), up to date |
| Photos on the RTX 3050 | the five presets standing, walking, running, swimming, crouching, on a saddle and gliding. `ivorypromenade`, `rosarium`, `nocturne`, `verdant`, `rosempress` in both forms |
| `python source/build.py` from a clean copy of the commit | exit 0, every check passed, about 48 minutes beside other tests. All 1293 outside references match Forge |

Looked at again and left as they are: very full curls under the winter bonnet are pressed to the shape of the bonnet, which is open behind. The short pleats of `mayfaircheck` rise with a raised thigh. A long train goes through the floor of a boat, as a boat is lower than any train. Small green flecks in the gold hem of `verdant` can be seen from the side on a saddle.


## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 332,332,814 bytes, SHA-256 `7ee1915012807084818fe2461ccabc89a72db4969ef31911b18ccf69370d7f81`. The finished file was started once on the RTX 3050.


## Limitations and next task

* No function is added after this release. 3.3.0 is for finding and correcting faults only.
* Found after this build and left for 3.3.0: the mask of `royalmasquerade` shows another part of its texture for a moment with every blink (since 3.1.0), and a skirt comes through a sheer overskirt on a horse.
* Not tested: a dedicated server with a client, players on two computers, shader packs other than BSL.
