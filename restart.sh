#!/bin/bash
# ═══════════════════════════════════════════
#  速记 QuickNote — 重启脚本
#  先停掉已有进程，再重新启动
# ═══════════════════════════════════════════

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# 杀掉已有的 quicknote 进程
echo "  停止旧进程..."
pkill -f "quicknote start" 2>/dev/null || true
pkill -f "python.*quicknote" 2>/dev/null || true
sleep 1

# 确认端口释放
if lsof -i :8765 &>/dev/null; then
  echo "  ⚠ 端口 8765 仍被占用，强制释放..."
  lsof -ti :8765 | xargs kill -9 2>/dev/null || true
  sleep 1
fi

echo "  启动速记 QuickNote..."
exec bash "$SCRIPT_DIR/start.sh"
