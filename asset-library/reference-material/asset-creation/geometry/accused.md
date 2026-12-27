# Accused • component ledger

`outfits/pv3/accused.json` · 54,740 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — hair

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|609|560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|crown|head|0 / 0|solid|4879|4189|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|fringe_soft|head|0 / 0|solid|5012|4256|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|longwaves|hair|0 / 0|solid|12984|11288|[0.95, 0.155, 0.64, 1.04, 0.82, -2.6, 7.4]|
|4|temple_waves|hair|0 / 0|solid|2520|2214|[0.95, 0.155, 0.64, 1.04, 0.82, -2.6, 7.4]|
|5|facelocks|fringe|2 / 0|solid|2152|1840|[0.88, 0.214, 0.57, 0.71, 0.7, -2.6, 3.6]|
|6|facelocks_tucked|fringe|0 / 2|solid|2152|1840|[0.88, 0.214, 0.57, 0.71, 0.7, -2.6, 3.6]|
|7|blouse|body|0 / 0|solid|5993|5022|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|jabot|body|0 / 0|solid|2993|2664|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|bow|body|0 / 0|solid|968|744|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|waistcoat|body|0 / 0|solid|6934|5904|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|left_sleeve|left|0 / 0|solid|3464|2894|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|right_sleeve|right|0 / 0|solid|3464|2894|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|left_wrap|left|8 / 0|solid|791|672|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|right_wrap|right|8 / 0|solid|791|672|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|rope|rope|8 / 0|solid|260|216|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|petticoat_day|skirt|0 / 1|solid|1095|1008|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|17|skirt_day|skirt|0 / 1|solid|6536|5880|[1.12, 0.205, 0.6, 0.94, 0.5, 9.6, 23.4]|
|18|petticoat_long|skirt|1 / 0|solid|1095|1008|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|19|skirt_long|skirt|1 / 0|solid|6536|5880|[1.12, 0.205, 0.6, 0.94, 0.5, 9.6, 23.4]|
|20|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|21|fan|fan|0 / 0|alpha|1920|1045|[1, 0.3, 0.32, 0, 0, 0, 8]|
|22|handle|handle|0 / 0|solid|318|120|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `blouse` → `accused.blouse` {'bone': 'body'}
* `jabot` → `accused.jabot` {'bone': 'body'}
* `bow` → `accused.bow` {'bone': 'body'}
* `waistcoat` → `accused.waistcoat` {'bone': 'body'}
* `left_sleeve` → `accused.sleeve` {'bone': 'left', 'side': 1}
* `right_sleeve` → `accused.sleeve` {'bone': 'right', 'side': -1}
* `left_wrap` → `accused.wraps` {'bone': 'left', 'side': 1, 'require': ['outer']}
* `right_wrap` → `accused.wraps` {'bone': 'right', 'side': -1, 'require': ['outer']}
* `rope` → `accused.connector` {'bone': 'rope', 'require': ['outer']}
* `petticoat_day` → `accused.petticoat` {'bone': 'skirt', 'motion': 'foundation', 'exclude': ['grand']}
* `skirt_day` → `accused.skirt` {'bone': 'skirt', 'motion': 'pleats', 'exclude': ['grand']}
* `petticoat_long` → `accused.petticoat` {'bone': 'skirt', 'grand': 1, 'motion': 'foundation', 'require': ['grand']}
* `skirt_long` → `accused.skirt` {'bone': 'skirt', 'grand': 1, 'motion': 'pleats', 'require': ['grand']}
* `shoes` → `accused.shoes` {'bone': 'boots'}
* `fan` → `accused.fan` {'bone': 'fan'}
* `handle` → `accused.handle` {'bone': 'handle'}

## Outfit material definitions

* silk — `{'kind': 'ac_skirt', 'color': '#17171d'}`
* stripe — `{'kind': 'ac_stripe', 'color': '#34343d'}`
* blouse — `{'kind': 'ac_blouse', 'color': '#24242c'}`
* crepe — `{'kind': 'ac_crepe', 'color': '#1c1c23'}`
* ruffle — `{'kind': 'ac_ruffle', 'color': '#a6a4ad'}`
* ivory — `{'kind': 'ac_ivory', 'color': '#e4dfdb'}`
* ribbon — `{'kind': 'ac_ribbon', 'color': '#a78589'}`
* band — `{'kind': 'ac_band', 'color': '#4b2c4c'}`
* rope — `{'kind': 'ac_rope', 'color': '#6d4a52'}`
* gold — `{'kind': 'gold', 'color': '#c6aa70'}`
* lace — `{'kind': 'ac_fan', 'color': '#17171d'}`
