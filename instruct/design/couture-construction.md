# Couture construction • Obsidian Couture

How AV1 is built, for reuse in later AV looks. Geometry is in library/generators/anok.py and obsidian.py. Motion is in source/src/main/java/dev/finestfashion/Couture.java. Units are model pixels, +Y down, -Z forward. ObsidianCheck protects all of it.

## Anok foundation

characters/anok.json holds the reusable face, head, neck, shoulders and bare arms. characters/anok_fingerwaves.json holds the event hair. `"hair": ["scalp","wave","curl"]` in the profile names the only materials a hairstyle may replace, so changing hair cannot strip skin. Penelope still uses the older rule.

* `skull(angle, y)` is one closed section table. `face()` takes the front columns and `head()` the rest, so the two always meet. The portrait fades to the plain skin colour along the actual panel edge, which narrows at the jaw.
* `trunk` and `chest` give a point on the torso. Bodice, necklace and shoulders all use them.
* `limb` closes a small open end to a point. A lathe that stops at radius .08 leaves a visible pinhole on bare skin.

## Scalp waves

1. `cap(direction, height)` is a smooth scalp surface with a compact fullness low at the back.
2. `comb(u, v)` is the combed direction field. u runs from hairline to nape and v from ear to ear over the crown. Four stations guide it: hairline, crown or above the ear, rear, nape. A Catmull-Rom curve joins them. Two stations are not enough, because the ends are nearly opposite and the path collapses across the crown.
3. `fingerwaves` lays 25 ribbons side by side in that field, 46 rows each. Each ribbon swings sideways and rises on one shared phase, so crests nest. A small offset per ribbon keeps it natural. Independent phases look woven.
4. A dark `scalp` sheet sits just inside the hairline and closes any gap. Bronze is painted only on the raised crest.
5. `babyhairs` adds uneven spirals and temple curls whose roots start behind the first wave.

## Ruched bodice

* `ruche(turn, h)` is a height field of about 17 horizontal tucks. Each rises slowly and drops sharply, like folded cloth. Low frequency sine terms bend the rows and `size` changes each row's depth. The texture reads the same function, so painted sheen lies on real folds.
* `bodice` is one tube from neckline to hip seam, split at row 50. The upper part is on the body. `hips` is on the skirt bone and shares the skirt's motion, so the dropped seam never opens.

## Three-stage train

* `cloth(turn, t)` holds 16 hand-placed folds with their own width, height, drift and starting point. Avoid a regular sine around the hem.
* `gown(turn, p, length)` maps each column from seam to hem. When a rear column reaches the floor its remaining length runs back along it. `TRAIN` sets the extra length: 5, 17 or 36. `spread_tail` keeps that length at the rear, so the front is the same in all three.
* The skirt is one surface with a returned hem. There is no separate train to join. `foundation` is an opaque inner skirt shared by all three.
* Runtime: `Couture.gown` blends each vertex from body pose to root pose down the skirt. Beyond z 8.6 the tail follows a centre line bent by four springs. Each spring turns later and settles more slowly. Fabric is placed along the bent line, so fold length and width are kept. Sideways bend is limited to .30 to .38 radians per zone.
* Height is clamped to just above the floor. In a crouch the skirt rises by the same amount the player drops. The sprint pose leans the whole model, so the tail is counter-tilted to stay on the ground. In the air or on a mount the tail hangs down. There is no terrain collision.

## Dual-anchor hood

* `RAISED` and `LOWERED` are control nets with seven stations from bust to crown and six rings from the rim to the tucked hem. `ply` adds sculpted folds. An inset lining and a returned rim give the opening thickness.
* Slot 19 (`hood`) is not on a bone. At load, `Couture.weights` gives each vertex a head share: 1 above y -3.4, easing to 0 at y 1.2. The lowered hood stays fully on the torso.
* Each frame `locate` reads the head and torso as rotations and offsets in root space. `prepareHood` makes 11 even steps between them. Vertices interpolate those steps. Blending the two matrices directly makes the neck cloth shrink on wide turns.
* Outer shoulder rolls follow the upper arm by up to 38 percent, so sleeves do not pierce them. The hood is drawn after the arms for this reason.

## Controls and poses

The settings byte is separate from the shared outfit switches. Bits 0 and 1 are the train (0 practical, 1 extended, 2 runway). Bits 2 and 3 are the hood (0 raised, 1 lowered, 2 removed). Then gloves 16, tears 32, necklace 64, earrings 128. A selector value of 3 is invalid and falls back to 0, leaving 144 states. Header byte 7 is 2 for this layout. The shared switches rest at neutral values, so no fan, stole or older skirt is drawn.

| Pose | Applies when | Yields to |
|---|---|---|
| Skirt lift | Sprinting, hands relaxed | Items, attack, crouch and other game poses |
| Runway walk | V on, walking forward on the ground | Sprint, crouch, jump, swim, climb, ride, sideways or backward steps, item use, attack |
| Hood hold | B on, idle, raised hood, an empty hand | Any movement or action, a lowered hood, a rim beyond reach |

Weights ease in and out and the saved preference is never changed. The held point is taken from the deformed hood, and the hand lets go once the rim has moved 1.7 to 3.2 pixels. If the rim shape changes, update RIM and PALM in Couture.java.
