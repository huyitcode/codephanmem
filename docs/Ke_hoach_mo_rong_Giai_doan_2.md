# KẾ HOẠCH MỞ RỘNG DỰ ÁN — GIAI ĐOẠN 2

## Nền tảng Trợ lý Học vụ Thông minh Đa phương thức & Hệ thống Gợi ý Lộ trình Học tập

> **Nguyên tắc thực hiện:** Giữ nguyên phạm vi Giai đoạn 1 (`F01–F10` + thí nghiệm `B0/B1/P/P+Hybrid` trên bộ dữ liệu giọng nói thật) để hoàn tất nghiệm thu NCKH sinh viên đúng hạn. Toàn bộ Giai đoạn 2 được triển khai trên nhánh phát triển riêng (`feature/phase2-*`), hướng tới quy mô **Đồ án Tốt nghiệp / NCKH cấp Bộ (Euréka) / Bài báo khoa học**.

---

## 1. Câu hỏi nghiên cứu mở rộng (tiếp nối RQ1–RQ3)

| Mã | Câu hỏi nghiên cứu mới | Phương pháp đối chứng | Chỉ số đánh giá |
|---|---|---|---|
| **RQ4** | Fine-tune **Whisper LoRA** trên giọng sinh viên Việt Nam + tên môn chuyên ngành có giảm WER thực thể so với Whisper gốc và Contextual Prompting không? | Whisper `base`/`small` gốc vs Whisper + `initial_prompt` vs Whisper LoRA | Entity WER, CER, Semantic Exact Match |
| **RQ5** | Mô hình **Joint Multi-Intent & Slot Filling** (PhoBERT) có xử lý tốt các câu ghép nhiều hành động và phủ định cục bộ hơn pipeline tách rời không? | Pipeline đơn ý định (`P+Hybrid`) vs Joint Multi-Intent PhoBERT | Multi-Intent Exact Match, Slot F1 |
| **RQ6** | **Course Recommender** kết hợp đồ thị tiên quyết + lịch sử điểm có tạo ra tổ hợp môn hợp lệ và hữu ích hơn chọn theo từ khóa không? | Gợi ý theo từ khóa/tín chỉ vs Graph-constrained Recommender | Constraint Satisfaction Rate, NDCG@5 |

---

## 2. Lộ trình 4 Milestone (16 tuần)

### Milestone 1 (Tuần 1–4): Nâng cấp Nghiệp vụ Đại học (Multi-Semester, Sections & Waitlist)
- **Mục tiêu:** Chuyển từ mô hình 1 kỳ / 1 môn học sang mô hình đại học thực tế.
- **Công việc chính:**
  1. Tách `courses` (học phần) khỏi `course_sections` (lớp mở theo `semester_id`, giảng viên, phòng học, lịch học nhiều ca, sĩ số riêng).
  2. Bổ sung luồng **Hủy học phần (`drop_course`)**, **Đổi lớp (`swap_section`)** và **Hàng đợi tự động (`waitlists`)** trong `EnrollmentService` (đảm bảo transaction + `lockForUpdate()`).
  3. Phân quyền **RBAC**: Sinh viên, Cố vấn học tập (duyệt vượt tín chỉ), Phòng Đào tạo (import CSV/Excel danh mục & lịch học, mở/đóng cổng theo khóa).
- **Đầu ra:** Migration mới, API/UI quản trị và bộ test đồng thời trên MySQL/PostgreSQL.

### Milestone 2 (Tuần 5–8): Nâng tầm ASR & SLU (Whisper LoRA + Multi-Intent PhoBERT)
- **Mục tiêu:** Giải quyết câu phức hợp nhiều ý định và lỗi nhận dạng tên môn ghép tiếng Anh/Việt.
- **Công việc chính:**
  1. Huấn luyện **Whisper LoRA** trên dữ liệu giọng nói đa vùng miền đã thu ở Giai đoạn 1 (tách tập chuẩn không rò rỉ người nói).
  2. Xây dựng bộ dữ liệu gán nhãn span/multi-intent cho câu ghép (*"Kiểm tra Mạng máy tính còn chỗ không, nếu còn thì đăng ký luôn kèm Giải tích 1"*).
  3. Fine-tune **PhoBERT Joint Intent–Slot** và so sánh trực tiếp với pipeline `P+Hybrid` về độ chính xác lẫn độ trễ CPU/GPU.
