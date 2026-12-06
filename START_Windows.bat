@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" goto nopy
%PY% -c "import tkinter" >nul 2>nul
if errorlevel 1 goto nopy
if not exist .deps_done goto deps
goto run
:deps
echo 第一次运行：正在安装可选组件 - 音乐和全屏缩放。需要联网，失败也没关系。
%PY% -m pip install --user pillow pygame >nul 2>nul
echo ok> .deps_done
:run
%PY% denison_apocalypse.py
if errorlevel 1 pause
exit /b
:nopy
echo.
echo 没有找到 Python。请先安装 Python 3，安装时务必勾选 "Add python.exe to PATH"，
echo 然后重新双击本文件。即将打开下载页面 python.org ...
start https://www.python.org/downloads/
pause
