"""Adapter cho Local SLM (Ollama / llama.cpp) có kiểm chứng đầu ra JSON cứng chống bịa mã môn."""

import json
import os
from typing import Any
from urllib import error, request

from .intent import INTENT_LABELS

EXTENDED_INTENTS = set(INTENT_LABELS) | {"drop_course", "swap_section", "join_waitlist", "recommend_courses"}


class ConstrainedSlmAdapter:
    def __init__(self, catalog: dict[str, Any], endpoint: str | None = None, model: str = "qwen2.5:3b"):
        self.catalog = catalog
        self.valid_codes = {c["course_code"].upper() for c in catalog.get("courses", [])}
        self.endpoint = endpoint or os.getenv("LOCAL_SLM_URL", "http://127.0.0.1:11434/api/generate")
        self.model = os.getenv("LOCAL_SLM_MODEL", model)

    def validate_structured_output(self, raw_json: str | dict[str, Any]) -> dict[str, Any]:
        """
        Kiểm chứng và lọc đầu ra JSON từ SLM để đảm bảo Hallucination Rate = 0% về mã môn và ý định.
        """
        data = json.loads(raw_json) if isinstance(raw_json, str) else dict(raw_json)
        intent = str(data.get("intent", "out_of_scope"))
        if intent not in EXTENDED_INTENTS:
            intent = "out_of_scope"

        raw_codes = data.get("course_codes") or []
        valid_codes = []
        rejected_codes = []
        for c in raw_codes:
            code = str(c).strip().upper()
            if code in self.valid_codes:
                if code not in valid_codes:
                    valid_codes.append(code)
            else:
                rejected_codes.append(code)

        return {
            "intent": intent,
            "course_codes": valid_codes,
            "rejected_hallucinated_codes": rejected_codes,
            "requires_clarification": bool(data.get("requires_clarification", False)) or bool(rejected_codes),
        }

    def infer(self, utterance: str, timeout_s: float = 8.0) -> dict[str, Any]:
        """Gọi SLM cục bộ với định dạng JSON ép buộc; fallback an toàn nếu SLM chưa bật."""
        catalog_summary = ", ".join(f"{c['course_code']}:{c['course_name']}" for c in self.catalog.get("courses", []))
        prompt = (
            "Bạn là bộ phân tích ý định đăng ký học phần. Chỉ trả về JSON gồm keys: "
            "intent, course_codes (list mã môn), requires_clarification (bool).\n"
            f"Danh mục: {catalog_summary}\nCâu nói: {utterance}"
        )
        payload = json.dumps({"model": self.model, "prompt": prompt, "format": "json", "stream": False}).encode("utf-8")
        req = request.Request(self.endpoint, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with request.urlopen(req, timeout=timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return self.validate_structured_output(body.get("response", "{}"))
        except (error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Local SLM không khả dụng: {exc}") from exc
