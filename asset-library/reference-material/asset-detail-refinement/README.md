# Refining details

First the silhouette from ten blocks away, then the way it is worn, then edges and folds, last the painting. A finer pattern never repairs a wrong outline.

## In which order to look

1. Front, both sides, back, from above and from the ground, beside the approved asset it is compared with. `look_at.py --views front,right,back,left,quarter,close,under` does it in one picture.
2. In a walk, a turn on the spot, a run, a crouch and on a horse.
3. Close up: seams, hem, inside of openings, the place where two cloths meet.
4. Dyed white and dyed black. White shows dirt in the painting, black shows holes and wrong normals.

## What has worked

* **Folds** that are not equal: vary depth and distance by a fifth, let every third one end early. Deep folds get narrower towards the waist.
* **Gathers** begin at the seam with twice as many folds as arrive at the hem.
* **Edges** that turn over, with a lining a shade darker. A thin tube along the hem gives weight.
* **Swags** hang between two points. Set the points first, then let the cloth fall between them, deepest a little below the middle.
* **Ruffles** as a banked wave with a tight valley, not as a ring with a wavy edge.
* **Hair** as few large locks with a clear direction, then medium ones, then a few loose. Roots lie under the neighbouring lock. Parallel locks share almost the same wave.
* **Fur** as a rounded body with short directed tufts, longer at the rim. The body carries the volume.
* **Flowers** as petals that overlap in a spiral, each bent twice, on a small dark base that sits on the cloth.
* **Bows** with two loops that are open, a knot that pinches them and tails that start under the knot.
* **Metal and pearls** smaller than one thinks. A setting is seen by its shadow, not by its size.

## What has not worked

* Even repetition of folds, tiers or flowers. It looks like a machine part.
* Thin sheets without an inside, and straps that end in the air.
* Painted highlights. They stay in place while she turns.
* Closing a gap by blowing a layer up. It floats from the side. Find the place where the lower layer sticks out and bend that.
* Glow or light of its own on cloth.
* More quads against angular folds. Mostly the points of a curve are spread unevenly.
* Changing a shared function for one asset. Give the function a parameter whose default is the old behavior.

## When it is good enough

Put it beside the picture of the outfits it will stand next to, at the same size. If somebody can say which one is newer, it is not finished. The house style is restrained: one idea for each piece, quiet cloth, fine edges.

Look up symptoms in [fit and motion](../../../instruct/troubleshooting/fit-and-motion.md). The construction of single outfits is described in `instruct/design`.
