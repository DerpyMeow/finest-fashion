# Before calling a release complete

- [ ] `asset.py check` and `compat.py` for every changed asset, `library_check.py` for the whole library, `preset.py check`. Look at every reported combination with `look_at.py`. Check that no garment replacement disappears on the opposite switch setting.
- [ ] After a change to a skirt, front or drape: `asset-library/engine/compatibility-engine/layers.py OUTFIT`. It names the places where a lower layer comes through the one above. Look at every place it calls `look here`.
- [ ] After a change to how layers are fitted or moved: the plan in which everything meets everything, `compat.py --cover 47 --part 1/12` to `12/12` with `--output`, about three minutes a part, then `compat.py --rows` with all twelve files. Compare *Seen from eight sides* with the numbers in the last build log. `compat.py --plain` measures the presets.
- [ ] Run source/build.py. For shared infrastructure run asset-library/engine/other-engine/wardrobe.py test as well. See other/validation for the original results. Use asset-library/engine/creation-engine/component_index.py --golden only for the original four generated looks where exact equality is expected.
- [ ] Inspect changed JAR entries. Compare panels, material tiles and flag values as needed. Check that fixtures such as net/minecraft classes never ship. Verify one current installable JAR in latest-jar.
- [ ] In Minecraft go through all twenty-six outfits with J and back with K, and take the outfit off in the salon. For each affected outfit inspect front, side, back, rear three-quarter, crown and underside. Use identical camera settings before and after.
- [ ] Check idle, walk, stationary twist, sprint, stop, crouch, ride, jump and rapid yaw. Check feet below lifted hem, arm pivots, hair over both shoulders and hand contact. Test a held item on either side, using an item and returning to empty hands.
- [ ] The letters G, H, U, N, Y, I, V, B and Z in this list are the switches of older versions. Since 2.0 they are in the salon: skirt, hairstyle, gloves, outerwear or muff, headwear, jewelry or veil, fan, fan pose, rear sash. Try each where supported. Repeat with outerwear, both skirt lengths and crouching. Check hair roots with all headwear off.
- [ ] Compare default lighting and the user's shader setup. Note any F5 frame time spikes. No offline fixture can certify a live shader or a visual clearance.
- [ ] Record evidence and limitations. Preserve existing approved pieces. Ask for screenshots of the specific view needed if a visual report is unresolved.
- [ ] The Accused Duchess: press N and stand, walk and turn. Hands, wraps and rope stay joined. Sprint, jump, crouch, ride, hit, use an item and hold an item: arms return to normal and the rope hides, then both come back. With a fan chosen, N hides it and N again returns it in the same pose.
- [ ] The Crimson Empress: view the gown from the front, both sides and the rear in both G modes. The folds stay joined, the skirt stays opaque and nothing shows through from below. Press Y: the bun and every ornament go together and the long hair appears, with the same fringe. Walk, sprint, stop, turn sharply, crouch and jump with the grand train. Sprint with the fan and check the free hand lifts the skirt. Look fully up, down and sideways with the headpiece on. Crouch and ride with long hair and check the shoulders. Try H (earrings) and I separately. Repeat U with bare arms. Press N: the black stole matches Ruby's in shape and motion, stays readable as fur at night and leaves necklace and bodice clear. Walk, sprint, turn, crouch and use the fan with it, with both hairstyles. Press N again: arms and skirt behave as before.
- [ ] SV1.1: look at Seraphina from the front, close from the side and from a distance, with the headpiece on and the fan away, then with long hair. Eyes, brows and lips stay clear of the fringe, and she blinks cleanly.
- [ ] The Rose Couturière: view front, both sides and back in both G modes, by day and at night. The wearer's right shows one embroidered length of satin over a plain one, each caught up once. Look up under both from the ground: pink lining, no dark opening and no stray silver. Check the cuffs from below. The left shows organza tiers, the back one deep swag, with no hole at the front fall, under the waist flounce or behind. Check that the pink stays dusty rose under the shader pack and does not turn ivory or lavender. Press Y: hat, flowers and updo go together and the usual long waves appear. Walk, sprint, stop, turn, crouch, jump and ride with both hairstyles and watch the waves against the sleeves and bustle. In a sprint the hands rest on the drapery. Sprint with the fan. Look fully up and down with the hat on. Try U, N and I separately. Bend the arms with the fan and watch the sleeve at the elbow. In first person the sleeve is drawn in and the hand shows. Look through the organza at water and glass, and watch the frame rate.
- [ ] The three TO1 gowns (Sapphire, Porcelain, Rosé): view front, both sides, back, overhead and from the ground in both G modes, by day, at night and under shaders. Try every H and Y combination: hat, clip and bow stay seated on both hairstyles and no scalp shows. Press N and walk, sprint, use the fan and an item: the lace wrap follows the arms and stays outside sleeves and puffs. Cycle V and B. Sapphire: braid follows both edges of the opening with no ivory showing beyond it, feathers and brim stay clear when looking up and down. Porcelain: same face, blink and waves as the Crimson Noblewoman, bouquets and bows stay on the drapes. Rosé: hands stay clear of the hip bows, ponytail and long waves stay outside the skirt in a crouch, the train turns in one piece. Watch the frame rate and the loading pause at first use.
- [ ] Obsidian Couture is archived. Its checklist applies only if it is restored: cycle G and Y, all trains, the hood in every head position, V and B, and tears on and off.
- [ ] Drawing: look at each affected outfit by day, at night, with and without a shader pack. Reload resources with F3+T. Put on the glowing effect and look for the outline. Run the release JAR itself in the game, not a development build.
- [ ] CW1 gowns (Reverie, Rosarium, Nocturne, Verdant, Mourning): view all sides, from above and from the ground in both G modes. Flowers and roses rest on the cloth while walking and turning. The Nocturne pattern keeps its scale over folds and on the bow. H on Rudbeckia gives either the new style or her long waves, never both and never neither. Tilt the head in the Mourning bonnet.
- [ ] CW1 coats: hands stay inside the muff while idle, walking, sprinting, turning and crouching. Jumping, riding, hitting or holding an item frees the arms and hides the muff, then it returns. V puts the muff away and N brings it back in place of the fan. Turn the head fully with the hat on: collars and fur clear the chin and jaw. Look at the front opening while walking: the underskirt stays inside the coat.
- [ ] Saved choices: change outfit and options, quit, start again. The same outfit and options are there, also after death and in the Nether.
- [ ] Z shows and hides the rear sash of the Sapphire Aristocrat. The sash seat is finished cloth without it. Look at Isolde's temples with H on long curls.
- [ ] Rudbeckia's violet gown: the lace stole is purple and brown, with and without shaders, near and far.
- [ ] In first person check the empty hand on every outfit, with gloves on and off, while hitting and while holding a map. Take the outfit off and confirm the normal skin arm returns.

