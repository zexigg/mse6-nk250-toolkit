@echo off
chcp 65001 >nul
rem 用系统自带的 .NET Framework 4.x C# 编译器编译两个启动器，无需安装 Visual Studio
set "CSC=%WINDIR%\Microsoft.NET\Framework\v4.0.30319\csc.exe"
if not exist "%CSC%" (echo 找不到 %CSC%，请先安装 .NET Framework 4.8 & pause & exit /b 1)
set "OUT=%~dp0..\03_读写软件\程序文件"
"%CSC%" /nologo /target:exe /platform:anycpu /r:System.Web.Extensions.dll /out:"%OUT%\Start-Mse6Reader.exe" "%~dp0PortableStart\PortableStart.cs" || goto fail
"%CSC%" /nologo /target:winexe /platform:anycpu /r:System.Web.Extensions.dll /r:System.Windows.Forms.dll /out:"%~dp0TunerProPortable\TunerProPortable.exe" "%~dp0TunerProPortable\TunerProPortable.cs" || goto fail
echo 编译完成：
echo   %OUT%\Start-Mse6Reader.exe
echo   %~dp0TunerProPortable\TunerProPortable.exe  （复制到 TunerPro 便携目录根，与 App 文件夹同级）
if /I not "%~1"=="--no-pause" pause
exit /b 0
:fail
echo 编译失败。
if /I not "%~1"=="--no-pause" pause
exit /b 1
