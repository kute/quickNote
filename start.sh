#!/bin/bash
# ═══════════════════════════════════════════
#  速记 QuickNote — 启动脚本（后台运行）
#  启动后可关闭终端，快捷键持续生效
# ═══════════════════════════════════════════

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

PYTHON=/usr/local/bin/python3.11
if [ ! -f "$PYTHON" ]; then
  PYTHON=$(which python3)
fi

echo "  使用 Python: $PYTHON"

# 安装依赖
if [ ! -d "venv" ]; then
  echo "  创建虚拟环境..."
  $PYTHON -m venv venv
  source venv/bin/activate
  pip install -e . 2>&1 | tail -3
else
  source venv/bin/activate
fi

# 初始化数据库
if [ ! -f ~/.quicknote/quicknote.db ]; then
  echo "  初始化数据库..."
  $PYTHON -m quicknote init
fi

LOG=~/.quicknote/quicknote.log
echo ""
echo "  启动速记 QuickNote（后台）..."
echo "  日志: $LOG"

nohup env CONDA_SHLVL=0 CONDA_NO_PLUGINS=true $PYTHON -m quicknote start "$@" > "$LOG" 2>&1 &

sleep 1
echo "  ✓ 已启动，可关闭终端"
echo "  ⌘9 笔记列表 | ⌘0 快捷录入"