## Test games on the owner's computer

Test games run only on the RTX 3050 and only on the Dell monitor DEL400D, never on the RTX 5060 Ti. `compatibility-engine/testbed.py` sees to that, and `showcase.py`, `look_at.py` and `stress.py` start their games through it:

* A copy of the JDK under the name `finest-test-java.exe` in `engine/build/testbed` has its own NVIDIA profile, *Finest Fashion test games*. No other program and no global setting is touched. `testbed.py --remove` takes the profile away.
* `Testbed.java` runs inside the game, puts its window on that monitor, and stops the game with code 7 if another graphics card draws it. Nothing is measured on a wrong card.
* One game at a time. Measurements want a quiet computer, a build of another program doubles the times.
* Two players: `compatibility-engine/duet.py` starts two games that meet in one world and compare what each shows of the other. The door of that world is open to this computer only.
* `stress.py`: `quit`, `again` and `worn LOOK` leave a world, come back and check that the look was kept.

## Live tests for 2.0

What a person should look at, because no test can judge it. Everything needs a normal game with the release JAR.

1. **Salon.** Press O. Walk through all pages. Combine three outfits, dye a skirt and the hair, undo five steps, redo them, save under a name, wear it. Listen to the music with the volume up. Close and reopen: the draft is there.
2. **Sharing.** Copy a look as text, delete the look, import the text. Do the same with a file.
3. **Armor.** Put on a full set, one piece at a time, on a ball gown, a coat and the Crimson Empress. Run, crouch, ride and look at the hips and shoulders. Try the three visor settings in a fight.
4. **Movement.** Run in third person from the side, front and back. Stop suddenly, turn, leap down a hill, curtsy to a friend.
5. **Hair.** Turn quickly, crouch and swim with long hair on Nocturne, Reverie and Verdant.
6. **Mannequin.** Craft one, place it, dress it, give it armor and a sword, pick it up and place it again. Build a shop window with ten and walk past.
7. **Together.** Two players with the mod on one server: each sees the other, also after one leaves and comes back. One can't change the mannequin of the other while it is locked.
8. **Shader pack.** Repeat 3, 4 and 6 with your own pack.

