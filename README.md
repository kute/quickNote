# ⚡ 速记 QuickNote

> 像发说说一样快，像 Alfred 一样顺手 — macOS 极速笔记工具

`⌘9` 弹出列表，`⌘0` 录入笔记，输入完回车即走。纯文本 + 图片，自动标签 + 全文搜索，零摩擦。

### ⌘9 笔记搜索列表

![搜索列表面板](screenshots/panel.png)

### ⌘0 快捷录入笔记

![快捷录入](screenshots/compose.png)

### 浏览器管理页面

![管理页面](screenshots/manager.png)

---

## 亮点

- **Alfred 式浮动窗口** — Chrome App Mode 打开，全局快捷键唤出，Esc 关闭
- **真·即时录入** — `⌘0` 直接进入录入模式，输入笔记回车保存自动关闭，全程无需鼠标
- **中文分词搜索** — jieba + SQLite FTS5，搜"重构"即命中"今天重构了订单模块"
- **智能标签** — 手动 `#标签` 或逗号分隔多标签；无标签时 NLP 自动提取关键词
- **图片粘贴** — `⌘V` 粘贴剪贴板图片，缩略图预览，点击放大
- **全本地** — SQLite 存文本，文件系统存图片，不联网
- **管理页面** — 浏览器 `localhost:8765/manager/` 按时间/标签筛选，hover 快捷删除

---

## 环境要求

| 依赖 | 说明 |
|------|------|
| macOS 13+ | 全局快捷键需要 |
| Python 3.11+ | `brew install python@3.11` |
| Chrome | 面板窗口（键盘输入完美支持） |

---

## 快速开始

```bash
cd quickNote
bash install.sh     # 一键安装依赖 + 初始化
bash start.sh        # 后台启动（可关闭终端）
```

首次使用需授予 macOS 辅助功能权限：**系统设置 → 隐私与安全性 → 辅助功能 → 勾选终端**

---

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| `⌘9` | 弹出笔记列表（搜索 + 浏览） |
| `⌘0` | 快捷录入笔记 |
| `Esc` | 关闭面板窗口 |
| `⌘N` | 面板内切换搜索/录入模式 |
| `⌘V` | 粘贴剪贴板图片 |

---

## 管理页面

浏览器打开 `http://localhost:8765/manager/`

- 左侧按时间范围筛选（3天 / 7天 / 30天 / 全部）
- 按标签过滤
- hover 笔记卡片显示 🗑 快捷删除
- 点击卡片查看详情 + 图片

---

## 使用

```bash
bash start.sh        # 启动
bash stop.sh         # 停止
bash restart.sh      # 重启
python -m quicknote config    # 查看配置
python -m quicknote config --set shortcut_record=cmd+9  # 修改快捷键
python3 test_suite.py         # 运行回归测试
```

---

## 配置

`~/.quicknote/config.json`：

```json
{
  "shortcut_record": "cmd+9",
  "shortcut_manager": "cmd+0",
  "server_host": "127.0.0.1",
  "server_port": 8765
}
```

---

## 数据存储

| 数据 | 位置 |
|------|------|
| SQLite 数据库 | `~/.quicknote/quicknote.db` |
| 图片文件 | `~/.quicknote/images/YYYY-MM-DD/` |
| 配置文件 | `~/.quicknote/config.json` |

---

## 技术栈

| 层 | 技术 |
|----|------|
| 后端 | Python 3.11 + Flask |
| 数据库 | SQLite + FTS5 |
| 前端 | Vanilla JS + CSS（零框架） |
| 中文分词 | jieba (TF-IDF) |
| 热键 | pynput (CGEvent) |
| 图片处理 | Pillow |
| 面板窗口 | Chrome App Mode / pywebview |

---

## 项目结构

```
quickNote/
├── install.sh / start.sh / stop.sh / restart.sh
├── test_suite.py              # 70 项回归测试
├── INSTALL.md                  # 详细安装文档
├── 极简说说笔记软件.md           # 设计文档
├── quicknote/                  # Python 后端
│   ├── cli.py / server.py / database.py
│   ├── repository.py / tag_extractor.py
│   ├── hotkey_daemon.py / hotkey.py
│   ├── panel_window.py / image_store.py
│   └── config.py / models.py / _keycodes.py
└── static/
    ├── panel/                  # 浮动面板
    └── manager/                # 管理页面
```

---

MIT License
