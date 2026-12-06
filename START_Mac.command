#!/bin/bash
cd "$(dirname "$0")"
PY=$(command -v python3)
if [ -z "$PY" ] || ! "$PY" -c "import tkinter" >/dev/null 2>&1; then
  echo "没有找到可用的 Python 3（需要带 tkinter）。"
  echo "请从 https://www.python.org/downloads/ 下载安装 Python 3，然后重新双击本文件。"
  open "https://www.python.org/downloads/"
  read -n 1 -s -r -p "按任意键关闭……"
  exit 1
fi
if ! "$PY" -c "import tkinter,sys; sys.exit(0 if tkinter.TkVersion>=8.6 else 1)" >/dev/null 2>&1; then
  echo "你的 Python 自带的 Tk 版本太旧，窗口可能无法正常显示。"
  echo "建议从 https://www.python.org/downloads/ 安装官方 Python 3 再试。"
fi
if [ ! -f .deps_done ]; then
  echo "第一次运行：正在安装可选组件（音乐和全屏缩放），需要联网，失败也没关系。"
  "$PY" -m pip install --user pillow pygame >/dev/null 2>&1 || "$PY" -m pip install --user --break-system-packages pillow pygame >/dev/null 2>&1
  echo ok > .deps_done
fi
"$PY" denison_apocalypse.py || read -n 1 -s -r -p "游戏出错了，按任意键关闭……"
