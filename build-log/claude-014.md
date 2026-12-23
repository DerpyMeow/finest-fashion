# claude / 014

2026-12-23T07:39:40.768424+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Implement instruct/Finest-Fashion-SV1.1-and-Rose-Couturiere-Brief.txt in full: a new portrait and fringe for Seraphina (SV1.1), then one new outfit, The Rose Couturière (id `couturiere`, RC1), for the accepted blonde avatar. The brief calls her Elise. In the mod she is Rudbeckia, and she was not renamed.

## Starting revision and references

The claude-013 build, SHA-256 8711c7c444da4fe8e42e8bfba57d1b64e78e0db6a35ae087b02d3db015fbb5c5, kept locally in source/build/previous/Finest-Fashion-empress-sv1.jar. References are the runway and close construction photographs of the pink gown, the hat close-up, the in-game views of the two hairstyles and the owner's layout diagram. No photograph is used as a texture. The back of the bodice, the rear drapery and train, the practical skirt, fan, gloves and necklace are artistic extensions.

## Design decisions and tradeoffs

* SV1.1: almond ruby eyes, soft lids and separate lashes, angled brows, small muted lips and a matching blink. The fringe is twelve broad tapered locks over five wide ones. Thin single hairs were tried and removed, because they crossed the eyes as dark spikes.
* RC1: the wearer's right side carries large embroidered loops and one plain front loop, the left side nine rows of organza. An opaque gown lies below everything.
* Y swaps hat and updo for the shared long waves. H does nothing. N is earrings, I the necklace and U sheer gloves. Gloves, necklace and fan start off.
* In a sprint the hands go to the first deep fold of the side drapery.
* The dense panels below the updo's locks were thinned to stay inside the quad limit.

## Files and reusable components

New: generators/couturiere.py, outfits/rc1/couturiere.json, tests/CouturiereCheck.java, geometry/couturiere.md.
Changed: generators/empress.py (portrait and fringe), build.py and materials.py (dispatch), wardrobe.py and source/build.py (catalog), Wardrobe.java, Menu.java, two outfit-specific lines in FinestFashion.java, tests and manuals.
Reusable: `Thread` for painted needlework, `surface`, `swag`, `fringe`, `onhat`, `blossom`.
Test changes: EmpressCheck no longer expects its outfit to be the last. MenuCheck expects H to do nothing on this outfit.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical.
* CouturiereCheck: same face, blink and long waves as the Crimson Noblewoman by vertex count and texture position, 32 settings standing and crouched, both grips, four fan poses with both hairstyles, remembered settings and return. Over idle, walk, sprint, turn, strafe, jump, crouch and settling, both skirts keep their lowest point at 23.74 and stretch at most .89 pixels.
* EmpressCheck 64 settings. MenuCheck 94 item clicks. ArmCheck 288 first-person views.
* 63,672 generated quads at most for RC1 and 63,311 for SV1.1, before inherited meshes, against a limit of 65,000.
* Compared with the SV1 JAR, the assets of all seven earlier outfits are byte-identical. In the Empress only the fringe panel and the two portrait tiles differ. 24 other panel groups are identical.
* All sources compile against the installed Forge 1.20.1 client.
* Reviewed in private stills: idle, walk, sprint, turn, jump, crouch, ride, item use, swim, head up and down, open and face-covering fan, waving fan, first person, both skirts and both hairstyles.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 8c82a0111503eac18b95340a8e6b83a7ab533bf19f89363d70eb59077e495098

## Limitations and next task

Not launched in Minecraft. FPS, shaders, transparency sorting of the organza, live clipping and uneven ground are unverified. The puffed sleeve takes a large part of the lower corner in first person. The grand train passes through blocks behind the player. Little quad budget is left. First live check: the SV1.1 and Rose Couturière lines in instruct/workflow/qa.md.
