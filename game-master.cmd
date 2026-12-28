@echo off
setlocal
set PYTHONUTF8=1
set PYTHONPATH=%~dp0
python -m gamemaster.cli %*
