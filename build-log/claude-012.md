# claude / 012

2026-12-23T05:33:55.557349+00:00 UTC

Status — complete, live game check pending

## Request and approved scope

Implement instruct/AV2-Reconstruction-Brief.txt in full. A visual reconstruction of the existing `obsidian` entry. No ninth outfit, new control, accessory or gameplay change.

## Starting revision and references

The claude-011 build, kept in source/build/previous/Finest-Fashion-obsidian-av1.jar. The photographs used, and what each supports, are listed in instruct/design/couture-construction.md.

## Design decisions and tradeoffs

* Face first. Proportions were measured from the straight portrait into one landmark file, which now drives mesh, portrait, blink and tears.
* The hood was rebuilt from its outline: peaked crown, deep V, flat folded planes, visible lining. The back and the whole lowered state are interpretations.
* The body stays at standard height. The gown's seam moved down to y 13 to give the long fitted line, so the skirt is shorter than in the photographs.
* The head keeps the mod's stylized scale. It is larger against the body than in life, and the hood is wider to match.
* The neck now bends between chest and jaw. Private stills showed an open stump with the hood off and the head fully up or down.
* No emissive layer, shader or projected photograph.

## Files and reusable components

New: characters/anok_landmarks.json.
Rebuilt: generators/anok.py, generators/obsidian.py. Changed: characters/anok.json, outfits/av1/obsidian.json, Couture.java (motion weights, hand target, throat), tests/ObsidianCheck.java, geometry ledgers and manuals.
Test changes: the hood slot now expects one more panel, the throat. New assertions check that the sheath join is still, the throat stays on the chest at its base and fully follows the head at the top, and the rim lies within .45 pixels of the hand target.

## Validation commands and results

* `python source/build.py` and `python library/wardrobe.py test` passed. 55 reference pose streams are identical.
* ObsidianCheck: 144 states standing and crouched, reserved values, blink, 8 pose interruptions, train sweep and settling. Trains reach 15.3, 27.5 and 45.5 pixels.
* MenuCheck 88 item clicks. ArmCheck 256 first-person views.
* Budget: 63,042 generated quads at most, 63,822 drawn. The limit is 65,000, so little room is left. The first candidate exceeded it and was not published.
* Against AV1 only obsidian.bin, obsidian.png and Couture.class differ. Every other entry is byte-identical.
* All sources compile against the installed Forge 1.20.1 client.
* An edge scan lists only intended openings. Poses reviewed in private stills: idle, head turns, crouch, sprint, runway walk, sharp turn, jump, ride, hood pose, first person, overhead and below the hem.

## Output name and SHA-256

latest-jar/Finest-Fashion.jar — e2a29fa38a92eb070d953ac55af8c7cc5618d72aaa4524533f79c935e23e3cd3

The JAR is +0.7 MB against AV1.

## Limitations and next task

Not launched in Minecraft. FPS, shader packs, live clipping, stairs and uneven ground are unverified. This look draws more geometry than AV1, so check FPS first on slower machines. In the hood pose the hand rests at the rim. It has no separate fingers and does not grip. The train has no terrain collision. First live check: the Obsidian Couture line in instruct/workflow/qa.md.
