# claude / 039

2026-12-30T07:48:08.171312+00:00 UTC

Status — finished, a candidate for the owner to check

## Request and approved scope

Release 3.4.0, the last candidate before the owner decides about going public ("Final Release Readiness", 2026-12-30). Finer hair for the 50 single hairstyles, a finish for the 17 outfits of 3.1, no lag at the first use of an outfit, outfit keys that reach every preset, a quiet update notice that can be switched off in the chat, logo and author, a license review, a README for players, a last search for faults and the full tests. No new outfit, hairstyle or function beyond that. Version 3.4.0 only. Nothing is announced or made public. The owner allowed autonomous work, commit, push and a private release.


## Starting revision and references

Starts from 3.3.0 (4aa8bd7). References: the hair of Emerald Heiress, The Accused Duchess, Celestial Duchess, Rose Princess, Rosé Empress, Woodland Heiress and Winter Blossom, and the outfits as they stood in 3.3.0. The logo is the picture the owner supplied, unchanged apart from its size.


## Design decisions and tradeoffs

**The outfit keys.** Cause: a wardrobe stored its rotation as a fixed list on the day it was made. Outfits that came later were never put into it, so J and K went past all of them. The first correction would have been to add them once more by hand. Instead a wardrobe now also remembers which presets it has seen (`Trunk.known`). Whatever is new joins the rotation beside its neighbors, whatever is gone leaves it, and what the owner of the wardrobe took out stays out. An old wardrobe has no such list. It gets the full rotation once, in the usual order, and keeps the saved looks it had in it. Looks, dyes, favorites, settings and what is worn are not touched. A second fault: quick presses sent one message each and ran into the limit of the server, so the player saw one outfit and the others another. Presses are gathered now, and only the last one is sent.

**The pause at the first use.** Measured with a fresh process for every run, not guessed. There were several causes, one behind the other:

* Java compiled the pose of a garment for the first few cuts it saw, met another kind of piece and threw the compiled code away again, 37 times while all outfits were chosen once. `Rehearsal` poses a small set of pieces of every kind on a thread of its own while the title screen is up. It loads no outfit and touches no graphics memory. It borrows the table on which every figure is posed, so it has to be over before the first frame of a world: in the two-player test the hand of the first person took a sleeve of the rehearsal for one frame, three times in six starts.
* The preparation of a mesh ran inside the frame that first drew it. It runs with the loading now.
* The small picture in the notice was read back from the graphics card at once, which waits for the card. It is fetched a few frames later.
* The pictures of the salon were read from the disk one after another.
* The helper threads had the lowest priority. A busy computer left them standing in the middle of a step the whole game had to wait for.

Nothing is loaded that was not asked for, and no picture or mesh got coarser.

**The update notice** (`Herald`). One request over HTTPS for each start of the game, with a time limit for the connection and for the whole answer, at most a few kilobytes, no name, no address of a player, no key. Only a stable version that is really newer is announced, once, in the chat. The part in brackets runs a command of the client that turns the notice off on this computer. No link, no download. Every failure is silent. **The address it asks is not live**, because the repository is private. It answers from the day the owner makes releases public.

**The hair.** The table of all fifty with old and new versions is in claude-039-pieces.md. `parted` lays one to three narrower strands on a broad lock. Every curl has a second strand. Nothing was multiplied evenly. See design/hair-fundamentals.md.

**The outfits.** 142 pieces have a new version, all listed in claude-039-pieces.md. `generators/finery.py` holds the finer ornaments and the raised embroidery. See the last chapter of design/outfits-3.1.md. All assets of the seventeen belong to one outfit each, so the next versions change nothing else. Faces, hair, shoes, fans, bags and umbrellas were left alone.

**The seat.** The new raised embroidery showed an old weakness: cloth that gives way to the legs or to the saddle moved both sides of a thin tube apart, so stems turned into bars. `Mesh.cord` finds thin tubes, and they follow their middle line now. The ends of the longest trains lay folded over behind the saddle, because a train was unrolled straight backwards instead of away from the wearer in every direction. `KneeCheck` weighs that by area now, not by the number of points, and looks at every point of small meshes. The limit is still 2 %. By that measure the grand Glacial Procession had 6.6 % in 3.3.0 and has 0.1 % now, the grand Crimson Opera Robe 2.3 % and 0.3 %.

