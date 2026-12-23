# Finest Fashion
**Seven outfits · two characters · Forge 47 · Minecraft Java 1.20.1 · client-side 6.1.1**

This private development kit continues Manhwa Wardrobe PV2.1 under the name Finest Fashion. The model is optional, uses the Minecraft player rig and adds clothing, portraits, accessories and fabric movement. Gameplay and combat are outside this project's scope.

## Start on Windows

1. Extract into a short path such as C:\Projects. The ZIP has one top folder, `finest-fashion`. For an existing Git clone, copy **the contents of that folder**, including dotfiles, into the clone. Keep its .git and LICENSE. This export deliberately supplies neither. Merge any pre-existing README or ignore rules if needed. Keep the archive elsewhere as a backup.
2. **To play now**, close Minecraft, remove any earlier Manhwa Wardrobe or Rudbeckia JAR from that instance's mods directory and put only `latest-jar/Finest-Fashion.jar` there. The mod ID is `finest_fashion`. Builds before this rename used `rudbeckia`. No Python or developer setup is needed to use the JAR.
3. **To develop**, open the repository root with Claude Code or Codex. Use Python 3.12 and a full JDK 21 on PATH to match the export host. The target is Java 17. Python 3.10+ and a JDK 17 are also intended to work. In PowerShell from this root run the following commands individually. Stop if a step fails.

```powershell
.\library\setup.bat
.\library\.venv\Scripts\python.exe .\source\build.py
.\library\.venv\Scripts\python.exe .\library\wardrobe.py test
```

Setup creates a local venv and installs NumPy. Only setup needs the package download. No need to activate the venv. If Java resolves to a runtime without a compiler, set `$env:WARDROBE_JAVA = 'C:\path\to\jdk\bin\java.exe'`. Build checks run before publication. The two JAR copies land in source/build/libs and latest-jar. The latter is reserved for a single JAR. Move unrelated files elsewhere first. A game process may lock an installed file. No command edits the mods directory.

## When switching agents

Start with AGENTS.md and instruct/history/current-state.md. The first useful local task is in instruct/workflow/first-session.md. A conventional ForgeGradle workspace is optional. The supplied build already compiles Java and assembles the mod. No decompilation is needed. The Gradle bridge is untested and has no wrapper or runClient task. See source/README.md.

| Where | What to edit |
|---|---|
| source/src/main | Active Java and fixed resources, including two legacy outfits |
| source/extracted | Frozen, expanded copy of the complete renamed JAR. Never compile from this tree |
| library | Active Python generator, templates, anchors, recipes, Java fixtures and tests |
| instruct | Start with INDEX.md. Follow the design, technical, history and workflow guides |
| build-log | One new Markdown entry per generation, with separate counters per agent |
| latest-jar | One installable build, replaced on success |
| reference | Archived art and tests indexed in index.csv. Place active inputs in latest |
| other | Verified archive recovery, historical scripts, transcript import and validation |

## Controls and roster

Press **O** for the basic wardrobe menu, or use the keys. Press **K** to equip. Each **J** advances one step. From a new session the order is Violet Aristocrat → Crimson Noblewoman → Winter Duchess → Rose Princess → Emerald Heiress → Celestial Duchess → The Accused Duchess → Violet. The first four are Rudbeckia, the last three Penelope. K returns to the normal model. G changes skirt styling, H hair, U gloves, N outerwear (on The Accused Duchess, the decorative wrist rope), V fan visibility, B fan pose, Y headwear, I veil or pendant. Availability depends on the outfit. Changes are session-local. See library/outfits and instruct/history for design context.

## Preservation and limits

The supplied JAR was built and tested against local API fixtures. Its classes, models, textures and catalog match PV2.1. Only mods.toml and the English controls labels changed. Live Minecraft, shaders, FPS, Windows and Gradle need local verification. The overhead neck/shoulder gap was fixed later. No cosmetic fixes were mixed into the export.

Original PV2.1, previous kits and predecessor builds are recoverable with other/legacy/releases/recover.py. The history is a curated record with selected direct excerpts. It does not claim to reproduce every chat turn. See other/conversation-archive. The repo does not contain a Git license supplied by the owner. Keep the existing one. The embedded mod metadata retains its original license field. The archive contains third-party art and legacy files for private reference. Review rights before sharing or publishing. Do not upload the repository as part of setup.
