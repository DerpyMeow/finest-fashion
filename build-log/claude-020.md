# claude / 020 — Finest Fashion 2.0, The Grand Atelier Update

2026-12-24. Status — in progress

## Request and approved scope

Finest-Fashion-2.0-Specification.txt (leads), "Additional additons" list and the sprint supplement. Nine phases: shared appearance model, hair, equipment-driven armor for every outfit, animation, 3D dressing salon, wooden mannequin, saving and networking, performance, release. No dress or accessory items, no new presets, no elytra wings, no gameplay changes. Local commits per phase are requested by the specification. No push.

## Starting revision and references

Branch atelier, d19b152, 6.3.0-atelier.2, latest-jar SHA-256 d44c312ae30388e6845d7951998cbad70f1765d0206245d1cc2a6c8452ec1503. 22 outfits, 6 characters (Anok archived). Client only, 12 keys (K V B N G J H U O Y I Z). CPU deformation through Loom, fabric shader without shader packs. Baseline speed in claude-019.

## Architecture

* One avatar at a time stands at the drawing table: the static fields of Events and Wardrobe hold it. Avatar swaps them, so the old paths and their reference checks stay valid for any number of figures.
* Look (both sides) is the versioned appearance: base preset, switches, and only the changed components. Untouched presets draw through the old path, bit for bit.
* library/components.py sorts every recipe piece into a component slot at bake time and writes components.txt into the JAR. Wardrobe composes a changed look from parts of any outfit.
* Dye recolours single atlas tiles into shared pages. Fit keeps hair, mixed layers and armor clear of each other.
* Gait owns poses. Armory owns equipment. Salon is the editor. Mannequin, Chronicle (world data) and Mail (network) are common code.
* library/names.py translates the sources to readable names and back. tests/api.jar names the parts of the game that the mod uses.

## Design decisions and tradeoffs

* JAR name returns to Finest-Fashion.jar, the name on main, which removes the atelier branding.
* Keys: O opens the salon, J next outfit, K previous outfit.

## Files and reusable components

## Validation commands and results

## Output name and SHA-256

## Limitations and next task

## Phase 3: hair

* `tailor.tresses()` and `tailor.swept()` replace the thin crossing strands of `reverie` and `verdant` with broad smooth locks. Other approved hairstyles keep their meshes.
* `Fit.Comb` lifts long hair off the cloth as it lies in the frame that is drawn.
* `HairCheck`: 1,056 scenes (idle, turning, walking, sprinting, crouching, riding). Hair under cloth fell from about 6 % to about 0.1 %. The worst scene is a riding one (32.5 %). Swimming and gliding are not measured by this check.

## Phase 4: armor

* `Gear` reads the real equipment, never changes it. `Armory` builds plates round the gown that is worn. `armor/styles.json` holds the authored cut for each of the 22 outfits. `library/generators/armory.py` draws the metals, leather, mail, crystal and the 16 trims.
* Unknown materials take the netherite cut. Turtle shell is green leather. Elytra, pumpkins and heads stay with the game.
* Every skirt layer under the plates takes the motion of the layer that carries them, otherwise flounces rode over the metal in a crouch.
* Corners of every quad now run round the outside. Shader packs derive their light from that order, and iron looked blue in shade before.
* A change of several pieces at once is one job. Looks nobody waits for any more are skipped.
* `ArmorCheck`: 660 combinations (22 outfits, 6 materials, full set and each piece alone), geometry, page limits, glint only on armor, trims, order of corners, restoration after removal. Skirt plates hidden by cloth stay below 6 % while moving and below 10 % while riding. What remains are mostly bows on the hips.
* Seen in a real 1.20.1 client: all 22 outfits front and back, six materials, four mixed sets on four outfits, closed visors, dyed leather, a trim, first-person hand, raised shield, walking, sprinting, crouching, and four outfits with a shader pack. Not seen: every material on every outfit, armor from other mods.
