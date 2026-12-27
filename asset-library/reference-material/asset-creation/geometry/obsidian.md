# Obsidian • component ledger

`outfits/av1/obsidian.json` · 63,042 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — gloves, tears, necklace, earrings

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|5092|4950|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|head|head|0 / 0|solid|5587|4932|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|neck|body|0 / 0|solid|1679|1584|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|throat|hood|0 / 0|solid|876|792|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|left_shoulder|left|0 / 0|solid|459|416|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|right_shoulder|right|0 / 0|solid|459|416|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|left_bare|left|0 / 16|solid|616|550|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|right_bare|right|0 / 16|solid|616|550|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|fingerwaves|head|0 / 0|solid|11209|9342|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|babyhairs|head|0 / 0|solid|2520|2160|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|slip|body|0 / 0|solid|833|768|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|bodice|body|0 / 0|solid|5775|5548|[1, 0.3, 0.32, 0, 0, 0, 8]|
|12|hips|skirt|0 / 0|solid|2002|1900|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|13|foundation|skirt|0 / 0|solid|910|832|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|14|practical|skirt|0 / 3|solid|7048|6464|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|15|extended|skirt|1 / 0|solid|8828|8224|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|16|runway|skirt|2 / 0|solid|11320|10688|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|17|hood_raised|hood|0 / 12|solid|10627|9936|[1, 0.3, 0.32, 0, 0, 0, 8]|
|18|hood_lowered|hood|4 / 0|solid|10627|9936|[1, 0.3, 0.32, 0, 0, 0, 8]|
|19|left_glove|left|16 / 0|solid|1662|1528|[1, 0.3, 0.32, 0, 0, 0, 8]|
|20|right_glove|right|16 / 0|solid|1662|1528|[1, 0.3, 0.32, 0, 0, 0, 8]|
|21|heels|boots|0 / 0|solid|917|780|[1, 0.3, 0.32, 0, 0, 0, 8]|
|22|necklace|body|64 / 0|solid|9810|3276|[1, 0.3, 0.32, 0, 0, 0, 8]|
|23|earrings|head|128 / 0|solid|3294|916|[1, 0.3, 0.32, 0, 0, 0, 8]|
|24|tears|head|32 / 0|solid|910|750|[1, 0.3, 0.32, 0, 0, 0, 8]|

## Construction calls

The character and hairstyle profiles prepend their own panels. The list below follows the outfit definition.

* `slip` → `anok.lining` {'bone': 'body'}
* `bodice` → `obsidian.bodice` {'bone': 'body'}
* `hips` → `obsidian.bodice` {'section': 'lower', 'bone': 'skirt', 'motion': 'gown'}
* `foundation` → `obsidian.foundation` {'bone': 'skirt', 'motion': 'gown'}
* `practical` → `obsidian.skirt` {'train': 'practical', 'bone': 'skirt', 'motion': 'gown', 'exclude': ['extended', 'runway']}
* `extended` → `obsidian.skirt` {'train': 'extended', 'bone': 'skirt', 'motion': 'gown', 'require': ['extended']}
* `runway` → `obsidian.skirt` {'train': 'runway', 'bone': 'skirt', 'motion': 'gown', 'require': ['runway']}
* `hood_raised` → `obsidian.hood` {'state': 'raised', 'bone': 'hood', 'exclude': ['lowered', 'removed']}
* `hood_lowered` → `obsidian.hood` {'state': 'lowered', 'bone': 'hood', 'require': ['lowered']}
* `left_glove` → `obsidian.glove` {'bone': 'left', 'side': 1, 'require': ['gloves']}
* `right_glove` → `obsidian.glove` {'bone': 'right', 'side': -1, 'require': ['gloves']}
* `heels` → `obsidian.heels` {'bone': 'boots'}
* `necklace` → `obsidian.necklace` {'bone': 'body', 'require': ['necklace']}
* `earrings` → `obsidian.earrings` {'bone': 'head', 'require': ['earrings']}
* `tears` → `obsidian.tears` {'bone': 'head', 'require': ['tears']}

## Outfit material definitions

* taffeta — `{'kind': 'ob_taffeta', 'color': '#2b2c31'}`
* lining — `{'kind': 'ob_lining', 'color': '#101013'}`
* ruche — `{'kind': 'ob_ruche', 'color': '#2a2a2e'}`
* silk — `{'kind': 'ob_silk', 'color': '#2b2b30'}`
* train — `{'kind': 'ob_train', 'color': '#2b2b30'}`
* underdress — `{'kind': 'ob_slip', 'color': '#151519'}`
* leather — `{'kind': 'ob_leather', 'color': '#19191d'}`
* silver — `{'kind': 'silver', 'color': '#b9bcc4'}`
* diamond — `{'kind': 'ob_gem', 'color': '#d3d8e2'}`
* gold — `{'kind': 'gold', 'color': '#c08a3e'}`
