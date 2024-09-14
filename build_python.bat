@echo off
setlocal

:: targets must be in the Python-Client folder
set target_file=StephanLauncher.py

set BASE_DIR=%~dp0

:: PYTHON Targets
set PY_TARGET=%BASE_DIR%Python-Client\%target_file%

:: add_data paths
set utils=%BASE_DIR%Python-Client\utils;utils
set components=%BASE_DIR%Python-Client\components;components
set pages=%BASE_DIR%Python-Client\pages;pages

:: if you are building without customtkinter comment out this line. 
:: if you are building with customtkinter use 'pip show customtkinter' to find the path
set ctk_path=c:\users\nasap\appdata\local\programs\python\python310\lib\site-packages
set ctk=%ctk_path%\customtkinter;customtkinter

echo %PY_TARGET%
echo %utils%
echo %components%
echo %pages%
echo %ctk%

pyinstaller --onedir --clean --add-data %utils% --add-data %components% --add-data %pages% --add-data %ctk% %PY_TARGET%