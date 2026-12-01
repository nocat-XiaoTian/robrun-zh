@echo off
rem ============================================================
rem  ROB RUN 简体中文补丁 - 还原
rem  恢复被替换的文件；原本不存在的新增文件直接删除
rem
rem  用法：
rem    双击运行                          还原到最近一次备份
rem    uninstall.bat /n                  演练，只看不改
rem    uninstall.bat "D:\...\Rob Run"    指定游戏根目录
rem    uninstall.bat 20261201072000      还原到指定备份
rem ============================================================
chcp 936 >nul
setlocal
title ROB RUN 简体中文补丁 - 还原

set "BASE=%~dp0.."
for %%I in ("%BASE%") do set "BASE=%%~fI"
set "BAKDIR=%BASE%\backup"
set "FONT=inbuild_assets_zh0.bundle"
set "TEXT=localization-string-tables-russian(russia)(ru-ru)_assets_zh0.bundle"
set "BUNDLEDIR="
set "CACHE="
set "PICK="
set "DRY="

:parse
if "%~1"=="" goto parsed
if /i "%~1"=="/n" set "DRY=1"
if /i "%~1"=="/n" goto pnext
set "A=%~1"
rem 带路径分隔符的当游戏目录，纯名字的当备份编号
if not "%A%"=="%A:\=%" set "BUNDLEDIR=%A%" & goto pnext
if not "%A%"=="%A:/=%" set "BUNDLEDIR=%A%" & goto pnext
if not defined PICK set "PICK=%A%"
:pnext
shift
goto parse
:parsed

echo.
echo   ============================================
echo    ROB RUN 简体中文补丁 - 还原
echo   ============================================
echo.

if not defined BUNDLEDIR if defined RR_GAMEDIR set "BUNDLEDIR=%RR_GAMEDIR%"
if not defined BUNDLEDIR call :detect
if not defined BUNDLEDIR goto :nodir
call :resolve
if errorlevel 1 goto :nodir
echo   资源目录：%BUNDLEDIR%

if not exist "%BAKDIR%\" goto :nobak
if defined PICK goto :havepick
for /f "delims=" %%D in ('dir /b /ad /o-n "%BAKDIR%" 2^>nul') do if not defined PICK set "PICK=%%D"
if not defined PICK goto :nobak
:havepick
if not exist "%BAKDIR%\%PICK%\" goto :badbak
echo   使用备份：%PICK%

rem 目录表名与缓存目录优先从备份的 info.txt 读：
rem 这样即使补丁目录里的 out\zh0 已被删除，也能正确恢复缓存 catalog
set "TARGETNAME="
if defined RR_CACHEDIR set "CACHE=%RR_CACHEDIR%"
if exist "%BAKDIR%\%PICK%\info.txt" for /f "usebackq tokens=1,* delims=：" %%A in ("%BAKDIR%\%PICK%\info.txt") do call :parseinfo "%%A" "%%B"
if not defined TARGETNAME if exist "%BASE%\out\zh0\_target.txt" for /f "usebackq delims=" %%L in ("%BASE%\out\zh0\_target.txt") do if not defined TARGETNAME set "TARGETNAME=%%L"
if not defined CACHE set "CACHE=%USERPROFILE%\AppData\LocalLow\Kefir\ROB RUN\com.unity.addressables"
set "SHOWN=%TARGETNAME%"
if not defined SHOWN set "SHOWN=(未记录，将跳过缓存还原)"
echo   缓存目录：%CACHE%
echo   目录表名：%SHOWN%

set "CCAT="
set "CHASH="
if defined TARGETNAME set "CCAT=%CACHE%\%TARGETNAME%"
if defined TARGETNAME set "CHASH=%CACHE%\%TARGETNAME:.bin=.hash%"
echo.

tasklist /fi "imagename eq ROB RUN.exe" 2>nul | findstr /i /c:"ROB RUN.exe" >nul
if not errorlevel 1 goto :running
tasklist /fi "imagename eq EasyAntiCheat.exe" 2>nul | findstr /i /c:"EasyAntiCheat.exe" >nul
if not errorlevel 1 goto :running
tasklist /fi "imagename eq EasyAntiCheat_EOS.exe" 2>nul | findstr /i /c:"EasyAntiCheat_EOS.exe" >nul
if not errorlevel 1 goto :running

if defined DRY goto :dryrun

if exist "%BAKDIR%\%PICK%\%FONT%" goto :restore_font
if exist "%BUNDLEDIR%\%FONT%" del /q "%BUNDLEDIR%\%FONT%"
echo   已删除新增文件：%FONT%
goto :after_font
:restore_font
copy /y "%BAKDIR%\%PICK%\%FONT%" "%BUNDLEDIR%\%FONT%" >nul
if errorlevel 1 goto :fail
echo   已还原：%FONT%
:after_font

if exist "%BAKDIR%\%PICK%\%TEXT%" goto :restore_text
if exist "%BUNDLEDIR%\%TEXT%" del /q "%BUNDLEDIR%\%TEXT%"
echo   已删除新增文件：%TEXT%
goto :after_text
:restore_text
copy /y "%BAKDIR%\%PICK%\%TEXT%" "%BUNDLEDIR%\%TEXT%" >nul
if errorlevel 1 goto :fail
echo   已还原：%TEXT%
:after_text

