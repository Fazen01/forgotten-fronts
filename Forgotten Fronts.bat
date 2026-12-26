@echo off
title Forgotten Fronts
cd /d "%~dp0"

where node >nul 2>nul
if errorlevel 1 goto nonode

rem Already running? Then get the newest version ready for that window too, and open the game again.
set "RUNNING="
netstat -ano | findstr /r /c:":5190 .*LISTENING" >nul
if not errorlevel 1 set "RUNNING=1"

if exist "node_modules\vite\bin\vite.js" goto build
echo First start: getting the parts the game needs. This happens only once...
call npm install
if errorlevel 1 goto bad

:build
echo Getting the game ready...
node "node_modules\vite\bin\vite.js" build --logLevel error
if errorlevel 1 goto bad
if defined RUNNING goto again

echo.
echo   Forgotten Fronts is running. It opens in your browser.
echo   Keep this window open while you play. Close it to stop the game.
echo.
node "node_modules\vite\bin\vite.js" preview --port 5190 --strictPort --open
if errorlevel 1 goto bad
exit /b 0

:again
start "" "http://localhost:5190/"
exit /b 0

:nonode
echo The game needs Node.js. Get it from https://nodejs.org and start this file again.
pause
exit /b 1

:bad
echo.
echo Something went wrong. Copy the text above and show it to Claude.
pause
exit /b 1
