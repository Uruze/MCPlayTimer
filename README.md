# MCPlayTimer（MC 游玩计时管家）

**中文** | [English](README_EN.md)

[![Release](https://img.shields.io/github/v/release/Uruze/MCPlayTimer?style=flat-square&color=38BDF8)](https://github.com/Uruze/MCPlayTimer/releases/latest)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square)
![License](https://img.shields.io/badge/License-PolyForm--Noncommercial--1.0.0-818CF8?style=flat-square)

轻量级 Windows 10/11 系统托盘工具：专为 **Minecraft Java 版** 打造的精准进图计时、无损自动存盘退出与防中文输入法误切管家。

<p align="center">
  <img src="./assets/preview.png" alt="MCPlayTimer 面板预览" width="440" />
</p>

## 解决什么痛点？

给家里小朋友（或自己防沉迷）玩 Minecraft Java 版时，通常会同时遇到四个很烦人的问题：

1. **启动器误触发计时**：HMCL 等第三方启动器同样运行在 `javaw.exe` 下，普通进程监控一打开启动器就开始算时间，真正进游戏后又乱套。
2. **捏世界、逛主菜单也在扣时**：小朋友在主菜单挑存档、新建世界花了几分钟，刚进图就没剩多少时间了。
3. **强制杀进程容易坏档，纯弹窗又管不住**：`taskkill /F` 直接杀 Java 进程极易导致单人存档区块损坏；只弹个提醒窗口小朋友随手关掉继续玩。
4. **中文输入法按 `Shift` 潜行/飞行下降就乱切中文**：搜狗、QQ 等拼音输入法默认单按 `Shift` 切换中英文，在游戏里一按潜行，再按 `WASD` 就弹出满屏中文候选框、人物原地罚站。

## 核心特性

- **严格过滤启动器，只认真正的游戏窗口**
  - 精准校验 `javaw.exe` / `java.exe` 进程且窗口标题以 `Minecraft` 开头，自动排除 HMCL（`Hello Minecraft! Launcher`）、PCL、BakaXL、Prism、MultiMC、CurseForge、Modrinth 等启动器。
- **进入世界才开始倒计时（主菜单 / 建世界不扣时）**
  - 实时识别 Minecraft Java 版进图后的窗口标题变化（如 `- 单人游戏` / `- Singleplayer` / `- 多人游戏` / `- 局域网` / `- Realms`），停留在主菜单与创建世界界面时仅锁定输入法、不扣减游玩时长。
- **到点无损自动存盘并安全退出（不可在面板关闭）**
  - 提供 **5 / 10 / 15 / 20 / 25 / 30 分钟** 快捷档位与醒目自定义分钟输入框，支持提前 3 分钟 / 1 分钟离线中文语音提醒与托盘气泡通知。
  - 时间到达后自动将 Minecraft 置前 → 发送 `Esc` 触发游戏暂停菜单自动保存区块 → 等待 3 秒落盘 → 发送标准 `WM_CLOSE` 安全关闭信号（绝不使用强杀，最大程度保护单人存档）。
- **三层死锁纯英文输入法（专治搜狗 / QQ 拼音 `Shift` 误切）**
  - **第一层**：动态加载标准美式英文键盘布局（`00000409`），游戏在前台时向窗口发送 `WM_INPUTLANGCHANGEREQUEST` 直接绕过中文输入法。
  - **第二层**：150ms 轮询兜底，通过 `ImmGetDefaultIMEWnd` 强制关闭 IME 中文转换态。
  - **第三层**：轻量级底层键盘钩子（`WH_KEYBOARD_LL`），游戏在前台时拦截 `Ctrl+Space` / `Win+Space` / `Alt+Shift` 切输入法快捷键；**完整放行游戏内的 `Shift` 潜行 / 飞行下降**，并在松开 `Shift` 时立刻补锁英文。
- **离线绿色运行，零外部依赖**
  - 纯 Python + Win32 API + Tkinter 实现，内置离线提示语音，无需联网、无需管理员权限、不修改游戏文件。配置与当日累计游玩时长自动保存于 `%APPDATA%\MCPlayTimer\records.json`。

## 使用方法

### 直接运行（推荐）

前往 [Releases](../../releases) 下载最新的 `MC游玩计时管家.exe`，双击即可在右下角系统托盘运行，无需安装 Python 环境。

- 左键点击托盘图标：展开 / 收起控制面板
- 右键点击托盘图标：查看状态 / 打开面板 / 退出程序

### 源码运行

环境要求：Windows 10 / 11，Python 3.10+。

```bash
git clone https://github.com/Uruze/MCPlayTimer.git
cd MCPlayTimer
pip install -r requirements.txt
pythonw mc_play_timer.py
```

如需自行打包单文件 `.exe`，可直接运行仓库内的 `build.bat`（需先 `pip install pyinstaller`）。

## 兼容性与说明

| 场景 | 行为说明 |
| :--- | :--- |
| **支持的 Minecraft 版本** | Minecraft Java 版（含原版、Fabric / Forge / NeoForge 等，支持中英文客户端标题识别） |
| **第三方启动器** | 已排除 HMCL、PCL2、BakaXL、MultiMC、Prism Launcher、CurseForge、Modrinth 等 |
| **老电脑 / 离线环境** | 语音文件已内置打包，完全离线可用；已支持标准非管理员 Windows 账户 |
| **安全软件提示** | Releases 中的 `.exe` 由本仓库源码经 PyInstaller 打包且无商业代码签名，加之内置了防误切输入法的键盘监听钩子，部分杀软可能误报；可自行审计源码后通过 `pythonw` 运行或本地构建 |

## License

本项目采用 [PolyForm Noncommercial License 1.0.0](LICENSE) 开源许可，仅供个人与非商业用途免费使用、修改与分发。
