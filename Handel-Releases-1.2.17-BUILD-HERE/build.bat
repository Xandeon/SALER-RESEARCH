call compile_proto.bat
if %ERRORLEVEL% neq 0 exit /b %ERRORLEVEL%
swtoolkit\hammer.bat --no-serial --no-xw --samples 
exit /b %ERRORLEVEL%