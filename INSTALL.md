# 速记 QuickNote — 安装与使用文档

> 像发说说一样快，像 Alfred 一样顺手

## 环境要求

| 依赖 | 最低版本 | 说明 |
|------|---------|------|
| macOS | 13 Ventura | 全局快捷键需要 |
| Python | 3.11+ | Homebrew 安装: `brew install python@3.11` |
| Chrome | 任意 | 面板用 Chrome App Mode 打开（键盘输入完美） |
| pip 包 | 见 pyproject.toml | flask, pynput, jieba, pillow, pywebview, pyperclip |

## 一键安装

```bash
cd quickNote
bash install.sh
```

## 手动安装

```bash
# 1. 安装 Python 依赖
pip install -e .
pip install jieba

# 2. 初始化数据库
python -m quicknote init

# 3. macOS 辅助功能权限（必须）
# 系统设置 → 隐私与安全性 → 辅助功能 → 勾选你的终端
```

## 使用

```bash
# 启动服务（终端保持运行）
bash start.sh

# 后台也可以：
python -m quicknote start

# 停止
bash stop.sh

# 重启
bash restart.sh
```

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| `⌘9` | 弹出笔记列表（搜索+浏览） |
| `⌘0` | 快捷录入笔记（保存即关闭） |
| `Esc` | 关闭面板窗口 |

> 快捷键可在 `~/.quicknote/config.json` 中修改, 或 `python -m quicknote config --set shortcut_record=cmd+9`

## 功能

- **纯文本 + 图片** — 不支持 Markdown
- **标签** — 支持 `#标签` 手动添加，逗号/空格分隔多个标签；无标签时 NLP 自动提取
- **全文搜索** — 中文分词（jieba + FTS5），支持 `#标签` 过滤
- **管理页面** — 浏览器 `http://localhost:8765/manager/`，按时间/标签筛选
- **本地存储** — SQLite `~/.quicknote/quicknote.db`，图片 `~/.quicknote/images/`

## 项目结构

```
quickNote/
├── install.sh              # 一键安装
├── start.sh / stop.sh / restart.sh
├── test_suite.py           # 回归测试
├── pyproject.toml
├── quicknote/              # Python 后端
│   ├── cli.py              # 命令行入口
│   ├── server.py           # Flask API
│   ├── database.py         # SQLite + FTS5
│   ├── repository.py       # 数据访问层
│   ├── tag_extractor.py    # 标签提取 (jieba NLP)
│   ├── hotkey.py           # 快捷键解析
│   ├── hotkey_daemon.py    # 快捷键守护子进程 (pynput)
│   ├── panel_window.py     # pywebview 面板窗口 (fallback)
│   ├── image_store.py      # 图片存储
│   ├── config.py           # 配置管理
│   ├── _keycodes.py        # macOS 键码映射
│   └── models.py           # 数据模型
├── static/
│   ├── panel/              # 浮动面板前端
│   └── manager/            # 管理页面前端
└── 极简说说笔记软件.md       # 设计文档
```

## 配置

`~/.quicknote/config.json`:

```json
{
  "shortcut_record": "cmd+9",
  "shortcut_manager": "cmd+0",
  "server_host": "127.0.0.1",
  "server_port": 8765
}
```

修改快捷键后重启生效。

## 运行测试

```bash
python3 test_suite.py
```

覆盖：API CRUD、中文搜索、标签提取/过滤、日期筛选、页面元素、数据库完整性、快捷键解析、项目文件检查。

## 常见问题

**快捷键不生效**
→ 检查辅助功能权限：系统设置 → 隐私与安全性 → 辅助功能 → 勾选终端

**面板无法输入**
→ 确保 Chrome 已安装，面板使用 Chrome App Mode 打开
→ 如果没有 Chrome，会退化为 pywebview 或系统浏览器

**管理页面无内容**
→ 默认筛选「最近 3 天」，切换到「全部」查看所有笔记

**Dock 出现 Python 图标跳动**
→ 已修复：pywebview 和热键监听都设置为 ACCESSORY 模式

**停止服务后面板窗口还在**
→ `bash stop.sh` 会同时关闭面板进程
