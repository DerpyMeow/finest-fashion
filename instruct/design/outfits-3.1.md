# The seventeen outfits of 3.1

Each answers one picture of the owner's set of 2026-12-29, by number. A picture gave the cut, the layers, the colors and the kind of cloth. Not taken: people, faces, characters of games, logos, and the exact print of any house. All ornament is drawn by our own generators. No face is new: seventeen approved faces that nobody wore yet have an outfit now, with dyes for the hair where the picture asked for them.

| No. | Preset | Lady | What the picture gave | What is our own |
|---|---|---|---|---|
| 1 | `pearlregalia` | Beatrice | black crinkled robe over ivory and gold, petal ruff, hanging sleeves, pearl clasps | ruff of needle lace petals in two rows, brocade bands, cap with pearl pins |
| 2 | `antiquetaffeta` | Elena | rose lace yoke, striped corset, crumpled dark taffeta sleeves, sheer dark skirt over bronze | scrollwork, pattern of the yoke |
| 3 | `ravenrosette` | Katya | nude corset caged in black bands, taffeta puffs, rosettes at the shoulders, wire on the head | scrollwork below the puffs, coil headpiece |
| 4 | `winecascade` | Inez | violet corset, wine apron in deep cowls between ragged scarves, crushed gloves | spray of rolled roses, dark cord with a bell |
| 5 | `houndstoothatelier` | Josephine | wide checked trousers, cropped jacket, red hat, gloves with red palms | the check itself, drawn anew |
| 6 | `rosesoiree` | Freya | close pink dress under rows of cut feathers, crystal, ruched hips, chiffon train | order of the crystal scrolls |
| 7 | `evergreenwinterball` | Noor | green velvet, ivory lace tiers, champagne swags, pearls, roses, round bonnet | gold snowflakes, embroidered front, halo |
| 8 | `crimsonoperarobe` | Maeve | crimson robe with balloon sleeves and dark fur over an embroidered ivory gown, tall crown | poppy embroidery, lattice crown |
| 9 | `violetpolonaise` | Mei | purple and black brocade over black lace, ruffled side drapes, crushed apron | figure of the brocade, jet |
| 10 | `cameltartan` | Adaeze | short tartan skirt, camel jacket, tall boots | a sett of our own |
| 11 | `gildedmeadow` | Lucia | golden gown under tulle with mauve blossoms, airy sleeves, band across the brow | the plants |
| 12 | `moonwatersatin` | Zuri | ice-blue halter gathered to a brooch, beads on the arms, pinned drape behind | brooch |
| 13 | `tealmedallion` | Leila | teal cape lined in gold, beaded collar, plaited front, round openwork at the hem | knots, coins, scrolls |
| 14 | `sunsetcascade` | Odette | half orange, half pink, short in front and long behind, ruffled edge | twisted sash |
| 15 | `midnightarcade` | Hana | black tiers, architecture in gold, tulle fans, pale flowers, wide lace hat | the arcade, built from columns and arches |
| 16 | `glacialprocession` | Celeste | powder-blue satin, silver fur, sapphires down every edge, hood | girdle, snow stars |
| 17 | `royalmasquerade` | Priya | royal blue velvet in gold lace over ivory and yellow, fan ruff, mask, small tiara | filigree of mask and tiara |

## How they are made

`generators/season.py` is the shared kit of this season, one generator module per outfit builds on it. Worth knowing for the next gown:

* `Layers(G, grand)` keeps every sheet of a skirt and lays the next one over it: `base`, `robe`, `panel`, `swag`, `cowl` (deep round folds between two points), `pouf` (cloth laid in pleats at the waist that fans out over a hip).
* `truesize` lays a woven pattern at its real size on a folded sheet. Without it the texture follows the light of the folds.
* `merged` joins the pieces of one cloth and turns every piece so that its faces look where its normals do. Jewels are mirrored orbs, so set stones always go through it.
* `strung` is a string of beads as one turned cord, a tenth of the weight of single pearls.
* `edgelace`, `furedge`, `along_hem`, `across`: borders that lie on a sheet and follow its hem or its open edge.
* `frilled`: a gathered strip along any line in any direction. `fan` in `midnightarcade.py` is a pleated disc of tulle.
* `mantle`: a sleeve that hangs from the shoulder to the knee, on the bone `capelet`. Java lets its lower half swing free of the arm (`Part.hangs`).
* One mesh holds at most 65,535 points. Split a rich overskirt into two pieces, as `evergreen` does with its tiers.
* Collars that stand behind the head are named in `Ruff.STANDING`, or the hair goes through them when she looks up.
* A full gown that lies close over the thighs needs the trait `narrow` (`preset.py set PRESET "traits=gown narrow"`). In water and in the air its front is then let out over the knees. Give the front of every new gown at least 3.4 pixels at 12.4 and 4.1 at 15, or the knees touch it while she sits down.
* Under an open robe the inner gown must follow the robe at the back. Where the innermost skirt falls straight down and the robe stands far off, the robe folds over itself on a horse.
* Two halves that meet behind must overlap by a few degrees (`violetpolonaise`). Ending both at 180 leaves a dark slit.
* A bodice that ends in a cord needs a narrow sheet from the cord to the skirt, or one looks in from below.
* A mask goes on the bone `face`. Pieces on `head` are lifted onto the hair.
