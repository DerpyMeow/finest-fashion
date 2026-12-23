# Historical recovery vault

The root ZIP contains a deduplicated store of 50 exact earlier JAR and ZIP files, including the predecessor Ronova work, which is outside the active cosmetic mod. The catalog stores ordered byte ranges and SHA-256 hashes. Each pack holds compressed ZIP entry streams and headers reused across releases. Keep the whole releases directory together. No external downloader or original machine is needed.

From this folder, list names, check every stored file in memory or restore one exact copy with standard Python.

```powershell
python releases/recover.py
python releases/recover.py --check
python releases/recover.py Manhwa-Wardrobe-Generator-PV2.1.zip Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar
```

Restored files appear in releases/restored. Existing copies are protected. Historical JARs are for recovery and comparison. Never place the whole archive in mods. Ronova predates this wardrobe and includes unrelated gameplay behavior. Never merge it into the cosmetic build.

work/ preserves earlier authored source, generation scripts, text fragments, mesh JSON and diagnostic notes. development/ has surviving QA and packaging helpers. Old scripts can assume earlier working directories, intermediate binaries, shell tools and additional Python packages such as SciPy and Pillow. Their ad hoc pipelines are not supported build commands. Some patch scripts modify files at import time. Read them as implementation history. Work on copies outside the repo if testing them. The live generator in library/ and Java under source/ supersede them. No claim is made that every transient edit, video preview, test cache or historical tool environment was recovered.
