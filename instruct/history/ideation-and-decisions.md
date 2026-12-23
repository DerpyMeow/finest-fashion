# Design history • recovered decisions

This chronology combines the owner's visible notes, version names, surviving briefs and implemented code. Milestones group iterations when the exact per-message attribution was unavailable. It is not a verbatim transcript.

## Why a wardrobe

The predecessor explored a floating white, blue and gold celestial figure with wing structures, a crown, armor, a neutral mature face and elaborate hair. The critiques were consistent. The hairline looked like a helmet, an attempted fix overloaded the front, armor floated away from the skin and distant spectacle hid weak underlying textures. The ornate version also lagged in F5. The useful lesson for the next project was that silhouette, controlled motion and visual hierarchy matter more than dense ornament. The earlier powers experiments are archived separately. They are outside the active cosmetic mod.

The owner wanted a dark interpretation of Rudbeckia from How to Get My Husband on My Side. Initial preferences included several interchangeable dresses and silhouettes, multiple hairstyles, elaborate jewelry and handheld pieces. The highest priorities were an elegant neutral face, a Minecraft body with detailed mesh additions, purely cosmetic behavior and smooth FPS. Long sleeves and gowns signaled nobility, but panel accuracy took precedence. Instead of creating five provisional looks at once, the plan became one polished garment at a time.

## Violet Aristocrat • original through 4.2.2

The first draft had good over-shoulder hair and a working head tilt. Heavy black stones, chunky shapes and rope-like sleeve trims pushed the model toward an unwanted toy-like appearance. Feedback called for finer jewelry, softer long lace sleeves and a skirt that trails instead of looking like an inverted cup. Preserve the restraint of the original palette and its warm brown, gold and purple balance. The user reported no noticeable F5 lag.

V2 added a fan and model toggles. The accepted fan set a high bar for later work. V3 introduced the dress lift while sprinting, including the one-handed lift with fan, plus a shoulder or elbow stole. Earlier apparent levitation became a problem once the skirt lifted. The correction cycle addressed feet, the raised fan-side sleeve, hair and stole intersections, headwear and overly broad shoulders. The wrap moved toward a distinct dark purple-black lace instead of matching the dress exactly.

The owner accidentally combined the earlier Ronova model with V2. Its second rear contour suggested an overgown without copying the celestial mesh. V4 explored that silhouette. Excess lace and stretch made it less convincing up close. The revision favored a more opaque layering treatment and a controlled sprint response. A later pass added angular follow-through and fine bead or diamond decoration. Crouching exposed leg and fan-side shoulder issues, then a stationary hair problem. The final corrections were accepted. Preserve the final hair behavior rather than reintroducing the bulky first attempts.

## Crimson Noblewoman • VV1

The initially suggested dark noblewoman repeated Violet, especially with the stole. The wardrobe collection therefore moved toward a distinct maroon look. Use the darker red of the jumping reference instead of bright comic red. The owner wanted glove toggling and both lengths. The early draft felt unfinished, then the silhouette and dress became convincing. Delicate jewelry and a fan followed. The owner reported smooth play.

The wrap required its own design cycle. Aerial views worked, but a side view showed floating fabric. A light lace solution would suit Violet, while this look depended on fluffy, flowing volume. Preserve the dark color, nest the roll under the hair, join the arm contact points, allow loose ends to lag and hold the wrap while running. A fan can take one hand. The other supports the stole. Intermediate VV1.4 parts were checkpoints and the final build was approved. VV1.4 became the frozen foundation for subsequent recipes.

## Moving to procedural generation

The generator formalized repeated work into curves, surfaces, procedural textiles, a common runtime, stable slots and switch tests. The creator still interprets references and chooses cuts. Two planned designs were used to test whether that approach could produce distinct proportions. User-reported usage fell from roughly 150 percentage points over the original iterative effort to about 27 points for building the generator, 25 for Winter and 18 for the initial Rose pass. These observations describe that session only.

## Winter Duchess • VV2

The blue and ivory recap look had limited front and back evidence. The red winter alternative repeated the heavy outerwear theme. The selected look borrows the more distinctive bonnet from a different outfit and recolors it. The cape, large bow and ivory trim carry the outdoor silhouette. The indoor bodice needs its own finished structure when the cape is off. Original player feedback confirmed crouching, hair, fan and switches worked. Later feedback prompted a softer fur trim. Preserve both the outdoor and indoor reads.

## Rose Princess • VV3 through VV3.2

Separate the brief wedding glimpse and promotional art from the chapter-one rose dress. The full-body panel looks much simpler than its close-ups. The design keeps a broad skirt and adds construction where the close-ups justify it. Inconsistent loose and tied hair became a soft half-up interpretation. The transparent lace fan was singled out as particularly successful. Without shaders the look initially felt clunky, though the shader version was a favorite. Refinement addressed that impression and the winter fur. The remaining clipping bangs belonged only to Rose and were isolated. All four Rudbeckia looks were then accepted.

## Penelope Eckhart • Emerald Heiress, PE1 and PE1.1

The Villainess Turns the Hourglass was considered first. Penelope from Villains Are Destined to Die was selected for a second identity. Reuse the body rig, establish the character with a new face, hair and dramatic styling. The owner traced the tea scene by matching earrings, necklace and ruffles and identified chapter 173. The first result was well received. The remaining work was a major hair integration pass, thinner blue returns and a lace outer layer. The lace needed to be denser than Rose's veil, still partly translucent, with visible design beyond a flat white sheet. Keep the result separate from the fur system.

## Celestial Duchess • PV2 and PV2.1

The second Penelope look came from the opening panels of chapter 150, identified by the owner. The galaxy skirt and its animated highlights were approved at once. The final request was to elevate the hair, add non-canonical glove lace and give the upper dress depth without increasing glitter. PV2.1 rebuilt the high knot, temple joins, side sweep, tucked and loose curls. A directional hair texture, navy embroidered gloves, silver accents, brocade, fitted seams and a folded neckline completed the upper silhouette. The glove work shares a separate region of the velvet tile to avoid changing the shoes. The 14 skirt panels were protected in that revision.

The high hairstyle exposed an overhead gap. Its precise cause remains unconfirmed. Avoid broad edits to the approved gown. Compare reference/penelope/celestial/foundation to the previous test views. Note that the earlier tests folder predominantly shows the pre-refinement PV2 build.

## Elise and the return to understated aristocracy

The owner missed the first gown's elegance and suggested Elise for country looks. The sage-green image in reference/elise/ideation is a candidate, possibly promotional. The attractive features were warm brown botanical embroidery, a prominent front panel, ruffled edging, ivory collar, plaid bow, gathered sleeves, straw bonnet and warm blonde hair. A muted palette of chocolate, olive, taupe, ivory, antique gold and dusty plum is a proposal. Any unseen rear closure or lower skirt would be an interpretation. This is research, not an approved build.
