"""Grounded RAG cho hỏi đáp quy chế học vụ: trích dẫn điều/khoản và từ chối khi thiếu bằng chứng."""

import re
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .catalog import normalize_text

DEFAULT_REGULATIONS_PATH = Path(__file__).resolve().parents[2] / "research" / "regulations_sample.md"


class RegulationRagEngine:
    def __init__(self, doc_path: Path | None = None, min_score: float = 0.18):
        self.doc_path = doc_path or DEFAULT_REGULATIONS_PATH
        self.min_score = min_score
        self.chunks: list[dict[str, str]] = []
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self._matrix = None
        if self.doc_path.exists():
            self._load_and_index(self.doc_path)

    def _load_and_index(self, path: Path) -> None:
        raw = path.read_text(encoding="utf-8")
        sections = re.split(r"\n(?=##\s+)", raw.strip())
        for sec in sections:
            lines = [ln.strip() for ln in sec.strip().splitlines() if ln.strip()]
            if not lines or lines[0].startswith("# ") and not lines[0].startswith("## "):
                continue
            title = lines[0].lstrip("#").strip()
            body = " ".join(lines[1:]).strip()
            if body:
                self.chunks.append({
                    "source": title,
                    "text": body,
                    "normalized": normalize_text(f"{title} {body}"),
                })

        if self.chunks:
            self._matrix = self._vectorizer.fit_transform([c["normalized"] for c in self.chunks])

    def query(self, question: str, top_k: int = 2) -> dict[str, Any]:
        if self._matrix is None or not self.chunks or not question.strip():
            return {
                "abstained": True,
                "answer": "Hiện chưa có tài liệu quy chế phù hợp để trả lời câu hỏi này.",
                "citations": [],
                "top_score": 0.0,
            }

        q_vec = self._vectorizer.transform([normalize_text(question)])
        sims = cosine_similarity(q_vec, self._matrix)[0]
        ranked = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)[:top_k]

        best_score = float(ranked[0][1]) if ranked else 0.0
        if best_score < self.min_score:
            return {
                "abstained": True,
                "answer": "Không tìm thấy điều khoản quy chế đủ liên quan trong tài liệu đã xác minh. Vui lòng liên hệ phòng Đào tạo.",
                "citations": [],
                "top_score": round(best_score, 4),
            }

        citations = [
            {
                "source": self.chunks[idx]["source"],
                "excerpt": self.chunks[idx]["text"],
                "score": round(float(score), 4),
            }
            for idx, score in ranked
            if score >= self.min_score
        ]

        top_chunk = self.chunks[ranked[0][0]]
        return {
            "abstained": False,
            "answer": f"Theo {top_chunk['source']}: {top_chunk['text']}",
            "citations": citations,
            "top_score": round(best_score, 4),
        }
