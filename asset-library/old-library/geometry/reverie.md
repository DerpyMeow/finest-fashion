# Reverie • component ledger

`outfits/cw1/reverie.json` · 67,664 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — grand, gloves, hat, veil, hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|crown|head|2 / 0|solid|16159|13853|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|curls|fringe|2 / 0|solid|2240|1922|[0.88, 0.214, 0.57, 0.66, 0.6, -2.6, 3.3]|
|2|lengths|hair|2 / 0|solid|6154|5331|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 9.0]|
|3|pins_up|head|18 / 0|solid|2766|1485|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|pins_down|head|16 / 2|solid|1080|580|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|earrings|head|32 / 0|solid|528|228|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|shoulders|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|bodice|body|0 / 0|solid|3357|2880|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|posy|body|0 / 0|solid|3138|1659|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|necklace|body|32 / 0|solid|1356|839|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|left_bare|left|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|left_sleeve|left|0 / 0|solid|2126|1527|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|left_glove|left|4 / 0|solid|1139|966|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|right_bare|right|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|right_sleeve|right|0 / 0|solid|2126|1527|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|right_glove|right|4 / 0|solid|1139|966|[1, 0.3, 0.32, 0, 0, 0, 8]|
|18|under_day|skirt|0 / 1|solid|748|640|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|19|skirt_day|skirt|0 / 1|solid|5777|5080|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|20|tiers_day|overskirt|0 / 1|solid|7462|6120|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|21|bustle_day|overskirt|0 / 1|solid|8230|7112|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|22|garlands_day|overskirt|0 / 1|solid|13086|6851|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|23|hipbow_day|overskirt|0 / 1|solid|2210|1816|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|24|under_grand|skirt|1 / 0|solid|748|640|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|25|skirt_grand|skirt|1 / 0|solid|5785|5080|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|26|tiers_grand|overskirt|1 / 0|solid|7466|6120|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|27|bustle_grand|overskirt|1 / 0|solid|8234|7112|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|28|garlands_grand|overskirt|1 / 0|solid|14364|7522|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|29|hipbow_grand|overskirt|1 / 0|solid|2210|1816|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|30|stole|capelet|8 / 0|solid|2092|1752|[0.85, 0.21, 0.6, 0.85, 0.55, 0.5, 5.5]|
|31|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|32|fan|fan|0 / 0|solid|872|529|[1, 0.3, 0.32, 0, 0, 0, 8]|
|33|handle|handle|0 / 0|solid|435|156|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `crown` → `reverie.crown` {'bone': 'head', 'require': ['hair']}
* `curls` → `reverie.curls` {'bone': 'fringe', 'motion': 'sidecurl', 'span': [-2.6, 3.3], 'require': ['hair']}
* `lengths` → `reverie.lengths` {'bone': 'hair', 'motion': 'loose', 'span': [-2.6, 9.0], 'require': ['hair']}
* `pins_up` → `reverie.pins` {'bone': 'head', 'raised': 1, 'require': ['hair', 'hat']}
* `pins_down` → `reverie.pins` {'bone': 'head', 'raised': 0, 'require': ['hat'], 'exclude': ['hair']}
* `earrings` → `reverie.earrings` {'bone': 'head', 'require': ['veil']}
* `shoulders` → `reverie.skin` {'bone': 'body'}
* `bodice` → `reverie.bodice` {'bone': 'body'}
* `posy` → `reverie.posy` {'bone': 'body'}
* `necklace` → `reverie.necklace` {'bone': 'body', 'require': ['veil']}
* `left_shoulder` → `reverie.shoulder` {'bone': 'left', 'side': 1}
* `left_bare` → `reverie.bare` {'bone': 'left', 'side': 1}
* `left_sleeve` → `reverie.sleeve` {'bone': 'left', 'side': 1}
* `left_glove` → `reverie.glove` {'bone': 'left', 'side': 1, 'require': ['gloves']}
* `right_shoulder` → `reverie.shoulder` {'bone': 'right', 'side': -1}
* `right_bare` → `reverie.bare` {'bone': 'right', 'side': -1}
* `right_sleeve` → `reverie.sleeve` {'bone': 'right', 'side': -1}
* `right_glove` → `reverie.glove` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `under_day` → `reverie.under` {'bone': 'skirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `skirt_day` → `reverie.skirt` {'bone': 'skirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `tiers_day` → `reverie.tiers` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `bustle_day` → `reverie.bustle` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `garlands_day` → `reverie.garlands` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `hipbow_day` → `reverie.hipbow` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `under_grand` → `reverie.under` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `skirt_grand` → `reverie.skirt` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `tiers_grand` → `reverie.tiers` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `bustle_grand` → `reverie.bustle` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `garlands_grand` → `reverie.garlands` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `hipbow_grand` → `reverie.hipbow` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `stole` → `reverie.stole` {'bone': 'capelet', 'motion': 'guipure', 'span': [0.5, 5.5], 'require': ['outer']}
* `shoes` → `reverie.shoes` {'bone': 'boots'}
* `fan` → `reverie.fan` {'bone': 'fan'}
* `handle` → `reverie.handle` {'bone': 'handle'}

## Outfit material definitions

* skin — `{'kind': 'skin', 'color': '#ffe8de'}`
* flax — `{'kind': 'rc_hair', 'color': '#f3dcae'}`
* honey — `{'kind': 'rc_hair', 'color': '#e2c08c'}`
* satin — `{'kind': 'at_cloth', 'color': '#b1c4dc', 'deep': '#7089ac', 'lit': '#e8f0f9', 'shadow': '#5b7294'}`
* bodice — `{'kind': 'at_art_bodice', 'color': '#abc3de', 'deep': '#7391b8', 'lit': '#e0ebf7', 'accent': '#c3cbd8'}`
* lace — `{'kind': 'nd_lace_vine', 'color': '#f3ecdf', 'deep': '#c9bba8', 'lit': '#fffcf3', 'style': 'chantilly'}`
* wrap — `{'kind': 'at_wrap_vine', 'color': '#f1ebe0', 'deep': '#b9b3ac', 'lit': '#fffdf6'}`
* fan — `{'kind': 'at_art_fan', 'color': '#f2ede3', 'deep': '#c9c6c4', 'lit': '#fffdf6', 'accent': '#8fb0d6', 'petal': '#c9d6e8'}`
* cloths — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_cloth', 'color': '#e9e5e2', 'deep': '#b0aeb9', 'lit': '#fbf9f5', 'shadow': '#9c9dab'}, {'kind': 'at_leather', 'color': '#efe9e2', 'lit': '#ffffff'}, {'kind': 'at_cloth', 'color': '#ecd3d0', 'deep': '#c4a0a2', 'lit': '#fbeeea'}]}`
* laces — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'nd_lace_vine', 'color': '#f3ecdf', 'deep': '#c9bba8', 'lit': '#fffcf3', 'style': 'edge'}]}`
* trims — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_plate', 'color': '#c3c7d1', 'deep': '#7d8496', 'lit': '#f7f9fd'}, {'kind': 'at_gem', 'color': '#f2ede6', 'lit': '#ffffff'}, {'kind': 'at_gem', 'color': '#7ea6d6', 'lit': '#e6f2ff'}]}`
* petals — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_petal', 'color': '#f4ecdc', 'deep': '#cdb99f', 'lit': '#fffdf5', 'accent': '#9fae92'}, {'kind': 'at_petal', 'color': '#9dbbe0', 'deep': '#6485b4', 'lit': '#dbe9f8', 'accent': '#93a58c'}, {'kind': 'at_petal', 'color': '#efcfca', 'deep': '#c6969a', 'lit': '#fdece6', 'accent': '#9fae92'}]}`
