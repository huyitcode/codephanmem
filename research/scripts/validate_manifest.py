"""Kiểm tra tính hợp lệ của manifest bộ dữ liệu nghiên cứu và ngăn rò rỉ train/dev/test."""

import json
import sys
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


def validate_manifest(manifest_path: Path) -> list[str]:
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

    return errors


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Cách dùng: python validate_manifest.py <path_to_manifest.jsonl>")
        sys.exit(1)

    path = Path(sys.argv[1])
    errs = validate_manifest(path)
    if errs:
        print("PHÁT HIỆN LỖI MANIFEST:")
        for err in errs:
            print(f" - {err}")
        sys.exit(2)
    print(f"Manifest hợp lệ, không phát hiện rò rỉ dữ liệu: {path}")
