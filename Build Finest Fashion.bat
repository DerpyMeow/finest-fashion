@echo off
rem Double-click to build the mod. The finished JAR lands in the folder latest-jar.
rem This window closes after a successful build and stays open if something went wrong.
setlocal EnableExtensions DisableDelayedExpansion
title Finest Fashion
cd /d "%~dp0"
echo.
echo  Finest Fashion
echo  ==============
echo.
if not exist "source\build.py" (
  echo  This file has to stay in the main folder of Finest Fashion.
  echo  If you opened it inside a ZIP file, extract the whole ZIP first.
  goto failed
)

rem ---- Python 3.10 or newer, best one that already has NumPy ----
set "PY="
set "BARE="
call :python "library\.venv\Scripts\python.exe"
for %%V in (3.13 3.12 3.11 3.10 3) do call :launcher %%V
for /f "delims=" %%P in ('where python 2^>nul') do call :python "%%P"
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do call :python "%%D\python.exe"
if defined PY goto java
if defined BARE goto numpy
echo  Python 3.10 or newer was not found. It makes the clothes and pictures of the mod.
call :install "Python 3.12" Python.Python.3.12 "https://www.python.org/downloads/windows/"
if errorlevel 1 goto failed
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do call :python "%%D\python.exe"
if defined PY goto java
if not defined BARE (
  echo  Python is still not found. Close this window and start this file again.
  goto failed
)

:numpy
echo  Python was found, but NumPy is missing. It is the only package the build needs.
echo  It comes from pypi.org and is kept inside this project, in library\.venv.
call :ask "Download NumPy now?"
if errorlevel 1 goto failed
if not exist "library\.venv\Scripts\python.exe" "%BARE%" -m venv "library\.venv"
if errorlevel 1 goto failed
"library\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=:all: -r "library\requirements.txt"
if errorlevel 1 (
  echo  NumPy could not be installed.
  goto failed
)
call :python "library\.venv\Scripts\python.exe"
if not defined PY (
  echo  NumPy was installed but does not start.
  goto failed
)

rem ---- A Java development kit, 17 if there is one ----
:java
set "JAVA_FOUND="
call :findjava
if defined JAVA_FOUND goto build
echo  A Java development kit, version 17, was not found. A plain Java runtime is not enough.
call :install "Eclipse Temurin JDK 17" EclipseAdoptium.Temurin.17.JDK "https://adoptium.net/temurin/releases/?version=17"
if errorlevel 1 goto failed
call :findjava
if not defined JAVA_FOUND (
  echo  The Java development kit is still not found. Close this window and start this file again.
  goto failed
)

:build
echo  Python  %PY%
echo  Java    %JAVA_FOUND%
echo.
echo  Building. This takes a few minutes.
echo.
set "WARDROBE_JAVA=%JAVA_FOUND%"
"%PY%" -u "source\build.py" --quick
if errorlevel 1 goto failed
echo.
echo  Done. Your mod is latest-jar\Finest-Fashion.jar
rem A short look at the result, then the window closes. PING waits even where TIMEOUT has no keyboard.
ping -n 6 127.0.0.1 >nul
exit /b 0

:failed
echo.
echo  The JAR was not built. The reason is printed above.
if exist "latest-jar\Finest-Fashion.jar" echo  The last working JAR in latest-jar was left as it is.
echo.
pause
exit /b 1

rem ==== Helpers ====

:launcher
if defined PY exit /b 0
where py >nul 2>&1 || exit /b 0
for /f "delims=" %%P in ('py -%1 -c "import sys;print(sys.executable)" 2^>nul') do call :python "%%P"
exit /b 0

:python
if defined PY exit /b 0
if not exist "%~1" exit /b 0
"%~1" -c "import sys,struct;sys.exit(sys.version_info<(3,10) or struct.calcsize('P')<8)" >nul 2>&1 || exit /b 0
"%~1" -c "import sys,numpy;v=tuple(map(int,numpy.__version__.split('.')[:2]));sys.exit(not (1,26)<=v<(3,0))" >nul 2>&1 && set "PY=%~1"
if not defined PY if not defined BARE set "BARE=%~1"
exit /b 0

:findjava
call :jdk "%WARDROBE_JAVA%" 17
call :jdk "%JAVA_HOME%\bin\java.exe" 17
for %%N in (17 21) do (
  for /d %%D in ("%ProgramFiles%\Eclipse Adoptium\jdk-%%N*" "%ProgramFiles%\Java\jdk-%%N*" "%ProgramFiles%\Microsoft\jdk-%%N*" "%ProgramFiles%\Zulu\zulu-%%N*" "%ProgramFiles%\Amazon Corretto\jdk%%N*" "%LOCALAPPDATA%\Programs\Eclipse Adoptium\jdk-%%N*") do call :jdk "%%D\bin\java.exe" %%N
  for /f "delims=" %%P in ('where java 2^>nul') do call :jdk "%%P" %%N
)
exit /b 0

:jdk
if defined JAVA_FOUND exit /b 0
if not exist "%~1" exit /b 0
"%~1" -m jdk.compiler/com.sun.tools.javac.Main -version 2>&1 | findstr /b /c:"javac %2" >nul && set "JAVA_FOUND=%~1"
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
