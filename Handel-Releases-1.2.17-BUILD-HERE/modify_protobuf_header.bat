@echo off
setlocal

REM Define the header file to be modified
set HEADER_FILE=%~dp0examples\SALERScope\commands.pb-c.h

REM Temporary file to store the modified content
set TEMP_FILE=%~dp0examples\SALERScope\temp.pb-c.h

REM Check if the header file exists
if not exist "%HEADER_FILE%" (
    echo Error: Header file not found.
    exit /b 1
)

REM Modify the specific line
echo Modifying the header file...
(
    for /f "delims=" %%A in ('type "%HEADER_FILE%"') do (
        echo %%A | find "<protobuf-c/protobuf-c.h>" >nul
        if errorlevel 1 (
            echo %%A
        ) else (
            echo #include "protobuf-c.h"
        )
    )
) > "%TEMP_FILE%"

REM Replace the original file with the modified one
move /y "%TEMP_FILE%" "%HEADER_FILE%"

echo Modification complete.

endlocal
