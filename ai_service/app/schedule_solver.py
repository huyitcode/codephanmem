"""Bộ giải Thời khóa biểu tối ưu có ràng buộc (Constraint-Satisfaction Schedule Solver)."""

from typing import Any

from .catalog import normalize_text
from .course_resolver import SemanticCourseIndex


class ScheduleSolver:
    """
    Tìm tổ hợp môn học tối ưu thỏa mãn:
    1) Không trùng ca học (`schedule_slot`).
    2) Đủ môn tiên quyết từ `passed_codes`.
    3) Không vượt `max_credits`.
    4) Tránh các ca trong `avoid_slots` và ưu tiên điểm liên quan tới `focus_query`.
    """

    def __init__(self, catalog: dict[str, Any], prerequisites: dict[str, list[str]] | None = None):
        self.courses = catalog.get("courses", [])
        self.prerequisites = {k.upper(): [r.upper() for r in v] for k, v in (prerequisites or {}).items()}
        self.sem_index = SemanticCourseIndex(self.courses)

    def solve(
        self,
        passed_codes: list[str],
        enrolled_codes: list[str] | None = None,
        avoid_slots: list[str] | None = None,
        focus_query: str = "",
        max_credits: int = 18,
        max_courses: int = 5,
        top_n_plans: int = 3,
    ) -> dict[str, Any]:
        passed_set = {c.upper() for c in passed_codes}
        excluded = passed_set | {c.upper() for c in (enrolled_codes or [])}
        avoid_set = {s.upper() for s in (avoid_slots or [])}

        sem_scores = (
            self.sem_index.score_all(normalize_text(focus_query))
            if focus_query.strip()
            else [0.5] * len(self.courses)
        )

        eligible: list[dict[str, Any]] = []
        for idx, course in enumerate(self.courses):
            code = course["course_code"].upper()
            if code in excluded:
                continue
            reqs = self.prerequisites.get(code, [])
            if any(r not in passed_set for r in reqs):
                continue
            slot = (course.get("schedule_slot") or "").upper() or None
            if slot and slot in avoid_set:
                continue

            eligible.append({
                "course_code": code,
                "course_name": course["course_name"],
                "credits": int(course.get("credits", 3)),
                "schedule_slot": slot,
                "score": round(float(sem_scores[idx]), 4),
            })

        # Giữ top 14 ứng viên điểm cao nhất để tìm kiếm nhánh cận nhanh trên CPU
        eligible.sort(key=lambda x: (x["score"], x["credits"]), reverse=True)
        pool = eligible[:14]

        plans: list[tuple[float, int, list[dict[str, Any]]]] = []

        def _backtrack(start: int, chosen: list[dict[str, Any]], used_slots: set[str], credits: int, score_sum: float) -> None:
            if chosen:
                # Điểm tổng hợp: ưu tiên độ liên quan + tận dụng hợp lý tín chỉ
                total_obj = score_sum + 0.02 * credits
                plans.append((round(total_obj, 4), credits, list(chosen)))
            if len(chosen) >= max_courses:
                return

            for i in range(start, len(pool)):
                cand = pool[i]
                if credits + cand["credits"] > max_credits:
                    continue
                slot = cand["schedule_slot"]
                if slot and slot in used_slots:
                    continue
                if slot:
                    used_slots.add(slot)
                chosen.append(cand)
                _backtrack(i + 1, chosen, used_slots, credits + cand["credits"], score_sum + cand["score"])
                chosen.pop()
                if slot:
                    used_slots.remove(slot)

        _backtrack(0, [], set(), 0, 0.0)
        plans.sort(key=lambda x: (x[0], x[1]), reverse=True)

        # Lấy top_n_plans phương án khác nhau về tập môn
        unique_plans = []
        seen_sets = set()
        for obj, cr, bundle in plans:
            key = frozenset(c["course_code"] for c in bundle)
            if key in seen_sets:
                continue
            seen_sets.add(key)
            unique_plans.append({
                "objective_score": obj,
                "total_credits": cr,
                "courses": bundle,
            })
            if len(unique_plans) >= top_n_plans:
                break

        return {
            "plans": unique_plans,
            "constraints": {
                "max_credits": max_credits,
                "max_courses": max_courses,
                "avoid_slots": sorted(avoid_set),
                "prerequisites_checked": True,
                "schedule_conflicts_checked": True,
            },
        }
