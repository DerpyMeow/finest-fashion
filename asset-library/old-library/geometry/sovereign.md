# Sovereign • component ledger

`outfits/cw1/sovereign.json` · 52,871 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — gloves, hat, veil, outer, hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|609|560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|fringe|head|0 / 0|solid|4500|3892|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|low_cap|head|2 / 0|solid|4786|4053|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|crown|head|0 / 2|solid|4879|4189|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|low_back|head|2 / 0|solid|2546|2187|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|low_lowroll|head|2 / 0|solid|3600|3068|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|sides|hair|0 / 2|solid|4108|3588|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 6.6]|
|7|fall|hair|0 / 2|solid|11352|9842|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 7.0]|
|8|hat|head|16 / 0|solid|3680|2727|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|earrings|head|32 / 0|solid|580|198|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|shoulders|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|bodice|body|0 / 0|solid|3681|3272|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|front|body|0 / 0|solid|2277|1732|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|collar|body|0 / 0|solid|1872|1356|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|back|body|0 / 0|solid|1048|784|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|brooch|body|32 / 0|solid|680|262|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|left_bare|left|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|18|left_sleeve|left|0 / 0|solid|2249|1808|[1, 0.3, 0.32, 0, 0, 0, 8]|
|19|left_glove|left|4 / 0|solid|623|556|[1, 0.3, 0.32, 0, 0, 0, 8]|
|20|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|21|right_bare|right|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|22|right_sleeve|right|0 / 0|solid|2255|1808|[1, 0.3, 0.32, 0, 0, 0, 8]|
|23|right_glove|right|4 / 0|solid|623|556|[1, 0.3, 0.32, 0, 0, 0, 8]|
|24|under_day|skirt|0 / 1|solid|748|640|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|25|petticoat_day|skirt|0 / 1|solid|2298|2020|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|26|skirt_day|overskirt|0 / 1|solid|4211|3740|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|27|trimming_day|overskirt|0 / 1|solid|3613|2720|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|28|under_grand|skirt|1 / 0|solid|748|640|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|29|petticoat_grand|skirt|1 / 0|solid|2298|2020|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|30|skirt_grand|overskirt|1 / 0|solid|4211|3740|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|31|trimming_grand|overskirt|1 / 0|solid|4111|3084|[1.62, 0.25, 0.66, 0.62, 0.16, 9.8, 23.7]|
|32|muff|rope|8 / 0|solid|2646|1818|[1, 0.3, 0.32, 0, 0, 0, 8]|
|33|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|34|fan|fan|0 / 0|solid|872|529|[1, 0.3, 0.32, 0, 0, 0, 8]|
|35|handle|handle|0 / 0|solid|435|156|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `hat` → `winterwear.hat` {'bone': 'head', 'first': 'sovereign', 'require': ['hat']}
* `earrings` → `winterwear.earrings` {'bone': 'head', 'first': 'sovereign', 'require': ['veil']}
* `shoulders` → `winterwear.skin` {'bone': 'body', 'first': 'sovereign'}
* `bodice` → `winterwear.bodice` {'bone': 'body', 'first': 'sovereign'}
* `front` → `winterwear.front` {'bone': 'body', 'first': 'sovereign'}
* `collar` → `winterwear.collar` {'bone': 'body', 'first': 'sovereign'}
* `back` → `winterwear.back` {'bone': 'body', 'first': 'sovereign'}
* `brooch` → `winterwear.brooch` {'bone': 'body', 'first': 'sovereign', 'require': ['veil']}
* `left_shoulder` → `winterwear.shoulder` {'bone': 'left', 'first': 'sovereign', 'side': 1}
* `left_bare` → `winterwear.bare` {'bone': 'left', 'first': 'sovereign', 'side': 1}
* `left_sleeve` → `winterwear.sleeve` {'bone': 'left', 'first': 'sovereign', 'side': 1}
* `left_glove` → `winterwear.glove` {'bone': 'left', 'first': 'sovereign', 'side': 1, 'require': ['gloves']}
* `right_shoulder` → `winterwear.shoulder` {'bone': 'right', 'first': 'sovereign', 'side': -1}
* `right_bare` → `winterwear.bare` {'bone': 'right', 'first': 'sovereign', 'side': -1}
* `right_sleeve` → `winterwear.sleeve` {'bone': 'right', 'first': 'sovereign', 'side': -1}
* `right_glove` → `winterwear.glove` {'bone': 'right', 'first': 'sovereign', 'side': -1, 'require': ['gloves']}
* `under_day` → `winterwear.under` {'bone': 'skirt', 'first': 'sovereign', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `petticoat_day` → `winterwear.petticoat` {'bone': 'skirt', 'first': 'sovereign', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `skirt_day` → `winterwear.skirt` {'bone': 'overskirt', 'first': 'sovereign', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `trimming_day` → `winterwear.trimming` {'bone': 'overskirt', 'first': 'sovereign', 'grand': 0, 'exclude': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `under_grand` → `winterwear.under` {'bone': 'skirt', 'first': 'sovereign', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `petticoat_grand` → `winterwear.petticoat` {'bone': 'skirt', 'first': 'sovereign', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `skirt_grand` → `winterwear.skirt` {'bone': 'overskirt', 'first': 'sovereign', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `trimming_grand` → `winterwear.trimming` {'bone': 'overskirt', 'first': 'sovereign', 'grand': 1, 'require': ['grand'], 'motion': 'heavy', 'span': [9.8, 23.7]}
* `muff` → `winterwear.muff` {'bone': 'rope', 'first': 'sovereign', 'require': ['outer']}
* `shoes` → `winterwear.shoes` {'bone': 'boots', 'first': 'sovereign'}
* `fan` → `winterwear.fan` {'bone': 'fan', 'first': 'sovereign'}
* `handle` → `winterwear.handle` {'bone': 'handle', 'first': 'sovereign'}

## Outfit material definitions

* wool — `{'kind': 'nd_wool', 'color': '#23222a', 'deep': '#0a0a0e', 'lit': '#5d5c6a', 'shadow': '#060608'}`
* fur — `{'kind': 'nd_fur', 'color': '#17161a', 'deep': '#050506', 'lit': '#4c4a54'}`
* tuft — `{'kind': 'nd_tuft_vine', 'color': '#17161a', 'deep': '#050506', 'lit': '#4c4a54'}`
* inner — `{'kind': 'at_cloth', 'color': '#22202a', 'deep': '#0a090d', 'lit': '#5e5a6c', 'shadow': '#060508'}`
* fan — `{'kind': 'at_art_fan', 'color': '#1c1a20', 'deep': '#0a090c', 'lit': '#4d4955', 'accent': '#6e1020', 'petal': '#9b2a3a'}`
* velvet — `{'kind': 'nd_velvet', 'color': '#1b1a20', 'deep': '#08080a', 'lit': '#4a4852', 'shadow': '#050506'}`
* embroidery — `{'kind': 'nd_briar_vine', 'color': '#7e1626', 'deep': '#38070f', 'lit': '#b5485a', 'accent': '#4b4a55'}`
* cloths — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_leather', 'color': '#19181c', 'lit': '#565460'}, {'kind': 'at_cloth', 'color': '#7c1022', 'deep': '#38040d', 'lit': '#bb4256', 'shadow': '#270208'}, {'kind': 'at_cloth', 'color': '#16151a', 'deep': '#060608', 'lit': '#403e49'}, {'kind': 'at_cloth', 'color': '#7c1022', 'deep': '#38040d', 'lit': '#bb4256'}]}`
* trims — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_plate', 'color': '#5c5a62', 'deep': '#201f25', 'lit': '#b9b7c2'}, {'kind': 'at_gem', 'color': '#a1142a', 'lit': '#ff9aa6'}, {'kind': 'at_plate', 'color': '#4b4951', 'deep': '#1a191d', 'lit': '#a4a2ad'}, {'kind': 'at_cloth', 'color': '#7c1022', 'deep': '#38040d', 'lit': '#bb4256'}]}`
* petals — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_petal', 'color': '#8c1428', 'deep': '#3c0510', 'lit': '#c94a5c', 'accent': '#2f3a30'}]}`
* cuts — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_feather_vine', 'color': '#1e1d23', 'deep': '#08080a', 'lit': '#5a5864'}]}`
