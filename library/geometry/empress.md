# Empress • component ledger

`outfits/sv1/empress.json` · 63,311 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — grand, gloves, outer, hat, veil

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|609|560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|fringe|head|0 / 0|solid|4500|3892|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|updo|head|16 / 0|solid|14150|12339|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|tendrils|fringe|16 / 0|solid|1048|876|[0.88, 0.214, 0.57, 0.66, 0.6, -2.9, 1.4]|
|4|crown|head|0 / 16|solid|4879|4189|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|sides|hair|0 / 16|solid|4108|3588|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 6.6]|
|6|fall|hair|0 / 16|solid|11352|9842|[0.95, 0.155, 0.64, 1.0, 0.7, -2.6, 7.0]|
|7|skin|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|bodice|body|0 / 0|solid|8009|6820|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|necklace|body|32 / 0|solid|4583|2752|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|earrings|head|8 / 0|solid|3052|1332|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|left_bare|left|0 / 4|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|right_bare|right|0 / 4|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|left_glove|left|4 / 0|solid|1773|1638|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|right_glove|right|4 / 0|solid|1773|1638|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|lining_day|skirt|0 / 1|solid|1241|1152|[1.12, 0.2, 0.6, 0.9, 0.4, 9.8, 23.7]|
|18|gown_day|overskirt|0 / 1|solid|26019|22176|[1.12, 0.2, 0.6, 0.9, 0.4, 9.8, 23.7]|
|19|lining_grand|skirt|1 / 0|solid|1241|1152|[1.12, 0.2, 0.6, 0.9, 0.4, 9.8, 23.7]|
|20|gown_grand|overskirt|1 / 0|solid|26019|22176|[1.12, 0.2, 0.6, 0.9, 0.4, 9.8, 23.7]|
|21|headpiece|head|16 / 0|solid|4216|3584|[1, 0.3, 0.32, 0, 0, 0, 8]|
|22|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|23|fan|fan|0 / 0|solid|1158|688|[1, 0.3, 0.32, 0, 0, 0, 8]|
|24|handle|handle|0 / 0|solid|528|178|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `skin` → `empress.skin` {'bone': 'body'}
* `bodice` → `empress.bodice` {'bone': 'body'}
* `necklace` → `empress.necklace` {'bone': 'body', 'require': ['veil']}
* `earrings` → `empress.earrings` {'bone': 'head', 'require': ['outer']}
* `left_shoulder` → `empress.shoulder` {'bone': 'left', 'side': 1}
* `right_shoulder` → `empress.shoulder` {'bone': 'right', 'side': -1}
* `left_bare` → `empress.bare` {'bone': 'left', 'side': 1, 'exclude': ['gloves']}
* `right_bare` → `empress.bare` {'bone': 'right', 'side': -1, 'exclude': ['gloves']}
* `left_glove` → `empress.glove` {'bone': 'left', 'side': 1, 'require': ['gloves']}
* `right_glove` → `empress.glove` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `lining_day` → `empress.lining` {'bone': 'skirt', 'exclude': ['grand'], 'motion': 'cascade', 'span': [9.8, 23.7]}
* `gown_day` → `empress.gown` {'bone': 'overskirt', 'exclude': ['grand'], 'motion': 'cascade', 'span': [9.8, 23.7]}
* `lining_grand` → `empress.lining` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'cascade', 'span': [9.8, 23.7]}
* `gown_grand` → `empress.gown` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'cascade', 'span': [9.8, 23.7]}
* `headpiece` → `empress.headpiece` {'bone': 'head', 'require': ['hat']}
* `shoes` → `empress.shoes` {'bone': 'boots'}
* `fan` → `empress.fan` {'bone': 'fan'}
* `handle` → `empress.handle` {'bone': 'handle'}

## Outfit material definitions

* flouncea — `{'kind': 'sv_flounce', 'color': '#781d27', 'step': 0}`
* flounceb — `{'kind': 'sv_flounce', 'color': '#781d27', 'step': 1}`
* flouncec — `{'kind': 'sv_flounce', 'color': '#781d27', 'step': 2}`
* flounced — `{'kind': 'sv_flounce', 'color': '#781d27', 'step': 3}`
* wrap — `{'kind': 'sv_wrap', 'color': '#8f2530'}`
* deep — `{'kind': 'sv_deep', 'color': '#45131c'}`
* glove — `{'kind': 'sv_glove', 'color': '#1b191e'}`
* comb — `{'kind': 'sv_comb', 'color': '#7a1b22'}`
* lacquer — `{'kind': 'sv_lacquer', 'color': '#17131a'}`
* metal — `{'kind': 'sv_metal', 'color': '#6d6b74'}`
* leaf — `{'kind': 'sv_leaf', 'color': '#6a1a25'}`
