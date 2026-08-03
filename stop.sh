#!/bin/bash
# 速记 QuickNote — 停止服务 + 弹窗

echo "  停止速记 QuickNote..."

# 停止主服务
pkill -f "quicknote start" 2>/dev/null

# 停止热键守护
pkill -f "hotkey_daemon" 2>/dev/null

# 关闭所有面板弹窗
pkill -f "panel_window" 2>/dev/null

# 释放端口
lsof -ti :8765 2>/dev/null | xargs kill -9 2>/dev/null

echo "  ✓ 已停止"
