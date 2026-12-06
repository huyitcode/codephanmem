import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.active_learning import log_correction
from ai_service.app.catalog import load_catalog
from ai_service.app.joint_slu import JointMultiIntentSlu
from ai_service.app.recommender import CourseRecommender
from ai_service.app.streaming_voice import build_voice_confirmation_text, has_speech_activity


class Phase2AiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.slu = JointMultiIntentSlu(cls.catalog)

    def test_compound_multi_intent_utterance(self):
        res = self.slu.understand_compound(
            "Kiểm tra Mạng máy tính còn chỗ không, nếu còn thì đăng ký luôn, bỏ môn Vật lý đại cương"
        )
        self.assertTrue(res["is_compound"])
        self.assertEqual(len(res["actions"]), 3)
        self.assertEqual(res["actions"][0]["intent"], "check_availability")
        self.assertEqual(res["actions"][0]["course_codes"], ["INT401"])
        self.assertEqual(res["actions"][1]["intent"], "register_courses")
        self.assertEqual(res["actions"][1]["course_codes"], ["INT401"])
        self.assertEqual(res["actions"][2]["intent"], "drop_course")
        self.assertEqual(res["actions"][2]["course_codes"], ["PHY101"])

    def test_recommender_respects_prerequisites_and_credit_limit(self):
        prereqs = {"INT502": ["INT501"]}
        rec_engine = CourseRecommender(self.catalog, prerequisites=prereqs)

        # Chưa qua INT501 -> không được gợi ý INT502
        res_without = rec_engine.recommend(passed_codes=[], focus_query="học máy", max_credits=10, top_k=5)
        codes_without = [c["course_code"] for c in res_without["recommended"]]
        self.assertNotIn("INT502", codes_without)
        self.assertLessEqual(res_without["total_credits"], 10)

        # Đã qua INT501 -> được phép gợi ý INT502
        res_with = rec_engine.recommend(passed_codes=["INT501"], focus_query="học máy", max_credits=10, top_k=5)
        codes_with = [c["course_code"] for c in res_with["recommended"]]
        self.assertIn("INT502", codes_with)

    def test_vad_tts_and_active_learning_helpers(self):
        silent = np.zeros(1600, dtype=np.float32)
        loud = np.ones(1600, dtype=np.float32) * 0.2
        self.assertFalse(has_speech_activity(silent))
        self.assertTrue(has_speech_activity(loud))

        msg = build_voice_confirmation_text([{"course_name": "Cơ sở dữ liệu"}], 3)
        self.assertIn("Cơ sở dữ liệu", msg)

        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            rec = log_correction("đăng ký cơ xở dữ liệu", "đăng ký cơ sở dữ liệu", "register_courses", ["INT201"], queue_path=tmp_path)
            self.assertTrue(rec["needs_review"])
            self.assertTrue(tmp_path.exists())
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
