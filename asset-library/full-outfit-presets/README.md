# Presets

`outfit-presets` has one page for each preset: its assets by ID, how it is shown at first, and adjustments that hold only there. The IDs carry no version, because a preset always wears the latest approved one. `outfit-preset-pictures` has six pictures of each from the real game: front, right, back, left, three-quarter and close-up.

The pages are written by `preset.py pages` from `other/preset-data`, which is what the build reads. Change a preset with `preset.py`, never in the page. Pictures are taken with

```
python instruct/showcase/showcase.py all --presets
```
