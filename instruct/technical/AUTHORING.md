# Authoring a wardrobe entry

Start with a copy of examples/fit.json. Work in a separate directory per look. Paths to OBJ files are relative to the JSON. The first productive test is a single accessory over the inherited model. Then replace one garment area at a time and check the silhouette from multiple angles.

## Data model

The top-level `id` and every piece ID use lowercase ASCII letters, numbers and underscores, starting with a letter, up to 40 characters. Keep IDs stable between builds. A piece can yield many meshes. They are batched by surface type per piece. The same ID in a different outfit is permitted.

| Field | Meaning |
|---|---|
| materials | Named material recipes |
| tile | Per-material resolution of 128, 256 or 512, default 256 |
| pieces | Ordered objects with id, kind, material, bone or anchor, and pattern arguments |
| defaults | Active switches on first use |
| replace | Slots whose inherited geometry is removed |
| profiles / anchors | Optional additions or overrides for the named presets |
| surfaces | Optional fabric per material name for the lighting, for example {"cloth": "velvet"}. See atelier-rendering.md |
| fur_grip | True selects the built-in Crimson fur wrap and its two-hand grip when outer is active |
| budget | Maximum visible generated quads over switch combinations, default 65,000, upper limit 250,000. Inherited meshes are separate |
| notes | Optional design comments |

Positions are in Minecraft model pixels. Sixteen pixels make a block. Y points down, front is negative Z. The neck is near Y 0, the head top near -8, waist near 9.4 and floor near 24. Positive X is the wearer's left. The base rig supplies the default face and blink unless a character profile replaces them. Use the original pose stream or in-game checks for final placement.

A named anchor expands to a bone and an XYZ origin from presets/anchors.json. Geometry is built locally, then resized by `resize` (scalar or three positive values), rotated around the model Y axis by `yaw` in degrees, and translated by the anchor plus `offset`. A pattern's optional `origin` is local. Do not apply the same position in both fields. Use a direct bone for model-space coordinates.

| Bone | Runtime behavior |
|---|---|
| head | Follows head. Good for pinned roots, hair flowers and hats |
| body | Follows torso. Use a moving profile for capes and hanging ribbons |
| left / right | Sleeve and hand skinning about the existing elbow pivots |
| skirt / overskirt | Gather, turn, train motion, crouch and weighted follow-through |
| fringe / hair | Head attachment with configurable transition into freely moving ends |
| boots | One centered leg and shoe, duplicated by the walking renderer |
| fan / handle | Angular folding surface and rigid handle in hand space |

Without replacement, panels are drawn over the native Crimson base. Use `replace` for complete replacement geometry. To hide the native overskirt or free hair entirely include its slot in replace without adding pieces for that slot. A head replacement must provide its own scalp covering. H off restores original hair in the head, fringe and hair slots. Put `"require":["hair"]` on hairstyle-specific meshes to avoid drawing them over that fallback. Unconditional headwear remains visible. Pass hair in defaults for a generated hairstyle. Control headwear and veil independently.

Pieces can specify `require` and `exclude` arrays of any of `grand`, `hair`, `gloves`, `outer`, `hat`, `veil`. Every required switch must be on and every excluded switch off. Use two complementary variants for toggled replacements. The compiler validates all 64 combinations. An ordinary cape should require outer with fur_grip false. The original lace behavior is retained in Outfit I. A custom draped wrap can use the body attachment. Setting fur_grip true specifically reuses the original dark fur geometry and grip animation. Custom patterns do not acquire arbitrary hand-contact points automatically.

## Example piece

```json
{
  "id": "pendant",
  "kind": "gem",
  "anchor": "sternum",
  "offset": [0, 0.2, -0.12],
  "material": "stone",
  "size": [0.25, 0.42, 0.16]
}
```

Add a material named stone with kind gem and a hex color. This is a piece inside the pieces array. Inspect examples/pin.json for a complete minimal entry.

## Pattern families

