@echo off
chcp 936 >nul
rem 转发到 tools\uninstall.bat。这里自己负责暂停，防止双击后一闪而过。
if not exist "%~dp0tools\uninstall.bat" goto :broken
set "RR_NOPAUSE=1"
call "%~dp0tools\uninstall.bat" %*
set "RC=%errorlevel%"
echo.
echo   ============================================
echo    还原流程已结束（退出码 %RC%），窗口不会自动关闭
echo   ============================================
pause
exit /b %RC%
:broken
echo.
echo   [错误] 缺少 tools\uninstall.bat
echo          压缩包不完整，请先解压整个 zip，再双击里面的 还原汉化.bat。
echo.
pause
exit /b 1
