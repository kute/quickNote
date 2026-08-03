"""速记 QuickNote — 配置管理"""

import json
import os
from pathlib import Path

CONFIG_DIR = Path.home() / ".quicknote"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "shortcut_record": "cmd+9",       # ⌘9 笔记列表
    "shortcut_manager": "cmd+0",      # ⌘0 添加快捷笔记
    "server_host": "127.0.0.1",
    "server_port": 8765,
}


def ensure_config_dir() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def load_config() -> dict:
    ensure_config_dir()
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    save_config(DEFAULT_CONFIG)
    return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> None:
    ensure_config_dir()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
