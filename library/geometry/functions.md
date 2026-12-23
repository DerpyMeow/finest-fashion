# Function locator

Line numbers refer to the accompanying Python sources. Rerun component_index.py after edits.

## __init__.py


## build.py

* L13 to 14 — `read(p)`
* L15 to 17 — `valid(name)`
* L18 to 19 — `mask(keys)`
* L20 to 31 — `templates()`
* L48 to 161 — `make(file)`
* L163 to 178 — `export(file, directory)`

## celestial.py

* L10 to 17 — `noise(rng, x, y, n)`
* L19 to 32 — `dust(img, rng, amount, region)`
* L35 to 39 — `embroidery(mesh, gauntlet=False)`
* L41 to 85 — `brocade(x, y, cloth, rng)`
* L87 to 136 — `textile(kind, res, color)`
* L138 to 139 — `gem(q, r, mat='pearl', dim=(1, 1, 1), cut=False)`
* L141 to 152 — `sparkle(q, r, normal)`
* L154 to 158 — `chain(points, beads=6, r=0.063, mat='pearl', wire=0.027)`
* L160 to 167 — `comb()`
* L169 to 175 — `drops()`
* L177 to 186 — `pearls()`
* L188 to 196 — `pendant()`
* L198 to 204 — `torso(a, t)`
* L206 to 271 — `corset()`
* L273 to 276 — `buststars()`
* L278 to 309 — `arm(side=1, glove=False)`
* L311 to 319 — `tails()`
* L321 to 322 — `shoes()`
* L323 to 333 — `fan()`
* L334 to 335 — `handle()`
* L337 to 345 — `silhouette(a, h, depth, train)`
* L347 to 389 — `skirt(tier=0, train=0, stars=False)`
* L391 to 409 — `falls(train)`

## core.py

* L7 to 8 — `unit(a)`
* L10 to 18 — `path(points, n)`
* L37 to 41 — `join(parts)`
* L43 to 53 — `grid(p, closed=False, reverse=False)`
* L55 to 69 — `tube(points, radius=0.12, sides=10, flat=1.0, twist=0.0, closed=False)`
* L71 to 79 — `orb(center, size, segments=12, rings=8, faceted=False)`
* L81 to 102 — `obj(file)`

## court.py

* L7 to 14 — `brush(x, y, color)`
* L16 to 20 — `patch(rows, h, w, s)`
* L22 to 73 — `scalp()`
* L75 to 97 — `bun()`
* L99 to 145 — `bangs()`
* L147 to 163 — `curls(pinned=False)`
* L165 to 172 — `wisps()`

## couture.py

* L6 to 45 — `ermine(points, radius, density, seed=14)`
* L47 to 59 — `silk_fold(points, side, layer)`
* L61 to 68 — `gathered_puff(profile, cx, depth, rows, count=9)`
* L70 to 78 — `satin_loop(side)`

## emerald.py

* L9 to 42 — `textile(kind, res, color)`
* L44 to 50 — `star(center, r, material='pearl')`
* L52 to 59 — `earrings()`
* L61 to 65 — `ribbon(q, w, mat='ink', edge='night')`
* L66 to 72 — `ruching(q, width, cycles, s, mat='lace')`
* L73 to 104 — `blouse()`
* L105 to 110 — `ribbons()`
* L111 to 123 — `waist()`
* L124 to 126 — `streamers()`
* L128 to 149 — `arm(side=1, gloves=False)`
* L151 to 159 — `shape(a, y, extra, train=0)`
* L161 to 173 — `under()`
* L174 to 196 — `over(train=0)`
* L197 to 221 — `cascade(train=0)`
* L223 to 254 — `lace_tile(res, c)`
* L256 to 282 — `capelet()`
* L284 to 286 — `shoes()`
* L287 to 289 — `fan()`
* L290 to 292 — `handle()`

## materials.py

* L5 to 7 — `rgb(color)`
* L9 to 46 — `tile(kind, color, res, seed=7, accent='#e2c995', embroidery=0.0, opacity=None, grain=1.0)`
* L48 to 76 — `atlas(materials, res)`

## patterns.py

