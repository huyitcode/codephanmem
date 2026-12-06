"""Sinh kế hoạch thu âm 30 người nói x 24 tình huống = 720 slot độc lập train/dev/test."""

import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT_DIR / "research" / "manifests" / "recording_plan_30_speakers.jsonl"

# 6 ý định x 4 tình huống = 24 tình huống/người.
# Mỗi tập (train/dev/test) dùng họ câu gợi ý (prompt_family_id) riêng biệt để tránh rò rỉ paraphrase.
SCENARIOS_BY_SPLIT = {
    "train": [
        ("train_reg_full_1", "register_courses", "Đăng ký 1 môn bằng tên đầy đủ (vd: Cơ sở dữ liệu)"),
        ("train_reg_alias_1", "register_courses", "Đăng ký 1 môn bằng tên viết tắt/gọi ngắn (vd: CSDL, OOP)"),
        ("train_reg_code_1", "register_courses", "Đăng ký 1 môn bằng cách đọc mã môn (vd: INT201)"),
        ("train_reg_multi_1", "register_courses", "Đăng ký cùng lúc 2–3 môn trong một câu"),
        ("train_chk_full_1", "check_availability", "Hỏi 1 môn còn chỗ không bằng tên đầy đủ"),
        ("train_chk_code_1", "check_availability", "Hỏi 1 môn còn chỗ không bằng mã môn"),
        ("train_chk_neg_1", "check_availability", "Câu phủ định đăng ký, chỉ hỏi còn chỗ (vd: Đừng đăng ký, chỉ xem...)"),
        ("train_chk_ambig_1", "check_availability", "Hỏi môn có tên gần giống nhiều môn (vd: môn lập trình)"),
        ("train_list_1", "list_my_enrollments", "Hỏi danh sách các môn mình đã đăng ký (cách nói 1)"),
        ("train_list_2", "list_my_enrollments", "Hỏi danh sách các môn mình đã đăng ký (cách nói 2)"),
        ("train_list_3", "list_my_enrollments", "Kiểm tra lại các học phần đã chọn"),
        ("train_list_4", "list_my_enrollments", "Xem tổng số môn đã đăng ký hiện tại"),
        ("train_limit_1", "ask_credit_limit", "Hỏi giới hạn tín chỉ tối đa"),
        ("train_limit_2", "ask_credit_limit", "Hỏi tối đa được đăng ký mấy môn mỗi lần"),
        ("train_limit_3", "ask_credit_limit", "Hỏi mình còn được đăng ký thêm bao nhiêu tín chỉ"),
        ("train_limit_4", "ask_credit_limit", "Hỏi quy định số tín chỉ áp dụng cho khóa mình"),
        ("train_win_1", "ask_registration_window", "Hỏi mấy giờ hệ thống mở đăng ký"),
        ("train_win_2", "ask_registration_window", "Hỏi khung giờ hành chính được phép đăng ký"),
        ("train_win_3", "ask_registration_window", "Hỏi hiện tại có đang trong giờ mở cổng không"),
        ("train_win_4", "ask_registration_window", "Hỏi mấy giờ đóng cổng đăng ký học phần"),
        ("train_oos_1", "out_of_scope", "Hỏi việc ngoài phạm vi (vd: tìm phòng trọ, thời tiết)"),
        ("train_oos_2", "out_of_scope", "Câu phủ định hoàn toàn (vd: Tôi không muốn đăng ký môn nào)"),
        ("train_oos_3", "out_of_scope", "Hỏi thông tin không hỗ trợ (vd: xem điểm thi, học phí)"),
        ("train_oos_4", "out_of_scope", "Câu trò chuyện xã giao ngoài tác vụ học vụ"),
    ],
    "dev": [
        ("dev_reg_full_1", "register_courses", "Diễn đạt tự nhiên đăng ký 1 môn tên đầy đủ (khác mẫu train)"),
        ("dev_reg_alias_1", "register_courses", "Diễn đạt tự nhiên đăng ký 1 môn viết tắt"),
        ("dev_reg_code_1", "register_courses", "Đọc mã học phần để đăng ký"),
        ("dev_reg_multi_1", "register_courses", "Đăng ký 2 môn trong 1 câu"),
        ("dev_chk_full_1", "check_availability", "Hỏi sĩ số/chỗ trống 1 môn"),
        ("dev_chk_code_1", "check_availability", "Hỏi chỗ trống bằng mã môn"),
        ("dev_chk_neg_1", "check_availability", "Chưa đăng ký, chỉ hỏi còn chỗ"),
        ("dev_chk_ambig_1", "check_availability", "Hỏi tên môn mơ hồ hoặc mã lạ"),
        ("dev_list_1", "list_my_enrollments", "Xem môn đã đăng ký (dev 1)"),
        ("dev_list_2", "list_my_enrollments", "Xem môn đã đăng ký (dev 2)"),
        ("dev_list_3", "list_my_enrollments", "Xem môn đã đăng ký (dev 3)"),
        ("dev_list_4", "list_my_enrollments", "Xem môn đã đăng ký (dev 4)"),
        ("dev_limit_1", "ask_credit_limit", "Hỏi giới hạn tín chỉ (dev 1)"),
        ("dev_limit_2", "ask_credit_limit", "Hỏi giới hạn số môn/lần (dev 2)"),
        ("dev_limit_3", "ask_credit_limit", "Hỏi tín chỉ tối đa (dev 3)"),
        ("dev_limit_4", "ask_credit_limit", "Hỏi số môn tối đa (dev 4)"),
        ("dev_win_1", "ask_registration_window", "Hỏi giờ mở cổng (dev 1)"),
        ("dev_win_2", "ask_registration_window", "Hỏi giờ đóng cổng (dev 2)"),
        ("dev_win_3", "ask_registration_window", "Hỏi thời gian đăng ký (dev 3)"),
        ("dev_win_4", "ask_registration_window", "Hỏi khung giờ hợp lệ (dev 4)"),
        ("dev_oos_1", "out_of_scope", "Ngoài phạm vi (dev 1)"),
        ("dev_oos_2", "out_of_scope", "Phủ định không đăng ký (dev 2)"),
        ("dev_oos_3", "out_of_scope", "Hỏi điểm/lịch thi ngoài phạm vi (dev 3)"),
        ("dev_oos_4", "out_of_scope", "Câu ngoài tác vụ (dev 4)"),
    ],
    "test": [
        ("test_reg_full_1", "register_courses", "Diễn đạt tự do đăng ký 1 môn tên đầy đủ"),
        ("test_reg_alias_1", "register_courses", "Diễn đạt tự do đăng ký 1 môn viết tắt"),
        ("test_reg_code_1", "register_courses", "Đọc mã môn để đăng ký"),
        ("test_reg_multi_1", "register_courses", "Đăng ký 2–3 môn trong 1 câu"),
        ("test_chk_full_1", "check_availability", "Kiểm tra chỗ còn lại theo tên môn"),
        ("test_chk_code_1", "check_availability", "Kiểm tra chỗ còn lại theo mã môn"),
        ("test_chk_neg_1", "check_availability", "Không đăng ký, chỉ hỏi còn chỗ"),
        ("test_chk_ambig_1", "check_availability", "Câu mơ hồ (vd: 'ai còn chỗ', 'môn lập trình')"),
        ("test_list_1", "list_my_enrollments", "Xem danh sách đã đăng ký (test 1)"),
        ("test_list_2", "list_my_enrollments", "Xem danh sách đã đăng ký (test 2)"),
        ("test_list_3", "list_my_enrollments", "Xem danh sách đã đăng ký (test 3)"),
        ("test_list_4", "list_my_enrollments", "Xem danh sách đã đăng ký (test 4)"),
        ("test_limit_1", "ask_credit_limit", "Hỏi giới hạn tín chỉ (test 1)"),
        ("test_limit_2", "ask_credit_limit", "Hỏi giới hạn số môn/lần (test 2)"),
        ("test_limit_3", "ask_credit_limit", "Hỏi tín chỉ tối đa (test 3)"),
        ("test_limit_4", "ask_credit_limit", "Hỏi số môn tối đa (test 4)"),
        ("test_win_1", "ask_registration_window", "Hỏi giờ mở đăng ký (test 1)"),
        ("test_win_2", "ask_registration_window", "Hỏi giờ đóng đăng ký (test 2)"),
        ("test_win_3", "ask_registration_window", "Hỏi thời gian mở cổng (test 3)"),
        ("test_win_4", "ask_registration_window", "Hỏi khung giờ hành chính (test 4)"),
        ("test_oos_1", "out_of_scope", "Ngoài phạm vi (test 1)"),
        ("test_oos_2", "out_of_scope", "Phủ định không đăng ký (test 2)"),
        ("test_oos_3", "out_of_scope", "Ngoài phạm vi (test 3)"),
        ("test_oos_4", "out_of_scope", "Ngoài phạm vi (test 4)"),
    ],
}

