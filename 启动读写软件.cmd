@echo off
chcp 65001 >nul
"%~dp003_读写软件\程序文件\Start-Mse6Reader.exe"
if errorlevel 1 pause
