# claude / 006

2026-12-23T02:45:48.805206+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Close the necks and shoulder holes on the other five outfits, following claude-005.

## Starting revision and references

The claude-005 build, SHA-256 630b95e88a3b01700fb7c193fa007c4a57e513355fb7962564cdfdb1bc3eef60.

## Design decisions and tradeoffs

* Emerald, Rose and Winter call core.seal in their generators. Winter's neck is skin rising from the ivory collar, and its sleeve tops use the sleeve brocade.
* Violet and Crimson are fixed meshes. library/foundation.py appends closures to the frozen VV1.4 data. Nothing original is moved, removed or reordered.
* The shipped meshes no longer equal the baseline, so the motion comparison now loads the frozen meshes on the modern side too. foundation.check covers the shipped files instead: original data byte-identical, additions current.
* Violet and Emerald shoulders were already closed.

## Files and reusable components

library/foundation.py (new), wardrobe.py, emerald.py, rose.py, winter.py, vespers.bin, crimson.bin, body-foundation.md, legacy-outfits.md and current-state.md.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed, with 55 identical reference streams.
* Against claude-005, only the five outfit meshes changed in the JAR. Winter's peak without fan rose from 59609 to 59937 quads.
* Private renders of each outfit looking up, crouched and at the shoulder, plus mixed walk, sprint, raised arms, both hairstyles, stoles, bonnet, veil and capelet. Not every combination was viewed. No neck or shoulder opening seen.
* Level front and back, side, crouch and sprint views before and after differ by at most 17 pixels in a 300 by 300 frame.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — 76a2c76fe4a2c859c377bc17212253c9477bc449c5b106df866fc8ad1cbd7630

## Limitations and next task

Not launched in Minecraft.
