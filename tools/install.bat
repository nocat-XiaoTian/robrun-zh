@echo off
rem ============================================================
rem  ROB RUN 简体中文补丁 - 一键安装（自包含）
rem
rem  写入的文件：
rem    游戏\aa\StandaloneWindows64\inbuild_assets_zh0.bundle                中文字体
rem    游戏\aa\StandaloneWindows64\localization-...ru-ru_assets_zh0.bundle  中文文本
rem    缓存\catalog_<版本>.bin + 同名 .hash                                 指向 zh0 的目录表
rem
rem  受保护文件（exe / dll / _all 包 / 安装目录 catalog）一个字节都不碰。
rem
rem  用法：
rem    双击运行                     自动探测并安装
rem    install.bat /n               演练，只检查不写入
rem    install.bat /y               跳过确认
rem    install.bat "D:\...\Rob Run" 指定游戏根目录
rem ============================================================
chcp 936 >nul
setlocal
title ROB RUN 简体中文补丁 - 安装

set "BASE=%~dp0.."
for %%I in ("%BASE%") do set "BASE=%%~fI"
set "SRCDIR=%BASE%\out\zh0"
set "BAKDIR=%BASE%\backup"
set "FONT=inbuild_assets_zh0.bundle"
set "TEXT=localization-string-tables-russian(russia)(ru-ru)_assets_zh0.bundle"
set "BUNDLEDIR="
set "CACHE="
set "ARGDIR="
set "DRY="
set "YES="

:parse
if "%~1"=="" goto parsed
if /i "%~1"=="/n" set "DRY=1"
if /i "%~1"=="/y" set "YES=1"
if /i "%~1"=="/n" goto pnext
if /i "%~1"=="/y" goto pnext
set "ARGDIR=%~1"
:pnext
shift
goto parse
:parsed

echo.
echo   ============================================
echo    ROB RUN 简体中文补丁   v1.1.1
echo   ============================================
echo.

if not exist "%SRCDIR%\%FONT%" goto :nosrc
if not exist "%SRCDIR%\%TEXT%" goto :nosrc
if not exist "%SRCDIR%\catalog.bin" goto :nosrc
if not exist "%SRCDIR%\catalog.hash" goto :nosrc
if not exist "%SRCDIR%\_target.txt" goto :nosrc

set "TARGETNAME="
for /f "usebackq delims=" %%L in ("%SRCDIR%\_target.txt") do if not defined TARGETNAME set "TARGETNAME=%%L"
if not defined TARGETNAME goto :nosrc

if defined ARGDIR set "BUNDLEDIR=%ARGDIR%"
if not defined BUNDLEDIR if defined RR_GAMEDIR set "BUNDLEDIR=%RR_GAMEDIR%"
if not defined BUNDLEDIR call :detect
if not defined BUNDLEDIR goto :nodir
call :resolve
if errorlevel 1 goto :nodir
for %%I in ("%BUNDLEDIR%\..\..\..\..") do set "GAMEROOT=%%~fI"

if defined RR_CACHEDIR set "CACHE=%RR_CACHEDIR%"
if not defined CACHE set "CACHE=%USERPROFILE%\AppData\LocalLow\Kefir\ROB RUN\com.unity.addressables"
if not exist "%CACHE%\" mkdir "%CACHE%" >nul 2>&1
if not exist "%CACHE%\" goto :nocache

set "CCAT=%CACHE%\%TARGETNAME%"
set "CHASH=%CACHE%\%TARGETNAME:.bin=.hash%"

rem 游戏更新后 settings.json 里的 catalog 时间戳会变，旧名字会静默失效，先拦住
if not exist "%BUNDLEDIR%\%TARGETNAME:.bin=.hash%" goto :stale

echo   游戏目录：%GAMEROOT%
echo   资源目录：%BUNDLEDIR%
echo   缓存目录：%CACHE%
echo   目录表名：%TARGETNAME%
echo.

