"""MLOps Active Learning: ghi nhận các ca người dùng sửa bản chép để tái huấn luyện."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
QUEUE_PATH = ROOT_DIR / "research" / "results" / "active_learning_queue.jsonl"


def log_correction(
    transcript_raw: str,
    transcript_corrected: str,
    intent: str | None = None,
    course_codes: list[str] | None = None,
    queue_path: Path | None = None,
) -> dict[str, Any]:
    path = queue_path or QUEUE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "transcript_raw": transcript_raw,
        "transcript_corrected": transcript_corrected,
        "intent": intent,
        "course_codes": course_codes or [],
        "needs_review": transcript_raw.strip().lower() != transcript_corrected.strip().lower(),
    }
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record
