# Finest Fashion 2.1.0: ledger and reference notes

Authority: the owner's document "Good & Bad With Finest Fashion 2.0.0 + New Changes" (P, bullets in reading order) leads. The supplemental text (S, by section) clarifies it. State: `[ ]` open, `[~]` in work, `[x]` done with its proof named. Nothing is `[x]` without a check or a look at the real game.

## Ledger

### Keep
- [x] K1 Editor, three keys (O, J, K), armor system, mannequins, wardrobe, saved looks, import and export stay as good as in 2.0.0 (P good stuff, S1). **Proof:** AtelierCheck, LookCheck (saving, reading, damaged input), TimberCheck, ArmorCheck. Salon, saving, import page and two players on one LAN world in the real game.
- [x] K2 No physical clothing items, no gameplay change, no comprehensive horse work, no change of the BAT (S1, S10, S13). **Proof:** No item, no gameplay code. LookCheck and HandbagCheck. BAT untouched.

### A. Defects of 2.0.0
- [x] A1 Rotation page: pictures, plain selection, order, removal, active marks (P, S2). **Proof:** Rotation cards with pictures, order, removal and the active mark, seen in the salon.
- [x] A2 Face plate stands off the head when seen from the side (P, S3). Seen on Nocturne with Rudbeckia's face: a skin-colored sheet about 0.6 px in front of the head, with a gap at the cheek and under the hair. **Proof:** The plate follows the head and is closed at the edge. Side views of all faces in the game.
- [x] A3 Hairs do not all fit without help (P, S4). Seen: Isolde's long curls without hat leave a comb-like fringe edge and stand away at one temple. **Proof:** Every style closes the head (`salonstyles.py`, `coiffure.py`). HairCheck: hair buried in cloth 0.00 to 0.02 % after fitting.
- [x] A4 Armor sits awkwardly on some models (P, S5). Seen on Nocturne: shoulder shells behind the sleeve stole, the lace collar pierces the shoulders, hair crosses the arms, fan stands away from the hand. **Proof:** `Armory` measures the worn gown. ArmorCheck, and views of all outfits in the game.
- [x] A5 Gaps between plates from behind and above (P, S5). Seen on Verdant: no back plate below the helmet, nothing between shoulder shell and vambrace, lace sleeve sticks out square, skirt plates missing at the back. **Proof:** Back plates, shoulder joints, tassets at the back. ArmorCheck measures cover.
- [x] A6 Many slight overlaps (P, S4). Seen on Nocturne with fan and armor. **Proof:** KneeCheck (legs, linings, cloth turned over), HairCheck, GaitCheck, and views from four sides.
- [x] A7 Runway run (P, S10). Seen on the Empress in the air: arms stiff and square, shoulders shrugged, neck hidden, body not leaning. **Proof:** New runway run. GaitCheck, sequences in the game.
- [x] A8 Graceful walk (P, S10). Seen on Ruby: arms hang out stiffly at both sides, hands closed blocks. **Proof:** New graceful walk with resting hands. GaitCheck, sequences in the game.
- [x] A9 Salon larger and more detailed, stylist who walks to racks and moves things (P, S7, S8). **Proof:** `salon.py`, `racks.py`, `Stylist`. Seen in the game in all four lights.
- [x] A10 Skin color flickers back to the original at intervals (P, S3). **Proof:** One color per look, kept while pictures reload. Watched over reloads and changes in the game.
- [x] A11 Eyes on dark skin: pale rims below the eyes (P, S3). **Proof:** Lids and lower rims are drawn for the chosen skin. Darkest and lightest skin seen on every face.

