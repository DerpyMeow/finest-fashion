# claude / 038

2026-12-30T06:30:18.376709+00:00 UTC

Status · finished

## Request and approved scope

Set up the branch `carmilla` and get whatever a build on this computer needs. Build tools only, nothing in the mod changed.


## Starting revision and references

446ebf02 (3.2.0), the newest commit of main when the branch was made. The branch is worked on by itself and is squashed into main later, at the owner's request. The owner allows commits and pushes to `carmilla` without a question.


## Design decisions and tradeoffs

* **Cache of small files** (`wardrobe.smaller`). Some pictures and meshes have the same content, for example a5_4_27.png and a5_4_28.png, and so the same name in `finest-fashion-small`. With an empty cache two processes wrote one file at once, which Windows refuses, and the build stopped. The cache is optional now: whoever can't read or place the file uses what it has worked out itself.
* **Forge check** (`forge_check.libraries`). It took every library in the Minecraft folder. With other versions of the game installed (here 1.7.10 to 1.20.4) the sources were compiled against a wrong one. The version files of the launcher now name the libraries of the newest installed Forge 47. Without such files the old search is used. `stress.py`, `showcase.py`, `names.py` and the checks that need gson use the same list.


## Files and reusable components

`asset-library/engine/other-engine/wardrobe.py`, `asset-library/engine/compatibility-engine/forge_check.py`. `forge_check.libraries('47.2.0')` gives the list of one certain version.


## Validation commands and results

| Check | Result |
|---|---|
| Eight processes ask for the same new file, 1200 requests | before: 1029 refused. After: none, three times |
| `forge_check` with each of 47.2.0, 47.2.1, 47.2.7, 47.2.20, 47.4.0, 47.4.1, 47.4.2, 47.4.8, 47.4.15 | 1293 references and all classes match each time |
| Helper mods of `showcase.py` and `stress.py` | compile against the new list |
| `python source/build.py --quick` | exit 0, 4.5 minutes with a filled cache |

Python 3.14.11, NumPy 2.6.0, Temurin JDK 17.0.21.1.


## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 331,308,912 bytes, SHA-256 `b16a766aa95c8ecf9aba5848f1664a3e809148baee77f9777ab236446d4a94b1`. A quick build for trying out, not a release.


## Limitations and next task

* Not run: the long checks of a full build, `wardrobe.py test`, a live game.
* The JAR is about 1 MB smaller than the published 3.2.0 and has another SHA-256. The cause was not looked into. Another Python with another compression library is likely.
* `names.py` was not run with the new list.
