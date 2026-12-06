@echo off
"%~dp0Start-Mse6Reader.exe" --check
if errorlevel 1 (echo Offline check FAILED.) else (echo Offline check PASSED. No ECU accessed.)
pause
