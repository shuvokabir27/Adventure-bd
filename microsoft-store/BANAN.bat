@echo off
setlocal
title Adventure BD - Microsoft Store package
cd /d "%~dp0"
if not exist "game\MicrosoftGame.config" (
  echo.
  echo  Age zip-ta "Extract All" kore niye tarpor ei file chalan.
  echo.
  pause
  exit /b 1
)
set "MP="
call :find
if defined MP goto pack
echo.
echo  Microsoft-er free tool (Microsoft GDK) lagbe. Ekhon seta namano hobe.
echo  Shorto (terms) dekhale nije pore "Y" likhe Enter chapun.
echo.
pause
winget install --id Microsoft.Gaming.GDK -e --source winget
call :find
if defined MP goto pack
echo.
echo  GDK pawa gelo na. Computer restart diye abar BANAN.bat chalan.
echo  Tarpor-o na hole ei window-r screenshot din.
echo.
pause
exit /b 1

:pack
echo.
echo  Tool: "%MP%"
if exist out rmdir /s /q out
mkdir out
echo  1/2  File-er talika banano hocche...
"%MP%" genmap /f "%~dp0layout.xml" /d "%~dp0game"
if errorlevel 1 goto bad
echo  2/2  Package banano hocche, koyek minute lagte pare...
"%MP%" pack /f "%~dp0layout.xml" /l /d "%~dp0game" /pc /pd "%~dp0out"
if errorlevel 1 goto bad
if not exist "out\*.msixvc" goto bad
echo.
echo  HOYE GECHE. "out" folder-er file gulo Partner Center-er Packages patay din.
start "" "%~dp0out"
pause
exit /b 0

:bad
echo.
echo  Kaj hoyni. Ei puro window-r screenshot din.
echo.
pause
exit /b 1

:find
for %%D in ("%ProgramFiles(x86)%\Microsoft GDK" "%ProgramFiles%\Microsoft GDK") do (
  if exist "%%~D" for /f "delims=" %%F in ('where /r "%%~D" makepkg.exe 2^>nul') do if not defined MP set "MP=%%F"
)
exit /b 0
