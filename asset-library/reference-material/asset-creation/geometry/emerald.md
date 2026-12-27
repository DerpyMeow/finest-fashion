# Emerald • component ledger

`outfits/pe1/emerald.json` · 63,482 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|609|560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|head|head|0 / 0|solid|3475|2989|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|bangs|head|0 / 0|solid|6218|5298|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|wave|hair|0 / 0|solid|11444|9930|[0.95, 0.155, 0.64, 1.04, 0.82, -3.15, 5.7]|
|4|front|fringe|2 / 0|solid|2060|1772|[0.88, 0.214, 0.57, 0.71, 0.7, -2.95, 2.15]|
|5|tucked|fringe|0 / 2|solid|2060|1772|[0.88, 0.214, 0.57, 0.71, 0.7, -2.95, 2.15]|
|6|capelet|capelet|8 / 0|alpha|3200|2880|[0.85, 0.21, 0.6, 0.85, 0.7, 0.5, 4.7]|
|7|capelet|capelet|8 / 0|solid|2285|1826|[0.85, 0.21, 0.6, 0.85, 0.7, 0.5, 4.7]|
|8|earrings|head|0 / 0|solid|872|554|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|blouse|body|0 / 0|solid|10174|8452|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|ribbons|body|0 / 0|solid|1778|1420|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|waist|body|0 / 0|solid|2251|1846|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|streamers|overskirt|0 / 0|solid|760|612|[0.78, 0.15, 0.66, 1.28, 1.47, 10.1, 18.1]|
|13|arm_l|left|0 / 4|solid|3394|2769|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|arm_r|right|0 / 4|solid|3394|2769|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|satin_l|left|4 / 0|solid|3681|3009|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|satin_r|right|4 / 0|solid|3681|3009|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|under|skirt|0 / 0|solid|5244|4448|[1.25, 0.183, 0.61, 0.88, 0.43, 9.6, 23.4]|
|18|silk|overskirt|0 / 1|solid|9240|8174|[1.08, 0.184, 0.63, 0.99, 0.71, 9.6, 23.4]|
|19|silk_train|overskirt|1 / 0|solid|9240|8174|[1.08, 0.184, 0.63, 0.99, 0.71, 9.6, 23.4]|
|20|cascade|overskirt|0 / 1|solid|5308|4848|[1.06, 0.151, 0.645, 1.12, 0.79, 9.6, 23.4]|
|21|long_cascade|overskirt|1 / 0|solid|5308|4848|[1.06, 0.151, 0.645, 1.12, 0.79, 9.6, 23.4]|
|22|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|23|fan|fan|0 / 0|alpha|1920|1045|[1, 0.3, 0.32, 0, 0, 0, 8]|
|24|handle|handle|0 / 0|solid|432|152|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `capelet` → `emerald.capelet` {'bone': 'capelet', 'motion': 'guipure', 'span': [0.5, 4.7], 'require': ['outer']}
* `earrings` → `emerald.earrings` {'bone': 'head'}
* `blouse` → `emerald.blouse` {'bone': 'body'}
* `ribbons` → `emerald.ribbons` {'bone': 'body'}
* `waist` → `emerald.waist` {'bone': 'body'}
* `streamers` → `emerald.streamers` {'bone': 'overskirt', 'span': [10.1, 18.1], 'motion': 'ribbon'}
* `arm_l` → `emerald.arm` {'bone': 'left', 'exclude': ['gloves']}
* `arm_r` → `emerald.arm` {'bone': 'right', 'side': -1, 'exclude': ['gloves']}
* `satin_l` → `emerald.arm` {'bone': 'left', 'gloves': True, 'require': ['gloves']}
* `satin_r` → `emerald.arm` {'bone': 'right', 'gloves': True, 'side': -1, 'require': ['gloves']}
* `under` → `emerald.under` {'bone': 'skirt', 'motion': 'petticoat'}
* `silk` → `emerald.over` {'bone': 'overskirt', 'motion': 'brocade', 'exclude': ['grand']}
* `silk_train` → `emerald.over` {'bone': 'overskirt', 'motion': 'brocade', 'train': 10, 'require': ['grand']}
* `cascade` → `emerald.cascade` {'bone': 'overskirt', 'motion': 'flounce', 'exclude': ['grand']}
* `long_cascade` → `emerald.cascade` {'bone': 'overskirt', 'motion': 'flounce', 'train': 10, 'require': ['grand']}
* `shoes` → `emerald.shoes` {'bone': 'boots'}
* `fan` → `emerald.fan` {'bone': 'fan'}
* `handle` → `emerald.handle` {'bone': 'handle'}

## Outfit material definitions

* shawl — `{'kind': 'em_shawl', 'color': '#f9eddb'}`
* jade — `{'kind': 'em_jade', 'color': '#10645b'}`
* pool — `{'kind': 'em_jade', 'color': '#103c40'}`
* night — `{'kind': 'em_satin', 'color': '#172330'}`
* milk — `{'kind': 'em_satin', 'color': '#fff4dc'}`
* lace — `{'kind': 'em_lace', 'color': '#fff8ec'}`
* ink — `{'kind': 'em_satin', 'color': '#17131f'}`
* gold — `{'kind': 'gold', 'color': '#d7ae68'}`
* lacing — `{'kind': 'satin', 'color': '#c45c81'}`
* pearl — `{'kind': 'pearl', 'color': '#fffbf4'}`
* fan — `{'kind': 'em_fan', 'color': '#125948'}`
