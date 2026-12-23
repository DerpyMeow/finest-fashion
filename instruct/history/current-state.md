# Handoff • December 22, 2026

Finest Fashion developer kit 1.0. Production mod 6.1.1. The last fashion revision is PV3, The Accused Duchess, the seventh entry and third Penelope look. It awaits the owner's first live check. The owner approved the other visual features and reported one remaining issue near the bare shoulder and neck from above. It is now fixed in the first six outfits, and PV3 is built closed, pending a live game check. See troubleshooting/body-foundation.md.

* Menu.java is a deliberately plain wardrobe menu on O. It picks a character and outfit and toggles items through Wardrobe.wear, has, on and flip, which the keys share. Its design, live preview and mixing between outfits are future work.
* Keep the seven entries, controls, matching portraits and performant hybrid meshes. Preserve the original .git and LICENSE at the destination. The mod ID and asset namespace are finest_fashion. The main class is dev.finestfashion.FinestFashion. The frozen baseline and source/extracted keep the old rudbeckia ID and dev.rubydress.Rudbeckia class, so wardrobe.py compiles a separate test copy for the baseline.
* Java source for the current mod was recovered. The new publisher rebuilds from that Java, editable resources, five recipes and the preserved baseline. No decompilation is required. A real ForgeGradle development workspace with mappings and wrapper is still optional local work.
* Work on outfits first unless redirected. No approved eighth outfit. Penelope can be expanded. Elise is a candidate for a different country-house aesthetic. Do not silently create a third character.
* PV3 uses N for a decorative wrist rope with its own arm pose. It is visual only. See the last section of technical/runtime-and-motion.md before touching arms, fans or slot 18.
* A future interface should allow mixing gowns, gloves, jewelry, fans and stoles. The present model binds character and accessories to the current look. Keybinds are enough for now. Equip animations, persistent loadouts and cross-outfit compatibility were deferred. The owner may delegate the interface to Claude.
* Ask whether a task is planning or implementation only if the request is genuinely ambiguous. No renders or videos unless requested. When usage is tight, preserve partial work with a clearly labeled checkpoint. Keep the most recent working JAR intact.

Export validation is recorded in other/validation. History files prefixed PV21 are preserved handoff notes for the old layout. Use today's root README for paths. The original project's name in older documentation is historical.
