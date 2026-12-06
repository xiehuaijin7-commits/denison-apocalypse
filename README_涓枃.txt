Denison Apocalypse 5.1 中文版（含英文）
==========================================

怎么玩
------
1. 先把整个压缩包解压（不要在压缩包里直接双击）。
2. Windows：双击 START_Windows.bat
   Mac：双击 START_Mac.command
   （Mac 第一次可能提示"无法验证开发者"：右键点这个文件 -> 打开 -> 再点"打开"。
    如果提示没有权限：打开"终端"，输入 chmod +x ，空一格，把 START_Mac.command 拖进终端，回车，再双击。）
3. 进入游戏后，标题画面右上角的按钮可以在 English / 中文 之间切换，选择会被记住。

需要先装一次 Python（只装一次）
--------------------------------
- 去 https://www.python.org/downloads/ 下载安装 Python 3。
- Windows 安装时一定要勾选 "Add python.exe to PATH"。
- 用 Spyder / Anaconda 的同学已经有 Python 了，可以直接双击启动脚本，
  或者在 Spyder 里打开 denison_apocalypse.py 点运行。
- 第一次启动会自动尝试安装 pillow 和 pygame（音乐、全屏缩放用），需要联网；失败也能玩，只是可能没有音乐。

遇到问题
--------
- 全屏显示不正常：在这个文件夹里新建一个空文件，文件名叫 windowed.txt，就会改成窗口模式。
- 想换回英文或中文：标题画面右上角的按钮。
- 游戏意外退出：文件夹里会生成 crash_log.txt，把它发给作者。
- 游戏文件请放在同一个文件夹里，不要单独移动 denison_apocalypse.py。
