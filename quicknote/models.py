"""速记 QuickNote — 数据模型"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Tag:
    id: Optional[int] = None
    name: str = ""


@dataclass
class Attachment:
    id: Optional[int] = None
    note_id: int = 0
    filename: str = ""
    original_name: Optional[str] = None
    mime_type: str = "image/png"
    file_size: Optional[int] = None
    created_at: str = ""


@dataclass
class Note:
    id: Optional[int] = None
    content: str = ""
    created_at: str = ""
    updated_at: str = ""
    tags: list[Tag] = field(default_factory=list)
    attachments: list[Attachment] = field(default_factory=list)
    snippet: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "tags": [{"id": t.id, "name": t.name} for t in self.tags],
            "attachments": [{
                "id": a.id, "filename": a.filename,
                "original_name": a.original_name, "mime_type": a.mime_type,
            } for a in self.attachments],
            "snippet": self.snippet,
        }
