# ❄️ Desktop Snow for Windows

A lightweight, click-through winter snowfall overlay for Windows that lets soft snowflakes and crystal stars fall across all your open windows while accumulating along the bottom of your screen.

---

## ✨ Features
* **True Click-Through Overlay:** Works seamlessly over VS Code, browsers, and open apps without blocking mouse clicks or typing.
* **Natural Snowfall & Accumulation:** Blends round snowflakes and crystal stars (`❄`, `❅`, `✻`) with gentle sine-wave wind sway and soft snowdrifts at the bottom edge.
* **Battery-Aware Performance:** Automatically lowers frame rate when your laptop switches to battery power.
* **Zero Setup Required:** Runs as a standalone `.exe`—no Python or dependencies needed.

---

## 🚀 Download & Run
1. Download **`DesktopSnow.exe`** from the [Latest Release](https://github.com/newtonspaxe-source/desktop-snow/releases/tag/v1.0.0).
2. Double-click **`DesktopSnow.exe`** to start the snow immediately.

### 🛡️ Windows SmartScreen Note (First Run)
Because `DesktopSnow.exe` is an independent open-source build without a paid Microsoft signing certificate, Windows Defender SmartScreen may show a **"Windows protected your PC"** popup on first launch:
1. Click **More info**.
2. Click **Run anyway**.

---

## 🎮 Controls

| Action | System Tray Menu | Global Shortcut |
|---|---|---|
| **Pause / Resume Snow** | Right-click the snowflake tray icon → **Pause / Resume** | `Ctrl + Alt + S` |
| **Clear Bottom Snow Pile** | Right-click the snowflake tray icon → **Clear Bottom Snow** | — |
| **Quit Application** | Right-click the snowflake tray icon → **Quit** | `Ctrl + Alt + Q` |

> **Tip:** If you don't see the snowflake icon right away, click the small up-arrow (`^` — *Show hidden icons*) on the bottom-right corner of your Windows taskbar near the clock.

---

## 🛠️ Run from Source (Optional)
If you want to customize snowflake count, crystal ratio, or snow pile speed in `CONFIG`:

```bash
pip install -r requirement.txt
python snow_overlay.py
```
