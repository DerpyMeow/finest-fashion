# Couturiere • component ledger

`outfits/rc1/couturiere.json` · 63,672 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — grand, hair, outer, hat

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|knot|head|16 / 0|solid|11864|10363|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|sweep|head|16 / 0|solid|9104|7954|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|curls|fringe|16 / 0|solid|2240|1922|[0.88, 0.214, 0.57, 0.66, 0.6, -2.6, 3.3]|
|3|wisps|hair|16 / 0|solid|1246|1064|[0.95, 0.155, 0.64, 1.0, 0.7, -2.36, 2.74]|
|4|millinery|head|16 / 0|solid|5237|3746|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|earrings|head|8 / 0|solid|1486|644|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|shoulders|body|0 / 0|solid|1322|1192|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|corset|body|0 / 0|solid|7476|5314|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|necklace|body|32 / 0|solid|1318|766|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|left_shoulder|left|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|left_arm|left|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|left_sleeve|left|0 / 0|solid|3257|2908|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|left_glove|left|4 / 0|alpha|565|500|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|right_shoulder|right|0 / 0|solid|606|508|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|right_arm|right|0 / 0|solid|507|444|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|right_sleeve|right|0 / 0|solid|3257|2908|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|right_glove|right|4 / 0|alpha|565|500|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|under_day|skirt|0 / 1|solid|3552|3312|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|18|peplum_day|overskirt|0 / 1|solid|2180|1960|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|19|drapery_day|overskirt|0 / 1|solid|8482|5560|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|20|bustle_day|overskirt|0 / 1|solid|4642|3540|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|21|tiers_day|overskirt|0 / 1|alpha|8020|6272|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|22|under_grand|skirt|1 / 0|solid|3552|3312|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|23|peplum_grand|overskirt|1 / 0|solid|2180|1960|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|24|drapery_grand|overskirt|1 / 0|solid|8482|5560|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|25|bustle_grand|overskirt|1 / 0|solid|4642|3540|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|26|tiers_grand|overskirt|1 / 0|alpha|8020|6272|[1.18, 0.205, 0.6, 0.86, 0.38, 9.8, 23.7]|
|27|slippers|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|28|fan|fan|0 / 0|alpha|872|529|[1, 0.3, 0.32, 0, 0, 0, 8]|
|29|handle|handle|0 / 0|solid|435|156|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `knot` → `couturiere.knot` {'bone': 'head', 'require': ['hat']}
* `sweep` → `couturiere.sweep` {'bone': 'head', 'require': ['hat']}
* `curls` → `couturiere.curls` {'bone': 'fringe', 'motion': 'sidecurl', 'span': [-2.6, 3.3], 'require': ['hat']}
* `wisps` → `couturiere.wisps` {'bone': 'hair', 'motion': 'loose', 'span': [-2.36, 2.74], 'require': ['hat']}
* `millinery` → `couturiere.hat` {'bone': 'head', 'require': ['hat']}
* `earrings` → `couturiere.earrings` {'bone': 'head', 'require': ['outer']}
* `shoulders` → `couturiere.shoulders` {'bone': 'body'}
* `corset` → `couturiere.corset` {'bone': 'body'}
* `necklace` → `couturiere.necklace` {'bone': 'body', 'require': ['veil']}
* `left_shoulder` → `couturiere.shoulder` {'bone': 'left', 'side': 1}
* `left_arm` → `couturiere.bare` {'bone': 'left', 'side': 1}
* `left_sleeve` → `couturiere.sleeve` {'bone': 'left', 'side': 1}
* `left_glove` → `couturiere.glove` {'bone': 'left', 'side': 1, 'require': ['gloves']}
* `right_shoulder` → `couturiere.shoulder` {'bone': 'right', 'side': -1}
* `right_arm` → `couturiere.bare` {'bone': 'right', 'side': -1}
* `right_sleeve` → `couturiere.sleeve` {'bone': 'right', 'side': -1}
* `right_glove` → `couturiere.glove` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `under_day` → `couturiere.under` {'bone': 'skirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `peplum_day` → `couturiere.peplum` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `drapery_day` → `couturiere.drapery` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `bustle_day` → `couturiere.bustle` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `tiers_day` → `couturiere.tiers` {'bone': 'overskirt', 'grand': 0, 'exclude': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `under_grand` → `couturiere.under` {'bone': 'skirt', 'grand': 1, 'require': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `peplum_grand` → `couturiere.peplum` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `drapery_grand` → `couturiere.drapery` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `bustle_grand` → `couturiere.bustle` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `tiers_grand` → `couturiere.tiers` {'bone': 'overskirt', 'grand': 1, 'require': ['grand'], 'motion': 'couture', 'span': [9.8, 23.7]}
* `slippers` → `couturiere.slippers` {'bone': 'boots'}
* `fan` → `couturiere.fan` {'bone': 'fan'}
* `handle` → `couturiere.handle` {'bone': 'handle'}

## Outfit material definitions

* satin — `{'kind': 'rc_satin', 'color': '#ddb6c4'}`
* scroll — `{'kind': 'rc_scroll', 'color': '#ddb6c4'}`
* corset — `{'kind': 'rc_corset', 'color': '#e0bac7'}`
* under — `{'kind': 'rc_under', 'color': '#d9b1c0'}`
* organza — `{'kind': 'rc_organza', 'color': '#e2bfcb'}`
* skin — `{'kind': 'skin', 'color': '#ffe8de'}`
* flax — `{'kind': 'rc_hair', 'color': '#f3dcae'}`
* honey — `{'kind': 'rc_hair', 'color': '#e2c08c'}`
* straw — `{'kind': 'rc_straw', 'color': '#f2ebdf'}`
* bloom — `{'kind': 'rc_bloom', 'color': '#a3aa97'}`
* silver — `{'kind': 'rc_silver', 'color': '#a9a8b4'}`
* crystal — `{'kind': 'rc_crystal', 'color': '#d9d8e6'}`
* fan — `{'kind': 'rc_fan', 'color': '#f8dae2'}`
* lace — `{'kind': 'rc_glove', 'color': '#f7ece6'}`
