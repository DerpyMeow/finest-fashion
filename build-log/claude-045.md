# claude / 045

2026-12-31T10:56:48.924368+00:00 UTC

Status — release v4.0.0 in the private repository, published without the release checks because the owner asked for it

## Request and approved scope

Release 4.0.0: only the version number changes. No development references in the README. No build tests. The owner makes the repository public later.


## Starting revision and references

3.4.5 and the license, commit 527f3a96.


## Design decisions and tradeoffs

None in the mod.


## Files and reusable components

`source/build.py` and `mods.toml` (version), README (logo from promo-assets, the sentence about tested shader packs), current-state.


## Validation commands and results

`wardrobe.py build --unchecked`: built. The archive is whole. Compared with 3.4.5 file by file: 586 files, only `META-INF/mods.toml` differs. **Not run:** the release checks and the game.


## Output name and SHA-256

`latest-jar/4.0.0/Finest-Fashion.jar`, 345860980 bytes, `e1cb6b6e8cf2fcc9e032e5cee9be9e0083d4db0ac28f91dad867d0dfa29f5465`.


## Limitations and next task

* The long hair of `tealmedallion` can jump beside her cape.
* The update notice finds nothing while the repository is private.
* Older commits still hold pictures by other people and Ronova files.
