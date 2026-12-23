# One file per generation

Run `python library/new_log.py claude`, `python library/new_log.py codex` or `python library/new_log.py chatgpt` once per approved implementation. The tool increments the largest numeric suffix for that agent, independently of other agents. It creates a file exclusively. Update that file until the run ends, including partial or failed work. Mark the outcome clearly. A repeated test build is part of the same generation. Planning discussions do not consume counters.

For simultaneous worktrees, fetch the other branch's logs before merging and renumber a conflicting new file. Keep previous entries intact. No Git commits are made by the helper. The first Codex record is this export. Earlier generations were not logged under this convention. See instruct/history and other/legacy/releases/catalog.json for their reconstruction.
