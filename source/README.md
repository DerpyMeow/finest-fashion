# Developer guide

## Setup on Windows

Use Python 3.10 or newer and a full JDK, 17 or newer. The mod targets Java 17. From the repository root in PowerShell, run these one at a time and stop if one fails.

```powershell
.\library\setup.bat
.\library\.venv\Scripts\python.exe .\source\build.py
.\library\.venv\Scripts\python.exe .\library\wardrobe.py test
```

Setup creates a local venv and installs NumPy. Only setup needs a download. If Java resolves to a runtime without a compiler, set `$env:WARDROBE_JAVA = 'C:\path\to\jdk\bin\java.exe'`. The JAR lands in source/build/libs and latest-jar. No command edits the mods folder.

## Where things are

| Folder | Contents |
|---|---|
| source/src/main | Active Java and fixed resources, including the first two outfits |
| source/extracted | Frozen copy of the original release. Never compile from it |
| library | Python generator, outfit recipes and tests |
| instruct | Guides. Start with INDEX.md and history/current-state.md |
| build-log | One entry per build, numbered per agent |
| latest-jar | The one current build, replaced on success |
| reference | Reference art. Active images go in latest |
| other | Archives, older releases and history |

Older releases can be recovered with other/legacy/releases/recover.py. The archives contain third-party art kept for private reference. Review rights before sharing or publishing the repository.

## Build ownership

All shipped classes come from the Java files in src/main/java/dev/finestfashion. Java 17 class version 61 is emitted. Names like m_115326_ and f_... are runtime mapping names. Keep these and the mod ID stable for the present workflow. Do not move test doubles under production sources.

**Supported route** from the repository root, using a Python with NumPy installed

```sh
python source/build.py
```

1. library/wardrobe.py checks the digest of library/baseline/Rudbeckia-VV1.4-Forge-1.20.1.jar. The generator uses that JAR for template meshes and regression streams. Keep it even though the new packager reads fixed assets directly from src/main/resources.
2. The default list generates winter, rose, emerald, celestial, accused, empress, couturiere, sapphire, porcelain and rosempress, then the ten CW1 looks (reverie, rosarium, nocturne, verdant, mourning, woodland, burgundy, sovereign, frost, blossom), then compiles the active Java sources with the signatures in library/tests/stubs and the test sources. Compilation runs through jdk.compiler. No network or Minecraft installation is used here.
3. The packager writes resources plus catalog index and generated BIN/PNG pairs. It also writes surfaces.txt, the fabric of every atlas cell. It selects the FinestFashion, Wardrobe, Menu, Couture, Atelier, Loom, Shade, Weave, Hands and Keep class families only. Meshes and pictures are stored in a smaller, lossless form (library/generators/pack.py) so the JAR stays under GitHub's 100 MB limit. If adding a new top-level Java class, update the allowlist in wardrobe.py and check the class list. Generated wardrobe files do not belong in src/main/resources.
4. A temporary JAR runs through WardrobeCheck, WinterWardrobeTest, RoseCheck, PenelopeCheck, CelestialCheck, AccusedCheck, EmpressCheck, CouturiereCheck, GalaCheck (one run for each TO1 and CW1 look), MenuCheck, KeepCheck (two starts), ArmCheck and AtelierCheck (four runs). The archived obsidian recipe adds ObsidianCheck when it is built by path: `python library/wardrobe.py build outfits/av1/obsidian.json -o build/obsidian.jar`. The versioned JAR goes to build/libs. The publisher validates the name and catalog, stages a copy beside latest-jar and atomically replaces Finest-Fashion-Atelier.jar on this branch. Another JAR there is removed only if other/atelier-baseline holds the same bytes. Do not store backups in that folder.
5. Before publishing, library/forge_check.py compiles the sources against the Forge 47 libraries of the local Minecraft installation, which it only reads, and requires identical classes. It exists because a JAR once passed every offline check and crashed in the game.
6. Install the resulting JAR manually. The extracted tree is an immutable export-day snapshot. It is intentionally not refreshed after builds.

**Optional Gradle bridge.** With a local Gradle supporting the base plugin and tasks.register, run `gradle -p source build` from the root. It delegates to the same Python publisher via assemble → jar. Use `-PffPython=FULL_PATH_TO_PYTHON` if needed. The Gradle script has not been executed here. A wrapper, ForgeGradle dependencies and live client launch are not included. Clean removes source/build, not latest-jar.

**Native development migration.** In a separate branch, confirm the exact Forge 47.x version installed on the target PC. Record it, generate a matching wrapper and map SRG members and render signatures to the chosen development names. Compile against real Forge, Minecraft and JOML. Keep fixture APIs off that classpath. Generate assets into a build directory before processResources and package them once. Publish only the production-mapped artifact after successful checks. Inspect the resulting manifest and event subscribers. Compare resources against the golden release. Test the installed mod and both player skin variants. Keep the offline route until parity is demonstrated. No Forge patch version was guessed here.

**Version changes** touch mods.toml, build.gradle and the filename in build.py. If the package or mod ID is migrated, account for annotation IDs, resource domains, language keys, class filters, stub tests, anchors and all lookup paths together.
