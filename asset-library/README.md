# The asset library

Everything anybody wears in Finest Fashion is an asset with its own number: a skirt, a face, a pair of gloves. This folder holds all of them, the tools that make and test them, and the guides. The JAR is built from here.

[INVENTORY.md](INVENTORY.md) lists every asset by type. The owner's specification is in [asset-library-formatting](asset-library-formatting/).

## Where to begin

| You want to | Read |
|---|---|
| design a new asset or outfit in ChatGPT | [Handoff for ChatGPT](asset-development-pipeline/handoff-for-chatgpt.md) |
| build an asset from a specification | [Asset pipeline](asset-development-pipeline/asset-pipeline.md) |
| put a preset together | [Preset pipeline](asset-development-pipeline/preset-pipeline.md) |
| know how large, where and how fine | [Creating assets](reference-material/asset-creation/README.md), [measures](reference-material/asset-creation/measures.md) |
| make a good asset better | [Refining details](reference-material/asset-detail-refinement/README.md) |
| make pieces fit each other | [Compatibility](reference-material/asset-compatibility/README.md) |
| understand IDs, files and versions | [Formatting](asset-library-formatting/README.md) |
| know what happens to saved looks | [Saved looks](reference-material/other/saved-looks.md) |

## Folders

| Folder | Contents |
|---|---|
| `asset-storage` | The approved assets, by group and type. These are in the game |
| `engine` | `creation-engine` makes assets, `compatibility-engine` tests them, `other-engine` builds the JAR and the presets |
| `reference-material` | What works, what does not, and the measures |
| `asset-library-formatting` | The specification, the format and `registry.json`, the book of all IDs |
| `full-outfit-presets` | One page and six pictures for each of the 25 presets |
| `pending` | Work in progress. Never in a release |
| `asset-development-pipeline` | The way from an idea to the game |
| `unintegrated` | What rests: the ten outfits of 2.1 with everything that was only theirs, and Obsidian Couture |
| `old-library` | The library before 2.2, for looking things up |
| `other` | What the build reads: presets as data, how the mesh files are put together, retired outfits, the migration |

## Commands

All from the root of the repository. They need Python with NumPy (`python asset-library/engine/other-engine/check_environment.py` checks the computer). Java 17 or newer is needed for tests and builds.

```
python asset-library/engine/creation-engine/asset.py list skirt
python asset-library/engine/creation-engine/asset.py info 5-2-7
python asset-library/engine/other-engine/preset.py info rose
python asset-library/engine/other-engine/wardrobe.py build --unchecked
python asset-library/engine/compatibility-engine/look_at.py "rose skirt=5-2-20 +grand"
python source/build.py
```

Every tool explains itself with `--help`.