tasklist /fi "imagename eq ROB RUN.exe" 2>nul | findstr /i /c:"ROB RUN.exe" >nul
if not errorlevel 1 goto :running
tasklist /fi "imagename eq start_protected_game.exe" 2>nul | findstr /i /c:"start_protected_game.exe" >nul
if not errorlevel 1 goto :running
tasklist /fi "imagename eq EasyAntiCheat.exe" 2>nul | findstr /i /c:"EasyAntiCheat.exe" >nul
if not errorlevel 1 goto :running
tasklist /fi "imagename eq EasyAntiCheat_EOS.exe" 2>nul | findstr /i /c:"EasyAntiCheat_EOS.exe" >nul
if not errorlevel 1 goto :running

call :snap P
echo   受保护文件已登记：%PCOUNT% 个（装完会逐个复核）
if %PCOUNT% LSS 5 echo   [警告] 只找到 %PCOUNT%/5 个受保护文件，exe 与 dll 可能未被校验，
if %PCOUNT% LSS 5 echo          若游戏装在非常规位置，请把游戏根目录拖到本脚本上重跑。
echo.

if defined DRY goto :dryrun
if defined YES goto :dobackup

echo   本次只会：新增 2 个 zh0 包、写入 1 组缓存 catalog（bin + hash）。
echo   exe、dll、_all 包、安装目录 catalog 均不改动。
echo.
echo   继续吗？(Y/N)
set "ANS="
set /p "ANS=   > "
if /i not "%ANS%"=="Y" goto :cancel

:dobackup
call :stamp
set "DEST=%BAKDIR%\%STAMP%"
if not exist "%DEST%" mkdir "%DEST%" >nul 2>&1
if not exist "%DEST%" goto :failbackup
> "%DEST%\info.txt" echo 安装时间：%STAMP%
>> "%DEST%\info.txt" echo 游戏目录：%GAMEROOT%
>> "%DEST%\info.txt" echo 缓存目录：%CACHE%
>> "%DEST%\info.txt" echo 目录表名：%TARGETNAME%
>> "%DEST%\info.txt" echo 受保护文件登记：%PCOUNT% 个

rem 两个 zh0 包是本补丁新增的文件，官方原版不存在 —— 永不备份，卸载一律删除。
rem 若备份它们，覆盖安装后再卸载就会退回上一版中文，而不是官方原版。
>> "%DEST%\info.txt" echo 新增文件：%FONT%
>> "%DEST%\info.txt" echo 新增文件：%TEXT%
rem catalog 只备份官方原版：从游戏安装目录取（本补丁从不修改该目录）。
rem 缓存里的 catalog 可能已是上次安装写入的改写版，不能当作原版备份。
if exist "%BUNDLEDIR%\%TARGETNAME%" copy /y "%BUNDLEDIR%\%TARGETNAME%" "%DEST%\catalog_original.bin" >nul
if exist "%BUNDLEDIR%\%TARGETNAME:.bin=.hash%" copy /y "%BUNDLEDIR%\%TARGETNAME:.bin=.hash%" "%DEST%\catalog_original.hash" >nul
if not exist "%DEST%\catalog_original.bin" >> "%DEST%\info.txt" echo 官方目录表：未找到（卸载将清空缓存 catalog，游戏会重新下载）

copy /y "%SRCDIR%\%FONT%" "%BUNDLEDIR%\%FONT%" >nul
if errorlevel 1 goto :failcopy
copy /y "%SRCDIR%\%TEXT%" "%BUNDLEDIR%\%TEXT%" >nul
if errorlevel 1 goto :failcopy
copy /y "%SRCDIR%\catalog.bin" "%CCAT%" >nul
if errorlevel 1 goto :failcopy
copy /y "%SRCDIR%\catalog.hash" "%CHASH%" >nul
if errorlevel 1 goto :failcopy

call :md5 "%SRCDIR%\%FONT%"
set "H1=%MD5%"
call :md5 "%BUNDLEDIR%\%FONT%"
if /i not "%MD5%"=="%H1%" goto :failverify
call :md5 "%SRCDIR%\%TEXT%"
set "H2=%MD5%"
call :md5 "%BUNDLEDIR%\%TEXT%"
if /i not "%MD5%"=="%H2%" goto :failverify
call :md5 "%SRCDIR%\catalog.bin"
set "H3=%MD5%"
call :md5 "%CCAT%"
if /i not "%MD5%"=="%H3%" goto :failverify
call :md5 "%SRCDIR%\catalog.hash"
set "H4=%MD5%"
call :md5 "%CHASH%"
if /i not "%MD5%"=="%H4%" goto :failverify

