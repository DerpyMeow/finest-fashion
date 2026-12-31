# From a key press to a rendered mesh

1. FinestFashion.Setup registers client key bindings and adds a Dress layer per player renderer. Events handles the local toggle and render callbacks. Inspect hide and restore together when editing model visibility. A restoration error can affect the vanilla player after K off.
2. Wardrobe.next enters Crimson after Violet. Generated outfits are loaded from wardrobe/index.txt on first visit. Each stores flags and fan pose. After the last one, the cycle restores the original entry. Retaining the same index order protects learned key sequences. Winter has an ID-specific hat tuck.
3. Motion.tick samples movement, carry, grip, turn and fur. Spring.advance computes new rate = drag × old rate + stiffness × (target − value), then adds rate to value. Spring.at interpolates between ticks. In Wardrobe.Part the effective stiffness is k / mass. Higher drag retains more of the old velocity. Test overshoot and return to rest after changing it.
4. Profiles live in asset-library/engine/creation-engine/presets/motion.json or outfit overrides. Start with silk [1,.19,.57,1,.65] for a skirt, wool [1.38,.18,.64,.68,.3] for a weightier layer, ribbon [.78,.15,.66,1.28,1.47] for narrow tails. Values are mass, k, drag, flex, flutter. Use fixed for a rigid pin. Flex zero stops custom spring movement. Arm slots use their dedicated arm weights.
5. For other moving panels the span determines weight through smoothstep of (16y−start)/(end−start) on stored coordinates. Put the start at a sewn seam and end near the free edge. Part.move reads rear, side and skirt-turn targets. Part.sample interpolates the current displacements. Dress.panel uses these to override the general garment motion. Test turning with zero stride.
6. Mesh.gather weights localize the skirt lift around the expected hand at either side. PrepareArm evaluates support for the fan, lifted skirt or fur. CrouchDrop projects the body pivot displacement onto model-down. Shoulder, loose lengths and the free wrist must use the same pose. Rigid hair roots stay with the head. For wrist streamers the pivot is y 9.78, then the lower strip hangs under gravity.
7. Slots 16 and 17 take the separate fan path. Slot 12 supplies a boot. Twinkle geometry must be grouped in four-quad stars. Brightness is animated in emitStars. Avoid particles, duplicate transparent surfaces or global glow alterations for the celestial effect.

When one adjustment affects several looks, check the inheritance path. Some original hair variants use Crimson slots 19–21, while new panels can replace only selected slots. Trace Dress.outfitMesh and Wardrobe.replaces before assuming a piece belongs to the recipe currently displayed.

## Wrist rope (The Accused Duchess)

Slot 18 holds a rope that belongs to neither arm. Only a recipe with bone `rope` has `Wardrobe.rope`, so other outfits never enter this path.

* Selection and pose are separate. `Wardrobe.bound()` means N is on. `Motion.tie` runs 0 to 1 and rises only with two empty hands, no action, on the ground (three ticks of grace for steps), and not sprinting, crouching, riding, swimming or gliding. Otherwise it falls quickly and the normal arm logic takes over.
* The fan and rope take turns. `tie` waits for `carry` to reach zero, and `carry` waits for `tie`. `wearingFanNow()` hides the fan while the rope is selected. The chosen fan and pose are never changed.
* `prepareArm` blends both hands to one shared target in front of the waist. Breathing and stride offsets are common to both, so the hands stay together.
* Wraps are normal arm panels on slots 3 and 4 that require `outer`. `Part.wrap` marks them. They shrink into the cuff as the pose fades.
* `Dress.knot` poses one point per wrist with the same steps as sleeve vertices. `Dress.rope` bends the baked unit tube between those points after both arms are done. KNOT_X, KNOT_Y and KNOT_Z must match the knot centre in `accused.wraps`. AccusedCheck fails if they drift.
* `Wardrobe.slim` is also limited to this outfit. It moves the sprint hands to the narrow skirt and pushes hip-length hair clear of the gown in a crouch.

## Cloth that follows (3.0)

`Sway` is a net of sixteen places round the hem at three heights, hung from the hips. `Gait` advances it once a tick with her speed, turn, step and landing. A frame blends the last ticks, so it is smooth at any frame rate and the same for every wearer who does the same.

