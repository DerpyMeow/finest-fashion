# Developer guide

## Only the finished JAR

`Download Finest Fashion.bat` in the main folder updates a Git clone (`git fetch origin`, then a fast-forward of the current branch to origin/<branch>) and fetches the newest GitHub release into latest-jar. It never merges, rebases, stashes or switches branches. If the pull replaces the file itself, the new one is started and goes on. If the pull is not possible, the JAR is still fetched, the window stays open and the exit code is 1. It builds nothing. It takes the file `Finest-Fashion.jar` of the newest full release, so a release must carry the JAR under that name. Drafts and pre-releases are not offered. The SHA-256 that GitHub reports is compared before anything is replaced.

## Building

You need

* Python 3.10 or newer, 64 bit, with NumPy 1.26 or 2. NumPy is the only package. `asset-library\engine\other-engine\setup.bat` puts it into a .venv beside it.
* a Java development kit 17. A kit of version 21 works as well, because everything is compiled for Java 17.

From the main folder in PowerShell, one at a time:

```powershell
.\asset-library\engine\other-engine\setup.bat
```

```powershell
.\asset-library\engine\other-engine\.venv\Scripts\python.exe .\source\build.py
```

```powershell
.\asset-library\engine\other-engine\.venv\Scripts\python.exe .\asset-library\engine\other-engine\wardrobe.py test
```

The build reads the asset library, compiles, runs every check, compares with an installed Forge if there is one and publishes to latest-jar. If anything fails, the JAR in latest-jar stays as it was. `--quick` leaves out the long checks, which a release needs. LookCheck also needs an installed Minecraft 1.20.1. If Java resolves to a runtime without a compiler, set `$env:WARDROBE_JAVA = 'C:\path\to\jdk\bin\java.exe'`. The JAR lands in source/build/libs and latest-jar. No command edits the mods folder.

## Where things are

| Folder | Contents |
|---|---|
| source/src/main | Active Java and fixed resources |
| source/extracted | Frozen copy of the original release. Never compile from it |
| asset-library | Every asset and preset with its history, the generators, tests and tools. Start with its README.md |
| instruct | Guides. Start with INDEX.md and history/current-state.md |
| build-log | One entry per build, numbered per agent |
| latest-jar | The one current JAR, built or downloaded. Not in Git |
| reference | Reference art. Active images go in latest |
| other | Archives, older releases and history |

Older releases can be recovered with other/legacy/releases/recover.py. The archives contain third-party art kept for private reference. Review rights before sharing or publishing the repository.

## Build ownership

All shipped classes come from the Java files in src/main/java/dev/finestfashion. Java 17 class version 61 is emitted. Names like m_115326_ and f_... are runtime mapping names. Keep these and the mod ID stable for the present workflow. Do not move test doubles under production sources.

**Supported route** from the repository root, using a Python with NumPy installed

```sh
python source/build.py
```

1. asset-library/engine/compatibility-engine/library_check.py looks at every asset: files, versions, limits, registry.
2. asset-library/engine/other-engine/assemble.py puts the approved assets together. `other/assembly` says for each outfit which panel comes where in its BIN and PNG, so these files are the same as in 2.1.1. It also writes the catalog of the mod: presets, asset IDs, names, heirs of retired pieces and fitting rules. Nothing is generated from recipes here. Only the room, armor metals and wood are painted by the creation engine.
3. other-engine/wardrobe.py compiles the Java sources against compatibility-engine/tests/api.jar, which only names the parts of the game that the mod uses, and the test sources against working stand-ins in tests/stubs. Compilation runs through jdk.compiler. No network or Minecraft installation is used here. Meshes and pictures are stored in a smaller, lossless form (generators/pack.py). The compiler works while the assets are put together.
   **Only what has changed is made anew.** `other-engine/shelf.py` keeps every finished, compressed file of the JAR in the folder for temporary files, together with the SHA-256 of all it was made from: asset files, plans and the Python behind them. Dates do not count. The whole library is read and compared before every build, and the finished JAR is read back and checked against the same sums. `shop.py` gives the jobs out to the processor cores. The folder `finest-fashion-shelf` may be deleted at any time, then the next build makes everything anew and the result is the same to the last byte. **Whoever lets a job in assemble.py open another file has to `note` it there**, otherwise a change to that file goes unseen. The build stops if a file it depends on is changed while it runs.
4. A temporary JAR runs through the checks in compatibility-engine/tests, as many side by side as there are processors less four, or fewer while other programs need the memory. Nothing is kept from an earlier run: every check runs every time. Each says when it is done, how long it took and what it found, and at the end all failures are named together. The longest run first, by the times of the last run, so none is left alone at the end. Each look has its own share of the walking and the armor check. The many shares run in a Java with one processor, the first share of each long check and the checks of loading and drawing in a normal one. `--quick` keeps only those that take seconds. `wardrobe.py check NAME --jar X.jar` runs single ones. The publisher then validates version and catalog, stages a copy beside latest-jar and replaces Finest-Fashion.jar in one step. Any other JAR in that folder is moved to other/previous-jars, never deleted.
5. Before publishing, forge_check.py compiles the sources against the Forge 47 libraries of the local Minecraft installation, which it only reads, and requires identical classes. It exists because a JAR once passed every offline check and crashed in the game.
6. Install the resulting JAR manually. The extracted tree is an immutable export-day snapshot. It is intentionally not refreshed after builds.

**Optional Gradle bridge.** With a local Gradle supporting the base plugin and tasks.register, run `gradle -p source build` from the root. It delegates to the same Python publisher via assemble → jar. Use `-PffPython=FULL_PATH_TO_PYTHON` if needed. If Gradle stands still before the first task, add `--no-watch-fs`: on one computer it hung while it listed the drives. A wrapper, ForgeGradle dependencies and live client launch are not included. Clean removes source/build, not latest-jar.

**Native development migration.** In a separate branch, confirm the exact Forge 47.x version installed on the target PC. Record it, generate a matching wrapper and map SRG members and render signatures to the chosen development names. Compile against real Forge, Minecraft and JOML. Keep fixture APIs off that classpath. Generate assets into a build directory before processResources and package them once. Publish only the production-mapped artifact after successful checks. Inspect the resulting manifest and event subscribers. Compare resources against the golden release. Test the installed mod and both player skin variants. Keep the offline route until parity is demonstrated. No Forge patch version was guessed here.

**Version changes** touch mods.toml, build.gradle, VERSION in build.py and the number in the FinestFashion constructor. If the package or mod ID is migrated, account for annotation IDs, resource domains, language keys, class filters, stub tests, anchors and all lookup paths together.
