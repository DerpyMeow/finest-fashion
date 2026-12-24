# claude / 021

2026-12-24T17:54:50.044849+00:00 UTC
Status — done, waits for the first GitHub release

## Request and approved scope

Replace the one-click build file by one that downloads the finished JAR from the private GitHub repository into latest-jar, through a signed-in GitHub CLI. The mod itself is unchanged.

## Starting revision and references

main, c0c8e87, release 2.0.0.

## Design decisions and tradeoffs

* The file is now called `Download Finest Fashion.bat`, because it builds nothing any more. Building is `python source/build.py`, as before.
* It takes `Finest-Fashion.jar` from the newest full release. Drafts and pre-releases are not offered.
* Download into latest-jar/.download, compare the SHA-256 that GitHub reports, then replace. A different JAR that was there moves to other/previous-jars. If the checksum is already the same, nothing is downloaded.
* A signed-in account also needs access to the private repository. The file says so and names the account.
* Missing GitHub CLI or sign-in: the file asks before it installs or signs in.

## Files and reusable components

Download Finest Fashion.bat, .gitattributes, .gitignore (comment), README.md, source/README.md, source/build.py (comment), current-state.md.

## Validation commands and results

19 cases in throwaway folders whose names hold spaces, & and an apostrophe, 18 of them with a stand-in for gh: first download, update, already current, no folder, old JAR locked or unreadable, damaged or broken download, no checksum, no such file in the release, no release, no access, offline, signed out, gh missing with and without winget, file opened outside the project. The real gh against the real repository answers "Nothing has been released on GitHub yet". Fault found and fixed: an empty checksum stopped the file with a syntax error.

## Output name and SHA-256

No new JAR. latest-jar/Finest-Fashion.jar stays 4ff0c024e5afbd09f8becd8e4d0937d50c8bf1e1967cf92797d5142ad28a6dea.

## Limitations and next task

Not run: a real download, because no release exists yet, and a real sign-in or installation started by the file. Try the download once after the first release.
