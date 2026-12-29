# From an idea to a preset

A preset is a list of asset IDs. It has no geometry of its own. `P` stands for `python asset-library/engine/other-engine/preset.py`.

1. The owner and ChatGPT look at the references. ChatGPT reads [INVENTORY.md](../INVENTORY.md) and decides which approved assets fit and which are missing.
2. Every missing asset goes through the [asset pipeline](asset-pipeline.md) up to step 7. It may stay in `pending` meanwhile.
3. Begin the preset. It starts dressed like an approved one, so face, shoes and skin are never missing.

   ```
   P new "Moonlit Heiress" --like rose
   P wear moonlitheiress 5-2-57:day 5-2-58:grand 4-1-6:bare 4-1-7:gloved 2-1-12
   P bare moonlitheiress veil drapery
   P set moonlitheiress mood=night defaults=34 "hair=Loose curls,Low knot"
   ```

   Forms after the colon: `day`, `grand`, `bare`, `gloved`, `style1`, `style0`. Without one the asset is worn always.
   `defaults` adds the switches that are on at first: 1 grand, 2 first hairstyle, 4 gloves, 8 stole and handpiece, 16 headwear, 32 jewelry, 64 fan, 128 extra.
   `mood` is court, garden, day, night, winter, couture, evening or bridal.
4. Build with `wardrobe.py build --pending --unchecked` and compare it with the references: `look_at.py moonlitheiress "moonlitheiress +grand" "moonlitheiress -hair"`.
5. If a piece sits wrong only here, use `P adjust moonlitheiress 2-1-12 --move 0 -0.3 0 --why "..."`. If it sits wrong beside one other asset, that is a rule of the asset: `asset.py fit`. A rule helps every player who combines the two, an adjustment only this preset.
6. Run `compat.py` for its new assets and the checks named in the asset pipeline.
7. The owner says yes. Approve the assets first, then `P approve moonlitheiress --note "..."`. It becomes the last preset of the wardrobe.
8. `python instruct/showcase/showcase.py moonlitheiress --presets` takes the six pictures, `P pages` writes the page again.
9. Update the README of the repository, the history and the build log, then `python source/build.py`.

A preset without gaps wears at least figure, face, hair, bodice, skirt and shoes. If the mod must know something about it, name it as a trait, `P set moonlitheiress traits="gown"`. Possible are `gown` (wide, hands rest on the hips in a run), `coat` (hands in a muff), `column` and `slender` (close skirt), `short`, `mini` (a skirt above the knee: legs walk freely, no cloth is gathered, she sits without a lap of cloth), and `trousers` (each leg of the cloth goes with the leg inside it, nothing is worn under it, and leg armor ends above the hem).

**An approved asset in another color.** A preset may name colors of its own: `"dyes": {"hair": {"0": "#8a3a22"}}` in its JSON, the place, then the number of the cloth as the salon counts it. The player sees them as the plain state of the outfit and can dye over them. So a new hair color never needs a new asset.

**An asset that several presets wear.** It is stored once. `asset-library/other/own-files.json` lists assets that were released before any preset wore them. They keep a file of their own for good, since saved looks may name them that way. After a release add its assets that no preset wears.

Handbags and umbrellas belong to no preset. They are chosen by the player.
