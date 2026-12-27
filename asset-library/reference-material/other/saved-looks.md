# Saved looks

Players save looks in `config/finest_fashion/wardrobe.json`, servers keep a copy with the world, and mannequins and shared texts use the same form.

## Identities

A saved piece names its source as before (`"from": "rose"`) and since 2.2 also its asset (`"asset": "5-2-7"`). If the source is unknown, the asset finds it. The text names no version, so every look wears the latest approved one. Versions before 2.2 ignore the new entry.

## The ten outfits that rest

The owner decided to replace their pieces for good. When a look is read that wears one of them,

* the outfit becomes its heir from `other/retired.json`, and every single piece the same piece of the heir. If the first heir has none, the next is asked. If nobody has one, the place stays as the outfit has it.
* Name, switches such as the grand skirt and the fan, stockings, nails, handbag and skin color stay. Colors, place and size of a replaced piece are dropped, because they were made for another shape.
* Changes to one of the ten presets themselves are dropped, so they do not become changes of the heir.
* It disappears from the rotation and the favorites. An empty rotation is filled again.
* The player reads once that outfits rest and that others take their place.

Before the file is changed, the mod copies it to `wardrobe-before-2.2.json` beside it. Whoever goes back to 2.1.1 can rename it. A server or world changes its copy when it is next saved and keeps no old one.

A look that comes back from a player with an older version is treated the same way. The outfit does not return by itself if it is approved again later: what was replaced stays replaced.

## Retiring an asset later

`asset.py retire ID --heir OTHER` writes the line into `other/retired.json`. No code changes.

RestCheck tests all of this with 250 old looks before every release.
