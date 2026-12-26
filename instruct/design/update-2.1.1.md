# Finest Fashion 2.1.1: quality ledger

Authority: the owner's document "Issues With New Finest Fashion Update" (P, bullets in reading order) leads, the supplemental text and the master prompt clarify it. A quality pass, not a content expansion: no new outfit, bag or character. The 22 older outfits are the measure and stay as they are. Each point names its cause, what was done and what proves it.

## The owner's points

1. **The ten outfits are below the level of the others.** They were cut for the wide figure and its hidden body. They now have a figure of their own (8, 9), new hair (2, 6), a fine tweed instead of tiles, shoulders whose weave does not run together in a star, linings that follow the cloth, and a rounder frame under Organza. **Proof:** ModernCheck for all ten, and front, back and close views of each in the game.
2. **New hair not good enough.** All styles drawn for 2.1.0 were scrapped. Olive, Peony and Swan wear approved styles of the older outfits unchanged. The others are built from the locks of approved styles (`salonstyles.py`). **Proof:** HairCheck, all views in the game, with helmets as well.
3. **Hair and other things run through handbags.** `Purse.Fence` knows the room a bag takes. A lock goes before or behind it as a whole, and hair on the back lies over the strap. Bags on a lap and under the arm respect the higher waist. **Proof:** HandbagCheck, five bags in all ways to carry in the game.
4. **Third-person hands.** New hand: a palm with a ball and a hollow, knuckles, four tapered fingers of different length with soft joints, a thumb that grows out of its ball, almond nails, and a slimmer wrist. The arm before the camera is untouched. **Proof:** the same first-person pictures with 2.1.0 and 2.1.1, ArmCheck.
5. **Shoes clip through the calf.** Shoes and stockings go through the same map as the leg, so they keep their distance to it. **Proof:** KneeCheck, views while standing, walking and seated.
6. **Hair sits oddly on the head.** The new styles start from the scalps, crowns and fringes of approved ones, which fit the head. Hats of Maison and others sit lower. **Proof:** views from all sides and above.
7. **Bare body under the gowns.** Linen closes the body from below, and legs wear drawers, or fitted shorts under what is cut close. It belongs to every outfit and mixture and is opaque. **Proof:** views from below, LookCheck.
8. **Proportions** and 9. **natural curvature.** `Stature` maps the ten outfits onto a second figure: narrower shoulders, a high waist, round hips, longer legs, a slightly smaller head on a longer neck. Every garment, armor plate and accessory takes part, and the gait knows the new joints. The wide gowns keep the first figure. **Proof:** compared with the eight reference pictures of the owner from the front, side and back.
10. **Holding a gown that is not there.** Only skirts that reach out are gathered. Others let the arms swing from the shoulder with bent elbows. **Proof:** GaitCheck, runs in the game.
11. **Floating shoulder plates.** The caps are measured on the shoulder with its cloth and lie on it. Their flowers sit in the metal. **Proof:** ArmorCheck, all six metals in the game.
12. **The stylist runs round with the camera.** Her places belong to the room. She is no longer moved by the view and fades when she would stand between the lens and the lady. **Proof:** the camera turned by 38 degrees a tick for 100 ticks, her path was logged and does not depend on it.
13. **Fans not held correctly.** The stick lies in the closed hand, and forearm and wrist turn with it. Seated, the fan is held above the lap. **Proof:** the grip seen close, all fan poses in GalaCheck and ModernCheck, walking, running and seated.
14. **The stylist is choppy.** Speed and turning have limited acceleration. She slows down before she turns. **Proof:** the logged path: at most 0.2 blocks a tick, its change at most 0.05, and at most 17 degrees a tick, its change at most 4.4 while she works.
15. **Odd expressions.** The lift of the mouth is gentler, a smile widens it, and the picture is sampled softly. The neutral face is the same. **Proof:** all expressions of Isolde, Amara, Vivienne, Marcelle and Rosalie seen close.
16. **Pieces of different outfits.** Foreign bodices, ornaments, collars and gloves go under a jacket, a push from the middle ends on top of the shoulder, and one figure is chosen for the whole look by its skirt. **Proof:** LookCheck (2,042 mixtures), eleven difficult mixtures in the game.
17. **The right side of the salon.** Five groups instead of eleven pages. A page lists the pieces that are worn, with a picture, their origin and a switch. A piece opens on its own page with Style, Colors and Fit. Rare controls are folded under *Fine adjustments*. A search field in every gallery. Nothing was removed. **Proof:** used at 1600 by 1000, 1280 by 720, 854 by 480 and with larger letters.
18. **Eight reference pictures for the body.** See 8 and 9. They were only looked at, no part of them is in the repository.

## Found on the way

* Seated in a close gown, crystals were drawn out into silver streaks, a full back stood off like a plate, and hands and fan lay inside the lap. That was already so in 2.1.0. Small stones now go as a whole (`stone`), the back sinks together (`settled`), hands lie on the lap (`Gait.lap`).
* The clutch disappeared in the skirt in a crouch. It is lifted before the knees.

## Each of the ten

| Outfit | What it kept | What is new |
|---|---|---|
| `maison` | ivory tweed, corset, medallion belt | figure, long waves and bob, hat sits lower, tidy tweed on the shoulders |
| `olive` | olive wool, openwork blouse, slanting hem | figure, Isolde's approved low style |
| `ermine` | fur, boned corset, pearls | figure, waves and bob, lining under the shoulders |
| `peony` | draped satin, bow, train | figure, Seraphina's approved salon style |
| `camellia` | blue tweed, braid, chain | figure, short bob and updo, tweed from two blues |
| `glacier` | ice blue bustle, crystal chains | figure, low chignon and long golden hair |
| `gobelin` | tapestry flowers, plum overskirt | figure, brushed set curls |
| `chapel` | bows, basque, veil | figure, long golden waves and chignon |
| `swan` | petals, crystals, bouquet | figure, Rosalie's approved winter style |
| `organza` | lace, crystal sprays, train | figure, a rounder frame, updo and short bob |
