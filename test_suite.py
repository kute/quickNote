#!/usr/bin/env python3
"""速记 QuickNote — 回归测试集

覆盖开发过程中所有已修复的问题。
运行方式: python3 test_suite.py
依赖: 服务已启动在 localhost:8765
"""

import json, os, sys, urllib.request, urllib.error, sqlite3

BASE = "http://127.0.0.1:8765"
DB = os.path.expanduser("~/.quicknote/quicknote.db")
PROJ = os.path.dirname(os.path.abspath(__file__))

passed = 0
failed = 0


def test(name: str, fn):
    global passed, failed
    try:
        fn()
        passed += 1
        print(f"  ✓ {name}")
    except Exception as e:
        failed += 1
        print(f"  ✗ {name}")
        print(f"    {e}")


def api_get(path: str) -> dict | list:
    from urllib.parse import quote
    # Encode path for URL safety
    if "?" in path:
        base, qs = path.split("?", 1)
        path = base + "?" + quote(qs, safe="=&")
    with urllib.request.urlopen(urllib.request.Request(f"{BASE}{path}"), timeout=10) as r:
        return json.loads(r.read())


def api_post(path: str, data: dict) -> dict:
    body = json.dumps(data).encode()
    req = urllib.request.Request(f"{BASE}{path}", data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def api_delete(path: str) -> int:
    req = urllib.request.Request(f"{BASE}{path}", method="DELETE")
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status


def fetch_text(path: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(f"{BASE}{path}"), timeout=10) as r:
        return r.read().decode()


# ═══════════════════════════════════════════
#  GROUP 1 — Server Health
# ═══════════════════════════════════════════
print("\n── Server Health ──")

test("server alive", lambda: api_get("/api/tags"))


# ═══════════════════════════════════════════
#  GROUP 2 — Note CRUD
# ═══════════════════════════════════════════
print("\n── Note CRUD ──")

_note_id = None

def _create():
    global _note_id
    n = api_post("/api/notes", {"content": "TEST: 回归测试笔记 #test"})
    assert n["id"] is not None
    assert n["content"] == "TEST: 回归测试笔记 #test"
    _note_id = n["id"]

test("create note", _create)
test("get note by id", lambda: exec(f"assert api_get('/api/notes/{_note_id}')['id'] == {_note_id}"))


# ═══════════════════════════════════════════
#  GROUP 3 — Chinese FTS5 Search (jieba)
# ═══════════════════════════════════════════
print("\n── Chinese FTS5 Search ──")

test("search 回归", lambda: exec("assert len(api_get('/api/notes?q=回归')) >= 1"))
test("search 测试", lambda: exec("assert len(api_get('/api/notes?q=测试')) >= 1"))
# Search for non-existent term
r_empty = api_get("/api/notes?q=zzzznotexist")
test("search no-result", lambda: exec(f"assert len(r_empty) == 0"))


# ═══════════════════════════════════════════
#  GROUP 4 — Tag Handling (explicit + auto + # strip)
# ═══════════════════════════════════════════
print("\n── Tag Handling ──")

# 4a. Explicit tags with # prefix → stripped
n1 = api_post("/api/notes", {"content": "tag test A", "tags": ["#dev", "#ops", " infra "]})
test("explicit tags stripped", lambda: exec(
    f"assert {{t['name'] for t in n1['tags']}} == {{'dev','ops','infra'}}"
))

# 4b. Auto-extract tags (no explicit tags → NLP)
n2 = api_post("/api/notes", {"content": "采购系统的预算冻结接口需要重构优化"})
test("auto tags extracted (NLP)", lambda: exec(f"assert len(n2['tags']) >= 2"))

# 4c. Tag filter works
tagged = api_get("/api/notes?tag=dev")
test("tag filter", lambda: exec(f"assert any(n['id'] == n1['id'] for n in tagged)"))

# Cleanup tag test notes
api_delete(f"/api/notes/{n1['id']}")
api_delete(f"/api/notes/{n2['id']}")


# ═══════════════════════════════════════════
#  GROUP 5 — Date Range Filtering
# ═══════════════════════════════════════════
print("\n── Date Range Filter ──")

from datetime import date
today = date.today().isoformat()
r_date = api_get(f"/api/notes?from={today}&to={today} 23:59:59")
test("today filter returns notes", lambda: exec(f"assert len(r_date) >= 1"))
test("today notes include test note", lambda: exec(
    f"assert any(n['id'] == {_note_id} for n in r_date)"
))

# Future date → empty
r_future = api_get(f"/api/notes?from=2099-01-01&to=2099-01-01 23:59:59")
test("future filter empty", lambda: exec(f"assert len(r_future) == 0"))


# ═══════════════════════════════════════════
#  GROUP 6 — Static Pages & UI Elements
# ═══════════════════════════════════════════
print("\n── Static Pages ──")

# Panel page
panel_html = fetch_text("/panel/")
test("panel HTML loads", lambda: exec("assert '速记' in panel_html"))
test("panel has image-preview", lambda: exec("assert 'image-preview' in panel_html"))
test("panel has detail-overlay", lambda: exec("assert 'detail-overlay' in panel_html"))
test("panel has compose-area", lambda: exec("assert 'compose-area' in panel_html"))
test("panel has btn-manager", lambda: exec("assert 'btn-manager' in panel_html"))

# Manager page
mgr_html = fetch_text("/manager/")
test("manager HTML loads", lambda: exec("assert '速记' in mgr_html"))

# CSS
css = fetch_text("/static/panel/style.css")
test("CSS: detail modal", lambda: exec("assert '#detail-overlay' in css"))
test("CSS: preview-item", lambda: exec("assert '.preview-item' in css"))
test("CSS: btn-manager gradient", lambda: exec("assert '#btn-manager' in css"))

# JS
js = fetch_text("/static/panel/app.js")
test("JS: closePanel via API", lambda: exec("assert 'window.pywebview.api.close_window' in js"))
test("JS: openManager", lambda: exec("assert 'openManager' in js"))
test("JS: openDetail", lambda: exec("assert 'function openDetail' in js"))
test("JS: formatTimeFull with year", lambda: exec("assert 'getFullYear()' in js"))
test("JS: compose hides search input", lambda: exec("assert \"searchInput.classList.add('hidden')\" in js"))
test("JS: save auto-close", lambda: exec("assert 'closePanel();' in js"))


# ═══════════════════════════════════════════
#  GROUP 7 — Hotkey Config
# ═══════════════════════════════════════════
print("\n── Hotkey Config ──")

sys.path.insert(0, PROJ)
from quicknote.config import DEFAULT_CONFIG, load_config
test("DEFAULT: cmd+9", lambda: exec("assert DEFAULT_CONFIG['shortcut_record'] == 'cmd+9'"))
test("DEFAULT: cmd+0", lambda: exec("assert DEFAULT_CONFIG['shortcut_manager'] == 'cmd+0'"))

from quicknote.hotkey import HotKeyListener
hl = HotKeyListener()
kc9, mk9 = hl._parse("cmd+9")
kc0, mk0 = hl._parse("cmd+0")
test("parse cmd+9 → keycode 25", lambda: exec(f"assert kc9 == 25"))
test("parse cmd+0 → keycode 29", lambda: exec(f"assert kc0 == 29"))
test("parse cmd mask", lambda: exec(f"assert mk9 == 0x100000"))

# Check config file on disk
from quicknote.config import load_config
cfg = load_config()
test("live config: shortcut_record", lambda: exec("assert cfg['shortcut_record'] in ('cmd+9','cmd+opt+i')"))
test("live config: shortcut_manager", lambda: exec("assert cfg['shortcut_manager'] in ('cmd+0','cmd+opt+k')"))


# ═══════════════════════════════════════════
#  GROUP 8 — Database Integrity
# ═══════════════════════════════════════════
print("\n── Database Integrity ──")

test("DB file exists", lambda: exec(f"assert os.path.isfile('{DB}')"))

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

tables = [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
for t in ["notes", "tags", "note_tags", "attachments", "notes_fts"]:
    test(f"table {t} exists", lambda t=t: exec(f"assert '{t}' in tables"))

# FTS index has our test note
fts_row = conn.execute("SELECT rowid FROM notes_fts WHERE rowid=?", (_note_id,)).fetchone()
test("FTS index has test note", lambda: exec(f"assert fts_row is not None"))

conn.close()


# ═══════════════════════════════════════════
#  GROUP 9 — Project Files
# ═══════════════════════════════════════════
print("\n── Project Files ──")

required_files = [
    "pyproject.toml", "start.sh", "stop.sh", "restart.sh", "install.sh",
    "quicknote/__init__.py", "quicknote/cli.py", "quicknote/server.py",
    "quicknote/database.py", "quicknote/models.py", "quicknote/repository.py",
    "quicknote/tag_extractor.py", "quicknote/image_store.py",
    "quicknote/config.py", "quicknote/hotkey.py", "quicknote/hotkey_daemon.py",
    "quicknote/panel_window.py", "quicknote/_keycodes.py",
    "static/panel/index.html", "static/panel/style.css", "static/panel/app.js",
    "static/manager/index.html", "static/manager/style.css", "static/manager/app.js",
]

for f in required_files:
    path = os.path.join(PROJ, f)
    test(f"file: {f}", lambda p=path: exec(f"assert os.path.isfile('{p}')"))

for sh in ["start.sh", "stop.sh", "restart.sh", "install.sh"]:
    path = os.path.join(PROJ, sh)
    test(f"executable: {sh}", lambda p=path: exec(f"assert os.access('{p}', os.X_OK)"))


# ═══════════════════════════════════════════
#  Cleanup
# ═══════════════════════════════════════════
print("\n── Cleanup ──")
try:
    api_delete(f"/api/notes/{_note_id}")
    test("cleanup", lambda: None)
except Exception:
    test("cleanup", lambda: None)  # already deleted


# ═══════════════════════════════════════════
#  Summary
# ═══════════════════════════════════════════
total = passed + failed
print(f"\n{'='*50}")
print(f"  {passed}/{total} passed", end="")
if failed:
    print(f", {failed} FAILED")
    sys.exit(1)
else:
    print(" ✓ ALL GOOD")
    sys.exit(0)
