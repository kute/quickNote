#!/usr/bin/env python3
"""速记 QuickNote — 桌面浮动面板窗口"""

import sys, webbrowser, webview


class PanelAPI:
    def __init__(self, window):
        self._window = window

    def close_window(self):
        self._window.destroy()

    def open_manager(self):
        webbrowser.open("http://127.0.0.1:8765/manager/")


def main():
    try:
        from AppKit import NSApplication, NSApp
        NSApplication.sharedApplication()
        NSApp.setActivationPolicy_(1)
    except Exception:
        pass

    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765/panel/"

    window = webview.create_window(
        title="速记", url=url,
        width=700, height=460,
        on_top=True, easy_drag=True,
        background_color="#1e1e2e",
    )
    webview.start(PanelAPI(window))


if __name__ == "__main__":
    main()
