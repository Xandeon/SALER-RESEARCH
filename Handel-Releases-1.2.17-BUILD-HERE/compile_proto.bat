@echo off
setlocal

REM Build Script for .proto files

REM Define the .proto file name ------ only change this
set PROTO_FILE_NAME=commands.proto

REM Base directory of the batch script (OF THE BATCH SCRIPT IDIOT)
set BASE_DIR=%~dp0

REM Relative paths
set PROTO_FILE=%BASE_DIR%\examples\SALERScope\%PROTO_FILE_NAME%
set PYTHON_OUT=%BASE_DIR%\..\SALERFrontend2
set C_OUT=%BASE_DIR%\examples\SALERScope

REM Get the absolute paths
for %%I in ("%PROTO_FILE%") do set ABS_PROTO_FILE=%%~fI
for %%I in ("%PYTHON_OUT%") do set ABS_PYTHON_OUT=%%~fI
for %%I in ("%C_OUT%") do set ABS_C_OUT=%%~fI

REM Remove old compilations
echo Removing old Python compilations...
del /q %ABS_PYTHON_OUT%\%PROTO_FILE_NAME:~0,-6%_pb2.py

echo Removing old C compilations...
del /q %ABS_C_OUT%\%PROTO_FILE_NAME:~0,-6%.pb-c.c
del /q %ABS_C_OUT%\%PROTO_FILE_NAME:~0,-6%.pb-c.h

REM Compile .proto for Python
protoc -I=%BASE_DIR%\examples\SALERScope --python_out=%ABS_PYTHON_OUT% %ABS_PROTO_FILE%

REM Compile .proto for C
protoc -I=%BASE_DIR%\examples\SALERScope --c_out=%ABS_C_OUT% %ABS_PROTO_FILE%

echo Protobuf compilation complete.

endlocal