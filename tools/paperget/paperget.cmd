@echo off
rem Run paperget from any directory.
setlocal
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
python -m paperget %*
