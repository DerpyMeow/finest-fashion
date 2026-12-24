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
