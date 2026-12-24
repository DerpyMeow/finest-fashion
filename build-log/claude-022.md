# claude / 022

2026-12-24T18:43:15.037957+00:00 UTC
Status — done

## Request and approved scope

`Download Finest Fashion.bat` also fetches from origin and pulls the current branch of the folder it lies in. The mod is unchanged. Release 2.0.0 was published before this (tag v2.0.0 on cab1257, JAR attached).

## Starting revision and references

main, cab1257.

## Design decisions and tradeoffs

* The pull comes first, then the JAR. It is `git fetch origin` and a fast-forward to origin/<current branch>. No merge commit, rebase, stash or change of branch, so own work can't be lost.
* If the pull is not possible (own changes in the way, own commits beside those on GitHub, offline, no branch, no Git), the JAR is still fetched. The window stays open and the exit code is 1.
* A folder without .git (a ZIP) and a branch that is not on GitHub are no errors.
* The pull can replace the running file, and Windows reads batch files while they run. The new file is therefore started from the same line as the pull.

## Files and reusable components

Download Finest Fashion.bat, README.md, source/README.md.

## Validation commands and results

14 cases in clones of throwaway repositories: up to date, behind, behind with a longer and a much shorter version of the file itself, another branch, own edits elsewhere and in the way, an untracked file in the way, diverged, ahead, offline, detached, unpublished branch, no Git. The 19 cases of claude-021 again, one of them now a real download of v2.0.0. All passed. In the real folder: up to date, JAR current, nothing changed. Fault found and fixed: a small temporary file stayed behind after a pull.

## Output name and SHA-256

No new JAR. latest-jar/Finest-Fashion.jar stays 4ff0c024e5afbd09f8becd8e4d0937d50c8bf1e1967cf92797d5142ad28a6dea.

## Limitations and next task

A pull of real changes from GitHub was not run, because the folder was up to date. Two copies started in the same second can pick the same temporary file name, then one stops with a wrong message.
