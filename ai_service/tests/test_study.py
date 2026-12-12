import io
import json
import tempfile
import unittest
import wave
from ai_service.app.intent import IntentClassifier
from research.scripts.run_experiments import run
from pathlib import Path
from unittest.mock import patch

from fastapi import UploadFile, HTTPException
from ai_service.app import recorder
from ai_service.app.catalog import load_catalog
from ai_service.app.course_resolver import resolve_courses
from research.scripts import validate_manifest as validator
from research.scripts.export_reviewed import export
from research.scripts.run_experiments import evaluation_text, evaluate_predictions


class StudyTests(unittest.TestCase):
    def test_empty_is_a_failure_missing_is_an_error(self):
        row = dict(utterance_id="a", transcript_ref="INT201", transcript_asr=" ")
        self.assertEqual(evaluation_text(row), "")
        del row["transcript_asr"]
        with self.assertRaises(ValueError):
            evaluation_text(row)

    def test_no_automatic_resolution_on_unrelated_prediction(self):
        gold = dict(intent="register_courses", resolution_status="resolved", course_codes=["INT101"])
        pred = dict(intent="out_of_scope", course_codes=[], requires_clarification=False)
        scores = evaluate_predictions([gold], [pred])
        self.assertEqual(scores["auto_coverage"], 0)
        self.assertIsNone(scores["auto_precision"])

    def test_compound_title_and_partial_match(self):
        catalog = load_catalog()
        result = resolve_courses("Đăng ký cấu trúc dữ liệu và giải thuật và mạng máy tính", catalog)
        self.assertEqual(result["course_codes"], ["INT104", "INT401"])
        self.assertFalse(result["requires_clarification"])
        result = resolve_courses("Đăng ký INT201 và zzzzzzzz", catalog)
        self.assertTrue(result["requires_clarification"])
        self.assertEqual(result["course_codes"], ["INT201"])

    def test_review_then_export(self):
        # A unique temporary file supplies a writable, isolated prefix on Windows.
        with tempfile.NamedTemporaryFile() as handle:
            root = Path(handle.name + "_study")
            private = root/"research/private"
            with patch.object(recorder, "ROOT_DIR", root), patch.object(recorder, "PRIVATE", private), patch.object(validator, "ROOT", root):
                self.addCleanup(self.clean_fixture, root)
                buf = io.BytesIO()
                with wave.open(buf,"wb") as wav:
                    wav.setparams((1,2,16000,0,"NONE",""))
                    wav.writeframes(b"\x00\x00"*16000)
                buf.seek(0)
                data = dict(utterance_id="spk001_001", transcript_ref="đăng ký cơ sở dữ liệu",
                            intent="register_courses", course_codes="INT201", resolution_status="resolved",
                            expected_behavior="preview", consent=True)
                result = recorder.save_recording(**data, audio=UploadFile(file=buf))
                self.assertEqual(result["status"], "pending")
                data["course_codes"] = "ZZZ999"
                with self.assertRaises(HTTPException):
                    recorder.save_recording(**data, audio=None)
                data["course_codes"] = "INT201"
                recorder.save_recording(**data, audio=None)
                dest = private/"approved.jsonl"
                export(private/"recordings.jsonl", dest)
                row = json.loads(dest.read_text(encoding="utf-8"))
                self.assertEqual(row["course_codes"], ["INT201"])
                row.update(split="dev", transcript_asr="")
                dest.write_text(json.dumps(row), encoding="utf-8")
                model = private/"test.joblib"
                IntentClassifier().save(model)
                config = private/"test.json"
                config.write_text(json.dumps(dict(catalog_version="catalog_v1", modes=["P","B1"],
                    fuzzy_threshold=.78, margin_threshold=.08, bootstrap_iterations=5, random_seed=42)))
                result = run(dest, config, model=model, split="dev", output=private/"run")
                self.assertEqual(result["P"]["semantic_em"], 0)
                self.assertEqual(result["T0"]["semantic_em"], 1)
                self.assertEqual(result["run"]["asr_empty"], 1)

    @staticmethod
    def clean_fixture(root):
        for path in sorted(root.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            else:
                path.rmdir()
        if root.exists():
            root.rmdir()
