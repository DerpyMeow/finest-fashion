# Celestial • component ledger

`outfits/pv2/celestial.json` · 63,803 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — gloves, hair, hat, veil

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|609|560|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|twist|head|0 / 0|solid|10412|9371|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|chignon|head|0 / 0|solid|3882|3392|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|sweep|head|0 / 0|solid|8732|7756|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|temples|fringe|2 / 0|solid|2240|1922|[0.88, 0.214, 0.57, 0.71, 0.7, -2.6, 3.3]|
|5|pinned|fringe|0 / 2|solid|1736|1512|[0.88, 0.214, 0.57, 0.71, 0.7, -2.6, 3.3]|
|6|nape|hair|0 / 0|solid|1246|1064|[0.95, 0.155, 0.64, 1.04, 0.82, -2.36, 2.74]|
|7|comb|head|16 / 0|solid|1919|984|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|drops|head|0 / 0|solid|848|484|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|corset|body|0 / 0|solid|17716|11040|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|pearls|body|0 / 0|solid|4517|1918|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|pendant|body|32 / 0|solid|616|396|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|fire|body|0 / 0|pulse|126|56|[1, 0.3, 0.32, 0, 0, 0, 8]|
|13|left_skin|left|0 / 4|solid|3644|2796|[1, 0.3, 0.32, 0, 0, 0, 8]|
|14|left_opera|left|4 / 0|solid|4608|3596|[1, 0.3, 0.32, 0, 0, 0, 8]|
|15|right_skin|right|0 / 4|solid|3283|2522|[1, 0.3, 0.32, 0, 0, 0, 8]|
|16|right_opera|right|4 / 0|solid|4247|3322|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|streamers|left|0 / 0|streamer|450|336|[0.78, 0.15, 0.66, 1.28, 1.47, 0, 8]|
|18|base|skirt|0 / 1|solid|4176|3696|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|19|base_stars|skirt|0 / 1|pulse|360|160|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|20|middle|overskirt|0 / 1|solid|4476|3936|[0.98, 0.188, 0.61, 0.98, 0.63, 9.6, 23.4]|
|21|middle_stars|overskirt|0 / 1|pulse|324|144|[0.98, 0.188, 0.61, 0.98, 0.63, 9.6, 23.4]|
|22|mantle|overskirt|0 / 1|solid|4476|3936|[0.97, 0.163, 0.64, 1.05, 0.86, 9.6, 23.4]|
|23|mantle_stars|overskirt|0 / 1|pulse|576|256|[0.97, 0.163, 0.64, 1.05, 0.86, 9.6, 23.4]|
|24|falls|overskirt|0 / 1|solid|4092|3584|[0.93, 0.144, 0.65, 1.08, 0.95, 9.6, 23.4]|
|25|base_grand|skirt|1 / 0|solid|4176|3696|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|26|base_grand_stars|skirt|1 / 0|pulse|360|160|[1.2, 0.215, 0.595, 0.88, 0.43, 9.6, 23.4]|
|27|middle_grand|overskirt|1 / 0|solid|4476|3936|[0.98, 0.188, 0.61, 0.98, 0.63, 9.6, 23.4]|
|28|middle_grand_stars|overskirt|1 / 0|pulse|324|144|[0.98, 0.188, 0.61, 0.98, 0.63, 9.6, 23.4]|
|29|mantle_grand|overskirt|1 / 0|solid|4476|3936|[0.97, 0.163, 0.64, 1.05, 0.86, 9.6, 23.4]|
|30|mantle_grand_stars|overskirt|1 / 0|pulse|576|256|[0.97, 0.163, 0.64, 1.05, 0.86, 9.6, 23.4]|
|31|falls_grand|overskirt|1 / 0|solid|4092|3584|[0.93, 0.144, 0.65, 1.08, 0.95, 9.6, 23.4]|
|32|shoes|boots|0 / 0|solid|895|658|[1, 0.3, 0.32, 0, 0, 0, 8]|
|33|fan|fan|0 / 0|alpha|2092|1116|[1, 0.3, 0.32, 0, 0, 0, 8]|
|34|handle|handle|0 / 0|solid|318|120|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `comb` → `celestial.comb` {'bone': 'head', 'require': ['hat']}
* `drops` → `celestial.drops` {'bone': 'head'}
* `corset` → `celestial.corset` {'bone': 'body'}
* `pearls` → `celestial.pearls` {'bone': 'body'}
* `pendant` → `celestial.pendant` {'bone': 'body', 'require': ['veil']}
* `fire` → `celestial.buststars` {'bone': 'body', 'effect': 'twinkle'}
* `left_skin` → `celestial.arm` {'bone': 'left', 'side': 1, 'exclude': ['gloves']}
* `left_opera` → `celestial.arm` {'bone': 'left', 'side': 1, 'glove': True, 'require': ['gloves']}
* `right_skin` → `celestial.arm` {'bone': 'right', 'side': -1, 'exclude': ['gloves']}
* `right_opera` → `celestial.arm` {'bone': 'right', 'side': -1, 'glove': True, 'require': ['gloves']}
* `streamers` → `celestial.tails` {'bone': 'left', 'effect': 'streamer', 'motion': 'ribbon'}
* `base` → `celestial.skirt` {'bone': 'skirt', 'tier': 0, 'train': 0, 'effect': 'none', 'stars': False, 'motion': 'foundation', 'exclude': ['grand']}
* `base_stars` → `celestial.skirt` {'bone': 'skirt', 'tier': 0, 'train': 0, 'effect': 'twinkle', 'stars': True, 'motion': 'foundation', 'exclude': ['grand']}
* `middle` → `celestial.skirt` {'bone': 'overskirt', 'tier': 1, 'train': 0, 'effect': 'none', 'stars': False, 'motion': 'flounce', 'exclude': ['grand']}
* `middle_stars` → `celestial.skirt` {'bone': 'overskirt', 'tier': 1, 'train': 0, 'effect': 'twinkle', 'stars': True, 'motion': 'flounce', 'exclude': ['grand']}
* `mantle` → `celestial.skirt` {'bone': 'overskirt', 'tier': 2, 'train': 0, 'effect': 'none', 'stars': False, 'motion': 'silkfall', 'exclude': ['grand']}
* `mantle_stars` → `celestial.skirt` {'bone': 'overskirt', 'tier': 2, 'train': 0, 'effect': 'twinkle', 'stars': True, 'motion': 'silkfall', 'exclude': ['grand']}
* `falls` → `celestial.skirt` {'bone': 'overskirt', 'tier': 3, 'train': 0, 'effect': 'none', 'stars': False, 'motion': 'curl', 'exclude': ['grand']}
* `base_grand` → `celestial.skirt` {'bone': 'skirt', 'tier': 0, 'train': 9, 'effect': 'none', 'stars': False, 'motion': 'foundation', 'require': ['grand']}
* `base_grand_stars` → `celestial.skirt` {'bone': 'skirt', 'tier': 0, 'train': 9, 'effect': 'twinkle', 'stars': True, 'motion': 'foundation', 'require': ['grand']}
* `middle_grand` → `celestial.skirt` {'bone': 'overskirt', 'tier': 1, 'train': 9, 'effect': 'none', 'stars': False, 'motion': 'flounce', 'require': ['grand']}
* `middle_grand_stars` → `celestial.skirt` {'bone': 'overskirt', 'tier': 1, 'train': 9, 'effect': 'twinkle', 'stars': True, 'motion': 'flounce', 'require': ['grand']}
* `mantle_grand` → `celestial.skirt` {'bone': 'overskirt', 'tier': 2, 'train': 9, 'effect': 'none', 'stars': False, 'motion': 'silkfall', 'require': ['grand']}
* `mantle_grand_stars` → `celestial.skirt` {'bone': 'overskirt', 'tier': 2, 'train': 9, 'effect': 'twinkle', 'stars': True, 'motion': 'silkfall', 'require': ['grand']}
* `falls_grand` → `celestial.skirt` {'bone': 'overskirt', 'tier': 3, 'train': 9, 'effect': 'none', 'stars': False, 'motion': 'curl', 'require': ['grand']}
* `shoes` → `celestial.shoes` {'bone': 'boots'}
* `fan` → `celestial.fan` {'bone': 'fan'}
* `handle` → `celestial.handle` {'bone': 'handle'}

## Outfit material definitions

* cosmos — `{'kind': 'sky_cosmos', 'color': '#121426'}`
* mist — `{'kind': 'sky_mist', 'color': '#151125'}`
* midnight — `{'kind': 'sky_midnight', 'color': '#10101f'}`
* lining — `{'kind': 'sky_lining', 'color': '#b6b4dd'}`
* velvet — `{'kind': 'sky_velvet', 'color': '#16152c'}`
* glove — `{'kind': 'sky_glove', 'color': '#282545'}`
* rose — `{'kind': 'sky_gem', 'color': '#f09ccc'}`
* silver — `{'kind': 'silver', 'color': '#c8d3ee'}`
* pearl — `{'kind': 'pearl', 'color': '#fcf7ff'}`
* ribbon — `{'kind': 'satin', 'color': '#ede7f2'}`
* fan — `{'kind': 'sky_fan', 'color': '#242749'}`
