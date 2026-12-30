# Making assets fit each other

Every asset must work beside every other. Most of that happens by itself. What is left is a rule of the asset, not a special case in the code.

## What the game does by itself

When pieces come from different outfits, in this order:

1. **Rules of the library** (`specific-fittings`) and adjustments of a preset.
2. **The sliders of the player.**
3. **The automatic fit.** From the body outward each layer is let out where the one below would come through: bodice and collar, waist, ornament and necklace, jacket, underskirt, skirt, overskirt, drapery, flourish, bow, stole, ribbons. What lies on a piece that moved goes with it. A hat sits as high as the hair is full, and all the way up on a tower of hair, with its ribbon still under the chin. The tails of a bodice go under a foreign skirt. Gloves go into the sleeves of a jacket, armor is measured on what is worn.
4. **Measure to Fit**, if the player asks for it, measures every layer once more, also inside.

The specification asks for the automatic fit before the sliders. The owner decided on 26 December 2026 to keep the order as it is, because changing it would move pieces in saved looks. A player who wants a piece to stay exactly where it is locks it.

## Rules

`fittings.json` holds what the automatic fit cannot know:

```
{"beside": "1-3-18", "move": [0.4, -0.6, 0.23], "why": "The comb was made for hair that is pinned up. ..."}
```

* `beside` is an asset ID, a type such as `1-3`, or `*` for always.
* `move` in model pixels, at most 3. For arms x points outward on both sides. `size` for x, y and z, 0.6 to 1.5, from the middle of the piece. `turn` in degrees, at most 45.
* `why` is required.

```
python asset-library/engine/creation-engine/asset.py fit 2-1-3 --beside 1-3-18 --move 0.4 -0.6 0.23 --why "..."
```

A rule is taken by all presets and saved looks at once. It needs no new version of the asset. If the same rule is needed beside most assets, the asset itself is wrong. If many assets need a rule beside one, that one is wrong. If a whole kind of pairing is wrong, repair the automatic fit in `Fit.java`, as in 2.2.0, when bows and drapes sank into the overskirt they belong to.

## The tools

| Command | Answers |
|---|---|
| `compat.py ID --solve` | Does this asset work on all presets? Which rule helps? |
| `compat.py --hidden` | Does any piece vanish beside another? All pairs, about four minutes |
| `compat.py --random 300` | Do mixtures of everything hold? |
| `compat.py --cover 47 --part 1/12 --output FILE` | The same with a plan: every piece of a slot meets every piece of the others. Twelve parts, about three minutes each |
| `compat.py --rows FILE.tsv ...` | One report of all parts |
| `compat.py --plain` | Measures the presets again. After a change of approved assets or of the fit |
| `look_at.py "rose skirt=5-2-20"` | How does it look in the real game? |
| `look_at.py --random 7,42` | The same for numbers out of a report |

`compat.py` stops at a broken point or a look that cannot be made. Everything else it measures. **Share outside** says how much of the covered area shows the lower layer outside the upper one, **mean depth** how far. Pleats, lace and open fronts do that by design, so the numbers of the approved presets stand beside them. The numbers are a list of places to look at, not a verdict. **Seen from eight sides** (since 3.3) is the number to go by. The figure is drawn from eight sides in nine movements, and what is seen of an inner layer right in front of an outer one is added up in square pixels of the model. `approved-seen.json` holds what the presets show by themselves. A few square pixels are a fold, above ten it is worth a photo. An underskirt seen through a slit counts too, so look before anything is changed. **Vanished** means that less than 45 percent of a piece is still seen compared with its own preset.

## What has to be tried

| | |
|---|---|
| Neighbours | widest and narrowest skirt, high and low collar, pinned and loose hair, large hat, wide sleeves, muff |
| Movement | idle, turning, walking, running, crouching, riding, swimming |
| Switches | day and grand, both hairstyles, gloves, stole, headwear, jewelry, fan |
| Over it | armor of each kind, a handbag, a held item |
| Colors | dyed light and dark |

The tools cover all of it except what needs an eye: whether it is beautiful.

## Known limits

* A coat with an open front on a skirt of another outfit shows what is under it, including boots if no underskirt is worn.
* Wide sleeves hide long gloves, and hair hides earrings. That is right and not reported as a fault.
* The Minou Bow is mostly covered in two cases: worn across the body with The Rose Couturière while swimming, and on the shoulder with Porcelain Reverie on a horse. It was the same in 2.1.1. HandbagCheck knows both.
* Four pairs lie just below the line of 45 percent: the pinstripe waistcoat (3-4-3) beside the bodices 3-1-11 (41) and 3-1-17 (45), the emerald shoulder ribbons (3-5-1) beside 3-1-13 (43), the antique lace collar (3-2-4) beside 3-1-20 (44). The other piece is cut wider there and lies over them.
* High collars of coats on off-shoulder bodices stand free at the front. `compat.py --random` measures the bodice about half a pixel through them.
* A piece that exists only in one form is worn only with its switch. The Violet Satin Back Drape (5-4-1) belongs to the grand skirt and appears on no gown without it. It was the same in 2.1.1.
* The train of the grand Rose Princess skirt shows a narrow dark red line at the hem, seen from behind. It was the same in 2.1.1 and was left alone, because the 22 outfits were not to change. It needs a new version of 5-2-8 or its underskirt.
* An underskirt that is longer than the skirt over it, or has a train where the skirt has none, is seen below its hem. That is how it is cut.
* In a deep crouch and at the back of a saddle layers of different outfits may still touch in a narrow strip. The body bends there more than the cloth can follow.
* Combs, clips and pins were made for flat hair. Beside the full styles of 2.5 nine headpieces have fitting rules. The Reverie Flower Pins (2-1-9) belong into long loose hair: on a bob or a pinned-up style the lowest of them hang free at the neck.
* A hood holds only the front of the Rounded Cloud Afro (1-3-64). Its sides stand outside.
* A dark full underskirt such as 5-1-39 or 5-1-41 under the Rose Princess skirt shows at the hem while she crouches. It was the same in 2.4.
