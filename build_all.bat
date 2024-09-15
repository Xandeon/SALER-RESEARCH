@echo off
setlocal

:: Benjamin Waters | CSM SALER Research | 9/12/2024
:: total release build script
:: This will delete all existing Files in the release folder so don't make anything 
:: important there


:: PYTHON Targets
set PY_TARGET=Python-Client\StephanLauncher.py


:: Make the output folder

set BASE_DIR=%~dp0
set OUTPUT=release
set OUTPUT_PATH=%BASE_DIR%%OUTPUT%

set C_COPY_TARGET=%BASE_DIR%C-Server\scons-out\rel-x86
set FIRMWARE_COPY_TARGET=%BASE_DIR%LM11_firmware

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
call build.bat

:: go back up to root
cd ..

:: Check if scons-out folder exists
echo Checking for scons-out in C-Server
if not exist "%C_COPY_TARGET%" (
    echo "%C_COPY_TARGET%" folder does not exist. scons build failed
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
echo Copying SCons output

robocopy "%C_COPY_TARGET%" "%OUTPUT_PATH%" /E /COPY:dat /R:3 /W:5
set exit_code=%ERRORLEVEL%

rem Check if robocopy failed
if %exit_code% geq 8 (
    echo Robocopy failed with exit code %exit_code%.
    exit /b %exit_code%
) else (
    echo Robocopy completed successfully with exit code %exit_code%.
)


:: copy lm11 firmware content to release\staging folder:
echo Copying firmware

set NEW_FIRM_PATH=%OUTPUT_PATH%\staging\LM11_firmware
mkdir %NEW_FIRM_PATH%

robocopy "%FIRMWARE_COPY_TARGET%" "%NEW_FIRM_PATH%" /E /COPY:dat /R:3 /W:5
set exit_code=%ERRORLEVEL%

rem Check if robocopy failed
if %exit_code% geq 8 (
    echo Robocopy failed with exit code %exit_code%.
    exit /b %exit_code%
) else (
    echo Robocopy completed successfully with exit code %exit_code%.
)

:: python modules
echo Copying python modules

set PY_ROOT=%BASE_DIR%Python-Client

robocopy "%PY_ROOT%\components" "%OUTPUT_PATH%\staging\components" /E 
robocopy "%PY_ROOT%\utils" "%OUTPUT_PATH%\staging\utils" /E 
robocopy "%PY_ROOT%\pages" "%OUTPUT_PATH%\staging\pages" /E 
robocopy "%PY_ROOT%\themes" "%OUTPUT_PATH%\staging\themes" /E
robocopy "%PY_ROOT%\icons" "%OUTPUT_PATH%\staging\icons" /E  
set exit_code=%ERRORLEVEL%

rem Check if robocopy failed
if %exit_code% geq 8 (
    echo Robocopy failed with exit code %exit_code%.
    exit /b %exit_code%
) else (
    echo Robocopy completed successfully with exit code %exit_code%.
)

:: python API for communication with server

echo Copying Python API elements

copy "%PY_ROOT%\commands_pb2.py" "%OUTPUT_PATH%\staging"  
copy "%PY_ROOT%\PipeManager2.py" "%OUTPUT_PATH%\staging"  
copy "%PY_ROOT%\PyClientAPI.py" "%OUTPUT_PATH%\staging"  

set exit_code=%ERRORLEVEL%

rem Check if robocopy failed
if %exit_code% geq 8 (
    echo copy failed with exit code %exit_code%.
    exit /b %exit_code%
) else (
    echo copy completed successfully with exit code %exit_code%.
)


:: copy python targets, this used to try to build to executable but that sucked shit so no

echo Building Python targets

copy "%PY_TARGET%" "%OUTPUT_PATH%\staging"  

:: requirements

pipreqs %BASE_DIR%Python-Client\ --force

copy "%BASE_DIR%Python-Client\requirements.txt" "%OUTPUT_PATH%\staging" 



