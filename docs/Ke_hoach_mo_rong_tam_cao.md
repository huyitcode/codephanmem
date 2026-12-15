# KẾ HOẠCH PHÁT TRIỂN VÀ MỞ RỘNG DỰ ÁN TẦM CAO

**Định hướng:** Nâng tầm từ *Đề tài NCKH Sinh viên (MVP 1 kỳ, 32 môn)* lên **Nền tảng Trợ lý Học vụ Thông minh Đa phương thức (Multimodal Academic Agent)** hướng tới **Đồ án Tốt nghiệp xuất sắc, Giải thưởng NCKH cấp Bộ / Euréka, Công bố khoa học (VLSP / RIVF / Interspeech Workshop) và Khả năng Ươm tạo EdTech**.

> **Nguyên tắc kỷ luật:** Không mở rộng dàn trải khi chưa khóa các mốc cốt lõi của [lộ trình hiện tại](Lo_trinh_NCKH_CS_DS_AI_ML.md) (`G1`–`G5`). Mọi mở rộng bên dưới được thiết kế theo mô-đun nối tiếp trực tiếp từ trạng thái mã nguồn hiện tại (`commit 096a66c`).

---

## 1. Đánh giá điểm xuất phát và khoảng trống tiềm năng

Dựa trên hiện trạng mã nguồn tại `096a66c`, dự án đã có nền tảng vững chắc (Laravel 12 + `EnrollmentService` an toàn giao dịch kiểm chứng trên MySQL 8.0 + FastAPI + `faster-whisper` + `P+Hybrid` + `recorder` có quy trình duyệt nhãn + bộ test tự động). Tuy nhiên, để **lớn hơn và có sức nặng đột phá**, đang có **5 khoảng trống lớn** có thể khai thác:

| Thành phần hiện tại | Khoảng trống cần bứt phá | Giá trị tạo ra khi hoàn thiện |
|---|---|---|
| Các mô hình `Semester`, `CourseSection`, `Waitlist`, `StudentTranscript`, `JointMultiIntentSlu`, `CourseRecommender`, `TTS` mới ở mức API/backend rời | Chưa nối khép kín vào `AssistantController` và giao diện người dùng | Biến trợ lý từ "chỉ đăng ký/hỏi chỗ" thành **tác nhân học vụ toàn diện** (đăng ký, đổi lớp, rút môn, vào hàng đợi, tư vấn lộ trình) |
| Giao diện trợ lý chỉ phản hồi chữ (`README.md`) | Chưa có hội thoại giọng nói 2 chiều hoàn chỉnh + chế độ hỗ trợ người khiếm thị (Voice-first / ARIA) | Tạo **tác động xã hội rõ nét** (Accessibility cho sinh viên khiếm thị/khuyết tật vận động) — điểm cộng rất mạnh tại Euréka / NCKH cấp Bộ |
| Dữ liệu `32` môn, chưa xử lý sâu trộn mã Anh–Việt (*"Machine Learning", "OOP"*) | Chưa có benchmark mở & chưa tối ưu Whisper cho giọng vùng miền + code-switching Anh–Việt | Đóng góp **tài nguyên dữ liệu & phương pháp ASR/SLU** có giá trị công bố bài báo khoa học |
| Gợi ý môn mới lọc đơn giản theo điểm chữ | Chưa giải bài toán **tối ưu Thời khóa biểu** (ILP/Constraint Solver) & **cảnh báo rủi ro học tập** | Nâng hàm lượng **Khoa học dữ liệu & Tối ưu hóa** (OR-Tools / Graph) |
| `docker-compose.yml` mới ở mức khung | Chưa có HTTPS reverse proxy (bắt buộc cho `getUserMedia` ngoài `localhost`), queue bất đồng bộ, giám sát tải & Active Learning khép kín | Sẵn sàng triển khai thử nghiệm thực tế cho **50–200 sinh viên dùng cùng lúc** |

---

## 2. Bốn trụ cột mở rộng chiến lược

### Trụ cột A — Tác nhân Học vụ Toàn diện & Tiếp cận Toàn diện (Product & Social Impact)
1. **Khép kín luồng giọng nói đa tác vụ trong `AssistantController` & UI:**
   - Hỗ trợ trực tiếp qua hội thoại: **Đăng ký theo lớp học phần (`CourseSection`)**, **Hủy môn (`drop_course`)**, **Đổi ca/đổi lớp (`swap_section`)**, **Đăng ký hàng đợi (`join_waitlist`)**, **Hỏi gợi ý lộ trình (`recommend_courses`)**.
   - Tích hợp **Voice-First Mode (Accessibility)**: Tự động đọc bản xem trước và cảnh báo xung đột bằng TTS (`/v1/tts`), hỗ trợ phím tắt (`Space` để nói), điều hướng Screen-reader (ARIA), và xác nhận/hủy bằng giọng nói có bộ lọc an toàn câu phủ định/sửa ý.
