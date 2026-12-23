# Rose • component ledger

`outfits/vv3/rose.json` · 60,670 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — hair, veil

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|bodice|body|0 / 0|solid|9165|7199|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|sash|body|0 / 0|solid|5061|4280|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|classic|skirt|0 / 1|solid|11088|9248|[1.12, 0.19, 0.63, 0.97, 0.61, 9.6, 23.4]|
|3|grand|skirt|1 / 0|solid|11088|9248|[1.12, 0.19, 0.63, 0.97, 0.61, 9.6, 23.4]|
|4|tails|overskirt|0 / 0|solid|1460|1200|[0.83, 0.235, 0.55, 0.89, 0.69, 9.8, 20.5]|
|5|left|left|0 / 4|solid|6271|5196|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|right|right|0 / 4|solid|6271|5196|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|left_gloved|left|4 / 0|solid|6603|5468|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|right_gloved|right|4 / 0|solid|6603|5468|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|slippers|boots|0 / 0|solid|1189|848|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|fringe|head|2 / 0|solid|7212|6194|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|curl|fringe|2 / 0|solid|2088|1796|[0.95, 0.204, 0.58, 0.88, 0.68, -3.2, 2.8]|
|12|waves|hair|2 / 0|solid|11248|9792|[0.95, 0.204, 0.58, 0.88, 0.68, -3.8, 6.4]|
|13|spray|head|0 / 0|solid|6380|4266|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|veil|hair|32 / 0|alpha|2001|1904|[0.74, 0.147, 0.65, 1.02, 0.84, -3.0, 9.2]|
|15|veil|hair|32 / 0|solid|2267|1652|[0.74, 0.147, 0.65, 1.02, 0.84, -3.0, 9.2]|
|16|fan|fan|0 / 0|alpha|1920|1045|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|handle|handle|0 / 0|solid|612|310|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `bodice` → `rose.bodice` {'bone': 'body'}
* `sash` → `rose.sash` {'bone': 'body'}
* `classic` → `rose.skirt` {'bone': 'skirt', 'motion': 'taffeta', 'exclude': ['grand']}
* `grand` → `rose.skirt` {'bone': 'skirt', 'motion': 'taffeta', 'train': 10.8, 'require': ['grand']}
* `tails` → `rose.tails` {'bone': 'overskirt', 'motion': 'streamers', 'span': [9.8, 20.5]}
* `left` → `rose.sleeve` {'bone': 'left', 'exclude': ['gloves']}
* `right` → `rose.sleeve` {'bone': 'right', 'side': -1, 'exclude': ['gloves']}
* `left_gloved` → `rose.sleeve` {'bone': 'left', 'glove': True, 'require': ['gloves']}
* `right_gloved` → `rose.sleeve` {'bone': 'right', 'glove': True, 'side': -1, 'require': ['gloves']}
* `slippers` → `rose.boots` {'bone': 'boots'}
* `fringe` → `rose.bangs` {'bone': 'head', 'require': ['hair']}
* `curl` → `rose.curls` {'bone': 'fringe', 'motion': 'ringlets', 'span': [-3.2, 2.8], 'require': ['hair']}
* `waves` → `rose.waves` {'bone': 'hair', 'motion': 'ringlets', 'span': [-3.8, 6.4], 'require': ['hair']}
* `spray` → `rose.flowers` {'bone': 'head'}
* `veil` → `rose.veil` {'bone': 'hair', 'require': ['veil'], 'motion': 'tulle', 'span': [-3.0, 9.2]}
* `fan` → `rose.fan` {'bone': 'fan'}
* `handle` → `rose.handle` {'bone': 'handle'}

## Outfit material definitions

* blush — `{'kind': 'rose_skirt', 'color': '#f1cbc6'}`
* ivory — `{'kind': 'rose_skirt', 'color': '#fff4e6'}`
* silk — `{'kind': 'rose_silk', 'color': '#fff0e8'}`
* corset — `{'kind': 'rose_corset', 'color': '#f8e0d9'}`
* ribbon — `{'kind': 'rose_silk', 'color': '#de8f8a'}`
* lining — `{'kind': 'rose_silk', 'color': '#c87776'}`
* petal — `{'kind': 'rose_petal', 'color': '#f6afac'}`
* leaf — `{'kind': 'rose_petal', 'color': '#fff3df'}`
* gold — `{'kind': 'gold', 'color': '#d4b17a'}`
* pearl — `{'kind': 'pearl', 'color': '#fff6e9'}`
* gem — `{'kind': 'gem', 'color': '#b6e8f3'}`
* skin — `{'kind': 'skin', 'color': '#ffe8de'}`
* flax — `{'kind': 'vv_blonde', 'color': '#ffe2aa'}`
* honey — `{'kind': 'vv_blonde', 'color': '#eec38b'}`
* veil — `{'kind': 'rose_veil', 'color': '#fff8ef'}`
* fan — `{'kind': 'rose_fan', 'color': '#f3babc'}`
