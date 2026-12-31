# Showcase: photos and films of outfits

The way pictures of Finest Fashion are made for the owner and for promotion. The owner saw the first set, the 22 original outfits of 2.1.1, on December 26, 2026 and asked that this method be kept.

**The rule:** every preview of a new or changed outfit, and all promotional material, is made with this command. Plain screenshots of a figure on grass are not shown to the owner. They are fine for looking for a fault while working.

```
python instruct/showcase/showcase.py rose                       one outfit: four photos and its turn as a film
python instruct/showcase/showcase.py rose winter --name garden   several outfits, one film
python instruct/showcase/showcase.py all --no-film              photos only (or --no-photos)
python instruct/showcase/showcase.py rose --jar some.jar        a candidate that is not in latest-jar yet
python instruct/showcase/showcase.py rose --presets             the six pictures for the asset library
python instruct/showcase/showcase.py --hair 1-3-2 1-3-46 --name hair   hairstyles alone, one film
```

One outfit takes about 40 seconds, two take 50. Results are in `reference/showcase/<name>`, which Git ignores: `photos/09_the-rose-couturiere_1-front.png` and `Finest-Fashion_<name>_360.mp4`.

With `--presets` the pictures go to `asset-library/full-outfit-presets/outfit-preset-pictures/<name>`: front, right, back, left, three-quarter and close-up, as JPEG, because these are in Git. All 22 outfits take a minute and a half. To look at one asset on another outfit use `asset-library/engine/compatibility-engine/look_at.py`. It uses the same stage without labels.

With `--hair` every hairstyle turns once in 20 seconds, with its name large and its ID small. Head and lengths fill the picture. Outfit, light, background and hair color are the same for all, and nothing is worn on the head. They come in the order of the salon.

## What the owner wants to see

* Four photos of each outfit: front, side, back, close-up. 1728 by 2160.
* One film for everything that was asked for, never one for each outfit. 1920 by 1080, 60 frames a second, no sound.
* A brisk turn: 4.5 seconds for 360 degrees.
* Text on every picture: name of the outfit, character, number, view. File names that say what is in them.
* The preset exactly as it ships. No handbag, no armor, no other pose, unless asked for.

## How it is done, and why

* **The stage is the salon** in its photography mode, in morning light, without the stylist and without pages.
* **She turns, the camera stands.** With a moving camera the mirror and a mannequin pass in front of her. The mirror shows her other side as well.
* She is turned only in the moment she is drawn. Her gait does not notice, so she takes no steps and the cloth hangs still.
* **The camera has its own clock.** Every drawn frame is a sixtieth of a second for the game, however long it takes, so the film is even. In the film the ambience is off, because candlelight and dust follow the real clock and would flicker.
* Everything is drawn at twice the size and halved on the graphics card. That smooths the edges and is about forty times faster than sending the large picture to ffmpeg.
* Photos are taken just after a blink. The film starts shortly before one, so she blinks once towards the camera. Gestures are kept away.
* Each turn is 24 frames longer than a circle. The next lady begins at the same angle, so one dissolves into the other while the turn goes on.
* Captions are cream and gold Georgia on a dark fade at the lower edge.

## Files

| File | What it does |
|---|---|
| `showcase.py` | The command. Sizes, views, speed and places of the camera are at its top. |
| `Camera.java` | A helper mod, compiled for each run. Its comment lists the script lines it knows. It never goes into the released JAR. |
| `Label.java` | Captions on photos and film. |
| `Film.java` | Joins the turns, with dissolves and captions, in several parts at once. |

Names and characters come from the presets of the asset library, so a new preset is known as soon as it exists.

It needs Windows, Minecraft 1.20.1 with Forge 47.4.0 installed, a JDK 17, and an ffmpeg with libopenh264. Krita brings one, which is found by itself. The game runs hidden in a temporary folder with a world of its own. The owner's game, worlds and mods are only read.

## When something goes wrong

* `Camera.java` calls the salon by name: `Salon.open`, `choose`, `pictures`, `now`, `figure`, `Look.preset`, `Figure.ready`, `yaw`, `oldYaw`, `avatar`, the fields of `View`, and `Taste.stylist` and `ambience`. If one is renamed, the command stops and names it.
* Two games at once need about 7 GB of graphics memory. Use `--games 1` on a smaller card or beside a running game.
* The overlay filter of Krita's ffmpeg ignores transparency. That is why the captions are blended in Java.
* A very tall hat or a longer train: change `VIEWS` or `STAGE` a little. The label needs the lowest tenth of the picture.
* Look at the result before giving it away: all photos on one sheet, and frames from every turn and one dissolve.
