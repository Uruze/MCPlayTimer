@echo off
chcp 65001 >nul
echo Building MCPlayTimer single-file executable...
python -m PyInstaller --noconfirm --onefile --windowed ^
  --name "MC游玩计时管家" ^
  --add-data "assets;assets" ^
  --exclude-module numpy --exclude-module pandas --exclude-module torch ^
  --exclude-module scipy --exclude-module matplotlib ^
  --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide6 ^
  --exclude-module cv2 --exclude-module lxml ^
  mc_play_timer.py
echo Done! Output: dist\MC游玩计时管家.exe
pause
