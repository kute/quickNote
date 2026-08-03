#!/usr/bin/env python3
"""速记 QuickNote — 热键守护进程

独立子进程，用 pynput 监听全局快捷键。
打开面板用 Chrome App Mode（完美键盘输入），
退化为 webbrowser 或 pywebview。
"""

import os, sys, subprocess, webbrowser, json
from pathlib import Path

CONFIG_FILE = Path.home() / ".quicknote" / "config.json"

def load_shortcuts():
    try:
        cfg = json.loads(CONFIG_FILE.read_text())
    except Exception:
        cfg = {}
    return (
        cfg.get("shortcut_record", "cmd+9"),
        cfg.get("shortcut_manager", "cmd+0"),
    )


def _open_chrome_app(url: str) -> bool:
    """Chrome App Mode — 无地址栏，键盘完美"""
    for chrome in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]:
        if os.path.exists(chrome):
            subprocess.Popen(
                [chrome, f"--app={url}"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            return True
    return False


def _open_panel(mode: str = "") -> None:
    url = f"http://127.0.0.1:8765/panel/"
    if mode:
        url += f"?mode={mode}"

    # 1. Chrome App Mode (best keyboard support)
    if _open_chrome_app(url):
        return

    # 2. Fallback: pywebview
    panel_script = os.path.join(os.path.dirname(__file__), "panel_window.py")
    try:
        subprocess.Popen(
            [sys.executable, panel_script, url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return
    except Exception:
        pass

    # 3. Last resort: system browser
    webbrowser.open(url)


def _normalize(s: str) -> str:
    m = {"cmd": "cmd", "command": "cmd", "shift": "shift",
         "ctrl": "ctrl", "control": "ctrl", "alt": "alt",
         "option": "alt", "opt": "alt"}
    parts = [p.strip() for p in s.lower().replace("+", " ").split()]
    return "+".join(f"<{m[p]}>" if p in m else p for p in parts)


def main():
    from pynput import keyboard

    shortcut_rec, shortcut_mgr = load_shortcuts()

    try:
        listener = keyboard.GlobalHotKeys({
            _normalize(shortcut_rec): lambda: _open_panel(),
            _normalize(shortcut_mgr): lambda: _open_panel("compose"),
        })
        listener.start()
        print(f"  🔑 快捷键就绪: {shortcut_rec} 列表 | {shortcut_mgr} 录入")
        listener.join()
    except Exception as e:
        print(f"  ⚠ 热键失败: {e}")
        print(f"  请授予辅助功能权限: 系统设置 → 隐私与安全性 → 辅助功能")


if __name__ == "__main__":
    main()
