"""速记 QuickNote — 图片文件存储"""

import uuid
from datetime import datetime
from pathlib import Path

from PIL import Image

IMAGES_DIR = Path.home() / ".quicknote" / "images"


def ensure_images_dir() -> Path:
    today = datetime.now().strftime("%Y-%m-%d")
    d = IMAGES_DIR / today
    d.mkdir(parents=True, exist_ok=True)
    return d


def save_image(data: bytes, original_name: str = "", mime_type: str = "image/png") -> dict:
    """保存图片到本地，返回文件元信息"""
    ext = ".png"
    if mime_type == "image/jpeg":
        ext = ".jpg"
    elif mime_type == "image/gif":
        ext = ".gif"
    elif mime_type == "image/webp":
        ext = ".webp"

    filename = f"{uuid.uuid4().hex}{ext}"
    d = ensure_images_dir()
    filepath = d / filename

    # 用 Pillow 处理，确保格式统一
    from io import BytesIO
    img = Image.open(BytesIO(data))
    # 超过 2048px 宽则缩放
    if img.width > 2048:
        ratio = 2048 / img.width
        new_size = (2048, int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
    img.save(filepath)

    return {
        "filename": f"{datetime.now().strftime('%Y-%m-%d')}/{filename}",
        "original_name": original_name,
        "mime_type": f"image/{img.format.lower()}" if img.format else mime_type,
        "file_size": filepath.stat().st_size,
    }


def get_image_path(filename: str) -> Path:
    return IMAGES_DIR / filename


def delete_image(filename: str) -> bool:
    p = IMAGES_DIR / filename
    if p.exists():
        p.unlink()
        return True
    return False
