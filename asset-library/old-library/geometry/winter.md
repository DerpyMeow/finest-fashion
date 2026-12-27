# Winter • component ledger

`outfits/vv2/winter.json` · 53,654 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — outer, gloves, hat, hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|court|body|0 / 0|solid|4927|3586|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|bell|skirt|0 / 1|solid|9937|8816|[1.34, 0.185, 0.6, 0.9, 0.41, 9.6, 23.4]|
|2|train|skirt|1 / 0|solid|9937|8816|[1.34, 0.185, 0.6, 0.9, 0.41, 9.6, 23.4]|
|3|sleeve_left|left|4 / 0|solid|2842|2132|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|sleeve_right|right|4 / 0|solid|2842|2132|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|bare_left|left|0 / 4|solid|2443|1864|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|bare_right|right|0 / 4|solid|2443|1864|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|boots|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|cloak|body|8 / 0|solid|14583|10894|[1.44, 0.19, 0.61, 0.53, 0.39, 1.55, 11]|
|9|collar|body|8 / 0|solid|5830|4034|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|cravat|body|8 / 0|solid|640|510|[0.78, 0.15, 0.66, 1.28, 1.47, 3.2, 8.1]|
|11|bonnet|head|16 / 0|solid|16084|11746|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|parting|head|2 / 0|solid|1026|864|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|forelocks|fringe|2 / 0|solid|522|448|[0.9, 0.2, 0.61, 0.83, 0.75, -2.5, 2.4]|
|14|cape_waves|hair|10 / 0|solid|7672|6669|[0.95, 0.207, 0.63, 0.88, 0.69, -4.3, 5.8]|
|15|indoor_waves|hair|2 / 8|solid|7672|6669|[0.95, 0.207, 0.63, 0.88, 0.69, -4.3, 5.8]|
|16|folding_fan|fan|0 / 0|solid|1920|1045|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|fan_grip|handle|0 / 0|solid|318|120|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `court` → `winter.bodice` {'bone': 'body'}
* `bell` → `winter.skirt` {'bone': 'skirt', 'motion': 'snow', 'exclude': ['grand']}
* `train` → `winter.skirt` {'train': 10.75, 'bone': 'skirt', 'motion': 'snow', 'require': ['grand']}
* `sleeve_left` → `winter.arm` {'bone': 'left', 'require': ['gloves']}
* `sleeve_right` → `winter.arm` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `bare_left` → `winter.arm` {'bone': 'left', 'glove': False, 'exclude': ['gloves']}
* `bare_right` → `winter.arm` {'bone': 'right', 'side': -1, 'glove': False, 'exclude': ['gloves']}
* `boots` → `winter.boot` {'bone': 'boots'}
* `cloak` → `winter.cape` {'bone': 'body', 'motion': 'mantle', 'span': [1.55, 11], 'require': ['outer']}
* `collar` → `winter.collar` {'bone': 'body', 'require': ['outer']}
* `cravat` → `winter.ties` {'bone': 'body', 'motion': 'ribbon', 'span': [3.2, 8.1], 'require': ['outer']}
* `bonnet` → `winter.bonnet` {'bone': 'head', 'require': ['hat']}
* `parting` → `winter.bangs` {'bone': 'head', 'require': ['hair']}
* `forelocks` → `winter.wisps` {'bone': 'fringe', 'span': [-2.5, 2.4], 'require': ['hair']}
* `cape_waves` → `winter.waves` {'bone': 'hair', 'motion': 'locks', 'span': [-4.3, 5.8], 'require': ['outer', 'hair']}
* `indoor_waves` → `winter.waves` {'outer': False, 'bone': 'hair', 'motion': 'locks', 'span': [-4.3, 5.8], 'require': ['hair'], 'exclude': ['outer']}
* `folding_fan` → `winter.fan` {'bone': 'fan'}
* `fan_grip` → `winter.handle` {'bone': 'handle'}

## Outfit material definitions

* scroll — `{'kind': 'vv_scroll', 'color': '#7786ad', 'accent': '#c2c8db'}`
* brocade — `{'kind': 'vv_damask', 'color': '#697aa2', 'accent': '#b0bbd5'}`
* ivory — `{'kind': 'vv_snow', 'color': '#fbf6ee', 'accent': '#c9c6c3'}`
* fur — `{'kind': 'vv_ermine', 'color': '#f9f7f2'}`
* deep — `{'kind': 'velvet', 'color': '#344265'}`
* silver — `{'kind': 'silver', 'color': '#c2c9da'}`
* pearl — `{'kind': 'pearl', 'color': '#f8f7f2'}`
* navy — `{'kind': 'satin', 'color': '#2c3659'}`
* ice — `{'kind': 'gem', 'color': '#65a2d8'}`
* flax — `{'kind': 'vv_blonde', 'color': '#f8dfa9'}`
* honey — `{'kind': 'vv_blonde', 'color': '#e5c58b'}`
* skin — `{'kind': 'skin', 'color': '#fbe7df'}`
* fan — `{'kind': 'vv_fan', 'color': '#4a5e89', 'accent': '#a7b8db'}`
