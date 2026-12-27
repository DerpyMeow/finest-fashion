# The library before 2.2

This was `/library`, the workbench of Finest Fashion up to version 2.1.1. It moved here on 26 December 2026, after the asset library had taken over everything and the 22 outfits had been compared with 2.1.1. Nothing reads this folder any more. It is kept for looking things up, and nothing in it should be changed.

| Then | Now, in `asset-library` |
|---|---|
| `outfits`, `characters`, `presets`, `examples`, `generators` | `engine/creation-engine`, for the ten resting outfits and Obsidian Couture `unintegrated/creation-engine` |
| `baseline`, `components.py`, `foundation.py`, `inspect_mesh.py`, `component_index.py` | `engine/creation-engine` |
| `wardrobe.py`, `names.py`, `new_log.py`, `check_environment.py`, `setup.bat`, `names` | `engine/other-engine` |
| `tests`, `forge_check.py`, `bytecode.py` | `engine/compatibility-engine` |
| `geometry` | `reference-material/asset-creation/geometry` |
| `collection.py` | `unintegrated/creation-engine` |

The great difference: the old library baked every outfit from its recipe in each build. The new one stores finished assets and only puts them together. The recipes are kept with the assets, and `asset.py reproduce` proves that they still give the same result.

The tools here still work in place if they are needed for a comparison, for example `python wardrobe.py validate outfits/vv3/rose.json` from this folder. Do not build a release with them.
