@echo off
setlocal

echo Hello

:: Make the output folder

set BASE_DIR=%~dp0
set OUTPUT=release
set OUTPUT_PATH=%BASE_DIR%%OUTPUT%

set C_COPY_TARGET=%BASE_DIR%C-Server\scons-out\rel-x86

:: Check if release folder exists
echo Checking for output path existence at %BASE_DIR%
if not exist "%OUTPUT_PATH%" (
    echo "%OUTPUT%" folder does not exist. Creating folder...
    mkdir "%OUTPUT_PATH%"
) else (
    echo "%OUTPUT%" folder already exists 
)

:: enter the C-Server Folder and run it's build.bat script
cd C-Server

:: run the scons build script
echo simulatting build

:: go back up to root
cd ..

:: Check if scons-out folder exists
echo Checking for scons-out in C-Server
if not exist "%C_COPY_TARGET%" (
    echo "%C_COPY_TARGET%" folder does not exist. Build Failed
    exit 1
) else (
    echo "%C_COPY_TARGET%" folder exists, continuing
)


:: purge any existing output files

:: Delete all files in the folder
del /q /f %OUTPUT_PATH%\*

:: Remove all subdirectories
for /d %%x in (%OUTPUT_PATH%\*) do rd /s /q "%%x"

:: copy rel-x86 content to release folder:

:: robocopy "%C_COPY_TARGET%" "%OUTPUT%" /E /COPY:dat /R:3 /W:5










