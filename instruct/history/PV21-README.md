# Manhwa Wardrobe • PV2.1 Celestial Duchess

Minecraft Java 1.20.1 · Forge 47 · Client mod 6.1.1

Close Minecraft. Replace the previous Manhwa Wardrobe or Rudbeckia mod in the mods folder with Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar. Keep this developer ZIP outside the mods folder. The internal mod ID remains rudbeckia, so installing both JARs together causes a duplicate.

On a fresh login press K to wear the model, then J five times to select Penelope Eckhart in Celestial Duchess. J cycles through Violet Aristocrat, Crimson Noblewoman, Winter Duchess, Rose Princess, Emerald Heiress and Celestial Duchess. The character switches with the dress. Press K again to return to your player skin.

Celestial Duchess starts with the classic train, a swept updo with loose curls, crystal hairpin, gloves, pearl collar and star pendant. G extends the train, H tucks the curls, U removes the gloves, Y hides the pin and I removes the secondary necklace. V toggles the lace fan and B changes its pose. The wrist ribbon stays tied. N has no visible effect on this look.

Emerald Heiress starts with a loose front curl, wrist ribbons and the regular skirt. H tucks the curl back, U adds dark gloves and G extends the train. V opens the coordinating fan. B cycles its poses. N toggles the embroidered ivory capelet. It starts off. The bonnet and veil keys have no effect here.

The production inputs are [winter.json](outfits/vv2/winter.json), [rose.json](outfits/vv3/rose.json) with the VV3.2 fringe correction, [emerald.json](outfits/pe1/emerald.json) and [celestial.json](outfits/pv2/celestial.json). Both Penelope outfits use [Penelope's character profile](characters/penelope.json).



## Build from source

Unzip the complete folder. Run these commands from the folder containing wardrobe.py. Use Python 3.10 or later with NumPy and a full JDK 17 or 21 on PATH. On Windows, replace `python` with `py -3` if needed. To select a Java executable set `WARDROBE_JAVA` to its full path. No Gradle downloads or Minecraft installation are needed for the offline checks.

```shell
python -m pip install -r requirements.txt
python wardrobe.py test
python wardrobe.py build
```

The production build writes a JAR under build. Optional fitting examples use these commands.

```shell
python wardrobe.py validate examples/fit.json examples/pin.json
python wardrobe.py export examples/fit.json
python wardrobe.py build examples/fit.json examples/pin.json -o build/Fitting.jar
```

The sample build adds two test entries after Crimson. The green fitting sample exercises layered garments, a transparent fan, a cape, headwear, gloves and a veil. The pin sample exercises a local OBJ accessory and the existing fur-grip pose. Treat both as technical fixtures. Neither is a planned wardrobe release.

With no file arguments the build includes Winter Duchess, Rose Princess, Emerald Heiress and Celestial Duchess. Explicit config paths replace the default list. Include outfits/vv2/winter.json, outfits/vv3/rose.json, outfits/pe1/emerald.json and outfits/pv2/celestial.json in that order, followed by any newer entries. The CLI checks the baseline, compiles Java, packages assets, exercises each entry offline and then writes the requested file. Use a new output filename if keeping a previous build. The build folder can be discarded.

## Controls

| Key | Action |
|---|---|
| K | Toggle the cosmetic model |
| J | Cycle Original, Crimson, then registered outfits in input order |
| G | Regular or extended style |
| H | Hair variant |
| U | Glove variant on supported outfits |
| N | Stole, capelet or shoulder outerwear |
| V / B | Toggle fan or cycle its four poses |
| Y | Winter bonnet or PV2 hairpin |
| I | Rose Princess veil or PV2 star pendant |

A switch only changes the appearance when matching pieces exist. Per-outfit selections last during the session. The two legacy entries retain their original behavior.

## Where to go next

* [PROJECT.md](PROJECT.md) explains scope, build provenance and the handoff.
* [Authoring guide](docs/AUTHORING.md) covers the file format, controls, attachment axes and motion.
* [Validation](docs/VALIDATION.md) explains what was tested and what needs a game client.
* [Winter Duchess](outfits/VV2-winter.md), [Rose Princess](outfits/VV3-rose.md) [Emerald Heiress](outfits/PE1-emerald.md) and [Celestial Duchess](outfits/PV2-celestial.md) preserve the approved decisions. Selected user-supplied panels are in docs/references for private design work. The packager excludes them.
* [Fitting sample](examples/fit.json) is an editable example. [Pin](examples/pin.json) shows how to add a piece to existing shapes.
