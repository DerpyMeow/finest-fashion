# claude / 039

2026-12-30T07:57:36.799726+00:00 UTC

Status · closed at a stopping point. Not a release, nothing approved. The owner announced full changes to the outfit next.

## Request and approved scope

A flagship preset `carmilla`, a vampire queen begun from Scarlet Regent, worked on alone on the branch `carmilla`: figure, face, hair, gown and jewelry, a train of six to ten blocks, a regal walk, floating and a throne, side by side with the Vampire mod. On 2026-12-30 the owner asked for a closing point, because the outfit will be changed as a whole.


## Starting revision and references

446ebf02 (3.2.0). The owner's Master Specification with ten pictures and their later corrections in the chat. The pictures are private and not in the repository. The first attempt with a humanoid of its own is paused and kept in commit d80ef730.


## Design decisions and tradeoffs

* design/carmilla.md has the shape, the train, the walk and what was tried and dropped.
* **The train is a ribbon.** Only the middle of each row moves, and the rows turn. The first version moved every point of the net by itself and turned over on stairs.
* **Direction of the body.** On a living seat (a horse, an armor stand) the game draws the body the way of the seat. The train used the player's own direction and was drawn up to 50 degrees beside the world it lay on (`Actor.drawn`). Only the train uses this so far. Skirt, handbag and umbrella keep the old direction.
* **Two players.** The message that the regal walk is off made an empty entry for a player who wears nothing. It is ignored now.
* The regal walk is on key I, because the Vampire mod uses G.


## Files and reusable components

New: `Train.java`, `Regal.java`, the checks `TrainCheck` and `StepCheck` with a small world to walk in, `generators/vesper.py`, `outfits/vq1`, thirteen pending assets and the pending preset. New in the test bench: `stroke`, `regal`, `net`, `--mods`, a newer OpenGL. `source/build.py --pending` makes a trial JAR.


## Validation commands and results

@CHECKS@


## Output name and SHA-256

@JAR@


## Limitations and next task

* The outfit is not approved and will be changed as a whole. The train, the walk, floating and the throne do not depend on its shape, only on a panel named `train`.
* From behind and from afar the hair with its gold ends reads like a headdress.
* Before a throne the first rows of the train pass through the foot of the back, under and beside her.
* From in front and below, a floating train shows its lining, now deep crimson.
* Not tested: shaders, a dedicated server, use by characters of other mods. `compat.py` was not run for the thirteen assets, because they will change.
* The names of some assets still describe the first design. README.md does not mention her yet.
