# claude / 046

2026-12-31T21:52:47.388196+00:00 UTC

Status — build tools only. No new version, no release, nothing in the mod changed.

## Request and approved scope

"refine your build tools to make the jar building time as fast as possible", then "push and commit when done, don't release". Same JAR, same checks, less time.

## Starting revision and references

4.0.0, commit 66d50567. Measured first: a build without checks took 217 s. 95 s of it packed pictures, 80 s put the assets together, 10 s read the library. A complete run of the checks used to take 23 to 37 minutes.

## Design decisions and tradeoffs

* **Keep what is finished** (`other-engine/shelf.py`). Each of the 491 files of the wardrobe is kept packed, together with the SHA-256 of every file it was made from and of the Python behind it. No dates, no sizes. Line endings of text do not count, because Git changes them by itself. The library check still reads every asset in every build.
* **Side by side** (`other-engine/shop.py`). The jobs that are left run in several processes, as many as memory and cores allow. Two builds may share the shelf.
* **The JAR is written from packed pieces**, then read back whole and compared with the checksums. A damaged piece is thrown out, the build stops, and the next one makes it anew.
* **The packing of pictures** tries the same row filters as before and gives the same bytes, but works in strips and drops hopeless filters early (`generators/pack.py`). A packed picture is also found again by its pixels.
* **The checks** all run every time, nothing of them is kept. Most now run in a Java with one processor and the simple collector: the same result for 16 instead of 26 processor seconds (`GaitCheck`). They run below normal priority. A new one starts only while 10 GB of memory are free. All failures are named at the end, not only the first.
* **Nothing is kept under a wrong sum.** If an asset, a plan, a Java source or a generator is saved while a build runs, the build stops and says which file it was.
* Two older gaps closed on the way: the kept light of the salon now also depends on `racks.py`, and the order of new cloths in a plan no longer depends on chance (`assemble.sheet`).
* Tried and dropped: a faster way of measuring inside the checks brought 4 percent. The test sources are unchanged.

## Files and reusable components

New: `other-engine/shelf.py`, `other-engine/shop.py`. Changed: `assemble.py`, `assetlib.py`, `wardrobe.py`, `library_check.py`, `forge_check.py`, `generators/pack.py`, `generators/racks.py`, `generators/chamber.py`, `source/build.py`. Guide: source/README.md, "Supported route".

`FINEST_FASHION_SHELF` puts the shelf into another folder. What was not used for a month is removed.

## Validation commands and results

| | before | now |
|---|---|---|
| JAR without checks, little or nothing changed | 217 s | 8 s |
| JAR without checks, from an empty shelf | 217 s | 107 s |
| Forge comparison, sources unchanged | 11 s | 1 s |
| JAR with all checks | 23 to 37 min | 23 min 17 s (claude-047: see there) |

* Every build above, with the cache and without: SHA-256 of the released 4.0.0.
* 17 changes one after the other in a copy of the project (picture, shape, umbrella, preset piece, leftover cloth and panel, fitting rule, preset text, plan, Java, version, wood, light of the rack): the JAR from the cache is the same to the last byte as one from an empty shelf.
* One wrong byte in a kept piece: the build stops, the next one is right. A missing piece: made anew. One wrong byte in an asset: the library check stops the build.
* A review of the code found nine gaps, all for files saved in the middle of a build or an ingredient missing in a key. All are closed, and each was tried.
* `wardrobe.py test` passed. `asset.py reproduce all`: 745 of 745 the same again. `assemble.py compare` with 4.0.0: 407 files the same. `forge_check.py`: all 1406 outside references match.
* All 138 release checks on 4.0.0, in several runs because other games needed the computer: 136 passed, 2 failed. Both faults are in 4.0.0 itself, see below. **Corrected afterwards:** this log first said that three times as many checks finish per minute. That came from a short mix beside other programs and does not hold for a whole build. Timed in one piece on a quiet computer, `source/build.py` took 1397 s, no better than the best runs before. claude-047 goes on from there.

## Output name and SHA-256

No JAR published. The new tools build 4.0.0 to the last byte: e1cb6b6e8cf2fcc9e032e5cee9be9e0083d4db0ac28f91dad867d0dfa29f5465.

## Limitations and next task

* **`LookCheck` fails on 3.4.5 and 4.0.0**, with the old tools as well; 3.4.4 passes. A look on `rose` with the hair 1-3-2 taken from `winter` is not the same after saving and loading. Likely the redirect of her hair in `Look.java` since 3.4.5.
* **`GaitCheck` fails for `tealmedallion`**: her hair moves 6.54 px in half a tick, the limit is 6.5. Known since 3.4.4.
* Until both are corrected, `source/build.py` publishes no JAR. Not corrected here, because fixes are updates of their own.
* Lesson: a game beside the checks can take 5 GB within seconds. Count what is free before every start, not once at the beginning.
