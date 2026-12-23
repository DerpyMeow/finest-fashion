# Release evidence

Tested with Linux, CPython 3.12.16, NumPy 2.3.5, OpenJDK 21 targeting Java 17. The complete output was compared with Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar. Both have 28 entries, including nine byte-identical classes. Only META-INF/mods.toml and assets/rudbeckia/lang/en_us.json differ. Every other member, including generated atlases and mesh binaries, matched exactly. The stage uses Minecraft and Forge test doubles. No live client, Windows setup script or Gradle command was executed here.

* release.txt records the build checks. regression.txt covers the independent framework tests.
* Run `python other/validation/verify.py --kit` at the root before modifications to check all supplied files. The command without --kit only compares the playable JAR with source/extracted. Changes after release are expected to show differences.
* Run `python other/legacy/releases/recover.py --check` to validate each historical artifact in memory.
* The extracted source snapshot includes classes for inspection. The two active Java files produce all nine of them. The Java files within library/tests or archive directories are not production source.
