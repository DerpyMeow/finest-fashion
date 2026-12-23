# Obsidian • component ledger

`outfits/av1/obsidian.json` · 55,318 peak generated quads. Includes mutually exclusive panels below. Inherited geometry is separate. Numbers match the zero-based inventory.csv index.

Defaults — gloves, tears, necklace, earrings

| # | Part | Bone | On / off masks | Pass | Vertices | Quads | Motion (mass, k, drag, flex, flutter, start, end) |
|---|---|---|---|---|---|---|---|
|0|face|face|0 / 0|solid|2295|2200|[1, 0.3, 0.32, 0, 0, 0, 8]|
|1|head|head|0 / 0|solid|3773|3326|[1, 0.3, 0.32, 0, 0, 0, 8]|
|2|neck|body|0 / 0|solid|2409|2304|[1, 0.3, 0.32, 0, 0, 0, 8]|
|3|left_shoulder|left|0 / 0|solid|459|416|[1, 0.3, 0.32, 0, 0, 0, 8]|
|4|right_shoulder|right|0 / 0|solid|459|416|[1, 0.3, 0.32, 0, 0, 0, 8]|
|5|left_bare|left|0 / 16|solid|616|550|[1, 0.3, 0.32, 0, 0, 0, 8]|
|6|right_bare|right|0 / 16|solid|616|550|[1, 0.3, 0.32, 0, 0, 0, 8]|
|7|fingerwaves|head|0 / 0|solid|9373|7998|[1, 0.3, 0.32, 0, 0, 0, 8]|
|8|babyhairs|head|0 / 0|solid|2128|1764|[1, 0.3, 0.32, 0, 0, 0, 8]|
|9|slip|body|0 / 0|solid|833|768|[1, 0.3, 0.32, 0, 0, 0, 8]|
|10|bodice|body|0 / 0|solid|6075|5680|[1, 0.3, 0.32, 0, 0, 0, 8]|
|11|hips|skirt|0 / 0|solid|2430|2320|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|12|foundation|skirt|0 / 0|solid|975|896|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|13|practical|skirt|0 / 3|solid|6796|6240|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|14|extended|skirt|1 / 0|solid|8578|8000|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|15|runway|skirt|2 / 0|solid|11008|10400|[1.6, 0.21, 0.66, 0.92, 0.4, 9.6, 23.4]|
|16|hood_raised|hood|0 / 12|solid|7837|7272|[1, 0.3, 0.32, 0, 0, 0, 8]|
|17|hood_lowered|hood|4 / 0|solid|7837|7272|[1, 0.3, 0.32, 0, 0, 0, 8]|
|18|left_glove|left|16 / 0|solid|1866|1728|[1, 0.3, 0.32, 0, 0, 0, 8]|
|19|right_glove|right|16 / 0|solid|1866|1728|[1, 0.3, 0.32, 0, 0, 0, 8]|
|20|heels|boots|0 / 0|solid|917|780|[1, 0.3, 0.32, 0, 0, 0, 8]|
|21|necklace|body|64 / 0|solid|10330|3716|[1, 0.3, 0.32, 0, 0, 0, 8]|
|22|earrings|head|128 / 0|solid|3294|916|[1, 0.3, 0.32, 0, 0, 0, 8]|
|23|tears|head|32 / 0|solid|840|690|[1, 0.3, 0.32, 0, 0, 0, 8]|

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

* taffeta — `{'kind': 'ob_taffeta', 'color': '#34363b'}`
* lining — `{'kind': 'ob_lining', 'color': '#131317'}`
* ruche — `{'kind': 'ob_ruche', 'color': '#29292d'}`
* silk — `{'kind': 'ob_silk', 'color': '#34343a'}`
* train — `{'kind': 'ob_train', 'color': '#34343a'}`
* underdress — `{'kind': 'ob_slip', 'color': '#151519'}`
* leather — `{'kind': 'ob_leather', 'color': '#19191d'}`
* silver — `{'kind': 'silver', 'color': '#b9bcc4'}`
* diamond — `{'kind': 'ob_gem', 'color': '#d3d8e2'}`
* gold — `{'kind': 'gold', 'color': '#c08a3e'}`