if not defined CCAT goto :no_cat
if exist "%BAKDIR%\%PICK%\catalog_original.bin" goto :restore_cat
if exist "%CCAT%" del /q "%CCAT%"
echo   已删除缓存目录表
goto :after_cat_hash
:restore_cat
copy /y "%BAKDIR%\%PICK%\catalog_original.bin" "%CCAT%" >nul
if errorlevel 1 goto :fail
echo   已还原：目录表
:after_cat_hash
if not defined CHASH goto :after_cat
if exist "%BAKDIR%\%PICK%\catalog_original.hash" goto :restore_hash
if exist "%CHASH%" del /q "%CHASH%"
echo   已删除缓存哈希
goto :after_cat
:restore_hash
copy /y "%BAKDIR%\%PICK%\catalog_original.hash" "%CHASH%" >nul
if errorlevel 1 goto :fail
echo   已还原：哈希
goto :after_cat

:no_cat
echo   [警告] 备份里没有记录目录表名，缓存 catalog 未改动。
echo          若游戏仍显示中文，手动删掉这个目录再启动：
echo          %CACHE%

:after_cat
echo.
echo   [完成] 已回到安装前状态
echo.
echo   若游戏仍显示中文，说明缓存没刷新，删掉这个目录再启动：
echo   %CACHE%
goto :end

:running
echo   [拒绝] 检测到游戏或反作弊正在运行，请完全退出后再还原。
goto :end

:nodir
echo   [错误] 没找到游戏目录。
echo          把游戏根目录文件夹拖到本脚本上，或设置环境变量，例如：
echo          set RR_GAMEDIR=D:\SteamLibrary\steamapps\common\Rob Run
goto :end

:nobak
echo   [错误] 没有可用备份：%BAKDIR%
echo          如果当初不是用本脚本安装的，请用 Steam 验证游戏文件完整性。
goto :end

:badbak
echo   [错误] 备份 %PICK% 不存在。可用备份：
dir /b /ad "%BAKDIR%"
goto :end

:dryrun
echo   [演练模式] 未做任何改动。
goto :end

:fail
echo.
echo   [错误] 还原过程中写入失败，请检查文件权限或先退出游戏。
goto :end

rem ---------- 工具函数 ----------

:parseinfo
if /i "%~1"=="目录表名" set "TARGETNAME=%~2"
if /i "%~1"=="缓存目录" if not defined CACHE set "CACHE=%~2"
exit /b 0

:resolve
rem 规范化：拖拽/手输的路径可能带双斜杠或正斜杠，先归一
for %%I in ("%BUNDLEDIR%") do set "BUNDLEDIR=%%~fI"
set "BUNDLEDIR=%BUNDLEDIR:/=\%"
set "T=%BUNDLEDIR%"
if not exist "%T%\*.bundle" goto :r1
set "BUNDLEDIR=%T%"
exit /b 0
:r1
if not exist "%T%\StandaloneWindows64\*.bundle" goto :r2
set "BUNDLEDIR=%T%\StandaloneWindows64"
exit /b 0
:r2
if not exist "%T%\aa\StandaloneWindows64\*.bundle" goto :r3
set "BUNDLEDIR=%T%\aa\StandaloneWindows64"
exit /b 0
:r3
if not exist "%T%\StreamingAssets\aa\StandaloneWindows64\*.bundle" goto :r4
set "BUNDLEDIR=%T%\StreamingAssets\aa\StandaloneWindows64"
exit /b 0
:r4
if not exist "%T%\ROB RUN_Data\StreamingAssets\aa\StandaloneWindows64\*.bundle" goto :r5
set "BUNDLEDIR=%T%\ROB RUN_Data\StreamingAssets\aa\StandaloneWindows64"
exit /b 0
:r5
set "BUNDLEDIR="
exit /b 1

rem 先试常见安装位置，再问 Steam 要库列表（自定义库也能找到）
:detect
for %%D in (D E F G C H) do if not defined BUNDLEDIR call :probe "%%D:\SteamLibrary\steamapps\common\Rob Run"
if not defined BUNDLEDIR call :probe "C:\Steam\steamapps\common\Rob Run"
if not defined BUNDLEDIR call :probe "C:\Program Files (x86)\Steam\steamapps\common\Rob Run"
if not defined BUNDLEDIR call :detect_steam
exit /b 0

:probe
if exist "%~1\ROB RUN_Data\StreamingAssets\aa\catalog.bin" set "BUNDLEDIR=%~1\ROB RUN_Data\StreamingAssets\aa\StandaloneWindows64"
exit /b 0

:detect_steam
set "STEAMDIR="
for /f "tokens=2,*" %%A in ('reg query "HKCU\Software\Valve\Steam" /v SteamPath 2^>nul ^| findstr /i /c:"SteamPath"') do set "STEAMDIR=%%B"
if not defined STEAMDIR for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\WOW6432Node\Valve\Steam" /v InstallPath 2^>nul ^| findstr /i /c:"InstallPath"') do set "STEAMDIR=%%B"
if not defined STEAMDIR exit /b 0
call :probe "%STEAMDIR%\steamapps\common\Rob Run"
if defined BUNDLEDIR exit /b 0
if not exist "%STEAMDIR%\steamapps\libraryfolders.vdf" exit /b 0
for /f "usebackq tokens=1,* delims=	 " %%A in (`findstr /i "path" "%STEAMDIR%\steamapps\libraryfolders.vdf" 2^>nul`) do call :vdfone "%%B"
exit /b 0

:vdfone
if "%~1"=="" exit /b 0
if defined BUNDLEDIR exit /b 0
set "P=%~1"
set "P=%P:\\=\%"
call :probe "%P%\steamapps\common\Rob Run"
exit /b 0

:end
echo.
if not defined RR_NOPAUSE pause
endlocal
