# Porcelain • component ledger

`outfits/to1/porcelain.json` · 64,352 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — grand, hair, gloves, hat, veil

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|updo|head|0 / 2|solid|20968|18317|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|curls|fringe|0 / 2|solid|2240|1922|[0.88, 0.214, 0.57, 0.66, 0.6, -2.6, 3.3]|
|2|wisps|hair|0 / 2|solid|1246|1064|[0.95, 0.155, 0.64, 1.0, 0.7, -2.36, 2.74]|
|3|clip_waves|head|18 / 0|solid|2777|1842|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|clip_updo|head|16 / 2|solid|2777|1842|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|earrings|head|32 / 0|solid|580|198|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|shoulders|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|bodice|body|0 / 0|solid|4774|3940|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|choker|body|32 / 0|solid|899|548|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|left_bare|left|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|left_sleeve|left|0 / 0|solid|2284|1946|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|left_glove|left|4 / 0|solid|1742|1521|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|right_bare|right|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|right_sleeve|right|0 / 0|solid|2284|1946|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|right_glove|right|4 / 0|solid|1742|1521|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|under_day|skirt|0 / 1|solid|748|640|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|18|skirt_day|skirt|0 / 1|solid|5772|5260|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|19|drapes_day|overskirt|0 / 1|solid|8173|7692|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|20|tails_day|overskirt|0 / 1|solid|7876|6496|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|21|flowers_day|overskirt|0 / 1|solid|6102|3308|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|22|under_grand|skirt|1 / 0|solid|748|640|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|23|skirt_grand|skirt|1 / 0|solid|5775|5260|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|24|drapes_grand|overskirt|1 / 0|solid|8173|7692|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|25|tails_grand|overskirt|1 / 0|solid|7876|6496|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|26|flowers_grand|overskirt|1 / 0|solid|6102|3308|[1.18, 0.205, 0.6, 0.86, 0.34, 9.8, 23.7]|
|27|stole|capelet|8 / 0|solid|2092|1752|[0.85, 0.21, 0.6, 0.85, 0.55, 0.5, 5.5]|
|28|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|29|fan|fan|0 / 0|solid|872|529|[1, 0.3, 0.32, 0, 0, 0, 8]|
|30|handle|handle|0 / 0|solid|435|156|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `updo` → `porcelain.updo` {'bone': 'head', 'exclude': ['hair']}
* `curls` → `porcelain.curls` {'bone': 'fringe', 'motion': 'sidecurl', 'span': [-2.6, 3.3], 'exclude': ['hair']}
* `wisps` → `porcelain.wisps` {'bone': 'hair', 'motion': 'loose', 'span': [-2.36, 2.74], 'exclude': ['hair']}
* `clip_waves` → `porcelain.clip` {'bone': 'head', 'raised': 0, 'require': ['hair', 'hat']}
* `clip_updo` → `porcelain.clip` {'bone': 'head', 'raised': 1, 'require': ['hat'], 'exclude': ['hair']}
* `earrings` → `porcelain.earrings` {'bone': 'head', 'require': ['veil']}
* `shoulders` → `porcelain.skin` {'bone': 'body'}
* `bodice` → `porcelain.bodice` {'bone': 'body'}
* `choker` → `porcelain.choker` {'bone': 'body', 'require': ['veil']}
* `left_shoulder` → `porcelain.shoulder` {'bone': 'left', 'side': 1}
* `left_bare` → `porcelain.bare` {'bone': 'left', 'side': 1}
* `left_sleeve` → `porcelain.sleeve` {'bone': 'left', 'side': 1}
* `left_glove` → `porcelain.glove` {'bone': 'left', 'side': 1, 'require': ['gloves']}
* `right_shoulder` → `porcelain.shoulder` {'bone': 'right', 'side': -1}
* `right_bare` → `porcelain.bare` {'bone': 'right', 'side': -1}
* `right_sleeve` → `porcelain.sleeve` {'bone': 'right', 'side': -1}
* `right_glove` → `porcelain.glove` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `under_day` → `porcelain.under` {'bone': 'skirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `skirt_day` → `porcelain.skirt` {'bone': 'skirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `drapes_day` → `porcelain.drapes` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `tails_day` → `porcelain.tails` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `flowers_day` → `porcelain.flowers` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `under_grand` → `porcelain.under` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `skirt_grand` → `porcelain.skirt` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `drapes_grand` → `porcelain.drapes` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `tails_grand` → `porcelain.tails` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `flowers_grand` → `porcelain.flowers` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'gala', 'span': [9.8, 23.7]}
* `stole` → `porcelain.stole` {'bone': 'capelet', 'motion': 'guipure', 'span': [0.5, 5.5], 'require': ['outer']}
* `shoes` → `porcelain.shoes` {'bone': 'boots'}
* `fan` → `porcelain.fan` {'bone': 'fan'}
* `handle` → `porcelain.handle` {'bone': 'handle'}

