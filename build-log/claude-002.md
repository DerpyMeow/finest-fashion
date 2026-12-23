# claude / 002

2026-12-23T02:25:22.854387+00:00 UTC

Status — complete

## Request and approved scope

Rename the mod ID from rudbeckia to finest_fashion everywhere it is live. No cosmetic or behavior changes.

## Starting revision and references

The claude-001 build, SHA-256 afa581b41affe560876a3366834923fb21858561c5e975f3d8a1ec61a9b49d5e.

## Design decisions and tradeoffs

* Changed the Forge ID, event subscribers, asset namespace, key binding names, language keys, packager paths and current docs.
* Kept rudbeckia in library/baseline, source/extracted, other/legacy, past logs and history notes, which are frozen records. generators/build.py, inspect_mesh.py and component_index.py still read those frozen files by their old paths.
* Kept the Java package dev.rubydress, the class name Rudbeckia and the reference/rudbeckia folders. They are not the mod ID.

## Files and reusable components

Both Java files, mods.toml, assets/finest_fashion (moved), wardrobe.py, source/build.py, existing.json, README.md, AUTHORING.md and current-state.md.

## Validation commands and results

`python source/build.py` and `python library/wardrobe.py test` passed, with 55 identical reference streams. The new JAR has the same 28 files as claude-001. Meshes and textures are byte-identical. All classes, mods.toml and en_us.json are identical once the ID text is substituted.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 1c6d387a98787804acc291ff8fe12c640639a054c385c459801e810dd4b4db7d

## Limitations and next task

Not launched in Minecraft. Custom key bindings reset once. Remove any older JAR before installing. other/validation/verify.py now reports the renamed paths as differences from export day.
