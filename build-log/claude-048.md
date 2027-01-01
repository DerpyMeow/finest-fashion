# claude / 048

2027-01-01T07:35:52.459715+00:00 UTC

Status — done. The JAR of the release v4.0.0 was replaced, the version number stays 4.0.0.

## Request and approved scope

Umbrellas set to "above the head" should really be over her head. Build as fast as possible, replace the JAR in v4.0.0, "measure quickly, skip build tests".

## Starting revision and references

Commit ae512cc2. Measured first: the middle of the cloth was 6 to 17 pixels beside the middle of her head, and the cloth reaches 7 to 11. In a crouch it also stood 10 pixels too far forward.

## Design decisions and tradeoffs

* The stick no longer has a fixed direction. It points from the hand to a place over her neck (`Parasol.aim`), so the cloth stays there while the hand swings. It stays upright in a crouch.
* `Parasol.fit` looks once for each look and umbrella for the place of the hand from which the cloth comes closest to the middle while the stick passes beside hair and hat. A new hat moves the hand smoothly.
* She holds the handle 2 pixels further down. What still touches in a movement moves the cloth outwards, as before.
* Shoulder and closed are as they were, and so is the usual way (shoulder). No umbrella was changed.

## Files and reusable components

source/src/main/java/dev/finestfashion/Parasol.java

## Validation commands and results

* First version on all 43 looks with two hairstyles, standing, walking, running, turning, crouching and riding, with 13 umbrellas. The final version on 7 looks. Most are 1 to 3 pixels from the middle, crouching included.
* Pictures from the real game of `violet`, `rose` and `woodland`.
* **Not run, at the owner's wish:** `UmbrellaCheck` and all release checks.

## Output name and SHA-256

Finest-Fashion.jar, 2fb5591e40cf2d0fba03e9d172abdf6cbdd987490f7d1a49e941dda792683fb5. Before: e1cb6b6e8cf2fcc9e032e5cee9be9e0083d4db0ac28f91dad867d0dfa29f5465. The tag v4.0.0 still points to the source of the earlier JAR.

## Limitations and next task

* Wide hats and tall feathers keep it 4 to 13 pixels to the side, worst `ravenrosette`, `empress` and `woodland`. It was 6 to 17 there.
* The two faults in claude-046 are still open.