2. **Cổng Quản trị & Đa trường / Đa khoa (Multi-tenant Admin Dashboard):**
   - Xây dựng giao diện web cho `SemesterAdminController` (Phòng Đào tạo & Cố vấn học tập): Import danh mục/lớp mở/tiên quyết từ Excel/CSV, mở/đóng cổng theo khóa, theo dõi tiến độ hàng đợi Waitlist và duyệt đơn vượt tín chỉ.
   - Hỗ trợ **Multi-tenant Config**: Nạp danh mục môn học và quy tắc tín chỉ riêng cho từng khoa/trường qua giao diện cấu hình mà không sửa code.

### Trụ cột B — Nghiên cứu ASR & NLP Chuyên sâu (Hướng Công bố Khoa học)
1. **Xử lý Code-Switching Việt–Anh trong Giọng nói Học vụ (`RQ4`):**
   - Sinh viên CNTT thường đọc lẫn tiếng Anh và tiếng Việt (*"đăng ký môn Machine Learning và OOP"*). Whisper gốc dễ phiên âm sai thành từ tiếng Việt gần âm.
   - **Giải pháp nghiên cứu:** So sánh có kiểm soát 3 hướng trên tập giọng nói thật:
     1. Whisper / **PhoWhisper** gốc + `initial_prompt` danh mục;
     2. **Whisper LoRA / Adapter** fine-tune trên dữ liệu giọng sinh viên 3 miền + thuật ngữ môn học;
     3. **Post-ASR Phonetic + Cross-lingual Homophone Reranker** (kết hợp âm vị Việt–Anh).
2. **So sánh Pipeline Lai (`P+Hybrid`) vs PhoBERT Joint SLU vs Local Constrained SLM (`RQ5`):**
   - Đối chứng khoa học giữa 3 kiến trúc trên câu đơn và **câu ghép đa ý định / sửa ý**:
     - Kiến trúc gọn nhẹ: `TF-IDF/LR + Phonetic + Semantic` (chạy CPU, độ trễ thấp);
     - Kiến trúc Deep Learning: `PhoBERT Joint Multi-Intent & Slot Filling`;
     - Kiến trúc SLM cục bộ (ví dụ `Qwen2.5-3B/7B` lượng tử hóa 4-bit + Grammar-constrained JSON Tool Calling) — đo cả **độ chính xác, độ trễ p95, VRAM và tỷ lệ bịa mã môn (Hallucination Rate)** (với Laravel làm lớp kiểm chứng cứng).
3. **Phát hành Bộ dữ liệu & Benchmark Chuẩn (`ViCourseReg-SLU`):**
   - Chuẩn hóa bộ dữ liệu đã thu (tách riêng phần được người tham gia đồng ý công bố công khai kèm phiếu đồng ý riêng), công bố kèm script tái lập, baseline và bảng lỗi chuẩn để các nhóm nghiên cứu khác có thể dùng làm benchmark SLU tiếng Việt.

### Trụ cột C — Khoa học Dữ liệu, Tối ưu hóa & Tư vấn Học tập (Data Science)
1. **Bộ Giải Thời khóa biểu Tối ưu (Schedule Solver trên Đồ thị Tiên quyết — `RQ6`):**
   - Kết hợp `StudentTranscript` + đồ thị `course_prerequisites` + danh sách `CourseSection` của học kỳ.
   - Dùng **Constraint Programming (Google OR-Tools CP-SAT)** hoặc thuật toán tìm kiếm có ràng buộc để sinh ra 2–3 phương án thời khóa biểu tối ưu theo mong muốn sinh viên (*"muốn nghỉ thứ Sáu"*, *"ưu tiên học buổi sáng"*, *"tập trung hướng AI"*), đảm bảo **100% không trùng lịch, đủ tiên quyết, đúng trần tín chỉ**.
2. **Phân tích Rủi ro & Hệ thống Cảnh báo Sớm cho Cố vấn Học tập:**
   - Theo dõi tín chỉ tích lũy, các môn bắt buộc bị trượt/chưa học, và tỷ lệ tắc nghẽn lớp học (`demand / max_seats`) để gợi ý Phòng Đào tạo mở thêm lớp học phần kịp thời.