* It only adds to the pose. While she stands still the net is empty and the gown is the approved one to the last point. Never store a resting shape in it.
* Every layer reads the same net, so no layer comes through another. Stones, lace and bows go where their cloth goes.
* `weight` decides the character: 0 is tulle, quick and light, 1 is velvet with a train, late and deliberate. `OUT`, `IN` and `ALONG` are the furthest a place may go. The nearer it comes, the less it gives. It never jumps there.
* On a seat, on a horse and in water `free` is 0, because the cloth lies there. After a teleport or a change of world the net starts empty.
* `SwayCheck` plays 30,000 random ticks for three weights and fails on a point that goes too far, a jump, two wearers who differ, or cloth that does not come to rest. After a change of the numbers also run `GaitCheck` whole.

## Sheer cloth, turned heads and sleeves (3.4.3)

* `Haze` draws veils and other sheer cloth after the world. Drawn with the player, a veil filled the depth buffer, and every boat, animal and block of water behind it was missing. A figure seen freely is drawn after the weather, one behind glass or water before it. With a shader pack everything stays as it was. `Vitrine` uses it for mannequins as well.
* `Gait.facing` is how far the game turns the head against the hips. On a seat the shoulders follow some of the way, and beyond about 43 degrees long hair follows too (`Gait.falls`). Held at the back alone it tore off the neck.
* `Dress.overShoulders` lays the locks at the face in front of a sleeve while the head is turned far or she swims. Only slot 6: the thick hair of the back collapses if single points are pushed.
* `Body.under` keeps the arm inside a sleeve from the wrist up to where the cloth lies close. Before, one looked past the hand into an empty cuff.
* The curtsy bends the knees less than half as deep as before and stays upright. The skirt is held out, the head bows. Judge it from the side as well.
* Beside a horse she is turned to the side of her legs, the hem ends above the shoes, and the gown falls lower over the croup than on the far side. A sleeve that hangs from the shoulder bends at the lap and lies back over the gown (`Dress.laid`).

## Beside a horse (3.4.4)

* `Dress.beside` is the side saddle, `saddle` only the seat astride. Heavy cloth comes down on three sides at once: over the thighs and round the knees on her left (`leg`), over the flank on her right, in short folds on the croup behind her. `RIDGE` is half the width of what the cloth hangs over.
* A table cloth has corners that stick out. What would run on straight backwards therefore turns to the nearer flank (`fan`), and on the croup a long gown takes about half of the way it is long.
* `weighed` pulls the layers together: what lies close keeps its distance, what stood off far lies closer. Drawn in by one factor for all, the layers came through each other. Not drawn in at all, the hem of `celestial` stood up and showed its lining.
* `spaced` splits the distance of a layer into its own billow and `kept`, the part that says which layer lies above which. Only the billow is pressed. When both were pressed, the grand skirts of `violet` and `emerald` came through themselves in blotches, seen only close and from behind. `BROAD` is the distance between layers on a horse. At full distance the skirts stood out as far as before the repair.
* A second sheet inside one piece, a hair's breadth below the first, has no rank of its own. Name it in `Composer.LOW` and `Mesh.below`, as the white sheet of `emerald`.
* Hair rests. `Loom` hands the tops of the skirts to `Comb.bed`, a small height map of the cloth behind her, and `Comb.lay` lets the lengths fall down her back, bend where they meet it and lie on it. Nothing of this runs outside the side saddle.
* The croup of the horse has corners. `square` makes the ridge squarer behind her, or a corner of the horse looks out of a long skirt. Pushing points out of the horse afterwards was tried: the hem got pointed tips and the layers came through each other.
* Judge it on a real horse, from her legs, from the other side, from behind and from above, with a day skirt and a grand one.

## First-person arm

`Events.arm` cancels Forge's RenderArmEvent for the wearer. `Dress.firstPerson` repeats vanilla's straight arm pose and draws the current outfit's slot 3 or 4 panels, so new outfits need no extra work. The third-person fan, sprint and rope poses do not apply. Rope wraps still show while the rope pose is active. Ribbons use a fixed screen-down pose.

## Couture (archived)

Obsidian Couture runs through Couture.java. `Couture.active()` guards every call, so other outfits never enter it. It replaces the slot 5 skirt motion and the sprint hands, draws the slot 19 hood and adds the runway and hood poses. `Dress.solve(side, pole)` is the shared two-bone arm. See design/couture-construction.md.