### B. New foundations and features
- [x] B1 Body instead of two leg posts under the skirt: neck, shoulders, torso, hips, legs, feet, arms (P legsbody, S3). **Proof:** `figure.py`, `Body`. Every outfit with covers off, ArmCheck.
- [x] B2 Quality of every one of the 22 outfits raised, new tier is the default (P new1 new2, S6). Seen: Verdant's back is a smooth balloon with holes and a floating peplum; Reverie's bustle is a plain shiny balloon with a jagged seam to the bodice. **Proof:** `finish.py` for all, `renewal.py` for the two oldest. Seen front, back and close on all 22.
- [x] B3 The block head never shows under the hair (P hairheadfix, S3). Seen: tan scalp and ragged intersections at the parting of a crown style. **Proof:** Scalp under every style. Crown views in the game.
- [x] B4 Elytra clear of body, hair, trains in every combination (P, S10). **Proof:** `Gait.Shape.fold`. Views on the ground and in the air, with trains and long hair.
- [x] B5 Swimming, flying, jumping more natural (P, S10). **Proof:** `stream` for trains, new poses. KneeCheck and GaitCheck play swim, glide, leap.
- [x] B6 Riding without overlap, sidesaddle on by default and switchable (P horse, S10). Seen: Reverie's skirt is a disk through the horse. **Proof:** `saddle`, `leg`, `hug`, `unroll`. KneeCheck: at most 1.1 % of the cloth turned over in the saddle, was 5 to 48 %. All 22 wide gowns seen on a horse from the hip, front and behind.
- [x] B7 Low lag, vanilla and shaders, F5, 8 to 20 mannequins, no growth of memory (P, S13). **Proof:** Measured, see the build log.
- [x] B8 First person hand close to the vanilla hand, in the colors of outfit, skin and glove (P, S9). **Proof:** ArmCheck: 1,024 views of the same arm as in third person.
- [x] B9 Third person hands with five fingers, gloves, grips for fans and bags (P handref fanref, S9). **Proof:** Five fingers, nails, gloves with matching wrists. Views with fans, bags and tools.
- [x] B10 Outfit notice as a decorated toast with a picture (P, S2). **Proof:** `Notice`, seen in the game.
- [x] B11 All movements work with all outfits and mixtures (P, S10). **Proof:** GaitCheck and KneeCheck over every outfit, LookCheck over 2,042 mixtures. Mixtures are far more than can be looked at, a sample was seen in the game.
- [x] B12 Measure to Fit: basic on selection, thorough on the button, deterministic, locks, per-axis position, rotation and size, reset, kept per look (S4). **Proof:** LookCheck: same look, same fit; locks and limits. Used in the salon with a handbag.
- [x] B13 Photography mode with own poses, returns to the former state (S7). **Proof:** Used in the salon, returns to the former state.
- [x] B14 Mirror, real or blurred polished metal (S7). **Proof:** Mirror with a switch, seen in the salon.
- [x] B15 Stylist: own assembled look, walks, picks, measures, different acts for dress, hair, accessory, armor; interruptible; can be switched off (S8). **Proof:** Odette walks, fetches and measures. Quick changes and sending her away tried in the salon.
- [x] B16 Shoes as a category, heels change stance only (S9). **Proof:** Shoes page, `Couturier.HEELS`. KneeCheck with flat shoes and boots.
- [x] B17 Nails: color and matte, glossy, pearl. Stockings and tights of their own (S9). **Proof:** Nails and hosiery pages, seen in the game.
- [x] B18 Movement per look, restrained idle variety, fan variants, fitted-gown run, combat overrides and returns, stairs if feasible (S10). **Proof:** Movement page per look. GaitCheck plays walk, run, turns, stairs, idle gestures, fight and return.
- [x] B19 Filters Couture, Evening, Bridal (S11). **Proof:** Filters Couture, Evening, Bridal seen in the salon.

### C. Ten outfits, only after A and B pass
- [x] C1 .. C10, notes below. **Proof:** maison, olive, ermine, peony, camellia, glacier, gobelin, chapel, swan, organza. ModernCheck (settings, movements, budget, floor), KneeCheck from four sides in every movement, HairCheck, ArmorCheck, GaitCheck, and views in the game standing, walking, running, on a horse, seated, swimming and gliding
### D. Five handbags, only after C passes
- [x] D1 .. D5, notes below. **Proof:** HandbagCheck (every bag on every outfit, never in a preset), five bags in all ways to carry seen in the game, a second player sees them; category of their own, never in a preset, strap length, carrying places, hand switching, swing as an option with vanilla damage (S12)
### E. Release
- [x] E1 Full review of both documents
- [x] E2 Generator and library, notes, README, version 2.1.0, `Finest-Fashion.jar`
- [x] E3 Commit and push main, private release, BAT fetches it

## Outfit references

People in the pictures are only a source for clothes, hair shape and color. No likeness is copied. Marks of real houses are replaced.

