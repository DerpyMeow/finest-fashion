# claude / 020 — Finest Fashion 2.0, The Grand Atelier Update

2026-12-24. Status — released as 2.0.0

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

Listed with each phase below, and by task in instruct/technical/grand-atelier.md.

## Validation commands and results

* `gradle --no-watch-fs -p source build`, which runs `python source/build.py`: every check of the release, 6 min 33 s, passed. 1053 outside references and all classes match Forge.
* `python library/wardrobe.py test`: 55 identical reference streams, all offline checks passed.
* The finished JAR in Forge 47.4 clients: two players with a mannequin, salon and import, death and the End, armored runs with Complementary Reimagined. No errors from the mod.
* Without `--no-watch-fs` Gradle 9.9.3 stood still on this computer while it listed the drives, before it reached the project.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar, 114.5 MB, 4ff0c024e5afbd09f8becd8e4d0937d50c8bf1e1967cf92797d5142ad28a6dea. The previous release is in other/previous-jars.

## Limitations and next task

See the table under phase 10. Next: the owner's live tests in instruct/workflow/qa.md.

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

## Phase 5: movement

* The reference video (youtu.be/aN3InSFRb1U, 42 s) was accessible and stepped through frame by frame in the built-in browser, 29.6 to 34.5 s densely. What it changed: the skirt is hoisted at both sides nearly to the elbows, elbows point out, the two sides billow in turn with the steps, hair whips from side to side. Nothing of it is copied into the mod.
* `Gait` mixes ten states (rest, stroll, gathered sprint, runway sprint, air, combat, riding, climbing, curtsy, crouch) into one pose: a frame of the upper body above the hips, two hands, two feet, and what the gown answers. Hem and feet stay with the ground. Speed, reach and hit box are untouched.
* `motion/styles.json` tunes weight, spread, lift, folds, train, lean, stride, arms, clasp, sway and hair for each of the 22 outfits. `Gait.Shape` measures each skirt so hands rest on it.
* `Dress.billow` shapes the skirt. The same place moves the same way in every layer, and lifted cloth never climbs faster than it is long. Without that limit linings came through the outer skirt.
* `Plain` lets held things, wings, capes and heads of the game follow the upper body.
* Cadence comes from the distance really covered. The runway run is the default sprint, the older one is "gathered" and stays selectable per outfit. Classic idle and walk are selectable too, and then no pose is changed (`GaitCheck` asserts it).
* Tests: the stand-in matrices of the test suite did nothing. They now calculate when `PoseStack.real` is on, used by HairCheck, ArmorCheck and the new `GaitCheck`. The 55 reference streams still use the old behaviour. `GaitCheck` plays 16 states with and without fan for all outfits: no point moves more than 4.1 px in half a tick, planted feet stay on the ground, no hand enters the face.
* HairCheck now covers swimming and gliding too. Long hair of Nocturne was under the bustle in a crouch, which the old check could not see. Fixed in `Fit.Comb`. Left: while riding, some curl ends of Frost and Sapphire lie up to 0.9 px under the collar.
* In a crouch the middle of the hips is only estimated by ArmorCheck, so its limit is 20 % there. Pictures from the game showed clean plates.
* Seen in a real client: runway run of all 22 outfits from three sides, idle, walk, gathered sprint, fan, sword and shield, guard stance, leap, landing, curtsy, crouch, riding, climbing, swimming, gliding on two to six outfits each. Not seen: other players on a real server.

## Phase 6: the dressing salon

A full-screen editor in a chamber of its own. Files: `Salon` (page, draft, dialogs), `Chamber` (room, camera, light), `Figure` (a lady without a player), `Portraits` (small pictures), `Brush` and `Quill` (drawing and letters), `Easel` (smooth edges), `Minstrel` (music and sounds). Generators: `salon.py` (furniture and baked light), `salon_paint.py` (materials), `salon_ui.py` (panels and icons), `chamber.py` (packs them and keeps the result, because baking takes about 15 s).

* The room is real geometry, 151,843 quads with four baked kinds of light (window, hearth, candles, openness). Four moods mix them. Nothing of the world is drawn behind it or changed.
* Letters come from the serif fonts of the computer (Palatino, Georgia, Times and relatives) and are drawn sharp at every size. No font file is shipped.
* Music is an original piece for lute, harp and recorder, computed while the game runs. No recording is shipped. It was checked for its rhythm, not listened to.
* The page edits a draft. Undo, redo, reset with a question, save, copy, delete, share as text or file, wear. The draft outlives the screen: being hurt closes the salon, and it opens again with everything in place.
* Dyes work in two ways: on the first page related cloths are dyed as one family and keep their lighter and darker shades, on the page of a component each cloth separately.
* A borrowed skirt that opens at the front brings its underskirt along.
* The three keys are O (salon), K (previous), J (next).

