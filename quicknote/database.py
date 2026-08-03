"""速记 QuickNote — SQLite 数据库"""

import sqlite3
from pathlib import Path
from .config import ensure_config_dir

DB_PATH = ensure_config_dir() / "quicknote.db"

SQL_SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    content     TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS tags (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS note_tags (
    note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    tag_id  INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (note_id, tag_id)
);

CREATE TABLE IF NOT EXISTS attachments (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    note_id       INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    filename      TEXT    NOT NULL,
    original_name TEXT,
    mime_type     TEXT    NOT NULL DEFAULT 'image/png',
    file_size     INTEGER,
    created_at    TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
);

-- FTS5 全文搜索 — 独立表，用 jieba 分词后手动维护
CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
    content,
    tokenize='unicode61 remove_diacritics 2'
);
"""

SQL_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_notes_created_at ON notes(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_note_tags_note_id ON note_tags(note_id);
CREATE INDEX IF NOT EXISTS idx_note_tags_tag_id ON note_tags(tag_id);
CREATE INDEX IF NOT EXISTS idx_attachments_note_id ON attachments(note_id);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SQL_SCHEMA)
        conn.executescript(SQL_INDEXES)
        conn.commit()
    finally:
        conn.close()