* L6 to 10 — `pattern(*names)`
* L12 to 13 — `field(n, m)`
* L15 to 16 — `polar(a, y, x, z)`
* L18 to 23 — `trim(p, depth, waves, ruffle)`
* L26 to 60 — `lathe(kind, material, profile=None, origin=(0, 0, 0), arc=None, scale=(1, 1, 1), pleats=0, depth=0.0, flare=1.0, train=0, lift=0, asymmetry=0, scallops=0, scallop=0, neck=0, hem=None, hem_depth=0.5, hem_waves=22, trim_width=0.18, segments=64, rows=24, fur=None, density=55)`
* L62 to 77 — `pelt(points, radius, density, seed=9)`
* L80 to 81 — `fur(kind, material, points, radius=0.64, density=110, seed=5, samples=64)`
* L84 to 112 — `curve(kind, material, points, radius=0.35, samples=32, sides=10, turns=2, amplitude=0.44, taper=0.035, width=1.0, twist=0.0, count=6, spacing=0.57)`
* L115 to 120 — `sheet(kind, material, points, width=8.0, spread=1.5, pleats=7, depth=0.36, scallop=0.08, segments=44, rows=28)`
* L123 to 125 — `jewels(kind, material, origin=(0, 0, 0), size=0.21, points=None, count=15, faceted=False)`
* L128 to 135 — `cuff(kind, material, start=0.0, length=3.0, radius=1.25, fullness=0.48, folds=12, hem=None, segments=40)`
* L138 to 150 — `bloom(kind, material, origin=(0, 0, 0), radius=1, petals=7, layers=3, center=None, points=None, count=4)`
* L153 to 159 — `bow(kind, material, origin=(0, 0, 0), width=4, height=1.35, depth=0.55)`
* L162 to 170 — `fan(kind, material, ribs, panels=16, length=5.18, inner=1.66)`

## penelope.py

* L8 to 75 — `portrait(n, color, closed)`
* L77 to 88 — `textile(kind, color, res)`
* L90 to 97 — `face()`
* L99 to 120 — `head()`
* L122 to 143 — `lock(control, width, n, axis=(1, 0, 0), flat=0.43, twist=0, sides=9, polish=0.32)`
* L145 to 171 — `bangs()`
* L173 to 217 — `wave()`
* L219 to 231 — `front(short=False)`

## rose.py

* L11 to 31 — `garland(res)`
* L32 to 71 — `textile(kind, color, res, seed=27)`
* L73 to 86 — `bloom(center, radius, normal=(0, 0, -1), pale=False, detail=False, phase=0)`
* L88 to 103 — `gown(a, t, train, outer)`
* L104 to 119 — `skirt(train=0)`
* L121 to 158 — `bodice()`
* L160 to 181 — `sash()`
* L183 to 187 — `knot()`
* L189 to 201 — `tails()`
* L203 to 227 — `sleeve(side=1, glove=False)`
* L228 to 231 — `boots()`
* L233 to 261 — `bangs()`
* L262 to 272 — `curls()`
* L273 to 287 — `waves()`
* L288 to 297 — `flowers()`
* L298 to 311 — `veil()`
* L312 to 314 — `fan()`
* L315 to 317 — `handle()`

## winter.py

* L11 to 43 — `damask(res)`
* L45 to 85 — `textile(kind, color, res, seed=8, accent='#c9d3e7')`
* L87 to 88 — `unitmesh(p, zscale=1)`
* L89 to 94 — `lathe(profile, n=40, roundness=1.0, pleat=0, cx=0, cz=0)`
* L95 to 96 — `cord(p, r=0.05, n=18, facets=6, flat=1)`
* L97 to 99 — `ring(x, y, z, r, cx=0, n=40)`
* L100 to 106 — `mount(center, size, back=False)`
* L107 to 116 — `bow(x, y, z, w, h, mat='navy', back=False)`
* L117 to 122 — `ribbon(points, width, mat='navy')`
* L123 to 156 — `skirt(train=0)`
* L158 to 180 — `bodice()`
* L182 to 192 — `arm(side=1, glove=True)`
* L193 to 199 — `boot()`
* L201 to 229 — `cape()`
* L230 to 234 — `collar()`
* L235 to 237 — `ties()`
* L238 to 261 — `bonnet()`
* L262 to 270 — `bangs()`
* L271 to 273 — `wisps()`
* L274 to 294 — `waves(outer=True)`
* L295 to 312 — `fan()`
* L313 to 315 — `handle()`