**Capes and linings.** The free lower edge of a long cape takes a longer way from the back to the arm, because it broke off in a step beside the elbow. The lining of an overskirt keeps a little further back in the saddle, and a lining with a hem of its own hangs half a pixel shorter in water and air. What is measured on an outfit is remembered for each set of visible pieces, now that it is measured beside the game.

**The click in the chat.** Forge passes a client command on only if it was typed. A click on *Disable update notifications* would have gone to the server as an unknown command. The click is caught on the chat screen now and never leaves the computer.

**License.** The owner would like *All Rights Reserved*. `LICENSE` has been The Unlicense since the first commit (8b90f02, 2026-12-22), and the history has commits under two names. What was given to the public domain cannot be taken back, so the license was not changed and the metadata, the README and the file say the same. The owner has to decide about later versions.


## Files and reusable components

* Java: `Trunk`, `Chronicle`, `Closet` (rotation, presses), `Rehearsal` (new), `Composer`, `Wardrobe`, `Gait`, `Purse`, `Parasol`, `Loom`, `Weave`, `Portraits`, `Avatar`, `Hands` (first use), `Herald` (new), `Taste`, `Salon`, `FinestFashion` (update notice).
* `mods.toml` (author, logo, description), `finest_fashion.png` (the supplied picture at 256 by 256, because the list of mods shows it at 100 and 900 looked grainy there).
* Generators: `tresses.py`, `finery.py` (new), `season.py` and the seventeen outfit modules, their masters in `outfits/ga1`.
* Checks: `RotationCheck`, `UpdateCheck` (new), `RestCheck`, `KneeCheck`, `Stress` (keys, first use of every outfit, clicks in the chat, list of mods), `duet.py` (both players use the keys, and each must see where the other one ended).
* `showcase.py` starts test games so that they never ask the internet for a version.
* README, design/outfits-3.1.md, design/hair-fundamentals.md, history/current-state.md.


## Validation commands and results

All games ran on the RTX 3050 and one Dell monitor, in throwaway worlds.

* **Keys in the game** (`stress.py --plan`, steps `turn`, `aged`, `bind`): 43 outfits, each exactly once forward and once back, in a new wardrobe, in one converted from a list of 26 outfits, and with other keys assigned. 40 presses without any pause ended at the 40th outfit, and the server had the same one after a restart. A look of one's own between the presets does not disturb the round.
* **Update notice in the game** (`news.py`, a stand-in server on this computer that answers with version 9.9.9): the line appeared once on joining, the click turned it off on this computer, the setting was saved, nothing came at the next start. The server received one request with no name, no key and no data of a player. Without a server nothing was shown.
* **All checks of the build** on the finished state: 79 of 79. `library_check.py` 897 assets whole, `preset.py check`, `asset.py reproduce all` 737 of 737.
* **Two players in one world** (`duet.py`): three runs, both use the keys and each sees where the other ended, switching the notice off stays on one side, leaving and coming back. The guest leaves, the host sees nobody. `--tour`, every preset and special looks from one to the other: two runs. A guest with 3.3.0 in a world with 3.4.0: passed. Both games ran on this one computer.
* **BSL 8.4** together with the other mods of the owner's test setup: the seventeen outfits in front and behind.
* **First use of all 43 outfits**, a fresh game each time, one outfit after the other with nothing warmed up (`first next`), RTX 3050, two runs each in alternation. Another project's programs were running on the computer, so single numbers scatter:

  | | 3.3.0 | 3.4.0 |
  |---|---|---|
  | Until an outfit is there, median | 355 and 350 ms | 200 and 200 ms |
  | 95 of 100 | 599 and 552 ms | 412 and 430 ms |
  | slowest | 736 and 644 ms | 449 and 680 ms |
  | longest single frame | 145 and 137 ms | 46 and 70 ms |
  | the same under full load, slowest / longest frame | 2470 / 307 ms | 882 / 127 ms |
  | with BSL and the other mods, slowest / longest frame | 1787 / 327 ms | 820 / 128 ms |

