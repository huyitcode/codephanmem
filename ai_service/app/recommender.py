"""Hệ thống gợi ý lộ trình học phần có ràng buộc đồ thị tiên quyết, lịch học và tín chỉ."""

from typing import Any

from .catalog import normalize_text
from .course_resolver import SemanticCourseIndex


class CourseRecommender:
    def __init__(self, catalog: dict[str, Any], prerequisites: dict[str, list[str]] | None = None):
        self.catalog = catalog
        self.courses = catalog.get("courses", [])
        self.prerequisites = prerequisites or {}
        self.sem_index = SemanticCourseIndex(self.courses)

    def recommend(
        self,
        passed_codes: list[str],
        enrolled_codes: list[str] | None = None,
        focus_query: str = "",
        max_credits: int = 18,
        top_k: int = 5,
    ) -> dict[str, Any]:
        passed_set = {c.upper() for c in passed_codes}
        enrolled_set = {c.upper() for c in (enrolled_codes or [])}
        excluded = passed_set | enrolled_set

        sem_scores = (
            self.sem_index.score_all(normalize_text(focus_query))
            if focus_query.strip()
            else [0.5] * len(self.courses)
        )

        candidates = []
        for idx, course in enumerate(self.courses):
            code = course["course_code"].upper()
            if code in excluded:
                continue

            reqs = [r.upper() for r in self.prerequisites.get(code, [])]
            if any(r not in passed_set for r in reqs):
                continue

            candidates.append({
                "course_code": code,
                "course_name": course["course_name"],
                "credits": int(course.get("credits", 3)),
                "schedule_slot": course.get("schedule_slot"),
                "score": round(float(sem_scores[idx]), 4),
            })

        candidates.sort(key=lambda x: x["score"], reverse=True)

        selected = []
        used_slots = set()
        total_credits = 0
        for item in candidates:
            if len(selected) >= top_k:
                break
            if total_credits + item["credits"] > max_credits:
                continue
            slot = item.get("schedule_slot")
            if slot and slot in used_slots:
                continue
            if slot:
                used_slots.add(slot)
            total_credits += item["credits"]
            selected.append(item)

        return {
            "recommended": selected,
            "total_credits": total_credits,
            "max_credits": max_credits,
            "focus_query": focus_query,
        }
