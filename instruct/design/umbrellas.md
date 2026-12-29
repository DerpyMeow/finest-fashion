# Umbrellas and whatever else a hand holds

Type 8-4. The first is 8-4-1, the Ivory Lace Parasol (`generators/parasol.py`, `outfits/ga1/parasol.json`). `Parasol.java` carries it, `UmbrellaCheck` tests it. No preset has one, and the check fails if that changes.

## The asset

The grip is the origin and the tip points up, so y is negative towards the canopy. All lengths are model pixels.

| Panel | Contents |
|---|---|
| `stick` | Shaft, handle, finial, bow. Always drawn |
| `open` | Canopy, lace, ribs, struts, opened |
| `closed` | The same meshes folded along the shaft |
| `tie` | The ribbon round the folded cloth. Only when it is closed |

`open` and `closed` must have the same points in the same order. The game leads every point on an arc round the crown from one to the other. If the numbers differ it changes at half way instead. The first parasol: crown at −17, finial to −18.6, handle to +3, radius 9 (9.6 with the frill), depth 3.6, ten ribs, 14,424 quads of which about half are drawn at a time.

Every cloth is a material of its own (canopy, lace, frill, ribbon, handle, metal), because each needs its own dye. A shared sheet with four quarters is dyed as one.

**Another umbrella needs no Java.** Make the four panels with the bone `umbrella`, approve it, and it stands beside the first in the salon. The mod measures crown, radius and depth from the mesh.

Since 3.0 there are ten more and new versions of these three: [the pieces of 3.0](collection-3.0.md).

`generators/umbrellas.py` has two more, 8-4-2 Midnight Pagoda Umbrella (eight ribs, upturned tips) and 8-4-3 Wisteria Oiled-Paper Umbrella (twelve bamboo ribs). Each describes one place on its cloth, `cloth(phi, s, shut, off)`, and everything sewn to it uses that. So open and closed have the same points by construction.

## How it is carried

Saved as the component `umbrella` and `"parasol":{"carry":"shoulder|overhead|closed","hand":"auto|left|right"}` (names as in `Look.SHADES` and `Look.ARMS`). A look without it has none, so older looks need no change.

* **Over the shoulder** is the usual way: the hand before the chest, the shaft back over the shoulder, the canopy behind it.
* **Above the head**: the hand beside the face, the shaft upright. Under a tall hat the hand holds it further down the handle.
* **Closed**: from a hanging arm, forward and down. It never goes deeper than the floor and is held further out beside a wide skirt.

`Parasol.place` keeps it clear. It knows the outermost points of head, hair, hat, collar and shoulders (`Hull`, 96 directions, once for each outfit) and leans the umbrella away until none lies in the canopy or on the shaft. It gives way within three ticks and returns slowly. Without that memory it jumped by six pixels at every step beside a swinging skirt.

## Who has the hand

1. Items of the game.
2. An open fan.
3. The umbrella. With *the free one* it takes the hand opposite to the fan, else the left. A chosen hand that is busy is changed for the other.
4. A handbag. It hangs on the other arm, or in the crook of the elbow.

A muff, a bouquet or a fur held together needs both hands, so the umbrella waits. It is also put away to swim, climb and glide, for 50 ticks after a blow or while something is used, and closed also to ride. It folds first, then goes, and returns in the opposite order. In first person it is not drawn, so the hands before the camera stay as they were.

## What the fit measures (3.0)

* `Parasol.Cut.low` is the real lower edge of the open umbrella for every pixel of distance from the stick. Fringe, lace and tassels hang lower than the dome that the ribs describe, and used to reach into tall hair.
* The head counts as a block, not only with its corners. A narrow dome can reach in between them (`Parasol.solid`).
* A closed umbrella is held by its real length, so a long tip does not go into the ground.
* `UmbrellaCheck` takes `-Dkind=a8_4_6` for one umbrella and names the point that touches. Run each kind by itself at the same time. The whole check in one process takes far longer.

## Lessons

* The palm is found with `wrist(...)` like the fan's. The umbrella is placed after both arms are posed, never before.
* Floor and skirt are measured in the frame of the feet, head and shoulders in that of the body. In a crouch the two are four pixels apart.
* `holds` and `clasps` of bag and umbrella are read together through `Avatar.holds` and `Avatar.clasps`. A third thing for the hand belongs there too.
