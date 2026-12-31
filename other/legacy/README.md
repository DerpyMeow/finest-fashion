# Historical recovery vault

The root ZIP contains a deduplicated store of 35 exact earlier JAR and ZIP files of this mod. The 15 Ronova JARs were taken out on 2026-12-31 at the request of the owner. The catalog stores ordered byte ranges and SHA-256 hashes. Each pack holds compressed ZIP entry streams and headers reused across releases. Keep the whole releases directory together. No external downloader or original machine is needed.

From this folder, list names, check every stored file in memory or restore one exact copy with standard Python.

```powershell
python releases/recover.py
python releases/recover.py --check
python releases/recover.py Manhwa-Wardrobe-Generator-PV2.1.zip Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar
```

Restored files appear in releases/restored. Existing copies are protected. Historical JARs are for recovery and comparison. Never place the whole archive in mods. The scripts of the Ronova mod left work/ the same day. work/opt/stubs keeps only the test stand-ins that the first Rudbeckia scripts read.

work/ preserves earlier authored source, generation scripts, text fragments, mesh JSON and diagnostic notes. development/ has surviving QA and packaging helpers. Old scripts can assume earlier working directories, intermediate binaries, shell tools and additional Python packages such as SciPy and Pillow. Their ad hoc pipelines are not supported build commands. Some patch scripts modify files at import time. Read them as implementation history. Work on copies outside the repo if testing them. The live generator in library/ and Java under source/ supersede them. No claim is made that every transient edit, video preview, test cache or historical tool environment was recovered.
