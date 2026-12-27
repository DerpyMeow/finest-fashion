# Assets and outfits that rest

Nothing in this folder is in the game. Its asset IDs are skipped and are never given to anything else.

## The ten outfits of 2.1

Set aside with 2.2.0 on the owner's wish. They are kept as they were in 2.1.1 and were not redesigned.

| Outfit | id in the mod | Old saves get |
|---|---|---|
| The Maison Ivory | maison | The Accused Duchess |
| The Olive Promenade | olive | Rosewood Mourning |
| The Ermine Soirée | ermine | The Crimson Empress |
| The Peony Satin | peony | Nocturne Brocade |
| The Camellia Tweed | camellia | Verdant Estate |
| The Glacier Muse | glacier | Porcelain Reverie |
| The Gobelin Column | gobelin | Midnight Rosarium |
| The Chapel Satin | chapel | Porcelain Duchess |
| The Swan Vow | swan | Rosé Empress |
| The Organza Vow | organza | Porcelain Duchess |

What only they used rests with them: the faces of Vivienne, Amara and Marcelle, ten hairstyles, all three jackets, the bridal bouquets and veils, and the slender figure. What they share with the 22 approved outfits stayed in `asset-storage`, for example the face and hair of Seraphina that the Peony Satin wore.

## Where things are

| Path | Contents |
|---|---|
| `assets/<group>/<type>/<id>` | The assets, in the same form as in `asset-storage` |
| `preset-data/<id>.json` | What each outfit wore, with switches, character and names of both hairstyles |
| `../other/assembly/<id>.json` | How its mesh file and picture were put together. From this and the assets the files of 2.1.1 can be made again |
| `creation-engine/` | Generators, recipes and characters. The active engine still finds them, so `asset.py reproduce` works on these assets too |
| `tests/` | ModernCheck and ObsidianCheck |

The slender figure (1-1-2) has no mesh. It is a map in `source/src/main/java/dev/finestfashion/Stature.java` that carries clothes from the classic figure onto it. The code stays in the mod and does nothing, because no outfit asks for it. The habits of the ten (close skirts, heels, hosiery) stay in `Couturier.java` and `Wardrobe.java` for the same reason.

The archived Obsidian Couture of Anok has been out of the game since long before the library. Its recipe and generators are here too. It has no asset IDs, because it was never taken apart. Do not bring Anok back without the owner's word.

## Bringing an outfit back

Only when the owner asks for it.

1. Move its folder contents back: for each ID in `preset-data/<id>.json` that the registry calls unintegrated, `python asset-library/engine/creation-engine/asset.py restore <ID>`.
2. Move `preset-data/<id>.json` to `other/preset-data` and add the id to `other/wardrobe-order.json`.
3. Remove its line from `other/retired.json`. Saved looks that were replaced meanwhile stay replaced.
4. Move its test back and build.
