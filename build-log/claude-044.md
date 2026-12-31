# claude / 044

2026-12-31T10:02:30.794132+00:00 UTC

Status — private release v3.4.5, published without the release checks because the owner asked for it

## Request and approved scope

Winter Duchess wears *Long curls* of Violet Aristocrat first and *Curls under a hat* of The Rose Couturiere second. The entry in the mod list says only "High quality fashion designing mod" and links to the CurseForge page of the owner. The mod says All Rights Reserved. The license file leaves the repository without a new one for now. The owner asked for the JAR alone, without build tests and without a test in the game.


## Starting revision and references

3.4.4, commit 87325db8.


## Design decisions and tradeoffs

* No new asset and no new version. `winter` lends `1-3-1` from the file of `rose` (where the long curls of Violet Aristocrat lie) and `1-3-12` from `couturiere`.
* `1-3-12` is the first hairstyle of its lender and the second one here. Until now a loan had to keep its place. `Composer.lent` finds the place at the lender, for `Composer.style`, `Look.asset` and the list in the salon. `preset.py wear` allows it for hair only.
* The second hairstyle of The Rose Couturiere shows with her hat. Winter Duchess keeps it with and without her bonnet, because it goes by her own hairstyle switch.
* `1-3-3`, her winter waves, stays in the salon as a single asset.
* Saved looks: a look with a name of its own, or with dyed hair, keeps the hair it had (`Look.keepWinter`, mark `since` 45). The preset itself takes the new hair. Pieces taken from `winter` go to `a1_3_3` or `violet`.


## Files and reusable components

`Composer.java`, `Look.java`, `Salon.java`, `mods.toml`, `preset.py`, `other/preset-data/winter.json`, `source/build.py` (version), README (license line gone), `LICENSE` removed.


## Validation commands and results

`wardrobe.py build --unchecked`: built. The archive is whole and says 3.4.5. One still picture (`look_at.py`) of `winter` with the first hairstyle, the second, and the second without the bonnet, front and back: both hairstyles are right. **Not run:** every release check and the game. `WinterWardrobeTest` still counts the panels of her old hair and may need new numbers.


## Output name and SHA-256

`latest-jar/3.4.5-untested/Finest-Fashion.jar`, 345860981 bytes, `f2dec6716b87af9485173ce937a8723eee0c75d57fcdeab9076f304775b1ffba`. `latest-jar/Finest-Fashion.jar` is still the completely checked 3.4.3.


## Limitations and next task

* Open from 3.4.4: the long hair of `tealmedallion` can jump beside her cape.
* Saved looks with her old hair were not tried out.
* Found by reading, not changed: the hair list of the salon sends the second hairstyle of The Rose Couturiere and four others to the card of Crimson Noblewoman, who wears other hair since 3.2.
* The repository has no license file until the owner chooses one.
