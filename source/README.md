# Build ownership

The source of the ten shipped classes is the three Java files in src/main/java/dev/finestfashion. Java 17 class version 61 is emitted. Names like m_115326_ and f_... are runtime mapping names. Keep these and the mod ID stable for the present workflow. Do not move test doubles under production sources.

**Supported route** from the repository root, using a Python with NumPy installed

```sh
python source/build.py
```

1. library/wardrobe.py checks the digest of library/baseline/Rudbeckia-VV1.4-Forge-1.20.1.jar. The generator uses that JAR for template meshes and regression streams. Keep it even though the new packager reads fixed assets directly from src/main/resources.
2. The default list generates winter, rose, emerald and celestial, then compiles both active Java sources with the signatures in library/tests/stubs and the test sources. Compilation runs through jdk.compiler. No network or Minecraft installation is used here.
3. The packager writes resources plus catalog index and generated BIN/PNG pairs. It selects the FinestFashion, Wardrobe and Menu class families only. If adding a new top-level Java class, update the allowlist in wardrobe.py and check the class list. Generated wardrobe files do not belong in src/main/resources.
4. A temporary JAR runs through WardrobeCheck, WinterWardrobeTest, RoseCheck, PenelopeCheck and CelestialCheck. The versioned JAR goes to build/libs. The publisher validates the name and catalog, stages a copy beside latest-jar and atomically replaces Finest-Fashion.jar. Extra JARs there are removed after publication. Do not store backups in that folder.
5. Install the resulting JAR manually. The extracted tree is an immutable export-day snapshot. It is intentionally not refreshed after builds.

**Optional Gradle bridge.** With a local Gradle supporting the base plugin and tasks.register, run `gradle -p source build` from the root. It delegates to the same Python publisher via assemble → jar. Use `-PffPython=FULL_PATH_TO_PYTHON` if needed. The Gradle script has not been executed here. A wrapper, ForgeGradle dependencies and live client launch are not included. Clean removes source/build, not latest-jar.

**Native development migration.** In a separate branch, confirm the exact Forge 47.x version installed on the target PC. Record it, generate a matching wrapper and map SRG members and render signatures to the chosen development names. Compile against real Forge, Minecraft and JOML. Keep fixture APIs off that classpath. Generate assets into a build directory before processResources and package them once. Publish only the production-mapped artifact after successful checks. Inspect the resulting manifest and event subscribers. Compare resources against the golden release. Test the installed mod and both player skin variants. Keep the offline route until parity is demonstrated. No Forge patch version was guessed here.

**Version changes** touch mods.toml, build.gradle and the filename in build.py. If the package or mod ID is migrated, account for annotation IDs, resource domains, language keys, class filters, stub tests, anchors and all lookup paths together.
