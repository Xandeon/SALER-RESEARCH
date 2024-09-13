:: Script that creates additional folders for default logging folders

@echo off
setlocal 

:: Set up base path and log name, also defined in tasks.h!
set BASE_DIR=%~dp0
set LOG_DIR=handel_logs 

:: Set up paths
set FOLDERPATH_REL=%BASE_DIR%\scons-out\rel-x86\staging\%LOG_DIR%
set FOLDERPATH_DBG=%BASE_DIR%\scons-out\dbg-x86\staging\%LOG_DIR%

:: Check if release folder exists
if not exist "%FOLDERPATH_REL%" (
    echo Handel Log folder does not exist for release. Creating folder...
    mkdir "%FOLDERPATH_REL%"
) else (
    echo Handel Log folder already exists for release build.
)

:: Check if dbg folder exists
if not exist "%FOLDERPATH_DBG%" (
    echo Handel Log folder does not exist for release. Creating folder...
    mkdir "%FOLDERPATH_DBG%"
) else (
    echo Handel Log folder already exists for release build.
)