Seen in the real game (Forge 47.4, isolated test instance): all pages, four lights, front, back and portrait views, movements, armor try-on, colors, saving, naming, wearing, writing a file, rotation, import list, damage in survival and reopening, 1024x768, 1280x720, 1600x1000, 2560x1080, and once with Oculus and Complementary Reimagined. That last test found that shader packs exchange the vertex layout of the room, which is now written out in the code. 563 frames a second standing and 489 running at 1600x1000 on an RTX 3050 (medians 1.72 and 1.99 ms).

Regression: 55 identical reference streams, 742 outside references match Forge, all outfit, hair, armor, look and first-person checks passed.

Not checked by a person: how the music sounds, and the salon on Linux or macOS.

## Phase 7: the wooden mannequin

`Mannequin` (entity, item, server rules), `Vitrine` (drawing, cache, salon page), `Timber` (the turned figure, made in code), `timber.py` (wood pictures and the inventory icon). Recipe: planks and sticks, like a small figure. Creative tab: functional blocks.

* The base is the artist's figure of the reference: egg head without a face, turned limbs, ball joints with brass pins, a waist ball, mitten hands, a turned stand. Under hats and hair the head is a little broader, because hats and hair were made for that size. Skin of an outfit becomes wood with one grain along the limb, ears are left out, and bare elbows and wrists get ball joints. `TimberCheck` proves for all 22 outfits, with and without armor, that no living skin or face remains.
* Right-click opens the salon for the mannequin. Its page has seven poses, direction, stand, name plate, pictures of carried things in both hands, and the owner's lock. The armor page shows six kinds for each of four places. Everything on display is a picture made from checked text; no real item is taken or given.
* Sneak and right-click turns it by 22.5 degrees. Two quick blows take it down. The item keeps look, pose, armor and name.
* A new mannequin is locked to whoever placed it. Only the owner or an operator changes, turns or takes it. The server checks distance, ownership, building rights and every value of an edit.
* A figure that stands still is posed once by the code that dresses players, then kept on the graphics card. Equal figures share one copy. Light is a value per drawing, not part of the mesh. Unused copies go after 40 seconds, 64 are kept at most.
* `fabric.vsh` now applies the model matrix to the normal, the direction of sight and the fog. For players that matrix does nothing, so their picture is unchanged.

Seen in the real game: all 22 outfits, six kinds of armor on the bare figure, name plate, things in the hands, day, night with a lantern, the fallback without the fabric shader, Complementary Reimagined with shadows, chunk unloading, leaving and reopening the world, picking up and placing again. A blow and a forged message against somebody else's figure were both refused.

Speed at 1600x1000 on an RTX 3050, every figure in a different outfit, frames per second (median milliseconds):

| Mannequins | Without shaders | Complementary Reimagined |
| --- | --- | --- |
| 0 | 3589 (0.26) | 254 (3.94) |
| 1 | 3242 (0.30) | 227 (4.41) |
| 8 | 923 (1.08) | 130 (7.67) |
| 12 | 656 (1.52) | 106 (9.46) |
| 20 | 436 (2.29) | 84 (11.98) |

The processor needed 0.37 ms for a whole frame with 20 of them. Dressing a new outfit for the first time still takes a moment on the way in; the figure appears when it is ready.

Regression: 55 identical reference streams, 1046 outside references match Forge, all other checks passed.

## Phase 8: saving, playing together, speed

Tested with two real clients (Forge 47.4) on one computer, one of them opening its world to the other:

* Both see the look of the other and the same mannequin. The guest left and came back with an empty settings folder: the look came back from the world.
* Fault found and fixed: a player who joined did not see the others. The server sent their looks at the login event, before the new client clears its lists. They are now sent when the client asks for its wardrobe.
* With the mod on a host without it: joining, dressing and running work, only the own player sees the look. Without the mod on a host with it: Forge refuses and names the missing mod. The server list is told the same (`DisplayTest`).
* The look stays through death, a visit to the End and back.
* Importing files in the salon: a good one is staged, a damaged one is refused, one from a "newer version" with unknown parts lists what is missing and uses the rest. A line that names a program does nothing.

Fault found by the import test and fixed: the piece called `front` of Sapphire, Rosé and Verdant was filed under hair, so borrowing that hair brought a piece of skirt. It is now underskirt, and the open gown of Sapphire and Rosé is their skirt, which they did not offer before. `components.slot` refuses a piece whose place on the body does not fit its component.

Speed, one figure standing, 1600x1000, RTX 3050, no shaders. Sum of the median frame times of all 22 outfits, released 6.3.0-atelier.2 against 2.0: 39.1 ms and 42.4 ms, that is 0.15 ms more per outfit (1.24 to 3.08 ms before, 1.14 to 3.19 ms now, three runs against two). The graphics card needs the same time. The first version of this phase was 9.8 ms slower in the sum. `Fit.Comb` now shares its work among the helpers, and five helpers instead of three are used from 16 processor threads up. HairCheck gives the same numbers as before that change. Other players farther away get fewer poses a second (`Avatar.pace`); this has no measurement of its own.

