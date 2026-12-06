"""Tạo bộ dữ liệu smoke-test giả lập (KHÔNG phải dữ liệu người nói thật) để chạy thử pipeline."""

import json
import struct
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SMOKE_AUDIO_DIR = ROOT_DIR / "research" / "audio" / "smoke"
AUDIO_MANIFEST = ROOT_DIR / "research" / "manifests" / "pilot_smoke_audio.jsonl"
TEXT_MANIFEST = ROOT_DIR / "research" / "manifests" / "pilot_smoke_text.jsonl"


def write_silent_wav(path: Path, duration_sec: float = 1.5, sample_rate: int = 16000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(duration_sec * sample_rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * n_frames, *([0] * n_frames)))


AUDIO_SAMPLES = [
    {
        "utterance_id": "smoke_a1",
        "speaker_id": "smoke_spk_1",
        "prompt_family_id": "smoke_fam_1",
        "split": "train",
        "audio_path": "research/audio/smoke/smoke_a1.wav",
        "duration_seconds": 1.5,
        "transcript_ref": "đăng ký cơ sở dữ liệu",
        "intent": "register_courses",
        "course_codes": ["INT201"],
        "resolution_status": "resolved",
        "expected_behavior": "preview",
        "catalog_version": "catalog_v1",
        "condition": "smoke_silent",
        "parent_utterance_id": None,
        "consent_scope": "synthetic_smoke_test",
    },
    {
        "utterance_id": "smoke_a2",
        "speaker_id": "smoke_spk_2",
        "prompt_family_id": "smoke_fam_2",
        "split": "test",
        "audio_path": "research/audio/smoke/smoke_a2.wav",
        "duration_seconds": 1.5,
        "transcript_ref": "mạng máy tính còn chỗ không",
        "intent": "check_availability",
        "course_codes": ["INT401"],
        "resolution_status": "resolved",
        "expected_behavior": "answer",
        "catalog_version": "catalog_v1",
        "condition": "smoke_silent",
        "parent_utterance_id": None,
        "consent_scope": "synthetic_smoke_test",
    },
]

TEXT_SAMPLES = [
    # Train (2 speakers)
    ("smk_t1", "smk_spk1", "smk_f1", "train", "đăng ký cho tôi cơ sở dữ liệu", "register_courses", ["INT201"], "resolved", "preview"),
    ("smk_t2", "smk_spk1", "smk_f2", "train", "mạng máy tính còn chỗ không", "check_availability", ["INT401"], "resolved", "answer"),
    ("smk_t3", "smk_spk1", "smk_f3", "train", "tôi đã đăng ký những môn nào", "list_my_enrollments", [], "not_applicable", "answer"),
    ("smk_t4", "smk_spk2", "smk_f4", "train", "tôi được đăng ký tối đa bao nhiêu tín chỉ", "ask_credit_limit", [], "not_applicable", "answer"),
    ("smk_t5", "smk_spk2", "smk_f5", "train", "mấy giờ hệ thống mở cổng đăng ký", "ask_registration_window", [], "not_applicable", "answer"),
    ("smk_t6", "smk_spk2", "smk_f6", "train", "tìm giúp tôi một phòng trọ", "out_of_scope", [], "not_applicable", "reject"),
    # Test (2 speakers)
    ("smk_e1", "smk_spk3", "smk_f7", "test", "đăng ký i en tê hai không một", "register_courses", ["INT201"], "resolved", "preview"),
    ("smk_e2", "smk_spk3", "smk_f8", "test", "đăng ký cơ xở dữ liệu và mạng máy tính", "register_courses", ["INT201", "INT401"], "resolved", "preview"),
    ("smk_e3", "smk_spk3", "smk_f9", "test", "không đăng ký chỉ xem lập trình web còn chỗ không", "check_availability", ["INT301"], "resolved", "answer"),
    ("smk_e4", "smk_spk4", "smk_f10", "test", "cho xem danh sách môn đã đăng ký", "list_my_enrollments", [], "not_applicable", "answer"),
    ("smk_e5", "smk_spk4", "smk_f11", "test", "giới hạn tín chỉ của tôi là bao nhiêu", "ask_credit_limit", [], "not_applicable", "answer"),
    ("smk_e6", "smk_spk4", "smk_f12", "test", "ai còn chỗ", "check_availability", [], "ambiguous", "clarify"),
]


def main() -> None:
    for item in AUDIO_SAMPLES:
        write_silent_wav(ROOT_DIR / item["audio_path"], duration_sec=item["duration_seconds"])

    AUDIO_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with open(AUDIO_MANIFEST, "w", encoding="utf-8") as f:
        for item in AUDIO_SAMPLES:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    with open(TEXT_MANIFEST, "w", encoding="utf-8") as f:
        for uid, spk, fam, split, text, intent, codes, status, beh in TEXT_SAMPLES:
            rec = {
                "utterance_id": uid,
                "speaker_id": spk,
                "prompt_family_id": fam,
                "split": split,
                "audio_path": f"research/audio/smoke/{uid}.wav",
                "duration_seconds": 2.5,
                "transcript_ref": text,
                "intent": intent,
                "course_codes": codes,
                "resolution_status": status,
                "expected_behavior": beh,
                "catalog_version": "catalog_v1",
                "condition": "synthetic_smoke_test",
                "parent_utterance_id": None,
                "consent_scope": "synthetic_smoke_test",
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Đã tạo smoke manifest audio: {AUDIO_MANIFEST}")
    print(f"Đã tạo smoke manifest text:  {TEXT_MANIFEST}")


if __name__ == "__main__":
    main()
