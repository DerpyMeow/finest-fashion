# Couture construction • Obsidian Couture

How Obsidian Couture is built since the AV2 reconstruction, for reuse in later AV looks. Geometry is in asset-library/unintegrated/creation-engine/generators/anok.py and obsidian.py. Motion is in source/src/main/java/dev/finestfashion/Couture.java. Units are model pixels, +Y down, -Z forward. ObsidianCheck protects the states, anchors and trains.

## Reference inventory

| Photographs | Used for | Confidence |
|---|---|---|
| reference/latest, straight portrait | Face contour, eyes, brows, lips, nose, tears | Measured by eye |
| reference/latest, three-quarter portraits and hood close-ups | Cheek planes, hairline, hood opening, rim, shoulder folds, bodice ruching | Good from the front and side |
| reference/latest, full figure with train, and two full-length fronts in reference/ | Proportions, dropped seam, skirt line, hem, train | Good from the front, train partly hidden |
| reference/, side and rear three-quarter hair | Ear, combing direction, tucked nape | Good |

Extensions with no photographic evidence: back of the raised hood, whole lowered hood, back of the bodice, inside of the hem, heels, practical and extended trains. One retouched face close-up was given low priority. No photograph is projected or stored in the mod.

## Anok foundation

characters/anok.json holds the reusable face, head, neck, shoulders and bare arms. characters/anok_fingerwaves.json holds the event hair. `"hair": ["scalp","wave","curl"]` in the profile names the only materials a hairstyle may replace, so changing hair cannot strip skin. Penelope still uses the older rule.

* characters/anok_landmarks.json is the only place for facial proportions. The unit is hairline to chin, x from the midline. The mesh, painted portrait, blink and tears all read it, so a changed eye moves everywhere at once.
* `skull(angle, y)` is one closed surface from the traced outline. `relief(x, y)` adds the brow, sockets, nose, cheeks, lips and chin in front of it. `face` and `head` are parts of the same grid and share normals.
* The portrait holds colour, makeup and soft depth only. It blends into the plain skin colour before the panel edge. That colour is written in anok.json and in the curl texture. Change both together.
* `neck` is one surface in two sections. `throat` bends from chest to jaw at runtime and `chest` stays on the torso. A rigid neck shows an open stump when the head looks fully up or down.
* `limb` closes a small open end to a point. A lathe that stops at radius .08 leaves a visible pinhole on bare skin.

## Scalp waves

1. `scalp(direction, offset)` is the bare skull along a direction, and `body_height` is the thin coiffure over it: tight at the hairline, fuller behind the crown, tucked at the nape.
2. `comb(u, v)` is the combed direction. u runs from hairline to nape and v from ear to ear over the crown.
3. `_locks` spaces 27 locks by hand, wide at the crown and fine at the temples. `rhythm` gives all of them one wave phase that bends forward at the temples. Independent phases look woven.
4. Each lock starts as a flat strand on the skin at the hairline. The dark underlayer begins behind it, otherwise it outlines the forehead in black.
5. `babyhairs` are flat tapered ribbons and two set curls. Round tubes look like tally marks.

## Ruched bodice

* `ruche(turn, h)` holds 25 bands of deliberately different width. Each face swells downwards and turns sharply under. The rows climb to one side at the bust and to the other at the hip, and some bands narrow or fade. The first band is the smooth folded neckline. The texture reads the same function, so painted sheen lies on real folds.
* `bodice` is one tube from neckline to the seam at y 13. The upper part is on the body. `hips` starts at y 10.6 on the skirt bone, and its motion weight is zero at the join, so the two parts cannot separate.

## Skirt and three trains

* `GORES`, `DRIFT` and `LEAN` list sixteen broad panels of unequal width with their drift and slant. `gathers` puts small tucks in the seam only. Avoid a regular sine round the hem.
* `gown(turn, p, length)` maps each column from seam to hem. When a rear column reaches the floor its remaining length runs back along it. `TRAIN` sets the extra length: 5.5, 17 or 35. `spread_tail` keeps it at the rear, so the front is the same in all three.
* Oblique waves of different length break against each other to pool the silk. Folds fade out over the last five pixels, otherwise the tip looks like separate fingers.
* The skirt is one surface with a returned hem. `foundation` is an opaque inner skirt shared by all three.
* Runtime: `Couture.gown` blends each vertex from body pose to root pose, starting at y 10.6. The sprint grips and lift start just below the seam. Beyond z 8.8 the tail follows a centre line bent by four springs. Each spring turns later and settles more slowly. Fabric is placed along the bent line, so fold length and width are kept. Sideways bend is limited to .30 to .38 radians per zone.
* Height is clamped to just above the floor. In a crouch the skirt rises by the same amount the player drops. The sprint pose leans the whole model, so the tail is counter-tilted to stay on the ground. In the air or on a mount the tail hangs down. There is no terrain collision.

## Dual-anchor hood

* `RAISED` and `LOWERED` are control nets of nine stations from centre front to centre back and seven rings from the rim to the tucked underside. The V opening, peak and shoulder width come from the net. Set those first and leave folds until the outline is right.
* `PLEATS` lists each fold by its path over four heights, width, depth and strength. `pleat` gives it straight flanks and a narrow crest. Round folds turn the hood into a bonnet or padding. The two sides differ slightly.
* An inset lining, a folded rim and a gathered underside close the drape from every view.
* The hood slot is not on a bone. At load, `Couture.weights` gives each vertex a head share: 1 above y -3.4, easing to 0 at y 1.2. The lowered hood stays fully on the torso.
* Each frame `locate` reads the head and torso as rotations and offsets in root space. `prepareHood` makes 11 even steps between them. Vertices interpolate those steps. Blending the two matrices directly makes the neck cloth shrink on wide turns. The throat uses the same steps and ignores the arms.
* Outer shoulder folds follow the upper arm by up to 38 percent, so sleeves do not pierce them. The hood is drawn after the arms for this reason.

## Controls and poses

The settings byte is separate from the shared outfit switches. Bits 0 and 1 are the train (0 practical, 1 extended, 2 runway). Bits 2 and 3 are the hood (0 raised, 1 lowered, 2 removed). Then gloves 16, tears 32, necklace 64, earrings 128. A selector value of 3 is invalid and falls back to 0, leaving 144 states. Header byte 7 is 2 for this layout. The shared switches rest at neutral values, so no fan, stole or older skirt is drawn.

| Pose | Applies when | Yields to |
|---|---|---|
| Skirt lift | Sprinting, hands relaxed | Items, attack, crouch and other game poses |
| Runway walk | V on, walking forward on the ground | Sprint, crouch, jump, swim, climb, ride, sideways or backward steps, item use, attack |
| Hood hold | B on, idle, raised hood, an empty hand | Any movement or action, a lowered hood, a rim beyond reach |

Weights ease in and out and the saved preference is never changed. The held point is taken from the deformed hood, and the hand lets go once the rim has moved 1.7 to 3.2 pixels. If the rim shape changes, update RIM and PALM in Couture.java. ObsidianCheck fails when the rim is more than .45 pixels from RIM.
