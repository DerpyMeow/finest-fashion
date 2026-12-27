# Finest Fashion - Asset Library System

------

### Details

- The asset library is a collection of assets within the mod in order to produce a system allowing outfits to be completely custom-made within the mod without issues
- The existing outfits will be cleanly ported into this system
- Assets that are only used in the latest update that added 10 new outfits will NOT be ported into this system but should still be preserved separately in the library, EXCEPT for being moved into an unintegrated folder
  - Any asset used by both an approved outfit and an excluded outfit should be eligible for migration, while preserving its existing behavior in both collections
- The asset library is used by Claude & ChatGPT to create new material for the mod through a set pipeline

------

### Asset Types

- There are 28 asset types

- Asset types are different parts of the character that can be edited, so one complete outfit has 28 variables

- Every asset has an ID, four parts

  - Reads as 'part1-part2-part3-verison#'
  - Part 1 is the asset group
  - Part 2 is the asset type
  - Part 3 is the asset number within the type, counting up and starting from 1, no leading zeros
  - Version # is the version of the asset, starting from 1 with no leading zeros
  - example: '5-2-1-3' is Lower body - skirt - "Blue Floral Skirt" (Version 3)

- The asset types are described below in the table

  - | Asset Group   | Asset Type                                          |
    | ------------- | --------------------------------------------------- |
    | 1-Character   | 1-Base Model Shape, 2-Face, 3-hair                  |
    | 2-Headwear    | 1-Hats, 2-veils, 3-earrings                         |
    | 3-Upper body  | 1-Bodice, 2-collar, 3-necklace, 4-waist, 5-ornament |
    | 4-Arms        | 1-Sleeves, 2-gloves                                 |
    | 5-Lower body  | 1-Underskirt, 2-skirt, 3-overskirt, 4-drapery       |
    | 6-Outerwear   | 1-Stole, 2-jacket                                   |
    | 7-Decorations | 1-Flourish, 2-bow, 3-ribbons                        |
    | 8-Handheld    | 1-Handpiece, 2-fan, 3-handbag                       |
    | 9-Finishing   | 1-Shoes, 2-hosiery, 3-nails                         |

- As of now, there is only one base model shape for the outfits, because we are excluding the 10 new outfits

- The rest of the asset types come from the existing parts of the presets

------

### Asset Storage Formatting

