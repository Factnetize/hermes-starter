@echo off
rem Double-click this file once to set up img-flow.
where python >nul 2>nul && (python "%~dp0flow.py" setup) || (py -3 "%~dp0flow.py" setup)
pause