1. **Ivory tweed suit.** Cropped collarless jacket ending above the waist, open, square shoulders, long straight sleeves slightly wide at the cuff. Cream boucle with pale glitter threads. Braided gold-cream cord round neck, front edges and pocket flaps, two breast flaps with a gold button. Under it a boned corset top in the same tweed with vertical braided cords and a pointed peplum hem over the hips. Mini skirt, straight, two gold buttons near the hem. Belt of round gold medallions on the hip with a large bow or flower clasp at her left, two chains swagged below. Long pearl and gold bead chain, small red drop pendant on a fine chain. Baker boy cap in the same tweed with gold cord over the peak. Long dark brown loose waves.
2. **Olive suit with pearl blouse.** Cropped collarless olive wool-satin jacket, strong square shoulders, row of covered buttons down one front, gold and cream flower embroidery on the shoulders and above the cuffs. Cream openwork blouse: wide double ruffled collar, chiffon under-ruffle, chiffon bow with long tails at the breast, ruffled peplum hem in points, chiffon cuffs showing from the sleeves. Many pearl strands from choker to breast, one drop. Mini skirt of the same olive cloth with a yoke, asymmetric wrapped hem, small pleat at the side. Sheer brown tights with scattered pearls. Black hair, low loose bun, long face strands. (The cream bag is not one of the five.)
3. **Pearl and fur gown.** Off-shoulder band of white fur, separate long fur sleeves in puffed rings, wider at the wrist, white gloves. Sheer nude-ivory corset with vertical bones and about ten strands of large pearls fanning from her left breast and side to the right waist, dense at the left. Diagonal waist line, lower at her right. Skirt of soft white fur with a high slit at her left leg, tulle lining falling from the slit, wide train. Two-row pearl choker with a drop. Pointed ivory satin heels with a small bow. Dark brown shoulder-length blown-out waves.
4. **Pink satin mermaid** (4, 4.2). Strapless dusty pink satin, straight draped neckline folds, waist seam, ruched folds over belly and hips, princess seams, tight to the knees, then a wide flare with a long round train and a gathered drape from the back of the hip. Net of crystals from a jeweled high collar over the shoulders to the neckline. Pink fur stole round the shoulders, open in front. Long satin opera gloves, gathered. Chandelier earrings. Black curly high updo with side fringe. The crystal bow bag may be hinted by a bracelet at most: bags are never in a preset.
5. **Blue check suit.** Boucle check of sky blue and white with fine pink threads. Collarless jacket to the hip bone, strong shoulders, white braid with a black inner line round neck, fronts, pockets and cuffs, two breast pockets, sleeves to below the elbow. White knit top with V neck, black satin bow with a white camellia at the breast. High pencil skirt to the knee, white and black trim at waist and hem, side slit. Three swagged chain belts of gold with black leather woven in, a gold emblem (own emblem), one end hanging at her left hip. White short gloves, pearl drop earrings. Auburn-brown bob turned out at the ends. White and black pumps.
6. **Sea glass gown** (6, 6.2). Halter of white scroll lace crossing the breast to a high collar, silver lace cups with sapphires, open back with chains. Fitted bodice in blue-green vertical stripes to the hip, silver ornament down the center front as a long pendant chain of lozenges. Panels of pale aqua in the middle, darker teal and blue waterfall ruffles from the hips, overskirt open in front, train of many narrow pleated tulle gores shading from aqua to deep blue. Pearl swags and star drops all over the back, tasselled ruffles at the hips. Fingerless striped lace gloves from above the elbow to the hand. Long pale pink fur boa over the elbows with pearl lattice. Blonde low chignon with side parting, star earrings.
7. **Mauve velvet flower gown.** Sweetheart bodice on beaded straps, rose-mauve net covered with raised velvet flowers in burgundy, plum, teal, gold with crystals and gold scrolls. Column skirt to the floor with embroidery thick at bodice, hips and hem, sparse at the thighs. On both hips large gathered taffeta panniers that fall in swags to a train on either side, open in front, embroidered at the lower edge. Crystal drop earrings. Short platinum set waves.
8. **Satin and lace bridal.** Strapless ivory satin corset with vertical bones, draped cowl over the top with a scalloped lace edge above, draped swag at the hip line ending in a huge flat bow at the back whose loops show at both sides. Column skirt of beaded, sequinned lace with small ribbon bows, ragged lace hem. Satin overskirt from the hips with stiff rolled edges, open in front, long train. Lace cuffs from elbow to hand with small bows. Two-tier tulle veil from the crown to the hips. Straight strawberry blonde hair, center parting, behind the shoulders. Pearl cluster earrings. Bouquet to match.
9. **Petal and crystal bridal.** Sweetheart bodice and flared trumpet skirt of silver-white tulle with dense beadwork: scrolls, long drops, medallions near the hem, scalloped border. Slim off-shoulder beaded sleeves. A huge stole of white organza petals and feathers worn on the upper arms, going over into a long petal train behind. Mannequin in the picture, so hair is ours: a soft low roll with petals.
10. **Pearl berry bridal.** Illusion neckline with scattered crystals, one off-shoulder draped tulle sleeve, bodice of beads with a crossed tulle sash. Straight nude-rose lace column in front, thick with crystals and clusters of white berries. Full organza overskirt open in front, clusters and silver swirls along its edges, very long round train with sparse clusters. Beaded long sleeves or gloves. Platinum bob turned out at the ends with a dark jeweled hairband. Pearl drop earrings.

## Handbag references

Each gets a house of its own, with its own name, emblem and hardware.

1. **Burgundy quilt.** Caviar-grain leather, diamond quilting with stitches, flap over a boxy body, tongue with turn lock, double chain with leather woven in through four eyelets. Gold.
2. **Beaded garden.** Long flap bag, sea-green sequin ground, rows of cream bugle-bead rosettes with pink centers, pink lattice border on the flap, grey satin piping, silver lock on a tongue, dark chain with grey leather.
3. **Black bow.** Puffy quilted lambskin gathered to a middle band so that the bag is a bow, emblem in gold on the band, two short tapered leather handles, fine long gold chain with black leather.
4. **Cream tweed quilt.** Wool boucle with gold sequin threads, soft diamond quilting, flap, tongue in tweed, gold double chain with gold leather, gold eyelets.
5. **Rose crystal tote.** Tall trapeze tote covered in pink crystals, white crystal roses at the lower corners, small red and white flowers, two butterflies. Smooth pink leather handles, side gussets, straps across the front to a gold turn lock with plates, padlock and leather key bell on a cord.
