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

## Layers of different outfits, since 3.3

Pieces of one outfit were made for each other. Between two outfits the game has to keep the order. What it does, and which fault each rule removed:

| Rule | Where | Without it |
|---|---|---|
| Layers at rest are .35 px apart, sheer ones .45 (`ROOM`, `VEIL`). The middle of a face counts as well as its corners | `Fit.adapt`, `Fit.within` | Blotches of the skirt in a veil |
| Below the bend of a train the measure from above goes on, but a hem that flares up to three pixels more is let out in full | `Fit.adapt` | The underskirt came through every narrower hem in jags. This was the largest fault of all |
| All skirts of a mixture lean with the body by the same measure | `Fit.hung` | The first gowns lean a little higher up, so the layers crossed over the knees in a crouch |
| Each layer has a number (`tier`), and bent cloth gets more room with it. An outfit by itself gets three tenths of that, and only while she sits, rides or swims | `FinestFashion.spaced`, `lap`, `giveWay`, `room` | Patches at the flank in the saddle |
| Over two raised knees a short skirt goes with the thighs, however far it stands out | `FinestFashion.follow` | A long underskirt lay on the lap of a short skirt |
| The lining of sheer cloth stays with its cloth | `Fit.pushed`, `sheer` | It was pushed back into the skirt below |
| Long panels that go all round her together are cloth, not trims | `Mesh.sewn` | The panels of `rosempress` and `emerald` rose through every overskirt in the saddle |
| A cord, a stem or a hem roll moves as one line. Its two sides are never pushed apart | `Mesh.cord`, `draped`, `giveWay` | Raised embroidery turned into flat golden bars across the lap |
| A train is unrolled away from her in every direction, and an inner skirt never crosses the axis | `Gait.Shape.unroll`, `NEAR` | The ends of the longest trains lay folded over behind the saddle |
| A necklace is let out only at the neck | `Fit.worn` | It hung free before a wide collar |
| A bodice never moves as loose cloth | `FinestFashion.emit` | Ruffles and laces slid into the bodice, or through a jacket |

The hand that rests on a lap goes up by as much as a mixture needs. If `GaitCheck` says *hands under cloth* or `HandbagCheck` says *lost* on a saddle, a layer was given more room than an outfit by itself may have.

To look at one mixture of the plan, take the three numbers from the report: *cover 0 19 7* is `look_at.py --cover 0,19,7 --act 5 --views front,right,left`.

## Hair under a hat, since 2.7

Hair and hat of different outfits did not know each other. `Fit.under` measures the wall of a deep crown (five of eight directions meet one) and presses the hair together between the head and that wall, in its order, so it comes out from under the rim. Pins, combs, flat hats and the hair a hat was made for are left alone. Never into the face or the ears.

## Hands on another figure

Higher hips lift a wide skirt under the hands. The folded hands, the hand with the fan and the hand that gathers the skirt go up as far as `Gait.Shape.clear` asks. For the first figure nothing changes. `GaitCheck -Dfigure=1-1-3 -Dlook=rosarium` is the hardest case.

## Flounces without a skirt

What is sewn to the hem of a long skirt is left out when the skirt ends above y 19 (`Composer.hems`). Otherwise it lay round the feet as a loose ring.

## Dark patches on thin cloth

Since 2.7.1. Small dark patches with straight edges on a turned-back corner, a ribbon or a skirt, each as large as one quad. Nothing was painted there and nothing lay above it.

Thin cloth has two faces with the same corners in opposite order. A quad is drawn as two triangles along the diagonal from its first corner, so the two faces were bent along different diagonals. Where the cloth is twisted, the inner face came out by more than the few hundredths of a pixel between them. `Mesh.fold` began every quad at its lowest corner while the mesh is read, so both faces have the same diagonal. No asset had to change. `GaitCheck` tests the rule. A mesh that is made in the game should go through `Mesh.fold` too if it has two faces.

Since 3.2.0 the build does this (`assetlib.bent`), because a lining made by `lined` is counted from the hem upwards and still got the other diagonal. For every quad the build looks for the face that lies less than .3 px behind it and turns its other side, and gives the whole pile the diagonal of its first quad. The game takes the corners as they come. `library_check.py` tests the rule. If such a patch appears again, first see whether the lining lies parallel to its cloth: too few rows cut through a curved hem (`tucked` in `generators/rosempress.py`).

## A slit behind

`ruffle` gathers with several waves that are not whole numbers, so a flounce from -180 to 180 degrees does not meet itself. If no bow or train covers the place, lead the last columns to the first with `winterwear.joined`.

## A lower layer comes through in one place

Pleats and gathers of different layers are made one after the other and meet by chance, so a single fold can stand higher than the hem or coat above it. `python asset-library/engine/compatibility-engine/layers.py` lays every outfit out by direction and height and lists small places where a lower layer is farthest out though the upper one covers it otherwise. With `--dents DIR` it writes recipes in which the lower asset is laid closer to the body there, fading out softly (`dents` in the recipe, `dented` in `creation-engine/asset.py`).

A mark deeper than about .6 px needs an eye. At an open edge the upper cloth folds back on itself, and a layer pressed below that edge shows the lining or the skirt instead. That is how the front of `sapphire` got a dark blue patch in 2.7.1. The tool lists such places as `look here`. After any change to press marks compare the outfit with the release before from all sides, standing and walking, not only where the fault was.

* Large places are left out, since cloth was laid that way. So are the gowns in `WOVEN`, whose folds lie through each other on purpose.
* A deep dent under the edge of a drape opens the view of its lining when the skirt lifts. `KneeCheck` finds that. Make the dent narrower and higher instead of deeper.
* Flounces that end under a panel should lie flat towards their ends (`ends` in `flounced`), as in `verdant.front`.
