@echo off
rem Double-click to start the frontend live server and open it in the browser.
title Sanjeevani frontend
set "NODE=node"
if exist "%ProgramFiles%\nodejs\node.exe" set "NODE=%ProgramFiles%\nodejs\node.exe"
"%NODE%" "%~dp0dev-server.mjs" --open
if errorlevel 1 pause
