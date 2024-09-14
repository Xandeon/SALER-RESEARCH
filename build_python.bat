@echo off
setlocal

echo this script is disabled, exiting
exit

:: Benjamin Waters | CSM SALER Research | 9/14/2024

:: It is recommended that you set up a virtual environment as the build will go way faster if you do
:: and probably have less errors

:: targets must be in the Python-Client folder
set target_file=StephanLauncher.py

set BASE_DIR=%~dp0

:: PYTHON Targets
set PY_TARGET=%BASE_DIR%Python-Client\%target_file%

:: add_data paths
set utils=%BASE_DIR%Python-Client\utils;utils
set components=%BASE_DIR%Python-Client\components;components
set pages=%BASE_DIR%Python-Client\pages;pages

set %my_data%= --add-data %utils% --add-data %components% --add-data %pages%


:: if you are building without customtkinter comment out this line. 
:: if you are building with customtkinter use 'pip show customtkinter' to find the path
set ctk_path=c:\users\nasap\appdata\local\programs\python\python310\lib\site-packages
set ctk= --add-data %ctk_path%\customtkinter;customtkinter

:: add binary path
:: this can also be commented out, or replaced with your path if necessary
set py_binary = --add-binary C:\Users\nasap\AppData\Local\Programs\Python\Python310\python310.dll;.

echo %PY_TARGET%
echo %utils%
echo %components%
echo %pages%
echo %ctk%

pyinstaller --onedir --clean %my_data% %ctk% %py_binary% %PY_TARGET%