call :snap Q
if not "%P1%"=="%Q1%" goto :protected
if not "%P2%"=="%Q2%" goto :protected
if not "%P3%"=="%Q3%" goto :protected
if not "%P4%"=="%Q4%" goto :protected
if not "%P5%"=="%Q5%" goto :protected

echo.
echo   [完成] 五个文件写入成功，校验通过
echo          受保护文件 %PCOUNT% 个：指纹全部未变
echo          文本包 %H2%
echo          字体包 %H1%
echo          目录表 %H3%
echo          哈希   %H4%
echo          备份   %DEST%
echo.
echo   进游戏：设置 - 语言，选「Русский」（该项显示为简体中文）。
echo   出问题：双击 还原汉化.bat，或用 Steam 验证文件完整性。
goto :end

:protected
echo.
echo   [严重] 受保护文件在安装过程中发生变化，请立刻还原！
goto :end

:running
echo   [拒绝] 检测到游戏或反作弊正在运行。
echo          请完全退出游戏（含托盘里的 EAC 与 Steam 的「停止」）后再安装。
goto :end

:nosrc
echo   [错误] 补丁文件不完整，缺少 out\zh0 下的产物。
echo          请重新解压完整压缩包，或从 Releases 重新下载。
goto :end

:stale
echo   [错误] 补丁与当前游戏版本不匹配。
echo          期望的文件不存在：%BUNDLEDIR%\%TARGETNAME:.bin=.hash%
echo          说明游戏更新过了，需要对应新版本的补丁。
echo          如果仍然进不去，请先运行 还原汉化.bat。
goto :end

:nodir
echo   [错误] 没找到游戏目录。
echo          把游戏根目录文件夹拖到本脚本上，或设置环境变量，例如：
echo          set RR_GAMEDIR=D:\SteamLibrary\steamapps\common\Rob Run
goto :end

:nocache
echo   [错误] 无法创建缓存目录：%CACHE%
goto :end

:dryrun
echo   [演练模式] 检查全部通过，未做任何改动。
goto :end

:cancel
echo.
echo   已取消，未做任何改动。
goto :end

:failbackup
echo.
echo   [错误] 备份失败，未做替换。
goto :end

:failcopy
echo.
echo   [错误] 写入失败：目标文件被占用或没有权限。
echo          多半是游戏没完全退出。彻底退出后重跑本脚本。
echo          备份在 %DEST%
goto :end

:failverify
echo.
echo   [错误] 写入后指纹不一致，请用 还原汉化.bat 回滚。
goto :end

rem ---------- 工具函数 ----------

:snap
set "PCOUNT=0"
set "PF1=%GAMEROOT%\ROB RUN.exe"
set "PF2=%GAMEROOT%\GameAssembly.dll"
set "PF3=%GAMEROOT%\UnityPlayer.dll"
set "PF4=%BUNDLEDIR%\inbuild_assets_all.bundle"
set "PF5=%BUNDLEDIR%\localization-string-tables-russian(russia)(ru-ru)_assets_all.bundle"
for %%A in (1 2 3 4 5) do call :snapone %1 %%A
exit /b 0

:snapone
set "F="
call set "F=%%PF%~2%%"
set "V="
if not exist "%F%" goto :snapdone
call :md5 "%F%"
set "V=%MD5%"
set /a PCOUNT+=1
:snapdone
set "%~1%~2=%V%"
exit /b 0

:stamp
set "STAMP="
for /f "delims=" %%I in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMddHHmmss" 2^>nul') do set "STAMP=%%I"
if not defined STAMP set "STAMP=manual"
exit /b 0

:md5
set "MD5="
for /f "delims=" %%H in ('powershell -NoProfile -Command "(Get-FileHash -Algorithm MD5 -LiteralPath '%~1').Hash" 2^>nul') do set "MD5=%%H"
if defined MD5 exit /b 0
for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%~1" MD5 2^>nul') do if not defined MD5 set "MD5=%%H"
if not defined MD5 exit /b 1
set "MD5=%MD5: =%"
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
