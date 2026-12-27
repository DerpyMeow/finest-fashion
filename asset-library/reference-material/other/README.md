# Other notes

* [Saved looks](saved-looks.md): how the mod reads them, and what happens to pieces that rest.
* The history of all designs is in `instruct/history` and `build-log`, the older library in `old-library`.
* How the 22 outfits came into the library: `other/migration` has the scripts. `gather.py` took the 2.1.1 files apart into panels, `migrate.py` compared all of them, gave each distinct one an ID and wrote the plans in `other/assembly`. They ran once and are kept as a record. Panels count as the same if no point is further away than 0.0005 pixels and the cloth is identical pixel for pixel. That is only the rounding of the old files.
