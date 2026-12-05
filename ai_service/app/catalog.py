import json
import re
import unicodedata
from pathlib import Path
from typing import Any


def normalize_text(text: str) -> str:
    """Chuẩn hóa Unicode NFC, chữ thường và khoảng trắng, giữ nguyên dấu tiếng Việt."""
    text = unicodedata.normalize("NFC", text or "")
    text = text.lower().strip()
    text = re.sub(r"[^\w\sÀ-ỹ]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


DEFAULT_CATALOG_PATH = Path(__file__).resolve().parents[2] / "research" / "catalog_v1.json"


def load_catalog(catalog_path: Path | None = None) -> dict[str, Any]:
    path = catalog_path or DEFAULT_CATALOG_PATH
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for course in data.get("courses", []):
        course["normalized_name"] = normalize_text(course["course_name"])
        course["normalized_aliases"] = [
            normalize_text(a) for a in course.get("aliases", [])
        ]
    return data
