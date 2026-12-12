@echo off
setlocal
cd /d "%~dp0"
set "BL="
for /d %%D in ("C:\Program Files\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL if exist "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" set "BL=C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"
if not defined BL for %%X in (blender.exe) do set "BL=%%~$PATH:X"
if not defined BL (
  echo Blender not found. Edit this file and set BL to the full path of blender.exe.> render_log.txt
  type render_log.txt
  pause
  exit /b 1
)
echo Using "%BL%"
echo Rendering 512 3840 ... (log: render_log.txt)
"%BL%" -b -P render_blender.py -- 512 3840 > render_log.txt 2>&1
findstr /C:"[render]" /C:"Error" /C:"Traceback" render_log.txt
echo.
echo Finished. Output: hero_blender.png
pause