| Family | Inputs and conventions |
|---|---|
| gown, underskirt, panel, cape, cloak, coat, jacket, bodice, corset, sleeve, glove, boot, collar, hat, bonnet, ruffle | Lathed `profile` rows [y, xRadius, zRadius] in order. Use `arc` degrees, `scale`, `flare`, `pleats`, `depth`, `train`, `asymmetry`, `scallops`, `scallop`, `neck`, `lift`, `segments` and `rows`. The front center is 0 degrees. Positive lift increases Y. Keep the lowest hem above the floor. For multiple layers use separate pieces with different profiles and motion |
| hem and fur trim | Set `hem` or `fur` to a second material on a lathed piece. Shape with hem_depth, hem_waves, trim_width and density. Bonnet trim follows front edges too |
| puff, cuff, bell_sleeve | Sleeve sections around an arm anchor. Use start, length, radius, fullness, folds and optional hem |
| lock, hair, strand, curl, bangs, braid, cord | Supply `points` along the path. Adjust radius, samples, sides, twist in radians, width, taper. Curls and braids use turns and amplitude. Bangs use count and spacing. Compose a half-updo from pinned upper paths and flowing lower locks |
| chain, ribbon | Supply points. Chain samples set the link count. Ribbon width and twist control its cross section |
| fur, stole, boa | Supply points, radius, density and seed for a swept pile and overlapping tufts |
| veil, drape, sash | Supply a spine of points from top to bottom and set width, spread, pleats, depth, scallop, segments and rows |
| pearl, gem, earring, brooch, beads, necklace | Origin and size or points and count. Faceted gems and smooth beads share a base primitive |
| flower, rose, cluster | Origin or points, radius, petals, layers, center material, count. Petals are curved meshes |
| bow | Origin, width, height and depth. Add separate ribbon pieces for animated tails |
| fan | Assign to fan and include fan in replace. Define a ribs material, panels, length and inner radius. Use one fan per active state. A translucent leaf and its ribs share an alpha pass. Inherit the handle or replace it with one opaque mesh. Handle replacement requires fan replacement |
| template | Extract slot from VV1.4 Crimson and assign one new material. Preserves geometry and local tile coordinates. This intentionally collapses the old multi-material palette |
| obj | Local UTF-8 file with v, vt and f records, positive one-based indices and UVs. Use triangles or quads with one material per piece. OBJ imports use model-space pixels. Flat normals are computed per face. No MTL or rig import |

Template slots are 1 hair cap, 2 torso, 3 and 4 gloved arms, 5 and 8 skirt layers, 6 and 7 hair, 9 and 10 bare arms, 12 leg, 13 and 14 long skirt, 15 earrings, 16 fan, 17 handle, 18 fur, and 19–22 alternate hair pieces. Template 18 as a generic panel loses its bespoke weight channels. Use the fur_grip switch to keep them.

## Materials and movement

Recipes accept kind, color, seed, accent, embroidery (0–1), opacity (0–1) and grain (0–5). Use #RRGGBB. Available finishes are silk, satin, velvet, brocade, fur, lace, organza, gold, silver, gem, pearl, skin, hair and linen. The atlas holds up to 64 tiles with edge padding. Shading is texture-based. Metal and fabric highlights are baked into the atlas. No shader pack is required.

Each motion preset is [mass, stiffness, damping retention, flexibility, flutter]. The spring updates on client ticks. Its acceleration uses stiffness divided by mass, while damping retention multiplies prior velocity. Larger retention gives a longer settling time. Set motion to a preset name and span to [pinnedY, freeY] measured after placement. The weight ramps smoothly between them. Use fixed for rigid body jewelry, wool for heavy capes, silk or train for skirts, hair for loose strands, and organza or ribbon for lighter hanging pieces. Group adjacent sections that must behave identically under the same settings. Arms, footwear, the folding fan and the built-in wrap use dedicated animation instead of general springs.

## Export and packaging

The export command writes a diagnostic OBJ, MTL, atlas and packed binary per input. The OBJ shows all authored pieces together, including mutually exclusive variants. Hide groups by ID to isolate them. It excludes inherited geometry and runtime deformation. Character profiles export their own portraits. Its axes are converted to Y-up and positive Z front. Undo those two sign changes before importing an exported OBJ.

The runtime reads a build-time list under assets/finest_fashion/wardrobe. Each RW01 file stores a big-endian header, flags, then attachment, visibility, motion and triangle-compatible quad data per panel. Each vertex holds XYZ in blocks, UV and a normal. Indices are unsigned 16-bit. Split a panel before 65,536 vertices. Entries load on first selection and are cached until the world session changes. Generated options have no menu or persistent settings yet.

## Winter Duchess

The winter pattern family is defined in generators/winter.py. Each piece uses kind winter and a part from the parts dictionary in that module. The parts refer to named materials in outfits/vv2/winter.json. The vv_scroll, vv_snow, vv_damask, vv_blonde, vv_ermine and vv_fan recipes use color and optional seed and accent values. The generator caches the ornamental repeat at build time.

The skirt has separate regular and trained cuts. The two back hair lengths are mutually exclusive. The outer switch selects the shorter waves to reveal the paired bows. Both wave pieces require hair because the alternate style already supplies its own locks. The renderer tucks the inherited crown under the bonnet only when winter headwear is active. Keep the winter ID stable for this adjustment. The cape stays on the shoulders during sprinting and leaves the hands available to lift the skirt.

## Rose Princess

The rose pattern family lives in generators/rose.py. The garment uses a single skirt panel for both tiers of each cut so the underskirt follows the outer hem during a lift. The ribbon tails move on the overskirt attachment. Keep both front cuts aligned with the base curve used by tails. The train extends only the rear. The full-body panel guides the shape, while the extended train and tonal embroidery are design interpretations.

