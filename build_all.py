"""Build a standalone game folder with PyInstaller (run on Windows to get Windows, on Mac to get Mac)."""
import glob, os, sys
import PyInstaller.__main__ as pi

sep = os.pathsep
args = ["denison_apocalypse.py", "--noconfirm", "--onedir", "--windowed", "--name", "DenisonApocalypse",
        "--hidden-import", "zh_data", "--hidden-import", "zh_radio"]
for pattern in ["*.gif", "*.mp3", "*.ogg", "*.wav"]:
    for f in glob.glob(pattern):
        args += ["--add-data", f + sep + "."]
pi.run(args)
