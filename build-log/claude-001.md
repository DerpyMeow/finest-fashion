# claude / 001

2026-12-23T02:18:55 UTC

Status — complete

## Request and approved scope

Build the JAR from source and confirm it matches the owner's PV2.1 JAR. No source, outfit or control changes.

## Starting revision and references

Commit 10eac20. Compared with Manhwa-Wardrobe-PV2.1-Forge-1.20.1.jar, SHA-256 764c80e1624ca4ad3c4fd2fd8c8aeef3718a0d1c4ed1d22eceb6c15ad4e49b80. This equals the archived copy in other/legacy/releases.

## Design decisions and tradeoffs

Used the supported Python publisher. Gradle was not needed or tested. Nothing was installed. The publisher removes other JARs from latest-jar, so the supplied JAR was first copied to source/build/previous (gitignored).

## Files and reusable components

Only this log was added to the tracked tree.

## Validation commands and results

Windows 11, Python 3.10.11, NumPy 2.2.6, Temurin JDK 21.0.13 through WARDROBE_JAVA.

* `python source/build.py` passed, including the Winter, Rose, Penelope and Celestial checks.
* `python library/wardrobe.py test` passed with 55 identical reference streams.
* Both JARs hold the same 28 entries. All nine classes, all textures, the catalog and both legacy meshes are byte-identical.
* The four generated meshes have identical faces, headers, flags and motion. Some near-zero floats differ, by at most 1e-14 in normals and 2e-19 in positions. Likely cause is the NumPy or platform math library.
* mods.toml and en_us.json differ by the Finest Fashion rename. MANIFEST.MF and pack.mcmeta differ only in line endings from the Windows checkout.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — afa581b41affe560876a3366834923fb21858561c5e975f3d8a1ec61a9b49d5e

## Limitations and next task

Not launched in Minecraft. other/validation/verify.py will report the line-ending and rounding differences because it compares raw bytes. The neck gap, Gradle wrapper, menu and next outfit remain open.
