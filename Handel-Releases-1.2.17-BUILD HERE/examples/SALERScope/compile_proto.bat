
REM Build Script for .proto files

@echo off
setlocal

REM Define the .proto file name ------ only change this
set PROTO_FILE_NAME=commands.proto

REM Relative paths
set PROTO_FILE=.\Handel-Releases-1.2.17-BUILD HERE\examples\SALERScope\%PROTO_FILE_NAME%
set PYTHON_OUT=.\SALERFrontend2
set C_OUT=.\Handel-Releases-1.2.17-BUILD HERE\examples\SALERScope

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

REM Compile .proto for Python   (include in py script)
protoc -I=%~dp0 --python_out=%ABS_PYTHON_OUT% %ABS_PROTO_FILE%

REM Compile .proto for C    (include in build.scons and other src)
protoc -I=%~dp0 --c_out=%ABS_C_OUT% %ABS_PROTO_FILE%

echo Protobuf compilation complete.

endlocal
