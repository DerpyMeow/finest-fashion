@echo off
rem Double-click to update this folder from GitHub and to get the newest released mod.
rem The project files are pulled on the branch you are on. The JAR lands in the folder latest-jar.
rem This window closes when it worked and stays open if something went wrong.
setlocal EnableExtensions DisableDelayedExpansion
set "REPO=DerpyMeow/finest-fashion"
set "JAR=Finest-Fashion.jar"
title Finest Fashion
set "SELF=%~f0"
set "STALE="
cd /d "%~dp0"
set "NOTE=%TEMP%\finest-fashion-%RANDOM%%RANDOM%.txt"
set "STAGE=latest-jar\.download"
if not "%~1"=="pulled" (
  echo.
  echo  Finest Fashion
  echo  ==============
  echo.
)
if not exist "source\build.py" (
  echo  This file has to stay in the main folder of Finest Fashion.
  echo  If you opened it inside a ZIP file, extract the whole ZIP first.
  goto failed
)

rem ---- The project files. Only a plain step forward is taken, so work of your own is never touched ----
if "%~1"=="pulled" (
  echo  The project files were updated from GitHub.
  goto tool
)
if not exist ".git" (
  echo  This folder was not cloned with Git, so only the JAR is updated.
  goto tool
)
set "STALE=1"
call :findgit
if not defined GIT (
  echo  Git was not found, so the project files can't be updated. It is at https://git-scm.com/
  goto tool
)
set "BRANCH="
"%GIT%" symbolic-ref --quiet --short HEAD >"%NOTE%"
set /p BRANCH=<"%NOTE%"
del /q "%NOTE%"
if not defined BRANCH (
  echo  No branch is checked out here, so the project files can't be updated.
  goto tool
)
echo  Looking for changes on the branch %BRANCH%.
"%GIT%" fetch --quiet origin
if errorlevel 1 (
  echo  The changes could not be fetched from GitHub.
  goto tool
)
"%GIT%" rev-parse --verify --quiet "refs/remotes/origin/%BRANCH%" >nul
if errorlevel 1 (
  echo  The branch %BRANCH% does not exist on GitHub, so there is nothing to pull.
  set "STALE="
  goto tool
)
"%GIT%" merge-base --is-ancestor "refs/remotes/origin/%BRANCH%" HEAD
if not errorlevel 1 (
  echo  The project files are up to date.
  set "STALE="
  goto tool
)
rem The pull may replace this very file. Windows reads a batch file while it runs, so the new one
rem has to be started from the same line. Nothing after it is read when the pull worked.
"%GIT%" merge --ff-only --quiet "refs/remotes/origin/%BRANCH%" && "%SELF%" pulled
echo  The changes from GitHub don't fit onto your own changes or commits. Yours were kept as they are.

rem ---- The command-line tool of GitHub ----
:tool
call :findgh
if defined GH goto account
echo  GitHub CLI, the command-line tool of GitHub, was not found.
call :install "GitHub CLI" GitHub.cli "https://cli.github.com/"
if errorlevel 1 goto failed
call :findgh
if not defined GH (
  echo  GitHub CLI is still not found. Close this window and start this file again.
  goto failed
)

:account
"%GH%" auth token --hostname github.com >nul 2>&1
if not errorlevel 1 goto release
echo  You are not signed in to GitHub yet. The sign-in happens in your browser.
call :ask "Sign in now?"
if errorlevel 1 goto failed
"%GH%" auth login --hostname github.com --git-protocol https --web
if errorlevel 1 (
  echo  The sign-in did not finish.
  goto failed
)

rem ---- The newest release. Drafts and pre-releases do not count ----
:release
echo  Looking for the newest release.
set "TAG="
set "WANT="
"%GH%" release view --repo "%REPO%" --json tagName,assets --jq ".tagName as $t|.assets[]|[.name,$t,.digest]|@tsv" >"%NOTE%" 2>&1
if errorlevel 1 goto norelease
for /f "usebackq tokens=1-3" %%A in ("%NOTE%") do if /i "%%A"=="%JAR%" (
  set "TAG=%%B"
  set "WANT=%%C"
)
if not defined TAG (
  echo  The newest release has no file called %JAR%.
  goto failed
)
rem Cutting pieces out of an empty variable is a syntax error, hence the filling.
if not defined WANT set "WANT=missing"
if /i not "%WANT:~0,7%"=="sha256:" (
  echo  GitHub gave no checksum for %JAR%, so the download could not be checked.
  goto failed
)
set "WANT=%WANT:~7%"
call :hash "latest-jar\%JAR%"
set "OLD=%HASH%"
if /i "%OLD%"=="%WANT%" (
  echo.
  echo  You already have the newest version, %TAG%, in latest-jar\%JAR%
  goto finished
)

echo  Downloading %TAG%. This can take a few minutes.
if not exist "latest-jar" mkdir "latest-jar"
if exist "%STAGE%\%JAR%" del /q "%STAGE%\%JAR%"
"%GH%" release download "%TAG%" --repo "%REPO%" --pattern "%JAR%" --dir "%STAGE%"
if errorlevel 1 (
  echo  The download did not finish.
  goto failed
)
call :hash "%STAGE%\%JAR%"
if /i not "%HASH%"=="%WANT%" (
  echo  The downloaded file is damaged. Its checksum differs from the one on GitHub.
  goto failed
)

