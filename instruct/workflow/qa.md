# Before calling a release complete

- [ ] Validate the affected recipe. Check masks, normals, material names, UV bounds, index limits and quad count. Check that no garment replacement disappears on the opposite switch setting.
- [ ] Run source/build.py. For shared infrastructure run library/wardrobe.py test as well. See other/validation for the original results. Use library/component_index.py --golden only for the original four generated looks where exact equality is expected.
- [ ] Inspect changed JAR entries. Compare panels, material tiles and flag values as needed. Check that fixtures such as net/minecraft classes never ship. Verify one current installable JAR in latest-jar.
- [ ] In Minecraft test K off/on, six J positions and full return. For each affected outfit inspect front, side, back, rear three-quarter, crown and underside. Use identical camera settings before and after.
- [ ] Check idle, walk, stationary twist, sprint, stop, crouch, ride, jump and rapid yaw. Check feet below lifted hem, arm pivots, hair over both shoulders and hand contact. Test a held item on either side, using an item and returning to empty hands.
- [ ] Try G, H, U, N, Y and I where supported. Open V and cycle all four B poses. Repeat with outerwear, both skirt lengths and crouching. Check hair roots with all headwear off.
- [ ] Compare default lighting and the user's shader setup. Note any F5 frame time spikes. No offline fixture can certify a live shader or a visual clearance.
- [ ] Record evidence and limitations. Preserve existing approved pieces. Ask for screenshots of the specific view needed if a visual report is unresolved.
