"""速记 QuickNote — 数据访问层"""

import sqlite3
from typing import Optional

from .database import get_connection
from .models import Note, Tag, Attachment


# ═══════════════════════════════════════════
#  jieba 分词（中文 FTS 索引）
# ═══════════════════════════════════════════

def _tokenize(text: str) -> str:
    """用 jieba 分词，返回空格分隔的词序列，用于 FTS5 索引"""
    import jieba
    import re
    # 清理显式标签
    cleaned = re.sub(r'#[\w\u4e00-\u9fff]+', '', text)
    # 清理 URL 和纯数字
    cleaned = re.sub(r'https?://\S+', '', cleaned)
    if not cleaned.strip():
        return text
    words = jieba.cut(cleaned)
    return " ".join(w for w in words if len(w.strip()) >= 1)


def _tokenize_for_search(query: str) -> str:
    """将搜索关键词转为 FTS5 查询表达式（jieba 分词后用 AND 连接）"""
    import jieba
    words = list(jieba.cut(query.strip()))
    words = [w for w in words if len(w.strip()) >= 1]
    if not words:
        return query.strip()
    # 用 AND 连接，精确匹配
    return " AND ".join(f'"{w}"' for w in words)


# ═══════════════════════════════════════════
#  笔记 CRUD
# ═══════════════════════════════════════════

def create_note(content: str, tag_names: list[str] | None = None,
                image_filenames: list[str] | None = None) -> Note:
    conn = get_connection()
    try:
        cur = conn.execute("INSERT INTO notes (content) VALUES (?)", (content,))
        note_id = cur.lastrowid

        if tag_names:
            _link_tags(conn, note_id, tag_names)

        if image_filenames:
            for fname in image_filenames:
                conn.execute(
                    "INSERT INTO attachments (note_id, filename) VALUES (?,?)",
                    (note_id, fname),
                )

        # 分词后写入 FTS 索引
        tokenized = _tokenize(content)
        conn.execute(
            "INSERT INTO notes_fts (rowid, content) VALUES (?, ?)",
            (note_id, tokenized),
        )

        conn.commit()
        return get_note_by_id(note_id)
    finally:
        conn.close()


def get_note_by_id(note_id: int) -> Optional[Note]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM notes WHERE id=?", (note_id,)).fetchone()
        if not row:
            return None
        return _row_to_note(conn, row)
    finally:
        conn.close()


def search_notes(query: str | None = None, tag_name: str | None = None,
                 date_from: str | None = None, date_to: str | None = None,
                 limit: int = 20, offset: int = 0) -> list[Note]:
    conn = get_connection()
    try:
        conditions = []
        params = []

        if query and query.strip():
            conditions.append("notes_fts MATCH ?")
            params.append(_tokenize_for_search(query.strip()))
            from_sql = "FROM notes n JOIN notes_fts f ON n.id = f.rowid"
            order_sql = "ORDER BY rank"
        else:
            from_sql = "FROM notes n"
            order_sql = "ORDER BY n.created_at DESC"

        if tag_name:
            conditions.append(
                "n.id IN (SELECT nt.note_id FROM note_tags nt "
                "JOIN tags t ON nt.tag_id = t.id WHERE t.name = ?)"
            )
            params.append(tag_name)

        if date_from:
            conditions.append("n.created_at >= ?")
            params.append(date_from)
        if date_to:
            conditions.append("n.created_at <= ?")
            params.append(date_to)

        where = (" WHERE " + " AND ".join(conditions)) if conditions else ""
        page = " LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        if query and query.strip():
            sql = f"SELECT n.*, snippet(notes_fts, 0, '<mark>', '</mark>', '...', 40) as snippet FROM notes n JOIN notes_fts f ON n.id = f.rowid{where} {order_sql}{page}"
        else:
            sql = f"SELECT n.* {from_sql}{where} {order_sql}{page}"

        rows = conn.execute(sql, params).fetchall()
        return [_row_to_note(conn, row) for row in rows]
    finally:
        conn.close()


def delete_note(note_id: int) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
        if cur.rowcount > 0:
            conn.execute("DELETE FROM notes_fts WHERE rowid=?", (note_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# ═══════════════════════════════════════════
#  标签
# ═══════════════════════════════════════════

def get_all_tags() -> list[Tag]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT t.*, COUNT(nt.note_id) as cnt FROM tags t "
            "LEFT JOIN note_tags nt ON t.id = nt.tag_id "
            "GROUP BY t.id ORDER BY cnt DESC"
        ).fetchall()
        return [Tag(id=r["id"], name=r["name"]) for r in rows]
    finally:
        conn.close()


def _ensure_tags(conn: sqlite3.Connection, names: list[str]) -> dict[str, int]:
    result = {}
    for name in names:
        name = name.strip().lstrip("#").strip().lower()
        if not name:
            continue
        row = conn.execute("SELECT id FROM tags WHERE name=?", (name,)).fetchone()
        if row:
            result[name] = row["id"]
        else:
            cur = conn.execute("INSERT INTO tags (name) VALUES (?)", (name,))
            result[name] = cur.lastrowid
    return result


def _link_tags(conn: sqlite3.Connection, note_id: int, names: list[str]) -> None:
    for tag_id in _ensure_tags(conn, names).values():
        conn.execute(
            "INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?,?)",
            (note_id, tag_id),
        )


# ═══════════════════════════════════════════
#  内部辅助
# ═══════════════════════════════════════════

def _row_to_note(conn: sqlite3.Connection, row: sqlite3.Row) -> Note:
    note_id = row["id"]
    tag_rows = conn.execute(
        "SELECT t.* FROM tags t JOIN note_tags nt ON t.id=nt.tag_id "
        "WHERE nt.note_id=?", (note_id,)
    ).fetchall()
    att_rows = conn.execute(
        "SELECT * FROM attachments WHERE note_id=? ORDER BY created_at", (note_id,)
    ).fetchall()
    snippet = row["snippet"] if "snippet" in row.keys() else None

    return Note(
        id=note_id,
        content=row["content"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        tags=[Tag(id=tr["id"], name=tr["name"]) for tr in tag_rows],
        attachments=[
            Attachment(id=ar["id"], note_id=ar["note_id"],
                       filename=ar["filename"],
                       original_name=ar["original_name"],
                       mime_type=ar["mime_type"],
                       file_size=ar["file_size"],
                       created_at=ar["created_at"])
            for ar in att_rows
        ],
        snippet=snippet,
    )
