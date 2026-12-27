# claude / 029

2026-12-27T10:12:52.544259+00:00 UTC

Status — finished and released as 2.5.0

## Request and approved scope

The owner attached a prompt and a specification ("Overnight Assets and Performance") and nine pictures: find and repair the causes of crashes and slow frames, refine the crimson gown (deeper maroon, longer imperial train, layered shoulders, dark contrast, the loved stone of the back bow untouched), make 97 single pieces (50 hairstyles, 20 faces, 15 pairs of shoes, 10 fans, 2 umbrellas), test everything and hand it over with a list. No photo packages and no videos.

The attached prompt forbids commits and releases. The owner's own later message, "make sure you commit, push, and release jar after full completion", takes its place. It was announced that finished pieces which pass their checks would be approved with it.

## Starting revision and references

`ff42e8f` on main, release 2.4.0 (SHA-256 `0142152d3381ceae61d68b353ffa626938217eacfca195ac183b1de54b52cefb`). The pictures decided the maroon, the length and the fall of the train, the tiers of the shoulders and the silhouettes of hair and accessories. No picture became a texture and no person was copied.

## Crashes: what the evidence says

The owner's installed game was only read: Forge 47.4.32, Java 17, 16 GB heap, render distance 32, Embeddium, Oculus with BSL, and Finest Fashion **2.3.0**. All nine sessions with the mod ended normally. There is no crash report, no `hs_err` file, no driver event of Windows and no exhausted memory. The only errors are a shader pack (Reverie) that Oculus could not read, and one line "Can't keep up". **No crash caused by the mod is recorded, and none could be reproduced.** So nothing here is called a crash fix.

What could be measured were long frames and memory that was not given back. Confirmed by a profile and repaired:

| Cause | Repair |
|---|---|
| Pictures decoded, dyed and reduced on the render thread at the moment they were needed | Prepared beside the game, at most six ahead, handed to the card in rows |
| Pictures of outfits long taken off stayed on the card | Given back above 512 MB and when the world is left |
| Shadows, looks and portraits nobody waited for any longer were still made | Dropped |
| The world was drawn behind the closed walls of the salon | Not any more |
| A look that cannot be made was tried again in every frame | Tried once, and said once in the log |

No quality, distance or test limit was lowered.

### Before and after, short plan of `stress.py`

The same computer (i7-13700K, RTX 5060 Ti 8 GB, 64 GB), hidden window, nothing else running, one run of about 150 seconds each. Times in milliseconds. "First" was measured when the performance work was done, with the catalog of that day.

| Step | 2.4.0 plain | First plain | 2.4.0 owner's mods and BSL | First, owner's mods and BSL |
|---|---|---|---|---|
| Changing through all outfits once, worst frame | 114.3 | 58.3 | 121.4 | 72.6 |
| The same, frames above 50 ms | 20 | 1 | 23 | 7 |
| Salon open, median | 11.94 | 7.64 | 27.26 | 15.54 |
| First time through the choices, worst | 102.9 | 54.0 | 116 | 66.6 |
| The same, frames above 50 ms | 27 | 2 | 27 | 12 |
| Portraits, median | 19.65 | 15.40 | 37.4 | 26.2 |
| Twenty dressed figures, median | 4.15 | 4.19 | 12.9 | 12.5 |
| Free graphics memory after leaving, MB | 5374 | 6135 | 5215 | 5978 |
| Mixed looks every 250 ms, median | 19.5 | **30.7, worse** | 36.7 | **46.6, worse** |
| The same, 95th percentile | 140 | 76 | 134 | 109 |
| The same, frames above 50 ms | 85 | 69 | 68 | **109, more** |

On the released JAR the mixed looks had a median of 15.8 and 26.6, with 85 and 98 frames above 50 ms. The looks are drawn from the catalog of each JAR, so they are not the same looks and these rows cannot be compared strictly. **A fast run through looks never seen before still stutters.** The second time through it does not.

### Sustained sessions on the released JAR

| Session | Length | Result |
|---|---|---|
| Forge alone, 12 rounds of all outfits, salon, choices, 40 mixed looks | 554 s | Ended normally, no OpenGL error. Median of the gown 3.87 ms in round 1 and 3.89 in round 12. Free graphics memory 4567 and 4567 MB. Heap 975 and 1013 MB |
| The owner's other mods and BSL 8.4, 36 rounds | 1332 s, 22 minutes | Ended normally, no OpenGL error. Median of the gown 11.35 ms in round 1 and 11.31 in round 36. Heap 1090 and 1090 MB, free graphics memory 4392 and 4390 MB |

Resources were reloaded and the world was left at the end of both. In the 12 plain rounds no frame was longer than 50 ms, in the 36 rounds with BSL two were (51 and 57 ms, both in mixed looks). This says the mod held for 31 minutes in these two sessions. It does not say that it can never crash. The world was a small one of its own, not the owner's, at the render distance of the test.

## Design decisions and tradeoffs