The raised hair sections use the existing head base. The spray stays enabled for either hair choice. Its veil has an opaque edge and translucent cloth, both driven by the tulle profile. Avoid stacking several transparent panels together. The fan uses a separate transparent material and the established opening mechanism.

When adding a new entry, keep all six existing JSON inputs in cycle order and update the default list in wardrobe.py. Run tests/WinterWardrobeTest.java, tests/RoseCheck.java, tests/PenelopeCheck.java, tests/CelestialCheck.java, tests/AccusedCheck.java and tests/ObsidianCheck.java through the production build. The original baseline remains unchanged.

## VV3.1 fabric details

The reusable functions in generators/couture.py depend only on NumPy and the core geometry helpers. The ermine function follows the supplied trim path with a rippled undercoat and gently arched patches. It uses the existing fur material and the same shoulder, head or arm attachment as the source piece. It takes 12 quads per tuft in addition to the undercoat. Use a fixed seed for stable builds.

The silk_fold helper returns a band and a sampled edge for piping. The gathered_puff helper interpolates a profile of height and two radii, concentrating folds near the ends. The satin_loop helper returns one mirrored bow loop and its rim. Knot and streamer placement stays in rose.py. The corset tile supplies the embroidery for both the bodice and lower sleeves.

## Reusing Penelope

Add the top-level field `"character": "penelope"` to use characters/penelope.json. The generator inserts the portrait, scalp, bangs, curls and both versions of the front lock. Leave face, head, hair and fringe replacement to the profile. Attach new pins and earrings to head. H selects between the two sets of front locks. The back waves stay in both.

The character reserves five tiles. Provide eleven distinct clothing materials to complete the 4 × 4 atlas. Tile 0 holds the open portrait and tile 15 holds the blink. The renderer advances both UV coordinates by 0.75 for the blink. Keep the face opaque. Reuse the body rig and anchor coordinates in emerald.json. The PenelopeCheck test verifies that rendered vertices stay on the correct atlas through hairstyle changes.

## PE1.1 patterns

The Penelope profile uses two hair tiles. The freed tile at index 4 now holds the capelet fabric. With emerald.json as a starting point, keep the atlas order stable. Hair strips use penelope.lock with a transported width axis, a changing radius, flattening and a final twist. The roots share the same off-center part. Keep the upper portion of the wave rigid when adjusting motion spans.

Use the emerald pattern named capelet with bone capelet and required flag outer. The mesh appears on N. The runtime samples upper sleeves and pins the center to the body. It binds outer vertices by their horizontal distance from the neck. The clasp and edge cord use opaque materials. The cloth uses em_shawl, including three lace repeats across each of the four patches per side. Keep the orientation of the stitch pattern consistent across the seam. The stole grip remains disabled for this short wrap.

The cascade part takes a train length in model pixels. It uses the same shape function as the emerald overskirt. Keep the same train value on the matching over and cascade pieces. To change fullness, edit the depth of the folds before adjusting the attachment edges.

## Court updo and celestial panels

The optional hairstyle field names a JSON file under characters. A hairstyle replaces the profile's hair pieces while preserving its portrait, blink, motion profiles and slot masks. The court variant expects Penelope's materials. Its comb and earrings are separate outfit pieces.

The celestial family uses a seeded 4 × 4 texture atlas. Each dress tier uses the silhouette function to keep the star inlays on the same surface and train path as the cloth. Keep each pair of star and fabric panels on matching bones, spans, motion profiles and visibility masks. The independent back godet uses turned hems in pale satin. The longer cut only extends behind the wearer.

The two high bits of the panel slot encode optional effects. A zero value preserves earlier asset files. The twinkle effect (128) accepts solid four-quad stars on body, skirt and overskirt. It varies the light floor and vertex tint without adding a particle system. The streamer effect (64) uses an arm attachment, beginning at wrist height 9.78 in model coordinates. The strip inherits the hand pose there, then drapes under gravity with spring motion. These effects require the PV2 runtime.


### PV2.1 hair and stitch details

Use `"hairstyle": "court"` with Penelope to select the sculpted updo. The hair recipe can override the existing berry and wine tiles. It keeps their atlas positions. The loose and tucked curls use the same head envelope and separate motion spans from the nape. Keep the face support and ear positions fixed when editing the guides in generators/court.py.

The velvet tile holds the damask and glove lace side by side. Use embroidery(mesh) on the bodice and embroidery(mesh, True) on the glove before attaching it to the arm. Glove UVs run from height 4.71 to 11.94. Keep the base glove texture intact for the shoes and satin edging. The skirt and inlays still use the PV2 materials and motions.
