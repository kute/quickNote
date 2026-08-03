"""速记 QuickNote — 全局快捷键 (macOS NSEvent)

NSEvent.addGlobalMonitorForEvents — pyobjc 稳定兼容，不需 CGEventTap 回调。
"""

import os, sys, subprocess, webbrowser, threading
from .config import load_config

# NSEvent 常量
_NSEventTypeKeyDown = 10
_NSEventMaskKeyDown = 1 << 10  # 0x400


def _start_monitor(handlers: list[tuple[int, int, callable]]):
    from AppKit import NSEvent, NSApplication, NSApp
    from Quartz import CFRunLoopGetCurrent, CFRunLoopRun

    # 隐藏 Dock 图标（ACCESSORY 模式）
    NSApplication.sharedApplication()
    try:
        NSApp.setActivationPolicy_(1)  # NSApplicationActivationPolicyAccessory
    except Exception:
        pass

    def callback(event):
        if event.type() != _NSEventTypeKeyDown:
            return
        mods = event.modifierFlags() & 0xFFFF0000
        kc = event.keyCode()
        for h_kc, h_mask, h_fn in handlers:
            if kc == h_kc and mods == h_mask:
                threading.Thread(target=h_fn, daemon=True).start()
                return

    NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(
        _NSEventMaskKeyDown, callback
    )
    CFRunLoopRun()


class HotKeyListener:
    def __init__(self):
        self.config = load_config()
        self._panel_script = os.path.join(os.path.dirname(__file__), "panel_window.py")

    def register(self):
        handlers = []
        for shortcut_str, action in [
            (self.config["shortcut_record"], self._on_panel),
            (self.config["shortcut_manager"], self._on_compose),
        ]:
            kc, mk = self._parse(shortcut_str)
            if kc is not None:
                handlers.append((kc, mk, action))

        t = threading.Thread(target=_start_monitor, args=(handlers,), daemon=True)
        t.start()
        print(f"  快捷键: {self.config['shortcut_record']} 列表 | {self.config['shortcut_manager']} 录入")

    def stop(self):
        pass

    def _parse(self, s: str) -> tuple[int | None, int]:
        from ._keycodes import CHAR_TO_KEYCODE, MASK_CMD, MASK_ALT, MASK_SHIFT, MASK_CTRL
        parts = [p.strip().lower() for p in s.replace("+", " ").split()]
        mask, key = 0, None
        for p in parts:
            if p in ("cmd", "command"):   mask |= MASK_CMD
            elif p in ("alt", "option", "opt"): mask |= MASK_ALT
            elif p in ("shift",):         mask |= MASK_SHIFT
            elif p in ("ctrl", "control"): mask |= MASK_CTRL
            else: key = p
        return CHAR_TO_KEYCODE.get(key), mask

    def _on_panel(self):
        h, p = self.config["server_host"], self.config["server_port"]
        self._open(f"http://{h}:{p}/panel/")

    def _on_compose(self):
        h, p = self.config["server_host"], self.config["server_port"]
        self._open(f"http://{h}:{p}/panel/?mode=compose")

    def _open(self, url: str):
        try:
            subprocess.Popen([sys.executable, self._panel_script, url],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            webbrowser.open(url)


def run_listener_forever(hotkey: HotKeyListener):
    hotkey.register()
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        hotkey.stop()
