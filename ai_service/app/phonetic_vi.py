"""Chuẩn hóa và tính độ tương đồng ngữ âm tiếng Việt (xử lý lỗi đồng âm / vùng miền sau ASR)."""

import re
import unicodedata
from difflib import SequenceMatcher

# Bỏ dấu thanh điệu để so sánh khung âm tiết khi ASR nghe nhầm thanh (hỏi/ngã, sắc/nặng)
_COMBINING_TONES = {
    "\u0300",  # huyền
    "\u0301",  # sắc
    "\u0309",  # hỏi
    "\u0303",  # ngã
    "\u0323",  # nặng
}


def strip_tones_keep_vowels(text: str) -> str:
    """Bỏ dấu thanh điệu nhưng giữ nguyên nguyên âm đặc trưng tiếng Việt (ă, â, ê, ô, ơ, ư, đ)."""
    nfd = unicodedata.normalize("NFD", text.lower())
    filtered = "".join(ch for ch in nfd if ch not in _COMBINING_TONES)
    return unicodedata.normalize("NFC", filtered)


def vietnamese_phonetic_key(text: str) -> str:
    """
    Chuyển chuỗi tiếng Việt về dạng khóa ngữ âm chuẩn hóa các cặp dễ nhầm của ASR:
    - Phụ âm đầu: l/n, s/x, tr/ch, r/d/gi, v/d, c/k/q, ngh/ng, gh/g
    - Vần cuối hay nhầm: n/ng, t/c, m/p
    """
    s = strip_tones_keep_vowels(text)
    s = re.sub(r"[^\w\sÀ-ỹđ]", " ", s, flags=re.UNICODE)
    tokens = s.split()
    out = []
    for tok in tokens:
        # Chuẩn hóa phụ âm đầu
        tok = re.sub(r"^(ngh|ng)", "ng", tok)
        tok = re.sub(r"^(gh|g)", "g", tok)
        tok = re.sub(r"^(tr|ch)", "ch", tok)
        tok = re.sub(r"^(gi|r|d)", "d", tok)
        tok = re.sub(r"^(x|s)", "s", tok)
        tok = re.sub(r"^(n|l)", "l", tok)
        tok = re.sub(r"^(q|k|c)", "k", tok)
        # Chuẩn hóa vần cuối dễ nhầm khi nói nhanh
        tok = re.sub(r"(ng|nh|n)$", "n", tok)
        tok = re.sub(r"(ch|t)$", "t", tok)
        out.append(tok)
    return " ".join(out)


def phonetic_similarity(a: str, b: str) -> float:
    """Độ tương đồng ngữ âm tiếng Việt trong khoảng [0.0, 1.0]."""
    ka = vietnamese_phonetic_key(a)
    kb = vietnamese_phonetic_key(b)
    if not ka or not kb:
        return 0.0
    return SequenceMatcher(None, ka, kb).ratio()


# Ánh xạ cách đọc tiếng Việt của thuật ngữ tiếng Anh phổ biến trong tên học phần CNTT
CROSS_LINGUAL_PHONETICS: dict[str, str] = {
    "pai thơn": "python",
    "pít thon": "python",
    "pai thon": "python",
    "ô ô pê": "oop",
    "o o p": "oop",
    "mơ sin lơ ning": "machine learning",
    "ma chin lơ ning": "machine learning",
    "đít lơ ning": "deep learning",
    "en eo pi": "nlp",
    "cờ lao": "cloud computing",
    "đây ta sai ần": "data science",
    "ai ô ti": "iot",
    "ét qui eo": "sql",
    "web": "web",
    "uép": "web",
    "mô bai": "mobile",
}


def normalize_cross_lingual(text: str) -> str:
    """Chuẩn hóa các cụm phiên âm tiếng Anh kiểu Việt về từ khóa chuẩn trong danh mục."""
    out = text.lower()
    for spoken, canonical in sorted(CROSS_LINGUAL_PHONETICS.items(), key=lambda x: len(x[0]), reverse=True):
        out = re.sub(rf"(?<!\w){re.escape(spoken)}(?!\w)", canonical, out)
    return out