- **Đầu ra:** Script train LoRA, checkpoint PhoBERT, bảng so sánh đối chứng `RQ4`, `RQ5`.

### Milestone 3 (Tuần 9–12): Hệ thống Gợi ý Lộ trình & Hội thoại Giọng nói 2 chiều
- **Mục tiêu:** Trợ lý chủ động tư vấn môn học và giao tiếp tự nhiên bằng giọng nói.
- **Công việc chính:**
  1. Bổ sung bảng `student_transcripts` (lịch sử điểm/môn đã qua) và xây dựng **Đồ thị tiên quyết (Prerequisite Graph)**.
  2. Xây dựng `RecommenderService` gợi ý tổ hợp môn kỳ tới (tối ưu không trùng lịch, đủ tiên quyết, cân bằng tín chỉ theo định hướng chuyên ngành).
  3. Tích hợp **Silero VAD + WebSocket Streaming ASR** và **Vietnamese TTS** đọc lại bản xem trước, hỗ trợ xác nhận/hủy bằng giọng nói có kiểm tra câu phủ định.
- **Đầu ra:** Endpoint `/v1/recommend`, demo hội thoại 2 chiều, báo cáo đánh giá `RQ6`.

### Milestone 4 (Tuần 13–16): Đóng gói Hạ tầng, MLOps & Đánh giá Quy mô lớn
- **Mục tiêu:** Sẵn sàng triển khai thực tế và tái lập 100%.
- **Công việc chính:**
  1. Đóng gói **Docker Compose**: Nginx + Laravel + MySQL/PostgreSQL + Redis + FastAPI Worker.
  2. Đưa tác vụ ASR dài hoặc batch log vào **Redis Queue**, cache danh mục/embedding.
  3. Xây dựng **MLOps & Active Learning Pipeline**: tự động gom các ca người dùng phải sửa `transcript_raw` trên UI vào hàng đợi gán nhãn lại để cải thiện mô hình theo từng học kỳ.
  4. Thử nghiệm tải (Locust/k6) và đánh giá người dùng mở rộng (20–30 sinh viên).
- **Đầu ra:** `docker-compose.yml`, báo cáo tải, bộ slide & bài báo hoàn chỉnh.

---

## 3. Cấu trúc thư mục mở rộng dự kiến

| Thành phần | Vị trí dự kiến | Vai trò |
|---|---|---|
| Nghiệp vụ nhiều kỳ & Waitlist | `app/Models/Semester.php`, `CourseSection.php`, `Waitlist.php` | Quản lý lớp mở, đổi lớp, xếp hàng |
| Phân quyền & Quản trị | `app/Http/Controllers/Admin/` | Import lịch học, mở/đóng cổng, duyệt đơn |
| Whisper LoRA & Streaming | `ai_service/app/whisper_lora.py`, `streaming_asr.py` | Giảm Entity WER, nhận dạng realtime |
| Joint Multi-Intent & Recommender | `ai_service/app/joint_slu.py`, `recommender.py` | Hiểu câu ghép & gợi ý lộ trình |
| Hạ tầng triển khai | `docker-compose.yml`, `docker/` | Chạy đồng bộ toàn hệ thống |

---

## 4. Rủi ro chính và cách kiểm soát

1. **Chưa xong Giai đoạn 1 đã nhảy sang Giai đoạn 2:** Bắt buộc hoàn thành thu dữ liệu thật và khóa kết quả Giai đoạn 1 trước khi mở nhánh `feature/phase2-*`.
2. **Thiếu GPU để fine-tune Whisper LoRA / PhoBERT:** Dùng Google Colab / Kaggle GPU miễn phí cho bước train offline, rồi xuất trọng số `int8`/ONNX về chạy suy luận trên CPU cục bộ.
3. **Độ trễ khi bật cả Streaming ASR + TTS + Recommender:** Tách riêng worker trên Redis và đo `p95 latency` cho từng mô-đun trước khi tích hợp.
