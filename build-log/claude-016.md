# claude / 016

2026-12-23T08:50:36.991249+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Final refinement of the pink gown (RC1.2) from the owner's brief and three in-game screenshots. Fix the visible defects first, then the satin, the sleeves and the waist, then light polish. Face, hair, hat, fan, controls, Seraphina and all other outfits are locked. The brief calls her Elise. In the mod she is Rudbeckia.

## Starting revision and references

The claude-015 build, SHA-256 6d4ae02b1fe7bbb41eea6a48420ab9c707bcb671ecf4b4340708e7f4d20a40da, kept locally in source/build/previous/Finest-Fashion-couturiere-rc1.1.jar. References are the screenshots and the runway photographs of the pink gown.

## Causes of the defects

* Dark undersides: the hip loops were single sheets. Both faces are lit with the outer normal, so an underside turns dark. They were not holes.
* Silver rods off the edge: stones followed the hem row over the steep side walls of each loop.
* Jagged peaks from below: hidden quads had been cut out, and the cut edge was visible.
* Open, ragged wrist: the last sleeve row was pinned with uneven radii and had no cuff behind it.
* Dark patch in the organza: normals were found piece by piece and jumped at a join. Positions are unchanged, only the normals are repaired.

## Design decisions and tradeoffs

* Satin side: two broad lengths replace the plain sheet and five loops. Folds leave real gathers at waist and hip and widen downward. The embroidered one is caught up once beside the hip and falls in a long diagonal to the front.
* Every open satin edge now turns under into a pink lining that runs back to the layer below.
* Lower satin skirt: broad unequal folds, small creases near the waist, and a hem that settles above the floor.
* Waist: a gathered flounce, longer at the front left, replaces the padded roll. The drapes are held below it.
* Sleeves: one volume with slanting creases instead of two lobes, and a fitted, closed cuff. The arms use different seeds.
* Silver is lighter. Corset shape, chains and stones keep their geometry.
* Tried and rejected: solver-made sleeves with one elbow catch (pockets and holes), and sinking the back swag before the side drape covers it (shreds).

## Files and reusable components

Changed: generators/couturiere.py, generators/rosecloth.py (now only the back swag), outfits/rc1/couturiere.json (silver color), outfits/rc1/satin.npz, geometry ledgers and manuals. No Java change.
New helpers in couturiere.py: `lined`, `pleat`, `swathe`, `trimmed`, `flounce`, `tucked`, `land`, `shift`, `sweepskirt`, `swag`, `puff`. Removed: `buried`, `panel`, `folded`.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical. All sources compile against the installed Forge 1.20.1 client.
* CouturiereCheck: 32 settings standing and crouched, 8 movements with both skirts, both grips, four fan poses with both hairstyles. Lowest hem 23.74, longest reach 21.9, largest stretch 1.27 pixels. EmpressCheck, MenuCheck (96 clicks) and ArmCheck (288 views) passed.
* Compared with the RC1.1 JAR, only couturiere.bin and couturiere.png differ. Corset, hair, hat, fan, jewelry, body, arm and glove panels and the organza positions are identical.

| | RC1.1 | RC1.2 |
|---|---|---|
| Peak quads generated | 64,117 | 64,736 |
| Vertices in the changed panels, one skirt length | 31,119 | 29,480 |
| Materials | 14 | 14 |
| Panels and render passes | as before | unchanged |

* Reviewed in private stills: front, back, both sides, raised and low views, idle, walk, sprint, turn, crouch, jump, fan open and closed, first person, both skirts and both hairstyles.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 79bdaca77555d039832697391199cada18bb76c926a0eec470e82adeb3abdc3a

## Limitations and next task

Not launched in Minecraft. FPS, the look under shaders, organza sorting and live clipping are unverified. Undersides are lined but still a shade darker than the face. 264 quads remain below the limit. First live check: the Rose Couturière line in instruct/workflow/qa.md.
