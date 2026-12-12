"""Kiểm tra tính hợp lệ của manifest bộ dữ liệu nghiên cứu và ngăn rò rỉ train/dev/test."""

import json
import sys
import wave
import argparse
from collections import defaultdict
from pathlib import Path

REQUIRED_FIELDS = {
    "utterance_id",
    "speaker_id",
    "prompt_family_id",
    "split",
    "audio_path",
    "duration_seconds",
    "transcript_ref",
    "intent",
    "course_codes",
    "resolution_status",
    "expected_behavior",
    "catalog_version",
    "condition",
    "parent_utterance_id",
    "consent_scope",
}

VALID_SPLITS = {"train", "dev", "test"}
VALID_INTENTS = {
    "register_courses",
    "check_availability",
    "list_my_enrollments",
    "ask_credit_limit",
    "ask_registration_window",
    "out_of_scope",
}
VALID_STATUSES = {"resolved", "ambiguous", "missing", "unknown_course", "not_applicable"}
VALID_BEHAVIORS = {"preview", "answer", "clarify", "reject"}


ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT/"research/catalog_v1.json").read_text(encoding="utf-8"))
CODES = {r["course_code"] for r in CATALOG["courses"]}


def check_labels(rec):
    intent = rec["intent"]
    codes = rec["course_codes"]
    status = rec["resolution_status"]
    if not isinstance(codes, list) or any(not isinstance(c, str) or c not in CODES for c in codes) or len(set(codes)) != len(codes):
        raise ValueError("Mã môn không hợp lệ hoặc trùng")
    if intent not in VALID_INTENTS or status not in VALID_STATUSES:
        raise ValueError("Ý định hoặc trạng thái chưa hợp lệ")
    if intent in {"register_courses", "check_availability"}:
        if status == "not_applicable" or (status == "resolved" and not codes) or (status == "missing" and codes):
            raise ValueError("Kiểm tra lại trạng thái và tập mã môn")
        expected = ("preview" if intent == "register_courses" else "answer") if status == "resolved" else "clarify"
    else:
        if codes or status != "not_applicable":
            raise ValueError("Ý định này không yêu cầu mã môn")
        expected = "reject" if intent == "out_of_scope" else "answer"
    if rec["expected_behavior"] != expected:
        raise ValueError(f"Hành vi phải là {expected}")


def check_collected(rec):
    if rec.get("consent_confirmed") is not True or rec.get("review_status") != "approved" or rec["consent_scope"] != "research_only":
        raise ValueError("Chưa duyệt hoặc không thuộc dữ liệu nghiên cứu")
    if not str(rec["transcript_ref"] or "").strip() or rec["catalog_version"] != CATALOG["catalog_version"]:
        raise ValueError("Thiếu bản chép hoặc sai phiên bản danh mục")
    check_labels(rec)
    path = (ROOT / rec["audio_path"]).resolve()
    if not path.is_relative_to((ROOT/"research/audio").resolve()):
        raise ValueError("Sai thư mục audio")
    with wave.open(str(path), "rb") as audio:
        if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
            raise ValueError("Cần WAV 16 kHz mono PCM16")
        if not audio.getnframes() or abs(audio.getnframes()/16000 - float(rec["duration_seconds"])) > .02:
            raise ValueError("Sai thời lượng")


def validate_manifest(manifest_path: Path, collected=False) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    speaker_splits: dict[str, set[str]] = defaultdict(set)
    family_splits: dict[str, set[str]] = defaultdict(set)
    utterance_split: dict[str, str] = {}
    records: list[dict] = []

    with open(manifest_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"Dòng {idx}: JSON không hợp lệ ({e})")
                continue

            missing = REQUIRED_FIELDS - set(rec.keys())
            if missing:
                errors.append(f"Dòng {idx}: Thiếu trường {sorted(missing)}")
                continue

            if collected:
                try:
                    check_collected(rec)
                except (ValueError, TypeError, OSError, EOFError, wave.Error) as error:
                    errors.append(f"Dòng {idx} {rec['utterance_id']}: {error}")
            uid = rec["utterance_id"]
            if uid in seen_ids:
                errors.append(f"Dòng {idx}: Trùng utterance_id '{uid}'")
            seen_ids.add(uid)

            split = rec["split"]
            if split not in VALID_SPLITS:
                errors.append(f"Dòng {idx}: split không hợp lệ '{split}'")
            if rec["intent"] not in VALID_INTENTS:
                errors.append(f"Dòng {idx}: intent không hợp lệ '{rec['intent']}'")
            if rec["resolution_status"] not in VALID_STATUSES:
                errors.append(f"Dòng {idx}: resolution_status không hợp lệ '{rec['resolution_status']}'")
            if rec["expected_behavior"] not in VALID_BEHAVIORS:
                errors.append(f"Dòng {idx}: expected_behavior không hợp lệ '{rec['expected_behavior']}'")

            speaker_splits[rec["speaker_id"]].add(split)
            family_splits[rec["prompt_family_id"]].add(split)
            utterance_split[uid] = split
            records.append(rec)

    for spk, splits in speaker_splits.items():
        if len(splits) > 1:
            errors.append(f"Rò rỉ người nói: speaker_id '{spk}' xuất hiện ở nhiều tập {sorted(splits)}")

    for fam, splits in family_splits.items():
        if len(splits) > 1:
            errors.append(f"Rò rỉ nguồn câu: prompt_family_id '{fam}' xuất hiện ở nhiều tập {sorted(splits)}")

    for rec in records:
        parent = rec.get("parent_utterance_id")
        if parent and parent in utterance_split and utterance_split[parent] != rec["split"]:
            errors.append(
                f"Rò rỉ bản dẫn xuất: '{rec['utterance_id']}' ({rec['split']}) khác tập với gốc '{parent}' ({utterance_split[parent]})"
            )

    if not records:
        errors.append("Manifest rỗng")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--collected", action="store_true")
    args = parser.parse_args()
    path = args.path
    errs = validate_manifest(path, args.collected)
    if errs:
        print("PHÁT HIỆN LỖI MANIFEST:")
        for err in errs:
            print(f" - {err}")
        sys.exit(2)
    print(f"Manifest hợp lệ, không phát hiện rò rỉ dữ liệu: {path}")
