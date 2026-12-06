@echo off
chcp 65001 >nul
"%~dp003_读写软件\程序文件\Start-Mse6Reader.exe" --check
set "CHECK_EXIT=%errorlevel%"
if not "%CHECK_EXIT%"=="0" (echo 软件检查失败，请查看报错信息。) else (echo 软件和运行环境检查通过；未核验 ECU 文件，也未连接 ECU。)
if /I not "%~1"=="--no-pause" pause
exit /b %CHECK_EXIT%
