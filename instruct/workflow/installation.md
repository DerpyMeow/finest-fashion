# Installing and getting the JAR

This used to be in the README, which since December 26, 2026 only describes the mod in the game.

## Installation

1. Install Forge 47 for Minecraft 1.20.1.
2. Close Minecraft and remove any older version of this mod, including *Finest-Fashion-Atelier.jar* and ones named Manhwa Wardrobe or Rudbeckia.
3. Put `Finest-Fashion.jar` in your `mods` folder. Never keep two versions of the mod there.
4. Start the game, join a world and press **O**.

**Playing with others.** You can join servers without the mod. Then only you see your look, it is kept on your computer, and there are no mannequins. If the server has the mod, everybody who joins needs it too, because of the mannequin.

## Getting the JAR

The finished JAR isn't among the files of this repository. It is attached to the [releases](https://github.com/DerpyMeow/finest-fashion/releases). On Windows 10 or 11, double-click **Download Finest Fashion.bat**. If you cloned the repository with Git, it first pulls the latest changes of the branch you are on. Your own changes are never overwritten: if they get in the way, the file says so and leaves the project files alone. Then it fetches the newest release, checks that the file arrived complete and puts it into the folder `latest-jar`. A different JAR that was there moves to `other/previous-jars`.

You need the [GitHub CLI](https://cli.github.com/) and a GitHub account. If the tool or the sign-in is missing, the file offers to take care of it. While the repository is private, its owner also has to add your account as a collaborator. The window closes when it is done and stays open if something goes wrong.

To build the JAR yourself or change the mod, see the [developer guide](../../source/README.md).

The wardrobe is in `config/finest_fashion`. Switches chosen in versions before 2.0 are taken over from `config/finest_fashion-wardrobe.txt`, which is left as it is.