rem ---- Only a complete, checked file replaces the old one, which is kept ----
set "KEPT="
if not exist "latest-jar\%JAR%" goto place
if not defined OLD (
  echo  The JAR in latest-jar can't be read. Close the program that uses it and try again.
  goto failed
)
set "KEPT=other\previous-jars\Finest-Fashion-%OLD:~0,8%.jar"
if not exist "other\previous-jars" mkdir "other\previous-jars"
move /y "latest-jar\%JAR%" "%KEPT%" >nul
if errorlevel 1 (
  echo  The JAR in latest-jar can't be moved. Close the program that uses it and try again.
  goto failed
)
:place
move /y "%STAGE%\%JAR%" "latest-jar\%JAR%" >nul
if errorlevel 1 (
  if defined KEPT move /y "%KEPT%" "latest-jar\%JAR%" >nul
  echo  The new JAR could not be put into latest-jar.
  goto failed
)
echo.
echo  Done. Version %TAG% is in latest-jar\%JAR%
if defined KEPT echo  The JAR that was there before is now %KEPT%

:finished
call :tidy
if defined STALE (
  echo.
  echo  But the project files were not updated. The reason is printed above.
  echo.
  pause
  exit /b 1
)
rem A short look at the result, then the window closes. PING waits even where TIMEOUT has no keyboard.
ping -n 6 127.0.0.1 >nul
exit /b 0

rem ---- Why there is no release: no access, nothing published, or no connection ----
:norelease
"%GH%" api "repos/%REPO%" --silent >nul 2>"%NOTE%.2"
if not errorlevel 1 (
  findstr /i /c:"release not found" "%NOTE%" >nul && echo  Nothing has been released on GitHub yet.
  findstr /i /c:"release not found" "%NOTE%" >nul || type "%NOTE%"
  goto failed
)
findstr /c:"HTTP 404" "%NOTE%.2" >nul
if errorlevel 1 (
  echo  GitHub could not be asked. Its answer:
  type "%NOTE%.2"
  goto failed
)
echo  Your GitHub account can't see %REPO%.
echo  The repository is private. Ask its owner to add your account as a collaborator,
echo  accept the invitation, then start this file again. You are signed in as:
"%GH%" api user --jq .login

:failed
call :tidy
echo.
echo  Nothing new was put into latest-jar. The reason is printed above.
if exist "latest-jar\%JAR%" echo  The JAR that is already there was left as it is.
echo.
pause
exit /b 1

rem ==== Helpers ====

:findgit
set "GIT="
for /f "delims=" %%P in ('where git.exe 2^>nul') do if not defined GIT set "GIT=%%P"
for %%P in ("%ProgramFiles%\Git\cmd\git.exe" "%LOCALAPPDATA%\Programs\Git\cmd\git.exe") do if not defined GIT if exist "%%~P" set "GIT=%%~P"
exit /b 0

:findgh
set "GH="
for /f "delims=" %%P in ('where gh.exe 2^>nul') do if not defined GH set "GH=%%P"
for %%P in ("%ProgramFiles%\GitHub CLI\gh.exe" "%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe" "%LOCALAPPDATA%\Microsoft\WinGet\Links\gh.exe") do if not defined GH if exist "%%~P" set "GH=%%~P"
exit /b 0

:hash
set "HASH="
if not exist "%~1" exit /b 0
for /f "skip=1 delims=" %%H in ('certutil -hashfile "%~1" SHA256 2^>nul') do if not defined HASH set "HASH=%%H"
if not defined HASH exit /b 0
set "HASH=%HASH: =%"
rem Anything but 64 characters of a checksum is an error message.
echo(%HASH%| findstr /r /i /x "[0-9a-f]*" >nul || set "HASH="
if not defined HASH exit /b 0
if "%HASH:~63,1%"=="" set "HASH="
if not defined HASH exit /b 0
if not "%HASH:~64%"=="" set "HASH="
exit /b 0

:tidy
if exist "%NOTE%" del /q "%NOTE%"
if exist "%NOTE%.2" del /q "%NOTE%.2"
if exist "%STAGE%\%JAR%" del /q "%STAGE%\%JAR%"
if exist "%STAGE%" rmdir "%STAGE%" 2>nul
exit /b 0

:ask
choice /c YN /n /m " %~1 [Y/N] "
if errorlevel 2 exit /b 1
if errorlevel 1 exit /b 0
exit /b 1

:install
where winget >nul 2>&1
if errorlevel 1 (
  echo  Please install %~1 from its official page, then start this file again:
  echo  %~3
  exit /b 1
)
echo  Windows can install %~1 with its own package manager, winget.
call :ask "Install %~1 now?"
if errorlevel 1 (
  echo  Nothing was installed. The official page is %~3
  exit /b 1
)
winget install --id %2 --exact --source winget
if errorlevel 1 (
  echo  The installation did not finish. The official page is %~3
  exit /b 1
)
exit /b 0