SPEAKER_SPLITS = (
    [("spk{:03d}".format(i), "train") for i in range(1, 17)]
    + [("spk{:03d}".format(i), "dev") for i in range(17, 23)]
    + [("spk{:03d}".format(i), "test") for i in range(23, 31)]
)


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        for speaker_id, split in SPEAKER_SPLITS:
            for idx, (fam_id, intent, prompt_hint) in enumerate(SCENARIOS_BY_SPLIT[split], start=1):
                uid = f"{speaker_id}_{idx:03d}"
                record = {
                    "utterance_id": uid,
                    "speaker_id": speaker_id,
                    "prompt_family_id": fam_id,
                    "split": split,
                    "audio_path": f"research/audio/clean/{uid}.wav",
                    "duration_seconds": None,
                    "transcript_ref": "",
                    "intent": intent,
                    "course_codes": [],
                    "resolution_status": "not_applicable" if intent in ("list_my_enrollments", "ask_credit_limit", "ask_registration_window", "out_of_scope") else "resolved",
                    "expected_behavior": "preview" if intent == "register_courses" else ("reject" if intent == "out_of_scope" else "answer"),
                    "catalog_version": "catalog_v1",
                    "condition": "clean",
                    "parent_utterance_id": None,
                    "consent_scope": "research_only",
                    "prompt_hint": prompt_hint,
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
    print(f"Đã tạo kế hoạch thu âm {count} mẫu tại: {OUT_PATH}")


if __name__ == "__main__":
    main()
