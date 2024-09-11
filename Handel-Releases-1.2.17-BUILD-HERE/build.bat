
 :: Obviously this will compile the .proto file. the name of which should not be changed unless you want
 :: to modify compile_proto.bat and modify_protobuf_headers.ps1
call compile_proto.bat
if %ERRORLEVEL% neq 0 exit /b %ERRORLEVEL%

 :: The SCons script appears to be the least flexible script in existence. this changes line 7 in
 :: commands.pb-c.h from  #include <protobuf-c/protobuf-c.h> to #include "protobuf.h"
 :: which is now directly in the src folder
powershell -ExecutionPolicy Bypass -File "%~dp0modify_protobuf_header.ps1"
if %ERRORLEVEL% neq 0 exit /b %ERRORLEVEL%

 :: This runs the afformentioned inflexible SCons script, which also, like witchcraft is the only
 :: build system that works with Handel. I have tried to replace it 3 times. 
 :: modify this at your own peril
cmd /c swtoolkit\hammer.bat --no-serial --no-xw --samples 
if %ERRORLEVEL% neq 0 exit /b %ERRORLEVEL%

:: this adds log folders to the release and debug folders
:: This will usually only create folders if it is the inital build or if handel_log has been deleted
:: if the folder is deleted and the system is not built again all errors by Handel will be redirected 
:: to stdout and stderr
call check_log_folders.bat
exit /b %ERRORLEVEL%