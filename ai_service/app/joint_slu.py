"""Joint Multi-Intent & Slot SLU: xử lý câu ghép nhiều hành động và cấu hình PhoBERT Joint SLU."""

import re
from dataclasses import dataclass
from typing import Any

from .catalog import normalize_text
from .course_resolver import resolve_courses
from .intent import IntentClassifier

CLAUSE_SPLIT_RE = re.compile(
    r"\b(?:nếu còn thì|rồi|sau đó|đồng thời|còn nếu)\b|[,;.]|(?=\b(?:bỏ môn|hủy môn|xóa môn|rút môn)\b)",
    flags=re.IGNORECASE,
)
DROP_KEYWORDS = ("bỏ môn", "hủy môn", "xóa môn", "rút môn", "bỏ học phần", "hủy học phần")
RECOMMEND_KEYWORDS = ("gợi ý", "nên học", "tư vấn môn", "lộ trình")


@dataclass
class JointPhoBertSluConfig:
    model_name: str = "vinai/phobert-base-v2"
    max_length: int = 96
    intent_loss_weight: float = 1.0
    slot_loss_weight: float = 1.0
    slot_labels: tuple[str, ...] = ("O", "B-COURSE", "I-COURSE", "B-CODE", "B-NEG")


class JointMultiIntentSlu:
    """Phân rã câu ghép tiếng Việt thành danh sách hành động có thứ tự (intent + course_codes)."""

    def __init__(self, catalog: dict[str, Any], intent_clf: IntentClassifier | None = None):
        self.catalog = catalog
        self.intent_clf = intent_clf or IntentClassifier()

    def understand_compound(self, text: str, mode: str = "P+Hybrid") -> dict[str, Any]:
        raw_clauses = [normalize_text(c) for c in CLAUSE_SPLIT_RE.split(text or "") if normalize_text(c)]
        if not raw_clauses:
            raw_clauses = [normalize_text(text)]

        actions: list[dict[str, Any]] = []
        last_codes: list[str] = []

        for clause in raw_clauses:
            if any(kw in clause for kw in DROP_KEYWORDS):
                intent = "drop_course"
            elif any(kw in clause for kw in RECOMMEND_KEYWORDS):
                intent = "recommend_courses"
            else:
                intent = self.intent_clf.predict(clause)["intent"]

            resolved = resolve_courses(clause, self.catalog, mode=mode)
            codes = resolved["course_codes"]

            # Đồng tham chiếu đơn giản cho câu điều kiện ("nếu còn thì đăng ký luôn")
            if not codes and intent in ("register_courses", "drop_course") and last_codes and "nếu còn" not in clause:
                if "luôn" in clause or "nó" in clause or "môn đó" in clause:
                    codes = list(last_codes)
            elif not codes and "đăng ký luôn" in clause and last_codes:
                codes = list(last_codes)

            if codes:
                last_codes = list(codes)

            actions.append({
                "clause": clause,
                "intent": intent,
                "course_codes": codes,
                "requires_clarification": resolved["requires_clarification"] and not codes,
                "candidates": resolved["candidates"],
            })

        return {
            "transcript_raw": text,
            "is_compound": len(actions) > 1,
            "actions": actions,
        }