* **The gown.** `instruct/design/royal-regent.md`, last section. 15 pieces have version 2 under their old IDs, 5-1-40 and 5-1-41 are new. The grand train ends at z 30.4 instead of 21.9 and reaches 17.6 pixels beyond the day hem instead of 9.1, 94 percent more. The day skirt has its old cut. The stone of the back bow is the same point for point (488 points, largest difference 0.0005 pixels) and its painted picture is identical. Only the cloth of the bow is darker.
* **The 97 pieces.** `instruct/design/collection-2.5.md` and the numbered list `build-log/claude-029-assets.md`.
* **Saved dyes.** The refined gown numbers its cloths as 2.4 did, so nothing has to be brought over. RestCheck holds a dyed look of 2.3 and one of 2.4.
* **Shoes.** Single shoes lost everything above the ankle in the game, because the old outfits had stockings sewn into their shoes. Found by looking, repaired for pieces of no outfit, guarded by LoadCheck.
* **Hats.** They rise fully on hair that stands higher than anything approved before (afro, high puff, pompadour), with the ribbon still under the chin. The limit lies above all approved hair, so no older combination changes.
* **Three hairstyles were corrected after a last look at all fifty in the game.** Lioness Coils (1-3-49), Round Curled Bob (1-3-73) and Soft Nape-Length Cut (1-3-75) had locks standing away from the head in loops. Their version 2 lies closer. The rules for combs and hats beside them were measured again.
* **Combs and clips.** 118 fitting rules for nine approved headpieces beside new hairstyles, the way the library intends. Their geometry and versions stay.

## Files and reusable components

* New generators `styles.py`, `faces.py` (extended), `footwear.py`, `fans.py`, `umbrellas.py`, with recipes in `outfits/ga1`. `regent.py` has `Court`, `royal.py` the new trimming.
* `stress.py` and `Stress.java` measure the real game. `LoadCheck` is a new check of every release. `look_at.py` has the view `feet`.
* A recipe may carry `traits`, for example the height of a heel.
* Java: Atelier, Composer, Dye, Shade, Weave, Portraits, Closet, Salon, Vitrine, FinestFashion (textures and memory), Catalog and Face (skin and blink of single faces), Couturier and Body (single shoes), Fit (hats).

## Validation commands and results

* `python source/build.py`: every check passed in 14.5 minutes, all 1279 outside references match Forge.
* `wardrobe.py test`: all offline checks passed, the reference streams are identical except for the shoes, the fan and the hand that holds it (the known exceptions).
* `asset.py reproduce all`: 511 of 511 the same again. The three corrected hairstyles afterwards alone: the same again.
* `library_check.py`: whole, 671 assets (554 approved, 116 unintegrated, 1 pending).
* `compat.py` on all approved outfits, no broken point in any look: gown 442 looks, 48 of 1,988 layers marked (2.4: 56). Hair 1,300 looks, faces 520, shoes, fans and umbrellas 702. In every marked layer both sides belong to the host outfit. The three corrected hairstyles 75 looks, 4 of 321, the same.
* `compat.py --random 300 --seed 23`: no broken point, 184 of 1,760 layers marked (10.5 percent, 2.4: 158 of 1,736, 9.1). The draw depends on the catalog, so the looks differ. No marked layer belongs to one of the 97 pieces, 15 belong to the gown, mostly its high collar on other bodices.
* `compat.py --hidden`: 6,161 pairs, 22 pieces are seen less than 45 percent beside another. 11 of them are old collars, chokers and waistcoats under coats, the others headwear in full new hair.
* Compared with the JAR of 2.4.0: nothing is missing, `scarletregent` is the only outfit whose files changed.
* Brooch: 1,849 points of 7-2-11 and 488 of the stone of 7-2-12 unchanged, picture identical.
* Looked at in the real game: all 50 hairstyles from the front and the back, all 20 faces, all shoes, fans shut and open, both umbrellas over the shoulder, overhead and closed, the gown by day and in its grand form standing, running, seated, swimming and gliding.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 206,788,522 bytes (2.4.0: 150,376,524)

SHA-256 `23027a8aec7a09f39d5989c59527ff15be3db168e6ab9b9fb444d6767ce3981e`

## Limitations and next task

* No crash was found, so none is claimed repaired. If one happens, the newest file in `crash-reports` and `logs/latest.log` are needed.
* Mixed looks that were never seen before still cost long frames the first time.
* The Reverie Flower Pins (2-1-9) belong into long loose hair. On short or full new hair some sink in or hang free at the neck. The Slate Winter Bonnet (2-1-1) sinks into the three fullest styles.
* A hood holds only the front of the Rounded Cloud Afro. Locks of curled bobs come slightly through the high collar of the gown.
* A dark full underskirt beneath some other skirts shows in patches in a crouch, as in 2.4.
* The JAR is 56 MB larger.
* Not tested: two live players, a dedicated server with a client, the owner's own worlds, shader packs other than BSL, armor on the gown by eye (measured only).
* The owner's installed game still had 2.3.0. It was only read.
* Next: the owner looks at the gown and the pieces in the game. Whatever they reject gets a new version or is retired.
