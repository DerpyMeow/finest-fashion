# A new outfit

An outfit is a preset made of assets. The way from the reference to the game is described in the asset library:

* [Asset pipeline](../../asset-library/asset-development-pipeline/asset-pipeline.md): one garment, face, hairstyle or accessory
* [Preset pipeline](../../asset-library/asset-development-pipeline/preset-pipeline.md): the whole outfit
* [Handoff for ChatGPT](../../asset-library/asset-development-pipeline/handoff-for-chatgpt.md) and the [specification](../../asset-library/asset-development-pipeline/specification-template.md)

What experience adds:

1. Review reference/latest. Record chapter, front, back, sleeves, jewelry, closing and movement. Where a view is missing propose the least conspicuous construction. Label what is seen, inferred and optional. While planning stop here.
2. Reserve a log when the work is approved.
3. Begin with the body of the garment: full coverage below, both lengths, sleeves, shoes. Then hair, then jewelry and accessories.
4. Choose a face and hair by ID. The portraits are shared, so do not change one for a new outfit.
5. Shared generators serve all outfits. Give a function a parameter whose default is the old behavior, and run `asset.py reproduce all`.
6. The preview for the owner is made with [the showcase](../showcase/README.md), never with plain screenshots.
7. Raise `Mail.VERSION` only if the form of the messages between client and server changes. An older version shows a base it doesn't know as the first outfit.
8. A test should not compare a new outfit with a frozen file that is older than it.

To refine an outfit, open only the assets concerned with `asset.py edit`. Everything else stays byte for byte the same.
