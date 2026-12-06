# BÁO CÁO NGHIÊN CỨU KHOA HỌC SINH VIÊN (MẪU CHUẨN)

**Tên đề tài:** Nghiên cứu cải thiện khả năng hiểu yêu cầu đăng ký học phần bằng giọng nói tiếng Việt thông qua chuẩn hóa theo ngữ cảnh và ánh xạ danh mục học phần

> **Lưu ý:** Đây là khung báo cáo chuẩn theo mục 20.1 của kế hoạch. Chỉ điền số liệu đo thực tế từ `research/scripts/run_experiments.py` và `transcribe_dataset.py` sau khi thu âm dữ liệu thật.

---

## Tóm tắt
- **Bài toán:** Hiểu yêu cầu đăng ký học phần từ giọng nói tiếng Việt (ý định + tập mã học phần + xử lý mơ hồ).
- **Dữ liệu:** `[Điền số người nói thực tế]` người nói, `[Điền số mẫu gốc]` câu sạch và `[Điền số mẫu nhiễu]` mẫu nhiễu SNR 10 dB trên danh mục 32 học phần (`catalog_v1`).
- **Phương pháp:** Whisper ASR (`[base/small]`) → TF-IDF + Logistic Regression (6 ý định) → Chuẩn hóa mã theo ngữ cảnh + ánh xạ đa bằng chứng + biên mơ hồ (`P`).
- **Kết quả chính:** `[Điền chênh lệch P - B1 theo điểm phần trăm và khoảng tin cậy 95%]`.

---

## Chương 1. Giới thiệu và Hiện trạng hệ thống
1.1. Đặt vấn đề và động cơ nghiên cứu  
1.2. Hiện trạng ứng dụng đăng ký học phần Laravel (`codephanmem`) và phần kế thừa  
1.3. Mục tiêu, câu hỏi nghiên cứu (`RQ1`–`RQ3`) và phạm vi (`F01`–`F10`)

## Chương 2. Tổng quan nghiên cứu liên quan
2.1. Nhận dạng giọng nói tiếng Việt (Whisper)  
2.2. Hiểu ngôn ngữ nói (SLU) và phân loại ý định trong miền đóng  
2.3. Ánh xạ thực thể, chuẩn hóa mã học phần và phát hiện mơ hồ  
2.4. Bảng tổng hợp 8–12 công trình liên quan và khoảng trống nghiên cứu

## Chương 3. Dữ liệu và Phương pháp đề xuất
3.1. Thiết kế bộ dữ liệu, quy trình thu âm và gán nhãn (`validate_manifest.py`)  
3.2. Các cấu hình đối chứng (`T0`, `B0`, `B1`) và loại bỏ thành phần (`P-N`, `P-M`)  
3.3. Phương pháp đề xuất (`P`): chuẩn hóa ngữ cảnh và cơ chế hỏi lại

## Chương 4. Kiến trúc hệ thống và Tích hợp nghiệp vụ
4.1. Kiến trúc tách biệt Laravel – FastAPI (`ai_service`)  
4.2. Dịch vụ đăng ký dùng chung `EnrollmentService` (all-or-nothing, `lockForUpdate`)  
4.3. Quản lý trạng thái hội thoại, xem trước 5 phút và xác nhận idempotent

## Chương 5. Thực nghiệm và Phân tích kết quả

| Cấu hình | Intent Macro-F1 | Course Set EM | Semantic EM | Auto precision | Coverage | p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| B0 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| B1 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P-N | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P-M | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

- **So sánh chính `P - B1` (Bootstrap 2.000 lần theo người nói):** `[Điền kết quả]`
- **Phân tích lỗi (10–15 ví dụ tiêu biểu):** `[Điền sau khi chạy test]`
- **Thử nghiệm sử dụng (8 người × 6 tác vụ):** `[Điền kết quả thăm dò]`

## Chương 6. Kết luận và Hướng phát triển
6.1. Kết luận theo từng câu hỏi nghiên cứu (`RQ1`–`RQ3`)  
6.2. Hạn chế của nghiên cứu (miền đóng, quy mô mẫu, một học kỳ)  
6.3. Hướng mở rộng (RAG quy chế, nhiều học kỳ, kiểm tra tiên quyết)

## Phụ lục
- Hướng dẫn gán nhãn, manifest checksum, phiên bản mô hình và lệnh tái lập.
