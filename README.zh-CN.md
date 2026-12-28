# nte-fishing

[English](README.md) | [繁體中文](README.zh-TW.md)

适用于异环／異環与 NTE 的 Windows 自动钓鱼工具。程序会动态查找游戏窗口、在后台捕获画面，并通过精简的状态机执行完整钓鱼流程。

## 运行方式

需要 Python 3.11 以上版本。

```powershell
uv sync
uv run run.py
```

`run.py` 是正式入口。可从系统托盘菜单或按 F12 启动／停止。关闭 OpenCV 预览窗口只会停用预览，不会让钓鱼操作停止。

托盘菜单默认跟随系统语言，也可在菜单中切换 English、简体中文或繁體中文。

## 运作流程

Runtime 每轮只捕获一次完整 client frame，状态机再按需触发 Detector：

```text
bar
├─ 找到   → fish-area segments → marker → LEFT / RIGHT / RELEASE
└─ 未找到或证据不完整 → result → hook
                         │        └─ 按排程点击 F
                         └─ 点击 ESC，3 秒内最多一次
```

Runtime 只保留三个状态：`NO_WINDOW`、`SEARCHING`、`FISHING`。只有 `FISHING` 使用高刷新率，其余状态使用一般轮询间隔。

## 设置

将 `.env.example` 复制为 `.env` 后调整；本机 `.env` 不会被 Git 跟踪。

输入后端与方向键配置互相独立：

```env
INPUT_FUNCTION=sendmessage   # sendmessage、postmessage、foreground
INPUT_ASSIGNMENT=ad          # ad、arrows
SEND_ACTIVATION_HINTS=false  # 实验性的 WM_ACTIVATE/WM_SETFOCUS 提示
```

`sendmessage` 与 `postmessage` 可以对后台 HWND 发送消息，但游戏仍可能在非前景时主动忽略输入。`foreground` 会先激活游戏窗口，再使用 SendInput。

### 界面语言

托盘菜单、托盘提示和预览窗口标题使用独立的界面语言，与游戏窗口语言映射无关：

```env
UI_LANGUAGE=auto   # auto、en、zh-CN、zh-TW
```

`auto` 会按系统区域设置选择 English、简体中文或繁體中文。也可写成 `zh`、`zh-Hans`、`zhtw`、`zh-Hant` 等常见别名。运行中还可通过托盘「语言」子菜单即时切换。

### 语言与结算模板

窗口标题以语言代码映射，结算图片则直接由语言代码推导：

```text
<lang> → WINDOW_TITLES_<LANG> → assets/click_bank_<lang>.png
```

目前默认：

```env
LANGUAGES=zh,zhtw
WINDOW_TITLES_ZH=异环,異環
WINDOW_TITLES_ZHTW=NTE
```

例如要新增日文：

1. 在 `LANGUAGES` 加入 `jp`。
2. 设置 `WINDOW_TITLES_JP`，多个标题以逗号分隔。
3. 加入 `assets/click_bank_jp.png`。

英文可使用相同规则加入 `click_bank_en.png`。不需修改 Python；当标题 aliases 重叠时，以 `LANGUAGES` 顺序决定优先级，而精确标题匹配永远优先于部分匹配。

## 项目结构

```text
assets/                 模板图片与程序图标
src/state_machine.py    probe 顺序、状态、计时与 actions
src/detector.py         单 frame、按需执行的 CV probes
src/runtime.py          capture／decision／input loop 与 debug render
src/padinput.py         输入后端及 A/D／方向键配置
src/capture.py          HWND 更新与画面捕获
src/i18n.py             托盘与界面文案的多语言支持
src/tray.py             系统托盘菜单与 F12 热键
run.py                  正式入口
```

## 测试与打包

```powershell
uv run pytest
uv run pyinstaller nte-fishing.spec
```

PyInstaller spec 会从 `assets/` 收入所有正式模板。
