@echo off
chcp 936 >nul
rem 转发到 tools\install.bat。放在根目录是为了双击就能用，也不容易被误删。
rem 这里自己负责暂停：子脚本无论成功失败都会回到这里，窗口不会一闪而过。
if not exist "%~dp0tools\install.bat" goto :broken
set "RR_NOPAUSE=1"
call "%~dp0tools\install.bat" %*
set "RC=%errorlevel%"
echo.
echo   ============================================
echo    安装流程已结束（退出码 %RC%），窗口不会自动关闭
echo   ============================================
pause
exit /b %RC%
:broken
echo.
echo   [错误] 缺少 tools\install.bat
echo          压缩包不完整，请先解压整个 zip，再双击里面的 安装汉化.bat。
echo.
pause
exit /b 1
