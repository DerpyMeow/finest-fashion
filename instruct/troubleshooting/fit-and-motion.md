# Diagnose by changing one variable

| Symptom | Isolate | Inspect or change first |
|---|---|---|
| Helmet line | H, Y and overhead | Match the crown and temple guide tangents. Hide the root beneath a sweep before adding strands |
| Long straight line next to face | Rotate in place | Identify the inner side wall or floating ribbon. Taper or bury the end. Avoid more bulk at the cheek |
| Bangs disconnect on crouch | Hold yaw fixed, crouch | Confirm head attachment and motion span. Preserve jaw contact, then ease toward shoulder alignment |
| Chunky collar | Compare at arm's length | Reduce metal radius before changing stone count. Use low-contrast texture relief on the cloth |
| Ruffles look blocky | Inspect profile and valley | Use a turned return, narrower lip and shaded valley instead of a thick independent ring |
| Skirt behaves like a cup | Walk, turn without walking | Check bottom flex, rear reach, overlapping panels and separate angular lag |
| Sprint stretches fabric | Test each grip separately | Inspect gather and span near the waist. Reduce local overpull, keep matching layers aligned |
| Missing feet or ghost gap | Sprint with G, V, crouch | Check slot 12 and legs logic before lowering the entire model |
| Fan-side shoulder remains high | Crouch with V only | Follow crouchDrop, shoulderDrop and wrist transform. Correct shared arm pivot before editing fan art |
| Stole floats from the back | Toggle H and N | Check center-back guide and shoulder depth. Layer beneath hair without removing the silhouette |
| Fur appears spiky | View against sky | Lower protrusion, use rounded undercoat and short directed locks. Spikes cannot replace volume |
| Sheer trim vanishes | Compare no shaders | Inspect alpha masks and batch split. Reduce transparent layers at crossings |
| Glove edit changed shoes | Compare shared tile names | Use an unused UV region in velvet as in PV2.1 |
| Existing outfit vanishes | Inspect index.txt | Explicit CLI file arguments override the four-entry default |
| Java compiler module missing | Run check_environment.py | Set WARDROBE_JAVA to a full JDK executable, without literal surrounding quote characters |
| JAR on disk looks old | Compare SHA-256 and mods folder | Only the publisher updates latest-jar. Remove the duplicate old mod and restart the game |

## Cloth over the thighs in a crouch, since 2.7

`Dress.giveWay` moves the cloth of a gown out of the way of the thighs. Every layer uses the same measure, so their order must hold by itself. Three things broke it, and all looked like patches of the inner skirt on the outer one:

* The strength began at a fixed height. An outer layer lies over a point of the inner one that is sewn on lower down, so the inner one moved more. The height counts together with the depth of the layer now.
* Over a thigh the cloth lies nearly flat. Layers must be apart upwards there, so forwards they need more. The slope is measured (`steep`).
* Between two lanes the measure had an edge. It is smoothed over the lanes, and the knee is a round dome.

To find such a fault, dye the inner skirt red (`"dye":{"2":"#ff0000"}` in a look) and print the drawn points of both layers at one place. Guessing at the numbers did not find it.

## Hair under a hat, since 2.7

Hair and hat of different outfits did not know each other. `Fit.under` measures the wall of a deep crown (five of eight directions meet one) and presses the hair together between the head and that wall, in its order, so it comes out from under the rim. Pins, combs, flat hats and the hair a hat was made for are left alone. Never into the face or the ears.

## Hands on another figure

Higher hips lift a wide skirt under the hands. The folded hands, the hand with the fan and the hand that gathers the skirt go up as far as `Gait.Shape.clear` asks. For the first figure nothing changes. `GaitCheck -Dfigure=1-1-3 -Dlook=rosarium` is the hardest case.

## Flounces without a skirt

What is sewn to the hem of a long skirt is left out when the skirt ends above y 19 (`Composer.hems`). Otherwise it lay round the feet as a loose ring.
