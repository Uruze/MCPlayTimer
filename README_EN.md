# MCPlayTimer

[中文](README.md) | **English**

[![Release](https://img.shields.io/github/v/release/Uruze/MCPlayTimer?style=flat-square&color=38BDF8)](https://github.com/Uruze/MCPlayTimer/releases/latest)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square)
![License](https://img.shields.io/badge/License-PolyForm--Noncommercial--1.0.0-818CF8?style=flat-square)

A lightweight Windows 10/11 system tray utility for **Minecraft: Java Edition** that combines **in-world-only session timing**, **safe auto-save & exit**, and an **anti-IME English keyboard lock**.

<p align="center">
  <img src="./assets/preview.png" alt="MCPlayTimer Preview" width="440" />
</p>

## Why MCPlayTimer?

1. **No Launcher False Triggers**: Third-party launchers like HMCL also run under `javaw.exe`. MCPlayTimer strictly verifies that the window title starts with `Minecraft` and explicitly excludes HMCL (`Hello Minecraft! Launcher`), PCL, BakaXL, Prism, MultiMC, CurseForge, and Modrinth.
2. **Count Only Inside a World**: Time spent in the main menu or creating a new world is not deducted. The countdown starts only when Minecraft appends the in-world title suffix (`- Singleplayer` / `- 单人游戏` / `- Multiplayer` / `- LAN` / `- Realms`).
3. **Graceful Save & Close (No World Corruption)**: Instead of force-killing Java (`taskkill /F`) or relying on dismissible popups, MCPlayTimer brings Minecraft to the foreground when time is up, sends `Esc` to open the Pause Menu (triggering integrated server chunk saving), waits 3 seconds, and sends a standard `WM_CLOSE`.
4. **3-Layer English Input Lock (Fixes Chinese IME `Shift` Interference)**: Prevents Sogou/QQ/Microsoft Pinyin from accidentally switching to Chinese when pressing `Shift` to sneak or descend in creative mode:
   - Dynamically loads US English layout (`00000409`) via `LoadKeyboardLayoutW` and posts `WM_INPUTLANGCHANGEREQUEST`.
   - 150ms fallback via `ImmGetDefaultIMEWnd` to keep IME closed.
   - Lightweight `WH_KEYBOARD_LL` hook blocking `Ctrl+Space`, `Win+Space`, and `Alt+Shift` while Minecraft is focused — letting `Shift` pass through cleanly to the game and re-asserting English on release.

## Usage

### Standalone Binary (Recommended)

Download the latest `MC游玩计时管家.exe` from [Releases](../../releases) and double-click to run. No Python installation or admin privileges required; works completely offline.

### Run from Source

Requirements: Windows 10 / 11, Python 3.10+.

```bash
git clone https://github.com/Uruze/MCPlayTimer.git
cd MCPlayTimer
pip install -r requirements.txt
pythonw mc_play_timer.py
```

Run `build.bat` (with `pyinstaller` installed) to build a single-file `.exe`.

## License

Licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE).