## Live tests for 2.1 and 2.2

1. **Horse and chair.** Each wide gown side saddle and astride, on a chair and in a boat, from the hip, from behind and from above. No legs through cloth, no underskirt at the waist, bows the right way up. Repeat with iron leggings and with a handbag.
2. **Water and air.** Swim and glide with Celestial, Rosé Empress and Porcelain Reverie. The train streams behind her with its right side outside.
3. **Handbags.** All five in both hands, on the elbow and on the shoulder, short and long strap. Take a sword and a fan. Try the swing with an empty hand.
4. **Fitting.** Mix a skirt, a coat and hair from three outfits. Press *Measure to Fit*, lock one piece, press it again, reset it.
5. **Stylist.** Change pieces quickly while Odette is on her way. Send her away in the settings and call her back.
6. **Body.** Every outfit with the darkest and the lightest skin, all covers off one after another: neck, hands, back, feet.
7. **Crowd.** Twenty mannequins in different gowns, with and without shaders. Watch the frame time and leave the game open for a while.
8. **Old saves.** Start 2.2 with a wardrobe that wears one of the ten resting outfits. The heir is worn, the notice appears once, and `wardrobe-before-2.2.json` lies beside the file. Do the same on a server.

## Live tests for 2.3

1. **Parasol.** Open over the shoulder, above the head and closed, in both hands, with the tall hat of Winter Sovereign, the collar of Scarlet Regent and the hat of Ivory Promenade. Turn the head fully, walk, run, crouch, ride. It never touches head or ground and never trembles.
2. **Who has the hand.** Take a sword, a shield, both, a fan, a handbag and a muff while she carries it. Hit something: it folds, is gone, and comes back after about three seconds. Swim, climb, glide.
3. **Mayfair Check.** Sit, ride and run in the short skirt, with and without stockings, in armor.
4. **Two players.** The other sees the parasol, its way of being carried, its hand and its dyes.

## Live tests for 2.5.1

1. **Hair.** The 50 single hairstyles beside hair of the outfits, at noon, at night and with your shader pack: close by, at walking distance, while turning, running and swimming.
2. **Scarlet Regent.** Look straight up and down, turn, crouch, ride and sit with the own hair, a bob, long waves and an updo. Hair lies inside the collar or over it, never through it.
3. **Neck.** Look straight up in F5 from in front, with a low and a high neckline, a light and a dark face.
4. **Winter bonnet.** Over an afro, a curly shag and long waves.

## Live tests for 2.5

1. **Long play.** An hour with your own mods and shader pack: change outfits often, open the salon many times, change worlds. Note the time if it ever stops, and keep `latest.log`, the crash report and any `hs_err` file.
2. **Scarlet Regent.** The long train on stairs, in doorways, on a horse and in water. Look at the stone of the back bow, which must be the one of 2.4.
3. **New hair.** Afro, high puff and pompadour under every hat and hood. Long styles while turning, swimming and with an umbrella.
4. **New faces.** With your own skin color, at noon, at night and with shaders: the edge between face and neck, and the blink.
5. **Shoes.** Tall boots under a short and a wide skirt, on a horse and on a chair. Shoes with armor boots put on and taken off.
6. **Fans and umbrellas.** Every fan closed, open, before the face and waving. The two rigid fans do not fold. Both umbrellas in all three ways of carrying.
7. **Old colors.** A dyed Scarlet Regent of 2.3 and of 2.4 keeps its colors.

## Live tests for 2.4

1. **Scarlet Regent.** Walk, run, sit, ride and glide with the day and the grand skirt, seen from behind: lace, embroidery and woven pattern stay on the folds, bow and roses do not sink in.
2. **Frame time.** Several players or mannequins in this gown, the heaviest of the wardrobe.
3. **Old colors.** A look of 2.3 with a dyed Scarlet Regent keeps its colors.
