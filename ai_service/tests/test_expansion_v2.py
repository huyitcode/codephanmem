import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.catalog import load_catalog
from ai_service.app.constrained_slm import ConstrainedSlmAdapter
from ai_service.app.course_resolver import resolve_courses
from ai_service.app.schedule_solver import ScheduleSolver


class ExpansionV2Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        # Gắn ca học mẫu để test ScheduleSolver
        for idx, c in enumerate(cls.catalog["courses"]):
            c["schedule_slot"] = ["T2_SANG", "T3_SANG", "T4_CHIEU", "T6_SANG"][idx % 4]

    def test_cross_lingual_code_switching_resolution(self):
        res = resolve_courses("đăng ký môn mơ sin lơ ning", self.catalog, mode="P+Hybrid")
        self.assertEqual(res["course_codes"], ["INT502"])
        self.assertFalse(res["requires_clarification"])

        res_py = resolve_courses("đăng ký lập trình pai thơn", self.catalog, mode="P+Hybrid")
        self.assertEqual(res_py["course_codes"], ["INT103"])

    def test_constrained_slm_rejects_hallucinated_codes(self):
        adapter = ConstrainedSlmAdapter(self.catalog)
        out = adapter.validate_structured_output({
            "intent": "register_courses",
            "course_codes": ["INT201", "FAKE999"],
            "requires_clarification": False,
        })
        self.assertEqual(out["course_codes"], ["INT201"])
        self.assertEqual(out["rejected_hallucinated_codes"], ["FAKE999"])
        self.assertTrue(out["requires_clarification"])

    def test_schedule_solver_avoids_slots_and_enforces_prerequisites(self):
        solver = ScheduleSolver(self.catalog, prerequisites={"INT502": ["INT501"]})
        res = solver.solve(
            passed_codes=[],
            avoid_slots=["T6_SANG"],
            focus_query="học máy trí tuệ nhân tạo",
            max_credits=10,
            max_courses=3,
        )
        self.assertTrue(len(res["plans"]) >= 1)
        top_plan = res["plans"][0]
        self.assertLessEqual(top_plan["total_credits"], 10)
        slots = [c["schedule_slot"] for c in top_plan["courses"] if c["schedule_slot"]]
        self.assertEqual(len(slots), len(set(slots)))
        self.assertNotIn("T6_SANG", slots)
        self.assertNotIn("INT502", [c["course_code"] for c in top_plan["courses"]])


if __name__ == "__main__":
    unittest.main()
