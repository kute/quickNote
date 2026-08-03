"""速记 QuickNote — 标签提取"""

import re
import jieba
from jieba import analyse


def extract_explicit_tags(text: str) -> list[str]:
    """提取用户手动输入的 #标签"""
    matches = re.findall(r'#([\w\u4e00-\u9fff]+)', text)
    seen = set()
    result = []
    for m in matches:
        if m.lower() not in seen:
            seen.add(m.lower())
            result.append(m)
    return result


def extract_auto_tags(text: str, top_k: int = 3) -> list[str]:
    """NLP 自动提取关键词作为标签"""
    # 移除显式标签、URL、纯数字
    cleaned = re.sub(r'#[\w\u4e00-\u9fff]+', '', text)
    cleaned = re.sub(r'https?://\S+', '', cleaned)
    cleaned = re.sub(r'\d+', '', cleaned)

    if len(cleaned.strip()) < 4:
        return []

    keywords = analyse.extract_tags(cleaned, topK=top_k)
    return [kw for kw in keywords if len(kw) >= 2]


def extract_tags(text: str) -> list[str]:
    """
    提取标签：
    - 如果有 #显式标签，只用显式标签
    - 如果没有，用 NLP 自动提取
    """
    # 先尝试 jieba 分词
    try:
        jieba.initialize()
    except Exception:
        pass

    explicit = extract_explicit_tags(text)
    if explicit:
        return explicit
    return extract_auto_tags(text)
