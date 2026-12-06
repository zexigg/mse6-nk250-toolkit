@echo off
chcp 65001 >nul
echo 【1】检查 .NET Framework 4 运行环境
reg query "HKLM\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full" /v Release /reg:32
if errorlevel 1 (echo 未找到完整运行环境记录；请运行 01_运行环境安装包 中的安装程序。) else (echo 已找到运行环境记录；具体兼容性可运行“离线检查文件.cmd”确认。)
echo.
echo 【2】检查 32 位 J2534 驱动注册信息
reg query "HKLM\SOFTWARE\PassThruSupport.04.04" /s /reg:32
if errorlevel 1 (echo 未找到 J2534 注册信息；请安装 02_SM2驱动安装包 中的驱动。) else (echo 已找到注册信息；仍需连接 SM2 并在软件内确认可用。)
echo.
echo 本检查只读取注册表，不连接 ECU、不安装软件。
if /I not "%~1"=="--no-pause" pause
