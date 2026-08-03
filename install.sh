#!/usr/bin/env python3
"""速记 QuickNote — 一键安装脚本

自动安装所有依赖、初始化数据库、配置启动项。
"""

import os, sys, subprocess, json, shutil
from pathlib import Path

PROJ_DIR = Path(__file__).resolve().parent
CONFIG_DIR = Path.home() / ".quicknote"
PYTHON = "/usr/local/bin/python3.11"

if not Path(PYTHON).exists():
    PYTHON = shutil.which("python3") or sys.executable

def run(cmd, **kw):
    print(f"  $ {cmd}")
    subprocess.run(cmd, shell=True, check=True, **kw)

def step(msg):
    print(f"\n{'='*50}\n  {msg}\n{'='*50}")

# ── 1. 检查 Python ────────────────────────
step("1/5 检查 Python 环境")
run(f"{PYTHON} --version")
assert sys.version_info >= (3, 11), "需要 Python 3.11+"

# ── 2. 安装 Python 依赖 ───────────────────
step("2/5 安装依赖")
os.chdir(str(PROJ_DIR))
run(f"{PYTHON} -m pip install -e . --quiet")
run(f"{PYTHON} -m pip install jieba --quiet")

# ── 3. 初始化数据库 ────────────────────────
step("3/5 初始化数据库")
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
run(f"{PYTHON} -m quicknote init")

# ── 4. 生成默认配置 ────────────────────────
step("4/5 配置文件")
config_file = CONFIG_DIR / "config.json"
default = {
    "shortcut_record": "cmd+9",
    "shortcut_manager": "cmd+0",
    "server_host": "127.0.0.1",
    "server_port": 8765,
}
if not config_file.exists():
    config_file.write_text(json.dumps(default, indent=2, ensure_ascii=False))
    print(f"  ✓ 配置已生成: {config_file}")
else:
    print(f"  ✓ 配置已存在: {config_file}")
    print(f"  当前快捷键: cmd+{json.loads(config_file.read_text()).get('shortcut_record','9')} / cmd+{json.loads(config_file.read_text()).get('shortcut_manager','0')}")

# ── 5. macOS 权限提示 ──────────────────────
step("5/5 macOS 辅助功能权限")
print("""
  快捷键需要辅助功能权限才能监听全局键盘。

  请确保：
    系统设置 → 隐私与安全性 → 辅助功能
    ✅ 你的终端（iTerm2 / Terminal）已勾选

  如果没有，点击 + 添加终端应用。
""")

# ── 完成 ───────────────────────────────────
print(f"""
{'='*50}
  ✅ 安装完成！

  启动服务:  cd {PROJ_DIR} && bash start.sh
  停止服务:  cd {PROJ_DIR} && bash stop.sh
  重启服务:  cd {PROJ_DIR} && bash restart.sh

  快捷键:
    ⌘9  笔记列表
    ⌘0  快捷录入

  管理页面: http://127.0.0.1:8765/manager/
  数据库:   {CONFIG_DIR}/quicknote.db
{'='*50}
""")