- Asset storage will follow the format below
  - /asset-library (a subfolder within the root folder, not the same as the current "/library\")
    - /asset-storage (stores all assets, grouped by type. Each folder should have the asset itself. notes on how it was done go in /reference-material, which is another folder. There should still be instructions and materials to reproduce the asset within the individual asset storage folder, in another subfolder called /reproduce. Each asset should be named by its ID correctly. Another subfolder called /specific-fittings should be in the asset's folder, detailing position and size changes when placed in certain situations. Asset position and size will still remain changeable by the slider in the editor. Every version of the asset should be stored in the asset's folder, with the every version including the latest being put in a subfolder called /versions, and the latest copied into the main folder of the asset without it's version number.)
      - /character
        - /base-model-shape
        - /face
        - /hair
      - /headwear
        - /hats
        - /veils
        - /earrings
      - /upper-body
        - /bodice
        - /collar
        - /necklace
        - /waist
        - /ornament
      - /arms
        - /sleeves
        - /gloves
      - /lower-body
        - /underskirt
        - /skirt
        - /overskirt
        - /drapery
      - /outerwear
        - /stole
        - /jacket
      - /decorations
        - /flourish
        - /bow
        - /ribbons
      - /handheld
        - /handpiece
        - /fan
        - /handbag
      - /finishing
        - /shoes
        - /hosiery
        - /nails
    - /engine (any code needed to help outfits and assets be created within the development process)
      - /creation-engine (used to help create an asset and refine the details)
      - /compatibility-engine (used to help an asset work with other assets, also includes tests needed to pass before completion)
      - /other-engine (any engine files that don't fit the other two folders)
    - /reference-material (includes .md files with notes and instructions on how to build certain things and what works and what doesn't. any other file type may also be in those folders.)
      - /asset-creation
      - /asset-detail-refinement
      - /asset-compatibility
      - /other
    - /asset-library-formatting
      - this document
      - anything relevant for preserving the format
    - /full-outfit-presets (stores data on preset outfits. Assets used in the preset outfits are not stored here, but in the main folder. This folder will be used as reference for new outfits)
      - /outfit-presets (one .md for each outfit)
        - (preset name).md (contains a list of asset IDs used in the preset plus notes on adjustments made to them. Meant to be read as reference during development, not like a JSON file. Preset name shouldn't be numbered but should conserve its name from the existing preset list, with spaces instead of dashes. Empty asset types are allowed in outfits for toggleable things.)
      - /outfit-preset-pictures
        - /(folder named with the same name as the .md in the notes folder, one folder per outfit)
          - (contains a minimum of 6 in game angles of the preset outfit, but more are allowed.)
    - /old-library (the entire old /library file will be in here to preserve it for reference. A .md folder will be in here too explaining that this is the old library from before this update)
    - /pending (the active work directory while creating assets and presets, used during development)
      - /pending-assets (subfolder with proper nomenclature required)
      - /pending-outfit-presets (subfolder with proper nomenclature required)
    - /asset-development-pipeline (contains written details on how assets are developed)
    - /unintegrated (anything that is retired, assets and outfits. If something is in here, it does not exist in game and it's asset ID is skipped. Should start out containing assets created just for the 10 new outfits in the last update that aren't used by other older outfits, also including the presets themselves for those 10. The 10 new outfits currently exist in the game but need to be stuffed here instead of ported to the new system, thus making them unplayable for now.)
    - /other (contains anything else needed)

------

### Implementation

- Nothing will change in game yet, this system is going to be used to help the developer create new assets and to ensure when players put pieces together to build a custom outfit, they fit okay. If an asset group doesn't have an in game toggle, don't add one, just still create them in the files.
- Every asset must fit together with every other asset, and whenever something new is added, it will be made to work with every other asset, even if specific instructions are needed in that asset for compatibility with certain assets. There will only be one asset per asset type in a complete outfit
- A new folder with it's subfolders will be made in the root directory, the old library put into it as per the instructions
- Asset IDs should never appear in game, instead the friendly name should
- Preset outfits contain assets, when a preset outfit is customized, it becomes a custom outfit, which already has a saving system
- The existing assets should be able to cleanly migrate into this system, nothing in game should change much, as this is building a development tool
- Asset IDs should never be reassigned, if they are retired then they are skipped. A friendly name for every asset and outfit should be stored within the relevant locations in the library.
- /library shouldn't be moved into the new folder until complete compatibility is garunteed. 

------

### Development Pipeline

- Creating an asset in development will follow a specific pathway. Creating a preset outfit will follow a similar pathway but different.
  - Asset development pipeline: (this can be done multiple at a time, with many images and a long specifications list inputted)
    - ChatGPT consulted with references for feasibility
    - Once the specific asset has been determined, ChatGPT will create a prompt with specifications for Claude's generation
    - The dev will upload the specifications from ChatGPT along with reference images, then paste the prompt
    - Claude will ask any clarifying questions if needed
    - Claude generates the specific asset (using the /pending folder within the library until finalization)
    - Claude polishes the details of the asset to be to the expected quality level
    - Claude tests the asset in every single scenario if possible
    - Claude fixes any mistakes found with the asset
    - Dev confirms asset
    - Once finalized, the asset gets permanently added to the library, leaving /pending
    - The asset becomes available as an option in the editor for the category
  - Preset development pipeline:
    - ChatGPT consulted with references for feasibility
    - ChatGPT decides what new assets are needed for creation of the specific preset outfit
    - Each asset follows the asset development pipeline, while the pending outfit is in /pending
    - The assets are tested together and must create a final outfit that is as close to the specifications and reference photo as possible
    - Dev confirms outfit
    - The preset is saved in the mod files, also leaving /pending and moving to the final folder in the library

------

