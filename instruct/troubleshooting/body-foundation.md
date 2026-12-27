# Resolved • visible gap near shoulder and neck

See reference/penelope/celestial/foundation/image(20261222-212759).webp. Celestial's updo exposed an opening in the neck from above. It was reproduced offline by tilting the head. The chest and shoulders do meet, and no back faces or moving parts were involved. The chest skin was a lathe whose first ring at the neck was never closed, so the camera saw down through the bodice. Each upper arm ended in a pinhole for the same reason.

core.seal(mesh, columns, height, rings) closes the open first ring of a lathe with a low dome that shares the rim's positions and normals. Celestial uses it on the neck and both shoulders. The neck dome sits inside the head when it is level.

All six outfits now have closed necks. The shoulder pinholes on Celestial, Rose, Winter and Crimson are closed too. Violet and Emerald shoulders were already covered. Call seal on the neck and any open shoulder in new outfits.

Violet and Crimson are fixed meshes. asset-library/engine/creation-engine/foundation.py appends their closures to the frozen VV1.4 meshes and writes vespers.bin and crimson.bin into source/src/main/resources. Do not edit those two files by hand. Rerun the script after changing seal. wardrobe.py checks that every frozen vertex and face is still in place, and compares motion using the frozen meshes themselves.