### Trụ cột D — Hạ tầng Production, MLOps & Thử nghiệm Thực tế (Engineering & Scale)
1. **Production Docker Stack (HTTPS + MySQL 8 + Redis + Queue Worker):**
   - Hoàn thiện `docker-compose.yml` với Nginx + SSL (tự ký cho LAN hoặc Let's Encrypt cho domain để bật `getUserMedia` trên mọi máy sinh viên), container PHP-FPM có `pdo_mysql`, Redis cho session/cache/queue và auto-healthcheck.
2. **Vòng lặp Active Learning Khép kín:**
   - Tự động thu thập các ca sinh viên sửa bản chép trên UI (`/v1/active-learning/correction`) và các ca hủy xem trước → đưa vào hàng đợi kiểm duyệt định kỳ để cập nhật từ điển bí danh (`course_aliases`) và tái huấn luyện bộ phân loại theo từng học kỳ.
3. **Thử nghiệm Hiện trường & Đánh giá Tâm lý học Người dùng (Field Trial — `RQ7`):**
   - Tổ chức thử nghiệm mô phỏng kỳ đăng ký thật với **50–100 sinh viên**, đo lường **SUS (System Usability Scale)**, **NASA-TLX** (gánh nặng nhận thức), tỷ lệ lỗi thao tác và tốc độ hoàn thành giữa nhóm dùng Form truyền thống, Nhóm dùng Trợ lý giọng nói và Nhóm hỗn hợp.

---

## 3. Lộ trình Triển khai Đề xuất (24 tuần / 2 Giai đoạn nối tiếp)

### Pha 1 (Tuần 1–8): Hoàn tất NCKH Cấp Trường & Khóa Bộ Dữ liệu Thật *(Ưu tiên tuyệt đối)*
- Hoàn thành thu pilot `G1` (2–3 người) và thu đại trà 20–30 người nói theo [Pilot_va_kiem_chung.md](Pilot_va_kiem_chung.md).
- Chốt bảng thực nghiệm `T0 / B0 / B1 / P / P+Hybrid / P-N / P-M` trên tập `test` sạch & nhiễu `10 dB`, chạy kiểm định MySQL race (`mysql_race.py`).
- Bảo vệ và hoàn thiện báo cáo NCKH Giai đoạn 1.

### Pha 2 (Tuần 9–14): Khép kín Nền tảng Đa học kỳ, Đa tác vụ & Accessibility
- **Tuần 9–10:** Nối `CourseSection`, `Semester`, `Waitlist`, `drop_course`, `swap_section` vào `AssistantController` + xây dựng UI quản trị cho Cố vấn/Phòng Đào tạo.
- **Tuần 11–12:** Tích hợp `JointMultiIntentSlu` (`/v1/slu/multi`), TTS (`/v1/tts`), Voice-First Accessibility mode (phím tắt, ARIA, xác nhận giọng nói an toàn) và vòng lặp Active Learning.
- **Tuần 13–14:** Hoàn thiện Docker Production (Nginx HTTPS, PHP `pdo_mysql`, Redis) + kiểm thử tải đồng thời (Locust/k6 cho 100+ người dùng ảo).

### Pha 3 (Tuần 15–20): Đột phá Nghiên cứu AI/DS (Code-Switching ASR, PhoBERT/SLM & Schedule Solver)
- **Tuần 15–17:** Thử nghiệm **PhoWhisper / Whisper LoRA** cho tên môn Anh–Việt và so sánh 3 kiến trúc SLU (`P+Hybrid` vs `PhoBERT Joint` vs `Constrained Local SLM`).
- **Tuần 18–20:** Xây dựng **Schedule Solver (OR-Tools CP-SAT)** trên `CourseRecommender` + đồ thị tiên quyết + sở thích ca học, đánh giá `Constraint Satisfaction Rate` và `NDCG@5`.

### Pha 4 (Tuần 21–24): Thử nghiệm Hiện trường, Đóng gói Công bố & Thi Giải
- **Tuần 21–22:** Chạy thử nghiệm hiện trường (50–100 sinh viên, đo SUS, NASA-TLX, thời gian hoàn thành); chuẩn hóa gói dữ liệu mở (phần có đồng ý công khai).
- **Tuần 23–24:** Hoàn thiện bài báo khoa học (chuẩn IEEE/ACL), hồ sơ dự thi NCKH cấp Bộ / Euréka, video demo thực tế và tài liệu tái lập.

---

## 4. Chỉ số Thành công Đích (Targets cho Tầm Cao)

| Trục đánh giá | Chỉ số | Mục tiêu định hướng (đo sau triển khai) |
|---|---|---|
| **An toàn hệ thống (CS)** | Vi phạm sĩ số / trùng lịch / vượt tín chỉ / xác nhận chéo | **0 vi phạm** trên bài kiểm thử tải đồng thời & race MySQL |
| **ASR & SLU (AI/NLP)** | Chênh lệch `P+Hybrid / Joint / LoRA` so với `B1` | Tăng có ý nghĩa thống kê (khoảng tin cậy bootstrap 95% không chứa 0) & giảm Entity WER trên môn tiếng Anh |
| **Tối ưu Lộ trình (DS)** | Tính hợp lệ của thời khóa biểu gợi ý | **100%** thỏa tiên quyết, trần tín chỉ và không trùng lịch |
| **Trải nghiệm (HCI)** | Điểm SUS (System Usability Scale) | **≥ 75/100** trên thử nghiệm 50–100 sinh viên (gồm nhóm thử nghiệm tiếp cận bằng giọng nói) |

---

## 5. Bước hành động ngay tuần này

1. **Không viết vội tính năng mới trước khi xong `G1`:** Hoàn tất thu pilot 2–3 người qua `http://127.0.0.1:8001/recorder` theo [Pilot_va_kiem_chung.md](Pilot_va_kiem_chung.md) để kiểm tra chất lượng mic, WER của Whisper `base` vs `small` và độ khớp nhãn.
2. **Sau khi chốt được quy trình thu ổn định:** Mở nhánh phát triển mới (`git checkout -b feature/full-platform-v2`) để lần lượt nối các mô-đun ở **Pha 2** vào sản phẩm chính mà không làm gián đoạn nhánh báo cáo NCKH Giai đoạn 1 (`main`).
