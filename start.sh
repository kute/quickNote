#!/bin/bash
# ═══════════════════════════════════════════
#  速记 QuickNote — 启动脚本
#  用法: bash start.sh
# ═══════════════════════════════════════════

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# 使用 brew 的 python3，避免 conda 环境问题
PYTHON=/usr/local/bin/python3.11
if [ ! -f "$PYTHON" ]; then
  PYTHON=$(which python3)
fi

echo "  使用 Python: $PYTHON"

# 安装依赖（如果需要）
if [ ! -d "venv" ]; then
  echo "  创建虚拟环境..."
  $PYTHON -m venv venv
  source venv/bin/activate
  pip install -e . 2>&1 | tail -3
else
  source venv/bin/activate
fi

# 初始化数据库（如果需要）
if [ ! -f ~/.quicknote/quicknote.db ]; then
  echo "  初始化数据库..."
  $PYTHON -m quicknote init
fi

echo ""
echo "  启动速记 QuickNote..."
CONDA_SHLVL=0 CONDA_NO_PLUGINS=true $PYTHON -m quicknote start "$@"
