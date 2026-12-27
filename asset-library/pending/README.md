# Work in progress

`asset.py new` and `asset.py edit` put assets in `pending-assets`, in the same folders as in `asset-storage`. `preset.py new` puts presets in `pending-outfit-presets`. Approval moves them out. Nothing in here is ever part of a release.

Inside the folder of an asset lies `work`: `asset.obj`, `asset.mtl`, `panels.json` and the pictures. Change those and read them back with `asset.py import ID`.
