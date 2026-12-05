import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.catalog import load_catalog
from ai_service.app.course_resolver import normalize_code_in_context, resolve_courses
from ai_service.app.intent import IntentClassifier
from research.scripts.validate_manifest import validate_manifest


class AiPipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.clf = IntentClassifier()

    def test_contextual_code_normalization_preserves_non_code_numbers(self):
        norm, trace = normalize_code_in_context("đăng ký 2 môn là i en tê hai không một", self.catalog)
        self.assertIn("int201", norm)
        self.assertIn("2 môn", norm)
        self.assertTrue(len(trace) >= 1)

    def test_proposed_p_resolves_spoken_code_while_p_n_does_not(self):
        text = "đăng ký cho mình i en tê hai không một"
        res_p = resolve_courses(text, self.catalog, mode="P")
        res_pn = resolve_courses(text, self.catalog, mode="P-N")
        self.assertEqual(res_p["course_codes"], ["INT201"])
        self.assertFalse(res_p["requires_clarification"])
        self.assertNotEqual(res_pn["course_codes"], ["INT201"])

    def test_multi_course_resolution(self):
        res = resolve_courses("đăng ký cơ sở dữ liệu và mạng máy tính", self.catalog, mode="P")
        self.assertEqual(res["course_codes"], ["INT201", "INT401"])
        self.assertFalse(res["requires_clarification"])

    def test_ambiguous_short_token_does_not_auto_map(self):
        res = resolve_courses("ai còn chỗ", self.catalog, mode="P")
        self.assertTrue(res["requires_clarification"])
        self.assertEqual(res["course_codes"], [])

    def test_unknown_course_code_triggers_clarification(self):
        res = resolve_courses("đăng ký mã xyz999", self.catalog, mode="P")
        self.assertTrue(res["requires_clarification"])
        self.assertEqual(res["resolution_status"], "unknown_course")

    def test_intent_negation_handling(self):
        pred = self.clf.predict("không đăng ký chỉ xem mạng máy tính còn chỗ không")
        self.assertEqual(pred["intent"], "check_availability")

        pred2 = self.clf.predict("tôi không muốn đăng ký môn nào")
        self.assertEqual(pred2["intent"], "out_of_scope")

    def test_manifest_validator_detects_speaker_leakage(self):
        rec1 = {
            "utterance_id": "u1", "speaker_id": "s1", "prompt_family_id": "f1",
            "split": "train", "audio_path": "a.wav", "duration_seconds": 3.0,
            "transcript_ref": "đăng ký cơ sở dữ liệu", "intent": "register_courses",
            "course_codes": ["INT201"], "resolution_status": "resolved",
            "expected_behavior": "preview", "catalog_version": "catalog_v1",
            "condition": "clean", "parent_utterance_id": None, "consent_scope": "research_only",
        }
        rec2 = dict(rec1, utterance_id="u2", split="test", prompt_family_id="f2")
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as tmp:
            tmp.write(json.dumps(rec1) + "\n")
            tmp.write(json.dumps(rec2) + "\n")
            tmp_path = Path(tmp.name)

        try:
            errs = validate_manifest(tmp_path)
            self.assertTrue(any("Rò rỉ người nói" in e for e in errs))
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