## Outfit material definitions

* satin — `{'kind': 'at_cloth', 'color': '#ece8dd', 'deep': '#a9a8a4', 'lit': '#fdfbf5', 'shadow': '#8d8f92'}`
* aqua — `{'kind': 'at_cloth', 'color': '#9fc8d6', 'deep': '#5f8ea1', 'lit': '#d9edf2', 'shadow': '#4c7789'}`
* fade — `{'kind': 'at_cloth', 'color': '#9cc6d5', 'deep': '#5f8ea1', 'lit': '#d9edf2', 'shadow': '#4c7789', 'to': '#f3f0e8'}`
* brocade — `{'kind': 'at_art_bodice', 'color': '#f7f3e9', 'deep': '#cbc5b8', 'lit': '#fdfbf4', 'accent': '#b5b39c'}`
* skin — `{'kind': 'skin', 'color': '#ffe8de'}`
* flax — `{'kind': 'rc_hair', 'color': '#f3dcae'}`
* honey — `{'kind': 'rc_hair', 'color': '#e2c08c'}`
* lace — `{'kind': 'at_lace_vine', 'color': '#f3f0e8', 'deep': '#b9b8b4', 'lit': '#ffffff'}`
* net — `{'kind': 'at_vine', 'color': '#c9c8c0', 'petal': '#f6f4ee', 'lit': '#ffffff'}`
* fan — `{'kind': 'at_art_fan', 'color': '#f3f0e6', 'deep': '#cdcbc2', 'lit': '#ffffff', 'accent': '#8fbccb', 'petal': '#ffffff'}`
* wrap — `{'kind': 'at_wrap_vine', 'color': '#d9e8ec', 'deep': '#8fb0bb', 'lit': '#ffffff'}`
* petals — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_petal', 'color': '#f1eee4', 'deep': '#b8b9a6', 'lit': '#ffffff', 'accent': '#a9b89f'}, {'kind': 'at_petal', 'color': '#26262e', 'deep': '#0f0f14', 'lit': '#5a5a68', 'accent': '#2c2f36'}]}`
* darks — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_cloth', 'color': '#24242c', 'deep': '#111116', 'lit': '#5c5d6b', 'shadow': '#0b0b0f'}, {'kind': 'at_leather', 'color': '#22232a', 'lit': '#666877'}, {'kind': 'at_plate', 'color': '#55575f', 'deep': '#26272d', 'lit': '#b9bcc4'}, {'kind': 'at_gem', 'color': '#e6d59a', 'lit': '#fff6cf'}]}`
* trims — `{'kind': 'at_sheet_vine', 'cells': [{'kind': 'at_plate', 'color': '#b8c1c2', 'deep': '#737d82', 'lit': '#ffffff'}, {'kind': 'at_gem', 'color': '#eceae4', 'lit': '#ffffff'}, {'kind': 'at_gem', 'color': '#7fb6cd', 'lit': '#eefaff'}]}`