The runway run in full armor was looked at in the game on Celestial (diamond), Empress (gold), Sapphire (netherite) and Frost (iron), with and without Complementary Reimagined. After a change of look the armor follows when it is ready. On the very first look of a game, with three clients starting at once, this took more than three seconds.

## Phase 9: one-click build

* `Build Finest Fashion.bat` looks for Python 3.10+ with NumPy and a JDK 17 (or 21), asks before installing through winget or pip, builds with `source/build.py --quick`, closes after success and stays open after an error. It uses no PowerShell script, so no execution policy has to be changed. `.gitattributes` keeps its line endings.
* Run for real: success with Python 3.13 and JDK 17; Python missing; Java missing with and without winget; NumPy missing and "no"; a broken source file. In every failure the exit code is 1, the reason is on the screen and latest-jar is unchanged. Not run: an actual installation by winget or pip.
* JARs are out of Git: latest-jar, other/*-baseline and other/previous-jars. library/baseline and library/tests/api.jar stay, a build needs them.
* A release still runs every check: `python source/build.py`.

## Phase 10: release and acceptance

A = automated check, G = seen in a real Forge 47.4 client, P = needs a person.

| Feature | State |
| --- | --- |
| All 22 outfits unchanged without changes by the player | A (55 reference streams), G |
| Mixing and dyeing 23 components, fit between layers | A (88 mixed looks), G for a selection. Small ruffles at the waist can show between a borrowed skirt and the bodice |
| Long hair clear of clothes | A (1,056 scenes and more poses), G. While riding, some curl ends of Frost and Sapphire lie up to 0.9 px under the collar |
| Armor on every outfit | A (660 combinations), G for each outfit in at least one material, single pieces and mixed sets on four outfits |
| Trims, dyed leather, glint | A, G for one trim and dyed leather |
| Movement, 16 states | A for all outfits, G: the run for all, the rest on two to six outfits each |
| Salon, all pages and dialogs | G. Clipboard buttons: the text itself A, the copying P. Music by ear P. Tab key and letter size slider P |
| Saving through death, dimension, restart, reconnect | G |
| Import and export | A (round trip, hostile texts), G (files) |
| Other players, two clients | G on one computer. A dedicated server: classes A, running P |
| Mannequin: placing, dressing, saving, lock, forged messages | A, G |
| Speed | measured, see phases 7 and 8. One computer only |
| One-click build | run, except the installation of missing programs |

Armor by outfit. Every row was checked in leather, chain, iron, gold, diamond and netherite, as a full set and piece by piece:

| Outfit | Visor, crest | Chest | Shoulder, cuff | Skirt plates | Toe | Motif |
| --- | --- | --- | --- | --- | --- | --- |
| violet | mask, ridge | heart | layered, hourglass | tassets | pointed | leaf |
| crimson | beak, rays | full | layered, claw | split | pointed | rose |
| winter | mask, frost | full | round, bell | petals | round | snow |
| rose | mask, petals | heart | shell, bell | petals | round | rose |
| emerald | sallet, wings | full | leaf, hourglass | tassets | pointed | leaf |
| celestial | mask, crescent | corselet | shell, bell | peplum | pointed | star |
| accused | bars, ridge | plastron | round, hourglass | split | pointed | cross |
| empress | beak, coronet | full | wing, claw | split | pointed | crown |
| couturiere | sallet, plume | corselet | leaf, slim | peplum | pointed | rose |
| sapphire | mask, fan | heart | layered, hourglass | pannier | pointed | gem |
| porcelain | half, petals | yoke | shell, bell | petals | round | leaf |
| rosempress | mask, coronet | heart | shell, bell | peplum | round | heart |
| reverie | half, rays | corselet | leaf, slim | petals | round | rose |
| rosarium | beak, petals | corselet | leaf, claw | pannier | pointed | rose |
| nocturne | mask, wings | plastron | wing, claw | split | pointed | moon |
| verdant | sallet, horns | yoke | leaf, hourglass | tassets | pointed | leaf |
| mourning | bars, crescent | full | round, claw | split | pointed | cross |
| woodland | sallet, horns | yoke | leaf, hourglass | tassets | round | leaf |
| burgundy | bars, plume | full | layered, hourglass | pannier | round | crown |
| sovereign | mask, rays | full | wing, hourglass | tassets | pointed | sun |
| frost | beak, frost | yoke | shell, bell | peplum | pointed | snow |
| blossom | half, fan | heart | shell, bell | petals | round | rose |
