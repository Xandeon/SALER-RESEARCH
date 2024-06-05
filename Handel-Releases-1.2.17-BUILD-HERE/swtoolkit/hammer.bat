@echo off
setlocal

:: Append SCONS_DIR to the python path
set PYTHONPATH=%PYTHONPATH%;%SCONS_DIR%

:: Specify site_scons directories
set HAMMER_OPTS=%HAMMER_OPTS% --site-dir="%~dp0site_scons"

:: Run SCons via software construction toolkit wrapper.
set HAMMER_CMD=python -x %COVERAGE_HOOK% "%~dp0wrapper.py" %HAMMER_OPTS% %*

%HAMMER_CMD%

endlocal