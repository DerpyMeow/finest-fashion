# Lace and fabric rendering

Choose the physical effect before choosing alpha. On gloves use opaque tonal embroidery. For a fan reserve opacity for ribs, border and stitching. On Rose's veil use an airy sheet. For Penelope's shoulder lace preserve enough backing to distinguish the wrap from the scenery.

Emerald.lace_tile maps three scallops across the material. A radial coordinate defines the flower, an angular cosine defines petals and negative spaces, and two crossing cosine fields form the net. The backing around .6–.74 contrasts with cutwork near .046. Restore thread opacity using the maximum of stitch and backing. Add a small displaced darker copy of the stitches for relief. Start by editing the flower or scallop spacing, keeping the border continuous at the seam.

Rose.veil uses one fluted grid with a narrow tube around three edges. Sample the pearl and gold border from that grid. Stacking nearly coplanar transparent copies leads to sorting artifacts. If a material turns a solid part translucent, check the entire tile's alpha, including unused corners. If the look works only with shaders, compare the unshaded silhouette, material value contrast and normals before increasing gloss or adding geometry.

For damask reuse winter.damask, which draws mirrored tapered strokes and paired leaves. Use the mask as a tonal perturbation on a larger fabric field. Keep pattern density low on compressed folds. Compose trim with independently sampled UVs when the motif must stay upright.
