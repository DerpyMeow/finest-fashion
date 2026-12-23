# Reproducing the starting state

The original PV2.1 ZIP remains available in the historical recovery packs. It used the VV1.4 base as the source of fixed resources. The live kit separates these resources under source/src/main/resources and keeps the baseline for template extraction and pose tests. Never replace a new release with an unreviewed legacy build.

On a fresh extraction run `python other/validation/verify.py --kit`. Checksums cover initial files other than the checksum file itself. Added files such as the existing LICENSE are allowed. After an intentional code change, use the same script without --kit to compare the latest JAR to the day-one expanded artifact. Differences are reported as filenames. For later comparisons use a copy of the last approved artifact or a prior Git worktree. Different JDK and NumPy releases may change compiled bytes. Compare decoded content and run behavioral checks before judging a regression.

For long-term work inspect git status including ignored paths. The generated latest JAR is local-only. A fresh clone can build it with Python. Source/extracted and the frozen baseline are intended tracked inputs to verification. Reference art and the history store should stay private. Do not publish the repository without reviewing the provenance of its contents. The source metadata's license string is preserved. No license was inferred or supplied for the user's Git project.

Use separate Git worktrees if Claude and Codex run simultaneously. Work on different scopes, especially when editing wardrobe.py, Wardrobe.java or shared profiles. Keep reference/latest local to the working tree. Merge the source changes first and rebuild once from the integrated branch. Do not resolve a conflict by picking one agent's generated JAR.
