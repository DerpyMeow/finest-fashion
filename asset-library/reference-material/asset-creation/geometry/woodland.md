# Woodland • component ledger

`outfits/cw1/woodland.json` · 43,998 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — gloves, hat, veil, outer, hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|crown_blonde|head|2 / 0|solid|12463|10706|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|coil|head|2 / 0|solid|2412|2060|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|framing|fringe|2 / 0|solid|480|406|[0.88, 0.214, 0.57, 0.66, 0.6, -2.6, 3.3]|
|3|plait|hair|2 / 0|solid|1674|1415|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 9.0]|
|4|hat|head|18 / 0|solid|4068|2849|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|hat_waves|head|16 / 2|solid|4068|2849|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|earrings|head|32 / 0|solid|580|198|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|shoulders|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|bodice|body|0 / 0|solid|2901|2672|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|front|body|0 / 0|solid|2067|1608|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|collar|body|0 / 0|solid|2185|1560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|back|body|0 / 0|solid|612|460|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|brooch|body|32 / 0|solid|326|132|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|left_bare|left|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|left_sleeve|left|0 / 0|solid|1675|1328|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|left_glove|left|4 / 0|solid|623|556|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|18|right_bare|right|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|19|right_sleeve|right|0 / 0|solid|1675|1328|[1, 0.3, 0.32, 0, 0, 0, 8]|
|20|right_glove|right|4 / 0|solid|623|556|[1, 0.3, 0.32, 0, 0, 0, 8]|
|21|under_day|skirt|0 / 1|solid|748|640|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|22|petticoat_day|skirt|0 / 1|solid|2050|1836|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|23|skirt_day|overskirt|0 / 1|solid|3611|3276|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|24|trimming_day|overskirt|0 / 1|solid|5544|4160|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|25|under_grand|skirt|1 / 0|solid|748|640|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|26|petticoat_grand|skirt|1 / 0|solid|2050|1836|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|27|skirt_grand|overskirt|1 / 0|solid|3611|3276|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|28|trimming_grand|overskirt|1 / 0|solid|5847|4385|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|29|muff|rope|8 / 0|solid|2289|1588|[1, 0.3, 0.32, 0, 0, 0, 8]|
|30|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|31|fan|fan|0 / 0|solid|872|529|[1, 0.3, 0.32, 0, 0, 0, 8]|
|32|handle|handle|0 / 0|solid|435|156|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `crown_blonde` → `winterwear.crown_blonde` {'bone': 'head', 'first': 'woodland', 'require': ['hair']}
* `coil` → `winterwear.lowcoil` {'bone': 'head', 'first': 'woodland', 'require': ['hair']}
* `framing` → `winterwear.framing` {'bone': 'fringe', 'first': 'woodland', 'motion': 'sidecurl', 'span': [-2.6, 3.3], 'require': ['hair']}
* `plait` → `winterwear.plait` {'bone': 'hair', 'first': 'woodland', 'motion': 'loose', 'span': [-2.6, 9.0], 'require': ['hair']}
* `hat` → `winterwear.hat` {'bone': 'head', 'first': 'woodland', 'require': ['hat', 'hair']}
* `hat_waves` → `winterwear.hat` {'bone': 'head', 'first': 'woodland', 'require': ['hat'], 'exclude': ['hair'], 'offset': [0.0, 0.3, 0.15]}
* `earrings` → `winterwear.earrings` {'bone': 'head', 'first': 'woodland', 'require': ['veil']}
* `shoulders` → `winterwear.skin` {'bone': 'body', 'first': 'woodland'}
* `bodice` → `winterwear.bodice` {'bone': 'body', 'first': 'woodland'}
* `front` → `winterwear.front` {'bone': 'body', 'first': 'woodland'}
* `collar` → `winterwear.collar` {'bone': 'body', 'first': 'woodland'}
* `back` → `winterwear.back` {'bone': 'body', 'first': 'woodland'}
* `brooch` → `winterwear.brooch` {'bone': 'body', 'first': 'woodland', 'require': ['veil']}
* `left_shoulder` → `winterwear.shoulder` {'bone': 'left', 'first': 'woodland', 'side': 1}
* `left_bare` → `winterwear.bare` {'bone': 'left', 'first': 'woodland', 'side': 1}
* `left_sleeve` → `winterwear.sleeve` {'bone': 'left', 'first': 'woodland', 'side': 1}
* `left_glove` → `winterwear.glove` {'bone': 'left', 'first': 'woodland', 'side': 1, 'require': ['gloves']}
* `right_shoulder` → `winterwear.shoulder` {'bone': 'right', 'first': 'woodland', 'side': -1}
* `right_bare` → `winterwear.bare` {'bone': 'right', 'first': 'woodland', 'side': -1}
* `right_sleeve` → `winterwear.sleeve` {'bone': 'right', 'first': 'woodland', 'side': -1}
* `right_glove` → `winterwear.glove` {'bone': 'right', 'first': 'woodland', 'side': -1, 'require': ['gloves']}
* `under_day` → `winterwear.under` {'bone': 'skirt', 'first': 'woodland', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `petticoat_day` → `winterwear.petticoat` {'bone': 'skirt', 'first': 'woodland', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `skirt_day` → `winterwear.skirt` {'bone': 'overskirt', 'first': 'woodland', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `trimming_day` → `winterwear.trimming` {'bone': 'overskirt', 'first': 'woodland', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `under_grand` → `winterwear.under` {'bone': 'skirt', 'first': 'woodland', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `petticoat_grand` → `winterwear.petticoat` {'bone': 'skirt', 'first': 'woodland', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `skirt_grand` → `winterwear.skirt` {'bone': 'overskirt', 'first': 'woodland', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `trimming_grand` → `winterwear.trimming` {'bone': 'overskirt', 'first': 'woodland', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `muff` → `winterwear.muff` {'bone': 'rope', 'first': 'woodland', 'require': ['outer']}
* `shoes` → `winterwear.shoes` {'bone': 'boots', 'first': 'woodland'}
* `fan` → `winterwear.fan` {'bone': 'fan', 'first': 'woodland'}
* `handle` → `winterwear.handle` {'bone': 'handle', 'first': 'woodland'}

## Outfit material definitions

* skin — `{'kind': 'skin', 'color': '#ffe8de'}`
* flax — `{'kind': 'rc_hair', 'color': '#f3dcae'}`
* honey — `{'kind': 'rc_hair', 'color': '#e2c08c'}`
* wool — `{'kind': 'nd_wool', 'color': '#5f5b34', 'deep': '#2e2c17', 'lit': '#97925f', 'shadow': '#1f1e10'}`
* fur — `{'kind': 'nd_fur', 'color': '#6b4730', 'deep': '#26150c', 'lit': '#b08a66'}`
* tuft — `{'kind': 'nd_tuft_vine', 'color': '#6b4730', 'deep': '#26150c', 'lit': '#b08a66'}`
* inner — `{'kind': 'nd_pinstripe', 'color': '#b98352', 'deep': '#6f4526', 'lit': '#e0b288', 'accent': '#6b4428', 'count': 22}`
* fan — `{'kind': 'at_art_fan', 'color': '#8a6a44', 'deep': '#4f3820', 'lit': '#c7a677', 'accent': '#4c4a2a', 'petal': '#d9bd8c'}`
* velvet — `{'kind': 'nd_velvet', 'color': '#4a2f1f', 'deep': '#21130b', 'lit': '#7f5a41', 'shadow': '#150b06'}`
* embroidery — `{'kind': 'nd_briar_vine', 'color': '#b08a4e', 'deep': '#5a4322', 'lit': '#dcc08a', 'accent': '#6e6a3e'}`
* cloths — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_leather', 'color': '#6a4a33', 'lit': '#a98565'}, {'kind': 'at_cloth', 'color': '#8f5f38', 'deep': '#4e301a', 'lit': '#c4966b'}, {'kind': 'at_cloth', 'color': '#35231a', 'deep': '#150c08', 'lit': '#5e4636'}, {'kind': 'at_cloth', 'color': '#7a5a36', 'deep': '#43301b', 'lit': '#b4926a'}]}`
* trims — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_plate', 'color': '#a07c44', 'deep': '#523c1c', 'lit': '#e2c38a'}, {'kind': 'at_gem', 'color': '#8a4a1e', 'lit': '#f0b77c'}, {'kind': 'at_plate', 'color': '#94652f', 'deep': '#432a10', 'lit': '#d9aa68'}, {'kind': 'at_cloth', 'color': '#8d6231', 'deep': '#4a3014', 'lit': '#c79a5f'}]}`
* petals — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_petal', 'color': '#a5743f', 'deep': '#5c3d1f', 'lit': '#d6ab74', 'accent': '#56582f'}]}`
* cuts — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_feather_vine', 'color': '#8b6238', 'deep': '#3c2714', 'lit': '#d2a873'}]}`