* **Speed when nothing changes**, three alternating runs, the calmest of each: Porcelain Reverie 4.6 ms in 3.3.0 and 4.1 ms now, Scarlet Regent 7.2 and 5.3, Midnight Arcade 11.3 and 10.2, Royal Masquerade 8.8 and 10.4, Pearl Regalia 8.1 and 9.3, the salon 22.1 and 23.8, quick choosing 26.8 and 28.8, mixtures 30.2 and 20.2. The older outfits cost what they did. The finer ones cost one to two milliseconds more at most, and the spread between two runs of the same version was larger than that.
* **Endurance**: 17.5 minutes without a break, ten rounds of every outfit, the keys, the whole salon, 400 random clicks, twelve dressed figures, three reloads and two returns to the world. Memory in use 1433 MB after the first round and 1426 MB after the last, no graphics error, no exception of the mod.
* **The 26 older outfits, point by point**: in thirteen movements nothing lies more than 0.7 px from where it was in 3.3.0, except on the side saddle, where the trains and their edges were corrected on purpose. `crimson`, `verdant` and `regentstately` have finer hair, because the owner gave them single hairstyles in 3.2.
* **Mixtures** (`compat.py --random 300`, seeds 31 to 34): 84, 92, 85 and 92 measured layers stand out, 81, 87, 83 and 93 in 3.3.0. No broken point in 1200 looks. A sixth of the plan of everything with everything: 4,753 square pixels in all where an inner layer is seen through an outer one, 5,099 before. The 43 outfits themselves: 5,043 and 4,920. Rose Soiree and Crimson Opera Robe were looked at from close by: petals, crystals and leaves that stand up from the cloth. Pearl Regalia is a real flaw, see the limitations (corrected after the release, an earlier text of this line counted it as decoration without a proper picture).
* **List of mods in the game** (`modlist`): logo, DerpyMeow, 3.4.0, The Unlicense.

## Output name and SHA-256

`latest-jar/Finest-Fashion.jar`, 344,863,046 bytes, SHA-256 `875e24cd87561e10ee00bbd971ef53b42142137945d95ac45e8b80d33aa9b1bc`. Made by `source/build.py` in a clean worktree with every check, 1354 outside references match Forge. `duet.py`, `duet.py --tour`, the keys, the update notice and the list of mods were run once more with the finished file on the RTX 3050.


## Limitations and next task

* **The update notice asks an address that does not answer yet.** The repository is private. When the owner makes its releases public (planned with 4.0.0), it works without a change to the mod. If the public address will be another one, `Herald.SOURCE` has to be changed in a version before that.
* **License.** See above. The owner decides, before anything is public.
* What is left in mixtures: an emerald underskirt under the Glacial Procession overskirt on a side saddle, a thin strip of the Blush Rose skirt over the lap in a deep crouch, an underskirt seen through a slit or behind her on a saddle, single flecks under sheer cloth. Long straight hair fans out over the skirt on a saddle.
* **Pearl Regalia in a crouch**: the ivory underskirt comes through the black overskirt, two slivers at the front of the waist and a few flecks lower down. Found after the release. The pictures of 3.3.0 show the same places; the higher number for the crouch in this release is only the embroidery that stands on the robe, it is the same when she stands. Not repaired in 3.4.0, repaired in 3.4.1 (claude-040).
* Rose Soiree: a small dark ragged spot in the hem at her left side, seen only from below the floor, also in 3.3.0. The cause was not looked for.
* The finer outfits have more to draw, up to 198,000 quads (Midnight Arcade, 152,000 before). A crowd that wears only those is heavier than one in the older gowns.
* Not tested: a dedicated server with a client (its terms have to be accepted by the owner), players on two computers, shader packs other than BSL, other graphics cards than the RTX 3050.
* Nothing else is planned. The ten outfits in `unintegrated` stay where they are.
