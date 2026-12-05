# KẾ HOẠCH NGHIÊN CỨU KHOA HỌC SINH VIÊN

## Trợ lý đăng ký học phần bằng giọng nói tiếng Việt sử dụng xử lý ngôn ngữ tự nhiên và tri thức miền

| Thông tin | Nội dung |
|---|---|
| Tên đề tài đầy đủ | Nghiên cứu cải thiện khả năng hiểu yêu cầu đăng ký học phần bằng giọng nói tiếng Việt thông qua chuẩn hóa theo ngữ cảnh và ánh xạ danh mục học phần |
| Tên sản phẩm dự kiến | Trợ lý học vụ tiếng Việt |
| Lĩnh vực | Trí tuệ nhân tạo; Nhận dạng giọng nói; Xử lý ngôn ngữ tự nhiên |
| Người thực hiện dự kiến | Nguyễn Huy Huấn |
| Dự án nền tảng | [huyitcode/codephanmem](https://github.com/huyitcode/codephanmem) |
| Phiên bản mã nguồn đã khảo sát | `2e102ee1f0a276e7b592491720bba0daf316ca11` |
| Thời gian | 12 tuần; có phương án thu gọn còn 8 tuần |
| Quy mô lập kế hoạch | 1 sinh viên, khoảng 18–20 giờ/tuần; có thể phân công lại nếu có thêm thành viên |
| Ngày lập | 06/12/2026 |
| Phiên bản tài liệu | 1.0 |
| Trạng thái | Kế hoạch đề xuất; chưa phải báo cáo kết quả thí nghiệm hoặc phần mềm đã triển khai |

> Các số lượng dữ liệu, mục tiêu chất lượng, thời gian phản hồi và dự toán bên dưới là mục tiêu lập kế hoạch. Chỉ kết quả đo thực tế mới được trình bày như kết quả nghiên cứu. Lịch dùng tuần tương đối để có thể bắt đầu sau khi giảng viên duyệt phạm vi.

## Mục lục

1. [Tóm tắt đề tài](#1-tóm-tắt-đề-tài)
2. [Hiện trạng dự án và phần có thể kế thừa](#2-hiện-trạng-dự-án-và-phần-có-thể-kế-thừa)
3. [Vấn đề nghiên cứu và đóng góp dự kiến](#3-vấn-đề-nghiên-cứu-và-đóng-góp-dự-kiến)
4. [Mục tiêu, câu hỏi và giả thuyết nghiên cứu](#4-mục-tiêu-câu-hỏi-và-giả-thuyết-nghiên-cứu)
5. [Phạm vi và chức năng](#5-phạm-vi-và-chức-năng)
6. [Kịch bản sử dụng và quản lý hội thoại](#6-kịch-bản-sử-dụng-và-quản-lý-hội-thoại)
7. [Kiến trúc và công nghệ](#7-kiến-trúc-và-công-nghệ)
8. [Thiết kế dữ liệu ứng dụng](#8-thiết-kế-dữ-liệu-ứng-dụng)
9. [Xây dựng bộ dữ liệu nghiên cứu](#9-xây-dựng-bộ-dữ-liệu-nghiên-cứu)
10. [Phương pháp ASR và NLP](#10-phương-pháp-asr-và-nlp)
11. [Thiết kế thí nghiệm](#11-thiết-kế-thí-nghiệm)
12. [Chỉ số và cách phân tích kết quả](#12-chỉ-số-và-cách-phân-tích-kết-quả)
13. [Thiết kế API và tích hợp Laravel](#13-thiết-kế-api-và-tích-hợp-laravel)
14. [Kiểm thử và tiêu chí nghiệm thu](#14-kiểm-thử-và-tiêu-chí-nghiệm-thu)
15. [Tiến độ 12 tuần](#15-tiến-độ-12-tuần)
16. [Gói công việc và phương án 8 tuần](#16-gói-công-việc-và-phương-án-8-tuần)
17. [Nhân lực, thiết bị và kinh phí](#17-nhân-lực-thiết-bị-và-kinh-phí)
18. [Rủi ro và phương án xử lý](#18-rủi-ro-và-phương-án-xử-lý)
19. [Sản phẩm bàn giao và tái lập](#19-sản-phẩm-bàn-giao-và-tái-lập)
20. [Bố cục báo cáo và kế hoạch bảo vệ](#20-bố-cục-báo-cáo-và-kế-hoạch-bảo-vệ)
21. [Hướng mở rộng sau phạm vi chính](#21-hướng-mở-rộng-sau-phạm-vi-chính)
22. [Danh sách việc cần làm và điều kiện hoàn thành](#22-danh-sách-việc-cần-làm-và-điều-kiện-hoàn-thành)
23. [Tài liệu tham khảo](#23-tài-liệu-tham-khảo)
24. [Phụ lục](#24-phụ-lục)

## 1. Tóm tắt đề tài

Đề tài phát triển ứng dụng đăng ký học phần Laravel hiện có thành trợ lý tiếp nhận câu nói tiếng Việt, xác định yêu cầu của sinh viên, nhận diện học phần được nhắc đến và gọi đúng chức năng đăng ký hoặc tra cứu. Sinh viên có thể nói những câu như “Tôi muốn đăng ký Cơ sở dữ liệu” hoặc “Mạng máy tính còn chỗ không?”. Hệ thống hiển thị nội dung đã hiểu, hỏi lại khi còn mơ hồ và kiểm tra nghiệp vụ trước khi thực hiện.

Trọng tâm nghiên cứu là bước hiểu yêu cầu sau nhận dạng giọng nói. Tên môn, mã học phần, từ viết tắt và cách đọc chữ số có thể bị nhận dạng khác nhau. Đề tài đề xuất chuẩn hóa theo ngữ cảnh, kết hợp danh mục học phần và cơ chế xác định trường hợp cần hỏi lại. Hiệu quả được đo bằng việc so sánh với các phương pháp đối chứng trên cùng dữ liệu, cùng mô hình nhận dạng và cùng bộ phân loại ý định.

Hệ thống sử dụng mô hình nhận dạng có sẵn; phần học máy được triển khai ở bộ phân loại ý định và, nếu đủ thời gian, mô hình NLP nâng cao. Không đặt mục tiêu huấn luyện mô hình âm học hoặc mô hình ngôn ngữ lớn từ đầu. Sản phẩm cuối gồm ứng dụng demo, bộ dữ liệu có nhãn theo phạm vi được phép sử dụng, mã chạy thí nghiệm và báo cáo nghiên cứu.

## 2. Hiện trạng dự án và phần có thể kế thừa

### 2.1. Kết quả khảo sát mã nguồn

Các nhận xét sau dựa trên mã nguồn tại commit ghi ở đầu tài liệu, không phải kết quả kiểm thử tải hoặc kiểm toán toàn bộ ứng dụng [R1].

| Thành phần | Hiện trạng đã quan sát | Hướng kế thừa hoặc điều chỉnh |
|---|---|---|
| Nền tảng | Laravel 12; yêu cầu PHP `^8.2`; giao diện Blade | Giữ ứng dụng chính bằng Laravel |
| Xác thực | Có đăng nhập và đăng xuất | Xác định sinh viên từ tài khoản đăng nhập |
| Mô hình dữ liệu | Có `User`, `SinhVien`, `Course`, `Enrollment` | Dùng lại cho bản thử nghiệm một kỳ đăng ký |
| Đăng ký | Chọn nhiều học phần và lưu đăng ký | Tách nghiệp vụ dùng chung cho giao diện thường và trợ lý |
| Kiểm tra | Đăng ký trùng, còn chỗ, tổng tín chỉ, số môn mỗi lần | Thực hiện lại tại thời điểm xác nhận |
| Giờ đăng ký | Middleware kiểm tra khoảng 07:00–17:00 theo giờ ứng dụng | Chuyển thành cấu hình có múi giờ rõ ràng |
| Công thức giới hạn | Tính từ hai số cuối mã sinh viên trong controller | Xác minh với giảng viên; cấu hình theo quy tắc thử nghiệm hoặc quy chế được cung cấp |
| Dữ liệu mẫu | Seeder tạo 4 sinh viên và 8 học phần | Chỉ dùng khởi động ứng dụng; phải xây dựng dữ liệu nghiên cứu riêng |
| Ràng buộc CSDL | Có khóa duy nhất cho cặp `student_id`, `course_id` | Giữ để ngăn trùng trong phạm vi một kỳ của MVP |
| AI, giọng nói | Chưa có thành phần ASR/NLP trong mã đã khảo sát | Bổ sung dịch vụ Python |

### 2.2. Các tệp liên quan

- [Routes](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/routes/web.php).
- [EnrollmentController](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/app/Http/Controllers/EnrollmentController.php).
- [Course](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/app/Models/Course.php).
- [CheckRegistrationTime](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/app/Http/Middleware/CheckRegistrationTime.php).
- [DatabaseSeeder](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/database/seeders/DatabaseSeeder.php).
- [Migration đăng ký](https://github.com/huyitcode/codephanmem/blob/2e102ee1f0a276e7b592491720bba0daf316ca11/database/migrations/2026_03_25_235931_create_enrollments_table.php).

### 2.3. Các điểm cần xử lý khi tích hợp

1. Controller hiện chấp nhận `student_id` từ yêu cầu. Luồng trợ lý phải suy ra hồ sơ từ người đang đăng nhập; đăng ký thay người khác chỉ được hỗ trợ nếu bổ sung vai trò và quyền riêng.
2. Kiểm tra số chỗ và ghi đăng ký đang diễn ra qua các thao tác riêng. Khi thêm xác nhận qua hội thoại, cần transaction và cơ chế khóa phù hợp để tránh kết quả xem trước bị lỗi thời.
3. Luồng hiện tại có thể đăng ký thành công một phần số môn. Kế hoạch MVP chọn chính sách “toàn bộ hoặc không môn nào” cho cả hai giao diện, nhằm làm rõ kết quả. Thay đổi này phải được mô tả trong báo cáo và kiểm thử hồi quy.
4. Chưa có học kỳ, lớp học phần, điểm hoặc môn tiên quyết. MVP giới hạn một kỳ đăng ký đang hoạt động; không tự suy ra các dữ liệu còn thiếu.
5. Dữ liệu mẫu và công thức của bài tập không được trình bày như quy chế chính thức của một trường.

## 3. Vấn đề nghiên cứu và đóng góp dự kiến

### 3.1. Bài toán

Đầu vào gồm một đoạn âm thanh ngắn hoặc văn bản tiếng Việt, danh mục học phần đã biết và trạng thái hội thoại. Đầu ra gồm ý định, danh sách mã học phần chuẩn, quyết định trả lời/hỏi lại/xem trước đăng ký và phản hồi nghiệp vụ.

Các khó khăn chính:

- Tên môn dài, tên gần giống nhau và cách gọi không thống nhất.
- Mã học phần gồm chữ và số, có nhiều cách đọc thành tiếng.
- Viết tắt có thể trùng từ thông thường; ví dụ “AI” và từ “ai” phụ thuộc ngữ cảnh.
- Nhận dạng được nhiều từ đúng nhưng sai đúng tên môn quan trọng.
- Câu phủ định hoặc hỏi thông tin không có nghĩa là yêu cầu đăng ký.
- Khi không đủ thông tin, hệ thống cần hỏi lại thay vì luôn gán về môn gần nhất.

### 3.2. Phần đóng góp dự kiến

1. Bộ dữ liệu câu nói tiếng Việt trong miền đăng ký học phần, có bản chép đúng, ý định và học phần chuẩn.
2. Phương pháp chuẩn hóa chữ số/mã môn theo ngữ cảnh, ánh xạ danh mục và phát hiện mơ hồ.
3. Thí nghiệm đối chứng và loại bỏ thành phần để xác định tác dụng của phương pháp.
4. Ứng dụng tích hợp được với đăng ký và tra cứu thực tế trong hệ thống mẫu.
5. Tài liệu phân tích lỗi, giới hạn và hướng mở rộng có căn cứ.

### 3.3. Định vị tính mới

ASR, phân loại ý định, ánh xạ thực thể và hỏi đáp có truy xuất đều đã có nền tảng nghiên cứu. Đề tài chưa khẳng định thuật toán hoàn toàn mới. Trong tuần 1–2, cần lập bảng tổng quan khoảng 8–12 công trình về tiếng Việt, spoken language understanding, xử lý tên riêng và trợ lý tác vụ; ghi rõ dữ liệu, phương pháp, đối chứng và hạn chế của từng công trình.

Khoảng trống dự kiến là đánh giá hiểu yêu cầu có tên/mã học phần tiếng Việt trên dữ liệu hạn chế, có cơ chế hỏi lại và tích hợp kiểm tra nghiệp vụ. Chỉ chốt tuyên bố đóng góp sau khi đối chiếu tổng quan. Whisper [R2–R3] và PhoBERT [R5] là các nền tảng có thể sử dụng, không phải đóng góp do đề tài tạo ra.

## 4. Mục tiêu, câu hỏi và giả thuyết nghiên cứu

### 4.1. Mục tiêu tổng quát

Xây dựng và đánh giá trợ lý hiểu yêu cầu đăng ký học phần bằng giọng nói tiếng Việt, tập trung vào độ chính xác của ý định và học phần, đồng thời bảo đảm thao tác đăng ký tuân thủ quy tắc ứng dụng.

### 4.2. Mục tiêu cụ thể

| Mã | Mục tiêu | Bằng chứng hoàn thành |
|---|---|---|
| MT1 | Thu thập và gán nhãn bộ dữ liệu theo đề cương | Manifest, hướng dẫn gán nhãn, thống kê và quy tắc chia tập |
| MT2 | Có hệ thống đối chứng ASR → NLP | Chạy lại được bằng cấu hình đã lưu |
| MT3 | Có chuẩn hóa theo ngữ cảnh và cơ chế xác định mơ hồ | Mô-đun, ca kiểm tra, so sánh với đối chứng |
| MT4 | Tích hợp đăng ký và tra cứu trong Laravel | Demo, API, kiểm thử nghiệp vụ |
| MT5 | Đánh giá và phân tích kết quả | Bảng số liệu, khoảng tin cậy, phân loại lỗi |
| MT6 | Có tài liệu bàn giao và tái lập | Báo cáo, hướng dẫn chạy, phiên bản dữ liệu và mô hình |

### 4.3. Câu hỏi và giả thuyết

| Câu hỏi | Giả thuyết cần kiểm tra | Chỉ số chính |
|---|---|---|
| RQ1: Chuẩn hóa theo ngữ cảnh có giúp hiểu đúng học phần hơn đối chứng fuzzy matching đơn giản không? | H1: Tỷ lệ đúng toàn bộ tập học phần tăng trên người nói chưa xuất hiện khi phát triển | Course Set Exact Match; Semantic Exact Match |
| RQ2: Cơ chế ngưỡng và phát hiện mơ hồ có giảm tự động ánh xạ sai không? | H2: Sai ánh xạ giảm ở cùng mức bao phủ, hoặc bao phủ tăng ở cùng mức chính xác | Precision–coverage; tỷ lệ hỏi lại |
| RQ3: Cải thiện hiểu yêu cầu có chuyển thành lợi ích khi dùng ứng dụng không? | H3: Tác vụ đúng tăng mà số lượt hỏi lại/thời gian không tăng quá mức | Task Success Rate; số lượt; thời gian hoàn thành |

H1 là giả thuyết chính. H2 là phân tích bổ trợ. RQ3 được đánh giá như thử nghiệm sử dụng quy mô nhỏ nếu còn thời gian; không dùng kết quả đó để khẳng định tác động tới điểm học tập hoặc thời gian tốt nghiệp.

## 5. Phạm vi và chức năng

### 5.1. Giới hạn phạm vi chính

- Một ngành hoặc một danh mục thống nhất; mục tiêu 30–40 học phần đã được xác minh tên và mã.
- Một kỳ đăng ký đang hoạt động; không hỗ trợ chuyển đổi lịch sử nhiều kỳ trong MVP.
- Tiếng Việt, câu nói ngắn khoảng 2–8 giây; giới hạn tải lên 15 giây.
- Một ý định chính mỗi lượt; ý định đăng ký có thể nhắc nhiều học phần.
- Đăng ký, kiểm tra chỗ, xem danh sách của mình và hỏi hai nhóm quy tắc đã cấu hình.
- Dữ liệu ứng dụng demo dùng hồ sơ sinh viên giả lập. Giọng nói nghiên cứu được thu theo sự đồng ý của người tham gia.

### 5.2. Danh mục chức năng theo ưu tiên

| Mã | Chức năng | Mức độ | Điều kiện hoàn thành |
|---|---|---|---|
| F01 | Đăng nhập và liên kết hồ sơ sinh viên | Bắt buộc | Chỉ truy cập dữ liệu được phép của tài khoản |
| F02 | Nhập bằng giọng nói hoặc văn bản | Bắt buộc | Ghi âm, nghe lại, gửi; vẫn dùng được khi không cấp quyền micro |
| F03 | Chuyển giọng nói thành văn bản | Bắt buộc | Hiển thị bản chép; xử lý được lỗi hoặc không có lời nói |
| F04 | Phân loại ý định | Bắt buộc | Trả một trong sáu nhãn ở mục 5.3 hoặc yêu cầu làm rõ |
| F05 | Nhận diện và chuẩn hóa học phần | Bắt buộc | Trả mã chuẩn; không ép ánh xạ khi mơ hồ |
| F06 | Hội thoại làm rõ | Bắt buộc | Hỏi lại môn còn thiếu; tối đa hai lượt trước khi đề nghị chọn từ danh sách |
| F07 | Xem trước và xác nhận đăng ký | Bắt buộc | Nêu rõ tên, mã, tín chỉ; chỉ ghi sau xác nhận trên giao diện |
| F08 | Tra cứu chỗ và môn đã đăng ký | Bắt buộc | Truy vấn dữ liệu hiện tại trong Laravel |
| F09 | Trả lời giới hạn tín chỉ và thời gian đăng ký | Bắt buộc | Lấy từ cùng cấu hình mà nghiệp vụ đang áp dụng |
| F10 | Ghi số liệu phục vụ đánh giá | Bắt buộc | Có thời gian xử lý, phiên bản, kết quả; tuân thủ quyền sử dụng dữ liệu |
| F11 | Hỏi đáp quy chế bằng RAG, kèm nguồn | Mở rộng | Chỉ triển khai sau khi phần chính và thí nghiệm ổn định |
| F12 | Đọc phản hồi thành tiếng; xác nhận bằng giọng nói | Mở rộng | Đánh giá riêng xử lý phủ định, sửa ý và xác nhận |
| F13 | Gợi ý môn cá nhân hóa | Giai đoạn sau | Có dữ liệu sở thích, chương trình học và đánh giá phù hợp |

### 5.3. Sáu nhãn ý định

| Nhãn | Ý nghĩa | Ví dụ | Thông tin cần |
|---|---|---|---|
| `register_courses` | Yêu cầu đăng ký | “Đăng ký cho mình Cơ sở dữ liệu.” | Ít nhất một học phần xác định được |
| `check_availability` | Kiểm tra chỗ còn lại | “Mạng máy tính còn chỗ không?” | Ít nhất một học phần |
| `list_my_enrollments` | Xem đăng ký của bản thân | “Tôi đã đăng ký những môn nào?” | Tài khoản đăng nhập |
| `ask_credit_limit` | Hỏi giới hạn tín chỉ/số môn | “Tôi được đăng ký tối đa bao nhiêu tín chỉ?” | Hồ sơ và cấu hình áp dụng |
| `ask_registration_window` | Hỏi thời gian mở đăng ký | “Mấy giờ thì hệ thống cho đăng ký?” | Lịch, múi giờ đã cấu hình |
| `out_of_scope` | Yêu cầu ngoài khả năng hoặc không đủ ý nghĩa tác vụ | “Tìm giúp tôi một phòng trọ.” | Không thực hiện nghiệp vụ đăng ký |

Câu “Đừng đăng ký, chỉ xem môn Cơ sở dữ liệu còn chỗ không” thuộc `check_availability`. Câu phủ định độc lập như “Tôi không muốn đăng ký môn nào” không được kích hoạt đăng ký. Nếu có hai yêu cầu khác nhau trong cùng một câu, MVP đề nghị người dùng thực hiện lần lượt. Xác nhận/hủy được xử lý theo trạng thái hội thoại, không trộn vào sáu nhãn nghiên cứu này.

## 6. Kịch bản sử dụng và quản lý hội thoại

### 6.1. Đăng ký thành công

1. Sinh viên đăng nhập bằng tài khoản demo.
2. Chọn micro, nói “Đăng ký Cơ sở dữ liệu và Mạng máy tính”.
3. Hệ thống hiển thị bản chép và ánh xạ sang `INT201`, `INT401` theo danh mục mẫu.
4. Laravel tính lại tín chỉ, kiểm tra số môn, đăng ký trùng, giờ mở và số chỗ.
5. Giao diện hiển thị hai học phần, tổng 6 tín chỉ và nút **Xác nhận đăng ký**.
6. Sinh viên bấm xác nhận. Laravel kiểm tra lại trong transaction và ghi toàn bộ nếu hợp lệ.
7. Giao diện hiển thị kết quả thực tế và cập nhật danh sách môn đã đăng ký.

Tên, mã và tín chỉ trong ví dụ trên lấy từ dữ liệu mẫu hiện có; trạng thái còn chỗ là dữ liệu tình huống demo, không phải thông tin lớp học thực tế.

### 6.2. Các tình huống cần xử lý

| Tình huống | Phản hồi mong đợi |
|---|---|
| “Đăng ký môn lập trình” nhưng có nhiều môn gần giống | Liệt kê tối đa ba ứng viên, yêu cầu chọn đúng môn |
| Không nhận diện được tên môn | Hiển thị bản chép, đề nghị nói lại hoặc chọn từ danh mục |
| Một trong nhiều môn còn mơ hồ | Giữ các môn đã rõ; chưa tạo bản xem trước để xác nhận toàn bộ |
| Không có tiếng nói hoặc âm thanh không hiểu được | Yêu cầu ghi âm lại; không tạo thao tác đăng ký |
| Đã đăng ký môn đó | Thông báo cụ thể môn trùng |
| Một môn hết chỗ khi xác nhận | Không ghi cả gói; thông báo thay đổi và yêu cầu tạo lại bản xem trước |
| Vượt tín chỉ hoặc vượt số môn mỗi lần | Hiển thị giới hạn, tổng hiện tại và phần muốn thêm |
| Ngoài giờ đăng ký | Thông báo giờ mở và thời điểm theo múi giờ ứng dụng |
| Dịch vụ AI bị gián đoạn | Giữ giao diện chọn môn thông thường và nhập văn bản khi khả dụng |
| Bấm xác nhận hai lần hoặc gửi lại cùng yêu cầu | Trả lại cùng kết quả đã lưu, không tạo đăng ký thứ hai |

### 6.3. Trạng thái hội thoại

| Trạng thái | Sự kiện vào | Xử lý tiếp |
|---|---|---|
| `idle` | Mở trợ lý hoặc kết thúc lượt trước | Chờ văn bản/âm thanh |
| `analyzing` | Nhận đầu vào hợp lệ | Gọi ASR/NLP, kiểm tra đầu ra |
| `clarifying` | Thiếu môn, có nhiều ứng viên hoặc ý định chưa rõ | Hỏi lại; lưu ngữ cảnh phiên ngắn hạn |
| `preview_ready` | Hiểu đủ yêu cầu đăng ký và kiểm tra sơ bộ đạt | Hiển thị bản xem trước, chờ bấm xác nhận hoặc hủy |
| `committing` | Xác nhận bản xem trước còn hiệu lực | Kiểm tra lại và ghi trong transaction |
| `responded` | Tra cứu xong hoặc có kết quả ghi | Trả kết quả; trở về `idle` |
| `failed` | Lỗi xử lý hoặc lỗi nghiệp vụ | Nêu nguyên nhân có thể xử lý, không tạo thao tác ngầm |

Bản xem trước dự kiến có hiệu lực 5 phút. Nội dung đã được người dùng sửa phải tạo bản xem trước mới. Giá trị 5 phút là lựa chọn thiết kế ban đầu, không phải quy định nhà trường.

## 7. Kiến trúc và công nghệ

### 7.1. Kiến trúc đề xuất

```mermaid
flowchart TD
    U["Trình duyệt sinh viên"] --> L["Laravel: phiên và điều phối"]
    L -->|"Âm thanh"| A["Python: nhận dạng giọng nói"]
    L -->|"Văn bản"| N["Python: ý định và học phần"]
    A --> N
    N -->|"Kết quả có cấu trúc"| L
    L --> Q["Tra cứu học vụ"]
    L --> P["Xem trước và xác nhận"]
    P --> E["Dịch vụ đăng ký dùng chung"]
    Q --> D["Cơ sở dữ liệu"]
    E --> D
```

Dịch vụ Python trả thông tin hiểu được và ứng viên; Laravel quyết định quyền truy cập và thao tác nghiệp vụ. Python không được cấp quyền ghi trực tiếp vào cơ sở dữ liệu đăng ký. Bản MVP dùng phản hồi mẫu để dễ kiểm chứng; không cần mô hình sinh văn bản cho các thao tác chính.

### 7.2. Lựa chọn công nghệ

| Thành phần | Lựa chọn ban đầu | Ghi chú |
|---|---|---|
| Web | Laravel hiện có, Blade, JavaScript | Giữ quy trình chọn môn bằng giao diện |
| Thu âm | `getUserMedia` và `MediaRecorder` | Dùng localhost hoặc HTTPS; có hướng dẫn khi chưa cấp quyền micro [R10] |
| Xử lý AI | Python trong môi trường ảo riêng, FastAPI | Chốt phiên bản sau thử nghiệm tuần 1; API tải tệp theo tài liệu chính thức [R9] |
| ASR | Một checkpoint Whisper đa ngôn ngữ | Thử `base` và `small` ở pilot, rồi cố định một mô hình [R2–R3] |
| Bộ suy luận | Whisper gốc hoặc faster-whisper | Nếu đổi engine, kiểm chứng đầu ra và cố định trước thí nghiệm chính [R4] |
| Phân loại ý định | TF-IDF từ/ký tự + Logistic Regression | Mô hình học từ tập train; không dùng nhãn test [R6] |
| Ánh xạ học phần | Từ điển bí danh + độ giống chuỗi + ngữ cảnh mã môn | Lưu tham số và phiên bản danh mục |
| NLP nâng cao | PhoBERT | Chỉ bổ sung như một thí nghiệm riêng nếu đủ dữ liệu và thời gian [R5] |
| CSDL kiểm thử nghiệp vụ đồng thời | MySQL/InnoDB hoặc PostgreSQL | Chọn một hệ trong tuần 1; kiểm thử khóa trên đúng hệ đó |
| Đánh giá | scikit-learn, jiwer và mã tổng hợp kết quả | Định nghĩa metric rõ ràng; lưu kết quả theo từng mẫu [R6, R11] |

Không chọn checkpoint tiếng Anh có hậu tố `.en` cho bài toán tiếng Việt. Không nâng cấp framework chỉ để phục vụ đề tài nếu phiên bản hiện tại đáp ứng phạm vi. Máy CPU là cấu hình khởi đầu; GPU có sẵn giúp thử mô hình lớn hơn nhưng không phải điều kiện bắt buộc.

### 7.3. Quy tắc xử lý âm thanh

- Trình duyệt có thể gửi WebM/Opus hoặc định dạng thực tế được hỗ trợ; không giả định tệp thu từ trình duyệt đã là WAV.
- Máy chủ kiểm tra loại tệp, thời lượng và giải mã trước khi suy luận.
- Chuẩn hóa bản nghiên cứu về WAV PCM 16-bit, mono, 16 kHz; giữ bản gốc theo quyền lưu trữ đã được đồng ý.
- Không chuẩn hóa âm lượng bằng cách cắt ngọn tín hiệu; ghi lại mọi bước tiền xử lý.
- Không đưa ngưỡng VAD mới vào riêng một cấu hình đối chứng. Nếu dùng VAD, tất cả cấu hình chính dùng cùng thiết lập.

## 8. Thiết kế dữ liệu ứng dụng

### 8.1. Dữ liệu giữ lại trong MVP

Giữ `users`, `sinh_viens`, `courses`, `enrollments`. Bản triển khai nghiên cứu chỉ phục vụ một kỳ đăng ký đang hoạt động và không tuyên bố quản lý lịch sử toàn khóa. Khóa duy nhất hiện tại của đăng ký được giữ trong phạm vi này.

### 8.2. Dữ liệu bổ sung tối thiểu

| Bảng/cấu hình | Trường chính đề xuất | Mục đích |
|---|---|---|
| `course_aliases` | `id`, `course_id`, `alias`, `normalized_alias`, `alias_type`, `catalog_version` | Tên đầy đủ, viết tắt, cách đọc mã môn được xác minh |
| `config/registration.php` | Múi giờ; giờ mở/đóng; giới hạn tín chỉ và số môn theo nhóm hồ sơ; phiên bản quy tắc | Một nguồn cấu hình dùng chung cho kiểm tra và hỏi đáp |
| `assistant_action_requests` | UUID, `user_id`, nội dung học phần chuẩn, mã băm nội dung, trạng thái, hạn hiệu lực, kết quả ghi | Quản lý xem trước, xác nhận và xử lý gửi lặp |
| `assistant_events` | UUID lượt, thời điểm, ý định, trạng thái, thời gian từng bước, phiên bản mô hình | Phân tích hành vi hệ thống và lỗi; hạn chế dữ liệu nhận dạng cá nhân |
| Phiên hội thoại | Môn đã xác định, ứng viên còn mơ hồ, số lượt hỏi lại, thời hạn | Lưu trong session/cache hiện có |

Bản ghi `assistant_action_requests` không thể được xác nhận từ tài khoản khác. Khóa yêu cầu chỉ được tạo ở máy chủ và luôn gắn với nội dung đã xem trước. Âm thanh không mặc định được lưu vào bảng sự kiện; chỉ đưa vào bộ dữ liệu nghiên cứu khi có sự đồng ý tương ứng.

### 8.3. Quy tắc cấu hình và phiên bản dữ liệu

1. Tuần 1 thống nhất quy tắc thử nghiệm với giảng viên và ghi rõ nguồn.
2. Nếu chưa có quy chế chính thức, dùng bộ quy tắc mô phỏng được ghi nhãn là mô phỏng.
3. Đặt múi giờ Việt Nam rõ ràng, dự kiến `Asia/Ho_Chi_Minh`.
4. Câu trả lời hỏi giới hạn phải lấy từ đúng cấu hình đang áp dụng cho sinh viên.
5. Gắn phiên bản vào danh mục, bí danh và quy tắc; không thay âm thầm sau khi khóa thí nghiệm.
6. Số chỗ và danh sách đã đăng ký lấy từ truy vấn hiện tại, không lấy từ bản ghi nhớ của AI.

### 8.4. Phần chỉ bổ sung khi mở rộng

Muốn quản lý nhiều kỳ phải thêm học kỳ và lớp học phần, chuyển đăng ký sang từng lớp mở và đổi khóa duy nhất tương ứng. Muốn kiểm tra tiên quyết phải có dữ liệu môn tiên quyết và kết quả hoàn thành, không suy ra từ việc đã từng đăng ký. Đây là phần mở rộng, không đưa vào điều kiện hoàn thành MVP.

## 9. Xây dựng bộ dữ liệu nghiên cứu

### 9.1. Quy mô mục tiêu

| Hạng mục | Quy mô dự kiến | Ghi chú |
|---|---|---|
| Danh mục học phần | 30–40 môn | Tên, mã được giảng viên hoặc nguồn chương trình học xác minh |
| Người nói | 30 người | Tuyển tự nguyện; ghi thiết bị và điều kiện thu |
| Số câu mỗi người | 24 câu | 6 ý định × 4 tình huống/cách diễn đạt |
| Âm thanh gốc | 720 câu | Không tính bản tăng cường như người tham gia mới |
| Bản có nhiễu | Tối đa 720 bản dẫn xuất | Một bản/mẫu ở điều kiện SNR đã chốt; chỉ tạo sau khi chia tập |
| Thời lượng gốc ước tính | Khoảng 1 giờ nếu trung bình 5 giây/câu | Số cuối cùng tính từ tệp thực tế |
| Thử nghiệm sử dụng | 8 người × 6 tác vụ = 48 phiên | Có thể dùng người nói thuộc test, nhưng báo cáo thành đánh giá riêng |

720 câu là mục tiêu ưu tiên, không phải dữ liệu đang có. Nếu chỉ đạt 20–24 người, giữ nguyên nguyên tắc chia độc lập và công bố quy mô nhỏ; không sao chép hoặc tăng cường rồi ghi là đủ người nói.

### 9.2. Thiết kế tình huống ghi âm

Mỗi người nhận tình huống rồi diễn đạt bằng lời của mình. Tránh để mọi người chỉ đọc cùng một danh sách câu. Với hai ý định có học phần, cân bằng tương đối giữa tên đầy đủ, bí danh, mã môn và yêu cầu nhiều môn.

Các nhóm phải có trong dữ liệu:

1. Tên đầy đủ, nói rõ trong môi trường yên tĩnh.
2. Tên viết tắt hoặc cách gọi ngắn đã được xác minh.
3. Đọc mã môn bằng chữ và số, có hoặc không ngắt quãng.
4. Hai hoặc ba học phần trong một câu đăng ký.
5. Tên gần giống hoặc cách gọi có thể chỉ nhiều môn.
6. Môn không có trong danh mục, thiếu tên môn hoặc câu ngoài phạm vi.
7. Câu phủ định và câu sửa ý, ví dụ “không đăng ký, chỉ xem còn chỗ”.
8. Khác biệt thiết bị, tốc độ nói và tiếng ồn ở mức có thể ghi nhận.

Thông tin giọng vùng miền chỉ ghi khi người tham gia tự cung cấp; không suy đoán vùng miền hoặc giới tính từ âm thanh. Nếu một nhóm có quá ít mẫu, chỉ mô tả và không kết luận chênh lệch giữa nhóm.

### 9.3. Quy trình thu và gán nhãn

1. Chuẩn bị danh mục môn, bản mô tả đồng ý tham gia và hướng dẫn thu.
2. Pilot với 2–3 người để kiểm tra micro, độ dài và cách diễn đạt. Mẫu pilot chỉ được đưa vào train nếu đáp ứng giao thức cuối cùng.
3. Chia trước người nói và các họ câu gợi ý cho train/dev/test; thu theo kế hoạch đó.
4. Mỗi người ghi 24 câu; cho thu lại khi tệp hỏng hoặc bị ngắt, lưu lý do loại mẫu.
5. Chép nguyên lời nói đúng vào `transcript_ref`; không sửa lời người nói thành câu mong muốn.
6. Gán nhãn ý định, tập mã môn, tình trạng mơ hồ và hành vi hệ thống cần thực hiện.
7. Người thứ hai kiểm tra ít nhất 20% mẫu và toàn bộ mẫu mơ hồ/phủ định. Nếu chưa có người kiểm tra, sinh viên rà soát lại sau một khoảng thời gian và ghi rõ hạn chế.
8. Đối chiếu bất đồng, cập nhật hướng dẫn và lưu lịch sử quyết định gán nhãn.
9. Chạy kiểm tra tự động trước khi khóa phiên bản dữ liệu.

### 9.4. Trường dữ liệu bắt buộc

| Trường | Ý nghĩa |
|---|---|
| `utterance_id` | Mã bản ghi duy nhất |
| `speaker_id` | Mã người nói đã ẩn danh |
| `prompt_family_id` | Nhóm câu gợi ý/nguồn diễn đạt; dùng kiểm tra rò rỉ |
| `split` | `train`, `dev` hoặc `test` |
| `audio_path` | Đường dẫn tương đối tới âm thanh |
| `duration_seconds` | Thời lượng sau kiểm tra |
| `transcript_ref` | Bản chép đúng do con người kiểm tra |
| `intent` | Một trong sáu nhãn đã định nghĩa |
| `course_codes` | Tập mã học phần đúng; rỗng khi không áp dụng hoặc chưa xác định duy nhất |
| `resolution_status` | `resolved`, `ambiguous`, `missing`, `unknown_course` hoặc `not_applicable` |
| `expected_behavior` | `preview`, `answer`, `clarify` hoặc `reject` |
| `catalog_version` | Phiên bản danh mục được dùng |
| `condition` | Điều kiện âm thanh, ví dụ `clean` hoặc `noise_10db` |
| `parent_utterance_id` | Mã âm thanh gốc nếu là bản tăng cường |
| `consent_scope` | Phạm vi sử dụng đã được đồng ý |

Với một cách gọi mơ hồ, nhãn chuẩn là yêu cầu làm rõ và danh sách ứng viên chấp nhận được, không gán tùy tiện một môn làm đáp án. Không cần gán nhãn BIO cho từng token trong MVP: bài toán thực thể được đánh giá trên mã môn chuẩn. Nếu bổ sung mô hình NER, phải xây dựng thêm nhãn span/token riêng.

### 9.5. Chia tập và ngăn rò rỉ

| Tập | Người nói | Bản ghi gốc | Vai trò |
|---|---:|---:|---|
| Train | 16 | 384 | Học bộ phân loại; xây dựng quy tắc ban đầu |
| Dev | 6 | 144 | Chọn mô hình ASR, tham số và ngưỡng |
| Test | 8 | 192 | Đánh giá cuối sau khi khóa cấu hình |
| Tổng | 30 | 720 | Không trùng người nói giữa các tập |

Quy tắc thực hiện:

- Một người chỉ xuất hiện trong một tập.
- Họ câu gợi ý hoặc nguồn paraphrase được phân bổ trước và không chia sang nhiều tập. Các tình huống vẫn thuộc cùng sáu ý định, nhưng cách diễn đạt mẫu phải khác.
- Tìm câu trùng và gần trùng; nếu do cùng một nguồn gợi ý thì gom về một tập hoặc thu lại theo tình huống khác. Báo cáo cách xử lý.
- Bản nhiễu, bản đổi tốc độ và mọi bản dẫn xuất ở cùng tập với âm thanh gốc.
- TF-IDF chỉ `fit` trên train; các tham số phân loại và ánh xạ chọn trên dev.
- Danh mục tên/mã và bí danh công khai được dùng chung cho tất cả phương pháp. Không thêm bí danh chỉ vì nhìn thấy lỗi của test rồi chạy lại như kết quả chính.
- Nếu phải thay đổi sau khi xem test, ghi đó là phân tích sau thí nghiệm; muốn có đánh giá xác nhận phải thu một tập giữ lại mới.
- Với số người nói thực tế thay đổi, lập lại bảng phân bổ và lưu manifest mới trước khi chạy thí nghiệm chính.

Tách theo nhóm là nguyên tắc quan trọng; công cụ chia tập theo nhóm của scikit-learn có thể hỗ trợ kiểm tra độc lập người nói, nhưng không tự bảo đảm độc lập nguồn paraphrase [R7].

### 9.6. Tiếng ồn và quyền sử dụng

- Chọn một loại nhiễu nền có quyền sử dụng, dự kiến SNR 10 dB cho phân tích bổ trợ; lưu nguồn, công thức và seed.
- Cùng một mẫu sạch và nhiễu là một cặp quan sát, không tính thành hai người nói độc lập.
- Tách kết quả sạch và nhiễu; không dùng bản tăng cường để che quy mô dữ liệu gốc.
- Giọng nói có thể nhận diện người nói; thay `speaker_id` không làm âm thanh trở thành dữ liệu hoàn toàn vô danh.
- Phân biệt đồng ý dùng để nghiên cứu và đồng ý công bố công khai. Không có quyền công bố âm thanh thì bàn giao bộ dữ liệu trong phạm vi được phép, kèm dữ liệu giả lập để chạy ví dụ công khai.
- Thống nhất thời hạn lưu và cơ chế rút dữ liệu với người tham gia trước khi thu; không mặc định quyền sử dụng từ việc dùng ứng dụng demo.

## 10. Phương pháp ASR và NLP

### 10.1. Nhận dạng giọng nói

Whisper là nền tảng nhận dạng đa ngôn ngữ được công bố cùng mã suy luận [R2–R3]. Đề tài dùng một checkpoint có sẵn để tạo bản chép; không tuyên bố đã huấn luyện một mô hình nhận dạng mới.

Pilot thử tối đa hai kích thước phù hợp thiết bị, ví dụ `base` và `small`. Chọn dựa trên dữ liệu phát triển và thời gian xử lý rồi cố định:

- Tên checkpoint và revision/hash nếu có.
- Engine, độ chính xác tính toán, cấu hình ngôn ngữ và giải mã.
- Tiền xử lý âm thanh, VAD và điều kiện phần cứng.
- Cách xử lý im lặng và bản thu không hợp lệ.

Không thêm danh mục môn vào prompt ASR riêng cho phương pháp đề xuất trong thí nghiệm chính. Nếu nghiên cứu contextual prompting, phải làm một thí nghiệm riêng để không trộn hiệu quả ASR với hiệu quả hậu xử lý.

### 10.2. Phân loại ý định

Mô hình chính: TF-IDF kết hợp đặc trưng từ và ký tự, đưa vào Logistic Regression. Đây là đối chứng học máy gọn, phù hợp dữ liệu nhỏ và có thể chạy trên CPU [R6].

Quy trình:

1. Chuẩn hóa Unicode NFC, khoảng trắng và hình thức chữ theo một hàm cố định.
2. Giữ dấu tiếng Việt và từ phủ định.
3. Thử phạm vi n-gram và tham số regularization trên train/dev.
4. Huấn luyện bằng bản chép chuẩn của train; nếu thêm bản chép ASR của train thì làm đồng nhất cho mọi cấu hình so sánh.
5. Chốt cùng một mô hình ý định cho các cấu hình đối chứng và đề xuất.
6. Chọn ngưỡng yêu cầu làm rõ trên dev; xác suất đầu ra chưa hiệu chuẩn không được hiểu như xác suất đúng thực tế.

PhoBERT là thí nghiệm mở rộng tùy chọn. Nếu dùng, phải chuẩn bị tiền xử lý theo mô hình, so sánh trên cùng dữ liệu và báo cáo chi phí tính toán; không coi mô hình tiền huấn luyện tự có sẵn bộ phân loại sáu ý định [R5].

### 10.3. Ánh xạ học phần

**Đối chứng mạnh:** tìm tên/bí danh chính xác, sau đó dùng fuzzy matching trên tên và bí danh khi không khớp. Ngưỡng được chọn trên dev. Nếu nhiều môn cùng khớp chính xác một bí danh thì vẫn phải hỏi lại.

**Phương pháp đề xuất:** bổ sung chuẩn hóa theo ngữ cảnh mã môn và đánh giá mức mơ hồ:

1. Giữ nguyên `transcript_raw`; tạo một bản chuẩn hóa riêng có lưu dấu vết biến đổi.
2. Tách đoạn có khả năng là tên/mã môn bằng danh mục và mẫu câu.
3. Chỉ đổi cách đọc chữ số trong vùng được nhận diện là mã môn. Không tự đổi mọi từ chỉ số trong cả câu.
4. Kiểm tra tiền tố mã có trong danh mục và các cách đọc đã xây dựng từ train/dev.
5. Tạo ứng viên từ tên, bí danh và mã. Dùng bằng chứng từ cả bản gốc và bản chuẩn hóa.
6. Tính độ giống phù hợp loại ứng viên: mã môn theo ký tự và vị trí chữ số; tên môn theo từ/ký tự.
7. Dùng điểm ứng viên cao nhất và khoảng cách với ứng viên thứ hai để chọn ánh xạ hoặc hỏi lại.
8. Với câu nhiều môn, chỉ chấp nhận toàn bộ tập khi tất cả môn đủ rõ; chưa rõ thì giữ ngữ cảnh và hỏi lại.

Ví dụ cần kiểm tra:

- “i en tê hai không một” có thể là cách đọc của `INT201` nếu tiền tố và danh mục hỗ trợ.
- “cơ sở dự liệu” có thể gần “Cơ sở dữ liệu”, nhưng không mặc định mọi câu gần giống đều đúng.
- “ai còn chỗ” không tự động trở thành môn Trí tuệ nhân tạo khi ngữ cảnh chưa rõ.
- Mã gần đúng nhưng không tồn tại phải được phân biệt với một mã hợp lệ khác.

Điểm giống chuỗi là điểm xếp hạng, không phải xác suất đúng. Giá trị ngưỡng và biên mơ hồ phải được chọn từ dev và báo cáo kèm tỷ lệ tự động xử lý. Trường hợp ASR nghe nhầm thành một tên môn hợp lệ khác vẫn có thể sai; giao diện xem trước là lớp kiểm tra hữu ích nhưng không được tính thành việc mô hình đã hiểu đúng ngay từ đầu.

### 10.4. Nguyên tắc trả lời

- Ý định tra cứu gọi hàm đọc dữ liệu tương ứng, dùng mẫu câu có các giá trị thực tế.
- Ý định đăng ký chỉ tạo bản xem trước; không dùng văn bản sinh để quyết định ghi.
- Lỗi nghiệp vụ lấy từ dịch vụ đăng ký dùng chung.
- Chưa có dữ liệu thì nêu chưa hỗ trợ hoặc hỏi lại.
- Không tạo SQL trực tiếp từ câu nói của người dùng trong MVP.

## 11. Thiết kế thí nghiệm

### 11.1. Các cấu hình chính

| Mã | Đầu vào | Bộ phân loại ý định | Ánh xạ học phần | Vai trò |
|---|---|---|---|---|
| T0 | Bản chép chuẩn | Cùng mô hình đã khóa | Đối chứng fuzzy | Chẩn đoán ảnh hưởng lỗi ASR; không coi là mức trần tuyệt đối |
| B0 | Bản chép ASR | Cùng mô hình đã khóa | Khớp chính xác tên/bí danh | Mốc đơn giản |
| B1 | Cùng bản chép ASR | Cùng mô hình đã khóa | Chính xác + fuzzy matching, có ngưỡng | Đối chứng mạnh |
| P | Cùng bản chép ASR | Cùng mô hình đã khóa | Chuẩn hóa mã theo ngữ cảnh + ánh xạ + biên mơ hồ | Phương pháp đề xuất |

So sánh chính là **P với B1**, không chỉ P với B0. Mọi cấu hình dùng cùng danh mục, cùng danh sách bí danh, cùng tập test và cùng quy tắc nghiệp vụ. Bản chép ASR được tạo một lần và lưu để tránh biến động giữa lần chạy.

### 11.2. Thí nghiệm loại bỏ thành phần

| Cấu hình bổ trợ | Thành phần bỏ | Câu hỏi kiểm tra |
|---|---|---|
| P-N | Chuẩn hóa số/mã theo ngữ cảnh | Lợi ích có thực sự đến từ xử lý mã môn không? |
| P-M | Biên giữa hai ứng viên; vẫn giữ ngưỡng tối thiểu | Hiệu quả phát hiện mơ hồ và đánh đổi chính xác–bao phủ |

Tổng số cấu hình chính và loại bỏ thành phần được giới hạn để vừa sức. Thử PhoBERT hoặc prompting ASR chỉ làm sau các thí nghiệm này; không buộc phải có để hoàn thành đề tài.

### 11.3. Quy trình khóa thí nghiệm

1. Chốt giao thức chia tập, tập metric và so sánh chính trước khi chạy test.
2. Dùng train/dev để hoàn thiện các cấu hình và chọn ngưỡng.
3. Lưu mã nguồn, mô hình, danh mục, manifest và tham số vào phiên bản phát hành thí nghiệm.
4. Chạy tất cả cấu hình trên cùng tập test sạch; tiếp theo chạy tập nhiễu dẫn xuất.
5. Lưu dự đoán từng mẫu, kể cả mẫu sai, hỏi lại và lỗi xử lý.
6. Tính metric bằng cùng một mã đánh giá; phân tích theo nhóm và theo người nói.
7. Báo cáo kết quả chính trước; sau đó mới phân tích lỗi và các thử nghiệm phát sinh.

Không chọn phiên bản tốt nhất bằng điểm test. Nếu P không tốt hơn B1, vẫn báo cáo trung thực và giải thích điều kiện phương pháp có/không có ích.

### 11.4. Đánh giá sử dụng quy mô nhỏ

- Dự kiến 8 người, mỗi người 6 tác vụ trên tài khoản và dữ liệu demo.
- Mỗi người thực hiện ba tác vụ với B1 và ba tác vụ tương đương với P; đảo thứ tự cấu hình và phân bổ loại tác vụ giữa người tham gia để hạn chế nhớ đáp án.
- 48 phiên tác vụ được chia tương đối đều cho hai cấu hình, không phải mỗi người lặp nguyên sáu tác vụ cho từng cấu hình.
- Cả hai giao diện đều có xem trước và nút xác nhận giống nhau.
- Ghi tác vụ đúng, số lần sửa/hỏi lại, thời gian và nhận xét ngắn.
- Báo cáo tính thăm dò của nghiên cứu nhỏ; không gộp 48 phiên thành 48 người độc lập.

## 12. Chỉ số và cách phân tích kết quả

### 12.1. Các chỉ số

| Chỉ số | Định nghĩa và phạm vi |
|---|---|
| WER | `(S + D + I) / N` trên bản chép ASR thô so với bản chép chuẩn; S/D/I là số thay thế/xóa/chèn |
| CER | Tương tự WER nhưng ở mức ký tự; hỗ trợ phân tích mã môn |
| Intent Macro-F1 | Trung bình F1 của sáu nhãn; báo cáo thêm ma trận nhầm lẫn |
| Entity Precision/Recall/F1 | Đối chiếu tập mã môn chuẩn của từng câu; tổng hợp TP/FP/FN, chỉ rõ cách tính |
| Course Set Exact Match | Toàn bộ tập mã dự đoán đúng và không thừa; tính trên các câu có môn xác định duy nhất |
| Semantic Exact Match | Đúng ý định, đúng toàn bộ tập môn và đúng trạng thái xử lý; chỉ số chính trên các câu cần xác định môn, không mơ hồ |
| Auto-resolution precision | Số câu tự ánh xạ đúng toàn bộ / tổng số câu hệ thống tự ánh xạ; báo cáo cùng số lượng mẫu |
| Auto-resolution coverage | Số câu hệ thống tự ánh xạ / số câu cần giải quyết học phần, gồm cả câu thiếu hoặc mơ hồ |
| Clarification quality | Khả năng hỏi lại đúng ở câu mơ hồ/thiếu thông tin và mức hỏi lại không cần thiết ở câu đã rõ |
| Task Success Rate | Hoàn thành đúng mục tiêu của kịch bản; với đăng ký là ghi đúng tập môn sau xác nhận |
| Lượt hội thoại | Số lượt hỏi lại/sửa trước khi hoàn thành hoặc dừng |
| Latency | Trung vị và p95 từng bước ASR, NLP và toàn luồng; tách thời gian thu âm khỏi thời gian máy xử lý |
| RTF | Thời gian suy luận ASR / thời lượng âm thanh; ghi điều kiện đo |

WER ở mức từ tiếng Việt trong kế hoạch dùng phân tách theo khoảng trắng, tức các đơn vị có thể là âm tiết. Phải ghi rõ quy ước này để tránh so sánh trực tiếp với nghiên cứu dùng bộ tách từ khác. Chuẩn hóa Unicode, chữ hoa/thường, khoảng trắng và dấu câu giống nhau cho hai phía; không xóa dấu tiếng Việt hoặc tùy tiện đổi số chỉ để giảm WER. Có thể dùng jiwer cho phần tính toán theo quy tắc đã công bố [R11].

### 12.2. Tránh kết luận sai từ metric

1. Tỷ lệ đúng học phần phải được báo cáo riêng trên nhóm thực sự có học phần; không để các câu tra cứu không có thực thể làm tăng điểm một cách dễ dàng.
2. Câu có môn rõ nhưng hệ thống hỏi lại được tính là chưa hiểu đúng ngay, không loại khỏi mẫu số của Semantic Exact Match.
3. Câu mơ hồ được đánh giá ở quyết định hỏi lại, không ép một mã làm đáp án duy nhất.
4. Hỏi lại mọi câu có thể làm precision cao nhưng coverage thấp; luôn trình bày cả hai.
5. Cải thiện hậu xử lý có thể tăng hiểu đúng mà WER thô không đổi. Không tuyên bố ASR tốt hơn chỉ vì ánh xạ học phần tốt hơn.
6. Không gọi “đăng ký thành công” khi thao tác ghi đúng nhưng hệ thống đã hiểu sai môn người dùng yêu cầu.

### 12.3. Thống kê và phân tích lỗi

- So sánh P và B1 theo từng người nói trên cùng mẫu; báo cáo chênh lệch theo **điểm phần trăm**.
- Dùng bootstrap theo cụm người nói, dự kiến 2.000 lần lấy mẫu lại, để ước lượng khoảng tin cậy 95% của chênh lệch. Số người test nhỏ có thể cho khoảng tin cậy rộng; cần nêu rõ.
- Không coi bản sạch và bản nhiễu cùng nguồn là quan sát độc lập.
- Kết quả phụ và nhiều cấu hình bổ sung được ghi là thăm dò, tránh chọn riêng phép so sánh thuận lợi.
- Phân tích lỗi theo: ASR; ý định; tên/mã; bí danh mơ hồ; nhiều môn; phủ định; quy tắc; hội thoại; lỗi tích hợp.
- Trích ít nhất 10–15 lỗi tiêu biểu có giải thích, đã loại thông tin nhận diện cá nhân khỏi phần văn bản công bố.

### 12.4. Mục tiêu kỹ thuật tham khảo

Các ngưỡng sau dùng để định hướng pilot, không phải số liệu đã đo hoặc điều kiện để được công bố kết quả:

| Nội dung | Mục tiêu ban đầu |
|---|---|
| Intent Macro-F1 trên tập sạch | Khoảng 0,85 trở lên |
| Tự ánh xạ học phần | Hướng tới precision ≥ 0,95 với coverage ≥ 0,70; báo cáo cả khoảng tin cậy và số mẫu |
| Phản hồi máy | Hướng tới p95 ≤ 8 giây với câu 2–8 giây trên máy được chọn sau pilot |
| Thao tác ghi | Không ghi trước xác nhận; không ghi trùng khi gửi lại; không vượt sức chứa trong các ca kiểm thử đã định nghĩa |
| Bằng chứng nghiên cứu | Có P–B1, phân tích thành phần, kết quả từng mẫu và giới hạn |

Chỉ điều chỉnh mục tiêu hiệu năng sau pilot và trước khi khóa test, kèm lý do. Không thay tiêu chí nghiên cứu sau khi thấy kết quả cuối để tạo cảm giác phương pháp thành công.

## 13. Thiết kế API và tích hợp Laravel

### 13.1. Phân chia trách nhiệm

| Thành phần | Trách nhiệm |
|---|---|
| JavaScript/Blade | Thu âm, hiển thị bản chép, ứng viên, bản xem trước và nút xác nhận |
| Laravel | Đăng nhập, phiên, kiểm tra đầu vào, gọi Python, tra cứu và kiểm tra nghiệp vụ |
| Python/FastAPI | Giải mã âm thanh, ASR, phân loại ý định, ánh xạ và báo mơ hồ |
| `EnrollmentService` dự kiến | Dùng chung cho đăng ký bằng form và trợ lý; kiểm tra, transaction và trả kết quả có cấu trúc |
| Mã thí nghiệm | Chạy offline, tính metric, lưu cấu hình và dự đoán |

### 13.2. API đề xuất

| Phía cung cấp | Endpoint dự kiến | Đầu vào | Đầu ra |
|---|---|---|---|
| Laravel | `POST /assistant/messages` | Văn bản hoặc tệp ghi âm; mã phiên | Phản hồi, ứng viên hoặc bản xem trước |
| Python | `POST /v1/understand/text` | Văn bản; phiên bản danh mục; ngữ cảnh tối thiểu | Ý định, học phần, ứng viên, trạng thái làm rõ |
| Python | `POST /v1/understand/audio` | Tệp âm thanh và metadata | Như API văn bản, thêm bản chép và thời gian ASR |
| Laravel | `POST /assistant/actions/{id}/confirm` | Mã yêu cầu do máy chủ đã tạo | Kết quả đăng ký hoặc lý do không thể thực hiện |
| Laravel | `POST /assistant/actions/{id}/cancel` | Mã yêu cầu | Hủy bản xem trước |
| Python | `GET /health` | Không có | Trạng thái dịch vụ và phiên bản mô hình |

Tên endpoint là thiết kế đề xuất, chưa phải API đang có. Danh mục được dịch vụ Python nạp/cập nhật theo phiên bản; không gửi dữ liệu toàn bộ sinh viên cho mỗi lần hiểu câu nói. Laravel không tin tuyệt đối mã môn từ AI mà kiểm tra lại trong danh mục ứng dụng.

### 13.3. Ghi đăng ký nhất quán

1. Kiểm tra chủ sở hữu, trạng thái và hạn hiệu lực của yêu cầu xác nhận.
2. Khóa bản ghi yêu cầu để xử lý gửi lặp; nếu đã hoàn thành, trả kết quả đã lưu.
3. Trong transaction, khóa hồ sơ sinh viên để tuần tự hóa các thay đổi tín chỉ của cùng người.
4. Khóa các học phần liên quan theo thứ tự ID nhất quán trên hệ CSDL đã chọn.
5. Đọc lại số chỗ, đăng ký trùng, tín chỉ, số môn và giờ đăng ký bằng các truy vấn phù hợp cơ chế cô lập giao dịch của hệ CSDL đó.
6. Chỉ ghi toàn bộ gói nếu mọi môn hợp lệ; nếu không, rollback và trả lý do.
7. Ghi trạng thái/kết quả yêu cầu trong cùng transaction, rồi phản hồi.

Mọi đường ghi, kể cả form cũ, phải đi qua cùng dịch vụ và cùng quy tắc khóa. Với MySQL/InnoDB, cần chốt cách dùng `READ COMMITTED` cho transaction đăng ký hoặc các phép đọc hiện tại tương đương; không tính số chỗ từ snapshot cũ được tạo trước khi chờ khóa. Tài liệu Laravel có hỗ trợ transaction và pessimistic locking; tính đúng của triển khai phải được kiểm thử trên hệ CSDL thực dùng, không chỉ SQLite [R8].

### 13.4. Trải nghiệm giao diện

- Một vùng trợ lý bên cạnh danh sách môn hiện có.
- Nút ghi âm rõ trạng thái đang thu/đang xử lý; nút dừng và nghe lại.
- Cho sửa bản chép trước khi gửi lại nếu nghe sai.
- Kết quả giải thích bằng ngôn ngữ đơn giản; không hiển thị log mô hình hoặc thông số kỹ thuật trong luồng đăng ký.
- Ứng viên mơ hồ hiển thị tên, mã và tín chỉ để chọn.
- Bản xem trước cho biết chính xác các môn sắp đăng ký và tổng tín chỉ.
- Xác nhận trong MVP bằng nút bấm; ghi nhận thao tác hủy và hết hạn.

## 14. Kiểm thử và tiêu chí nghiệm thu

### 14.1. Nhóm ca kiểm thử có ý nghĩa

| Mã | Tình huống | Kết quả cần đạt |
|---|---|---|
| TC01 | Câu đăng ký một môn rõ ràng | Đúng mã và bản xem trước, chưa có bản ghi đăng ký |
| TC02 | Hai môn trong một câu | Nhận đúng tập môn; tổng tín chỉ đúng |
| TC03 | Câu chỉ hỏi còn chỗ | Chỉ đọc dữ liệu, không tạo đăng ký |
| TC04 | Có phủ định “không đăng ký” | Không đi vào ghi đăng ký |
| TC05 | Tên gần giống nhiều môn | Hỏi lại, không tự chọn sai |
| TC06 | Môn hoặc mã không tồn tại | Báo chưa xác định được, không ánh xạ cưỡng ép |
| TC07 | Âm thanh rỗng, hỏng hoặc quá dài | Phản hồi hợp lệ, không gọi ghi dữ liệu |
| TC08 | Một môn trùng trong gói | Không ghi cả gói, thông báo môn trùng |
| TC09 | Vượt tín chỉ hoặc số môn | Không ghi; hiển thị giới hạn đang áp dụng |
| TC10 | Ngoài giờ mở đăng ký | Bị từ chối ở bước xác nhận theo giờ cấu hình |
| TC11 | Xác nhận khi bản xem trước hết hạn | Yêu cầu tạo lại bản xem trước |
| TC12 | Người khác xác nhận mã yêu cầu | Từ chối; không lộ kết quả của chủ yêu cầu |
| TC13 | Bấm xác nhận hai lần | Chỉ có một lần ghi; kết quả nhất quán |
| TC14 | Hai người tranh chỗ cuối cùng | Chỉ một người thành công; không vượt sức chứa |
| TC15 | Một người xác nhận hai gói đồng thời | Không vượt tổng tín chỉ và không ghi trùng |
| TC16 | Một môn hết chỗ sau lúc xem trước | Không ghi gói; thông báo trạng thái mới |
| TC17 | Python không hoạt động hoặc trả JSON sai | Lỗi có kiểm soát; form cũ vẫn dùng được |
| TC18 | Thay nội dung sau xem trước | Bắt buộc tạo bản xem trước mới |

Các tình huống có nhiều điều kiện biên được triển khai thành ca kiểm thử riêng. Mục tiêu không phải đạt số lượng test cố định mà là kiểm chứng các bất biến nghiệp vụ và luồng người dùng quan trọng.

### 14.2. Điều kiện nghiệm thu sản phẩm

- Các chức năng bắt buộc F01–F10 chạy được trong môi trường demo đã mô tả.
- Có ít nhất một luồng hoàn chỉnh từ âm thanh đến đăng ký và một luồng tra cứu chỉ đọc.
- Có xử lý mơ hồ, sai định dạng, lỗi AI, xác nhận, gửi lặp và tranh chỗ.
- Hệ thống lấy dữ liệu hiện tại và không ghi thay người khác trái quyền.
- Các thay đổi hành vi so với ứng dụng gốc được mô tả rõ và kiểm thử.

### 14.3. Điều kiện nghiệm thu nghiên cứu

- Bộ dữ liệu có nguồn, quyền sử dụng, nhãn và manifest chia tập.
- Có đối chứng mạnh B1 và so sánh chính với P trên tập test chưa dùng để chỉnh tham số.
- Có chỉ số theo người nói, phân tích sai và phần giới hạn.
- Có hướng dẫn tái lập, dự đoán từng mẫu và cấu hình.
- Kết luận đúng với số liệu, kể cả khi giả thuyết chưa được ủng hộ. Việc đạt điểm AI rất cao không thay thế các điều kiện trên.

## 15. Tiến độ 12 tuần

### 15.1. Lịch công việc

| Tuần | Giờ dự kiến | Công việc chính | Đầu ra kiểm tra được |
|---|---:|---|---|
| 1 | 18 | Chạy dự án gốc; tổng quan tài liệu; chốt quy tắc và phạm vi; chọn CSDL | Biên bản phạm vi, sơ đồ kiến trúc, danh sách tài liệu, môi trường chạy |
| 2 | 20 | Chốt danh mục; thiết kế nhãn và chia tập; pilot thu âm; tuyển người tham gia | Hướng dẫn gán nhãn, manifest ban đầu, 48–72 bản pilot phù hợp |
| 3 | 20 | Thu âm chính; chép lời; đối chiếu nhãn; kiểm tra dữ liệu | Mục tiêu 720 câu gốc; báo cáo chất lượng và phân bổ tập |
| 4 | 20 | Tích hợp ASR; xây mô hình ý định; B0 và B1; đo pilot | Pipeline đối chứng; checkpoint và tham số ban đầu |
| 5 | 20 | Xây chuẩn hóa mã/tên theo ngữ cảnh; phân tích lỗi train/dev | Phương pháp P bản đầu, ca kiểm tra xử lý mã và tên |
| 6 | 20 | Hoàn thiện ngưỡng, biên mơ hồ, câu nhiều môn; chuẩn bị ablation | P, P-N, P-M; cấu hình chọn từ dev; hướng dẫn thuật toán |
| 7 | 20 | Tách dịch vụ đăng ký; API Python–Laravel; thu âm và giao diện trợ lý | Luồng âm thanh đến xem trước; luồng tra cứu dùng dữ liệu thật của demo |
| 8 | 20 | Hoàn thiện xác nhận; gửi lặp; transaction; kiểm thử tích hợp và đồng thời | MVP, báo cáo kiểm thử, phiên bản khóa thí nghiệm |
| 9 | 18 | Chạy test sạch/nhiễu và các đối chứng; tổng hợp metric | Dự đoán từng mẫu, bảng kết quả, khoảng tin cậy |
| 10 | 18 | Phân tích lỗi; thử nghiệm sử dụng nếu đạt điều kiện; hoàn thiện kết luận | Nhóm lỗi, ví dụ minh họa, kết quả sử dụng thăm dò |
| 11 | 18 | Hoàn thiện báo cáo, biểu đồ, hướng dẫn chạy; xử lý lỗi còn lại | Bản báo cáo đầy đủ, tài liệu tái lập và bản demo ổn định |
| 12 | 18 | Dự phòng; rà soát nguồn và số liệu; slide, video và tập dượt | Gói bàn giao, slide, video dự phòng và kịch bản bảo vệ |
| **Tổng** | **230** | Khối lượng lập kế hoạch cho 1 sinh viên | Điều chỉnh nếu nhân lực hoặc lịch học thay đổi |

Viết nhật ký, phần phương pháp và thống kê dữ liệu ngay từ đầu; không dồn toàn bộ báo cáo vào hai tuần cuối. Thời gian chờ người tham gia không được coi là đã có dữ liệu.

### 15.2. Các mốc quyết định

| Mốc | Thời điểm | Điều kiện và quyết định |
|---|---|---|
| G1 | Cuối tuần 2 | Có pilot, giao thức thu khả thi và lịch người tham gia; nếu thiếu, ưu tiên thu dữ liệu, chưa thêm chức năng |
| G2 | Cuối tuần 3 | Có tập dữ liệu kiểm tra được; nếu quy mô thấp hơn mục tiêu, chốt lại phạm vi mẫu và giới hạn kết luận |
| G3 | Cuối tuần 6 | Có B1 và P chạy trên dev; nếu P không cải thiện, kiểm tra thiết kế và phân tích lỗi thay vì tiếp tục mở rộng mô hình |
| G4 | Cuối tuần 8 | Chức năng bắt buộc đạt kiểm thử; khóa cấu hình, danh mục và manifest trước đánh giá test |
| G5 | Cuối tuần 10 | Đủ số liệu và phân tích chính; chỉ xem xét mở rộng nếu báo cáo và bàn giao vẫn đảm bảo |
| G6 | Cuối tuần 12 | Nghiệm thu theo checklist, không còn số liệu thiếu nguồn hoặc tính năng được mô tả sai trạng thái |

## 16. Gói công việc và phương án 8 tuần

### 16.1. Gói công việc

| Gói | Nội dung | Khối lượng dự kiến | Phụ thuộc |
|---|---|---:|---|
| WP1 | Tổng quan, vấn đề, phạm vi, môi trường | 18 giờ | Không |
| WP2 | Danh mục, thu âm, nhãn và chia tập | 40 giờ | WP1 |
| WP3 | ASR và NLP đối chứng | 20 giờ | Có dữ liệu train/dev ban đầu |
| WP4 | Phương pháp và loại bỏ thành phần | 40 giờ | WP3 |
| WP5 | Tích hợp và kiểm thử ứng dụng | 40 giờ | API ổn định; có thể dùng đầu ra giả lập trước |
| WP6 | Thí nghiệm và phân tích | 36 giờ | Dữ liệu và cấu hình đã khóa |
| WP7 | Báo cáo, tái lập và bảo vệ | 36 giờ | Nội dung được viết dần; chốt sau WP6 |

Nếu có hai thành viên, có thể phân công một người phụ trách AI/dữ liệu và một người phụ trách Laravel/tích hợp, cùng rà soát nhãn và kết quả. Đây là phương án phân công cho nhóm sinh viên, không yêu cầu thêm nhân sự để kế hoạch khả thi.

### 16.2. Phương án thu gọn 8 tuần

Giữ trọng tâm nghiên cứu, giảm phần mở rộng và số loại mô hình:

| Thời gian | Công việc ưu tiên |
|---|---|
| Tuần 1 | Phạm vi, danh mục, môi trường, pilot và chia tập |
| Tuần 2–3 | Thu/gán nhãn; chạy ASR và mô hình ý định song song |
| Tuần 4 | Hoàn thiện B1 và P trên dev |
| Tuần 5 | Tích hợp trợ lý và dịch vụ đăng ký |
| Tuần 6 | Kiểm thử nghiệp vụ; khóa cấu hình |
| Tuần 7 | Test chính, phân tích lỗi; một ablation ưu tiên |
| Tuần 8 | Báo cáo, tái lập, demo và bảo vệ |

Nếu nguồn lực thực tế chỉ đủ 20 người × 24 câu = 480 bản gốc, phương án tham khảo là 10 người train, 4 dev và 6 test, tương ứng 240/96/144 câu. Phải giữ độc lập người nói và nguồn diễn đạt; ghi rõ quy mô nhỏ trong báo cáo. Không gọi 480 câu cộng bản nhiễu là 960 mẫu gốc độc lập.

Trong bản 8 tuần, bỏ PhoBERT, RAG, đọc phản hồi, gợi ý môn và thử nghiệm sử dụng mở rộng. Giữ B1–P, một phân tích thành phần, kiểm tra mơ hồ và các bất biến đăng ký. Nếu chưa thu được dữ liệu kiểm thử độc lập thì không kết luận về hiệu quả ASR/NLP chỉ từ demo.

## 17. Nhân lực, thiết bị và kinh phí

### 17.1. Vai trò

| Vai trò | Trách nhiệm |
|---|---|
| Sinh viên thực hiện | Phát triển, thu/gán nhãn, chạy thí nghiệm, báo cáo và demo |
| Giảng viên hướng dẫn | Duyệt câu hỏi nghiên cứu, phạm vi, quy tắc nghiệp vụ và cách đánh giá |
| Người tham gia | Ghi âm theo sự đồng ý; một nhóm tham gia thử nghiệm sử dụng |
| Người kiểm tra nhãn nếu có | Kiểm tra mẫu và thảo luận bất đồng; không tự chỉnh theo dự đoán của mô hình |

### 17.2. Thiết bị và môi trường

- Dùng máy tính hiện có; mục tiêu khởi đầu là CPU và khoảng 16 GB RAM. Khả năng chạy thực tế được xác nhận bằng pilot.
- Không cần mua GPU trước khi đánh giá nhu cầu. Nếu dùng GPU có sẵn, ghi tên, VRAM, driver và phiên bản thư viện liên quan.
- Micro laptop/điện thoại/tai nghe có thể dùng; ghi metadata thiết bị thay vì giả định mọi người có cùng chất lượng thu.
- Dự phòng khoảng 10–20 GB cho môi trường, checkpoint, âm thanh và kết quả; đây là dung lượng lập kế hoạch.
- Python dùng môi trường ảo riêng; lưu dependency lock và ghi lại phiên bản PHP/Composer/CSDL.
- Dùng mã nguồn và công cụ theo giấy phép tương ứng; rà soát điều kiện công bố mô hình, dữ liệu và mã trước bàn giao.

### 17.3. Dự toán nội bộ tham khảo

Đây là khoản phân bổ dự kiến, không phải báo giá thị trường hoặc yêu cầu phải chi:

| Hạng mục | Khoản dự phòng | Điều kiện |
|---|---:|---|
| Máy tính, micro đang có | 0 đồng mua mới | Tận dụng thiết bị sẵn có |
| Mô hình và phần mềm chạy cục bộ | 0 đồng phí dịch vụ bắt buộc | Không đặt API trả phí làm phụ thuộc chính |
| Hỗ trợ người tham gia | 0–600.000 đồng | Ví dụ tự chọn mức hỗ trợ tối đa 20.000 đồng/người cho 30 người |
| Thuê tính toán bổ sung | 0–300.000 đồng | Chỉ dùng nếu pilot cho thấy cần và người thực hiện chấp nhận khoản chi |
| In ấn, vật tư khác | 0–200.000 đồng | Tùy hình thức nộp của đơn vị |
| **Tổng khoản dự phòng** | **0–1.100.000 đồng** | Không tính giá trị thiết bị và thời gian lao động sẵn có |

Nếu không có kinh phí, thu âm tự nguyện, dùng CPU và bàn giao điện tử. Kinh phí không thay thế việc xin quyền sử dụng âm thanh và tài liệu.

## 18. Rủi ro và phương án xử lý

| Rủi ro | Dấu hiệu | Phương án xử lý |
|---|---|---|
| Thiếu người tham gia | Cuối tuần 2 chưa có lịch thu đủ | Tuyển sớm, thu theo nhóm nhỏ; giảm quy mô có công bố, giữ test độc lập |
| Câu ghi âm quá giống nhau | Nhiều bản đọc nguyên cùng mẫu | Dùng tình huống và lời nói tự nhiên; kiểm tra nguồn paraphrase |
| Mô hình quá chậm | Pilot có RTF hoặc p95 không đạt | Chọn checkpoint nhỏ hơn, dùng engine phù hợp; khóa thay đổi trước test |
| Chuẩn hóa làm sai mã môn | Sửa số ở sai vị trí, ép về mã gần nhất | Chỉ chuẩn hóa trong ngữ cảnh mã; giữ bản gốc; hỏi lại khi chưa rõ |
| Có quá ít trường hợp khó | Phương pháp nào cũng gần như đúng hết | Bổ sung nhóm thử thách từ thiết kế trước khi khóa test, không tạo riêng theo lỗi của test |
| Không cải thiện so với B1 | Chênh lệch nhỏ hoặc khoảng tin cậy chứa 0 | Báo cáo trung thực, phân tích điều kiện và giới hạn; không đổi thước đo để chọn kết quả đẹp |
| Rò rỉ train/test | Trùng người, nguồn câu hoặc bản tăng cường | Kiểm tra manifest bằng script, khóa phiên bản và sửa trước chạy chính |
| Sai nghiệp vụ khi đồng thời | Vượt chỗ, vượt tín chỉ, ghi hai lần | Dịch vụ ghi dùng chung, transaction và kiểm thử trên CSDL đã chọn |
| Phạm vi phình to | Thêm RAG, gợi ý, điểm số cùng lúc | Ưu tiên F01–F10; mở rộng chỉ sau G5 |
| Không thể công bố âm thanh | Người tham gia chỉ đồng ý nghiên cứu nội bộ | Bàn giao trong phạm vi cho phép; công bố schema, mã và dữ liệu minh họa giả lập |
| Kết quả chưa khái quát | Test ít người, một ngành và một danh mục | Nêu rõ miền đóng, tập mẫu nhỏ; không suy rộng toàn trường hoặc mọi giọng tiếng Việt |

## 19. Sản phẩm bàn giao và tái lập

### 19.1. Sản phẩm bắt buộc

1. **Mã nguồn ứng dụng:** Laravel, dịch vụ Python, tệp cấu hình mẫu và hướng dẫn khởi động.
2. **Bộ dữ liệu:** danh mục, bí danh, manifest, nhãn và âm thanh trong phạm vi được phép; mã kiểm tra chia tập.
3. **Mã thí nghiệm:** huấn luyện ý định, chạy đối chứng/đề xuất, tính metric và xuất bảng.
4. **Kết quả:** dự đoán từng mẫu, cấu hình, phiên bản mô hình, bảng số liệu và phân tích lỗi.
5. **Báo cáo:** bản hoàn chỉnh theo biểu mẫu đơn vị, bảng tài liệu liên quan và kết luận.
6. **Demo:** kịch bản trực tiếp, video dự phòng và slide trình bày.

### 19.2. Cấu trúc thư mục dự kiến

Các đường dẫn bên dưới là đề xuất để triển khai trong repository, chưa phải các tệp đã được tạo bởi kế hoạch này:

| Đường dẫn | Nội dung |
|---|---|
| `app/Services/EnrollmentService.php` | Nghiệp vụ ghi dùng chung |
| `app/Http/Controllers/AssistantController.php` | Điều phối trợ lý |
| `resources/views/assistant/` | Giao diện và thành phần hội thoại |
| `config/registration.php` | Quy tắc đã chốt |
| `ai_service/app/asr.py` | Nhận dạng âm thanh |
| `ai_service/app/intent.py` | Phân loại ý định |
| `ai_service/app/course_resolver.py` | Ánh xạ và phát hiện mơ hồ |
| `ai_service/app/main.py` | API nội bộ |
| `research/configs/` | Cấu hình B0, B1, P và ablation |
| `research/manifests/` | Chia tập và metadata không chứa thông tin định danh không cần thiết |
| `research/scripts/` | Chuẩn bị dữ liệu, huấn luyện, suy luận, đánh giá |
| `research/results/` | Metric, dự đoán và biểu đồ được phép chia sẻ |
| `docs/` | Hướng dẫn gán nhãn, dữ liệu, thực nghiệm và báo cáo |
| `tests/Feature/Assistant/` | Luồng trợ lý, quyền truy cập, xác nhận |
| `tests/Feature/Enrollment/` | Hồi quy và bất biến đăng ký |

Âm thanh riêng tư, danh tính người tham gia, mật khẩu, token và dữ liệu sinh viên thực không được đưa vào repository công khai. Đây là cách tổ chức đề xuất, không phải yêu cầu công bố toàn bộ dữ liệu.

### 19.3. Gói tái lập

- Ghi commit ứng dụng và mã thí nghiệm.
- Lưu tên/revision checkpoint, engine, dependency lock, seed và cấu hình giải mã.
- Lưu manifest cùng checksum để xác định đúng bộ dữ liệu.
- Lưu danh mục/bí danh/quy tắc theo phiên bản.
- Ghi lệnh chuẩn bị dữ liệu, huấn luyện, đánh giá và sinh biểu đồ trong README khi triển khai.
- Ghi phần cứng, số luồng, trạng thái warm-up và cách đo thời gian.
- Kết quả phải có mã mẫu để truy ngược lỗi; ẩn thông tin cá nhân khỏi phần công bố.
- Nếu môi trường gây biến động không quyết định hoàn toàn, nêu mức biến động quan sát được thay vì hứa tái tạo bit-for-bit.

## 20. Bố cục báo cáo và kế hoạch bảo vệ

### 20.1. Bố cục báo cáo

| Phần | Nội dung |
|---|---|
| Tóm tắt | Bài toán, dữ liệu, phương pháp, kết quả thực tế và giới hạn |
| Chương 1 | Động cơ, hiện trạng ứng dụng, mục tiêu và phạm vi |
| Chương 2 | ASR, hiểu ngôn ngữ nói, ánh xạ thực thể, tổng quan liên quan và khoảng trống |
| Chương 3 | Thu thập/gán nhãn, chia tập, bộ đối chứng và phương pháp đề xuất |
| Chương 4 | Kiến trúc, tích hợp Laravel, hội thoại và nghiệp vụ |
| Chương 5 | Thiết lập, kết quả, khoảng tin cậy, ablation, hiệu năng và phân tích lỗi |
| Chương 6 | Kết luận theo từng RQ, hạn chế và hướng phát triển |
| Phụ lục | Nhãn, ví dụ, biểu mẫu, phiên bản và hướng dẫn tái lập |

Phần kết quả chỉ được điền sau khi chạy thí nghiệm. Không dùng mục tiêu dự kiến để thay số liệu hoặc tạo biểu đồ minh họa khiến người đọc tưởng là kết quả đã đo.

### 20.2. Kịch bản demo khoảng 5–7 phút

1. Giới thiệu bài toán và phần được kế thừa từ ứng dụng gốc.
2. Nói một câu tra cứu chỗ, cho thấy dữ liệu được lấy từ ứng dụng.
3. Nói yêu cầu đăng ký hai môn, xem trước và xác nhận.
4. Minh họa một câu mơ hồ hoặc mã môn khó, cho thấy cơ chế hỏi lại.
5. Minh họa lỗi nghiệp vụ như môn đã đăng ký hoặc hết chỗ.
6. Trình bày bảng P–B1, một kết quả loại bỏ thành phần và giới hạn.

Chuẩn bị video dự phòng, tập âm thanh được phép trình chiếu và dữ liệu demo có thể reset. Gắn nhãn rõ bản ghi phát lại nếu không phải lời nói trực tiếp tại buổi bảo vệ.

### 20.3. Các câu hỏi cần trả lời được

- Đóng góp của đề tài nằm ở đâu ngoài việc gọi mô hình có sẵn?
- Vì sao dùng bộ dữ liệu này và tách tập theo người nói/nguồn diễn đạt?
- Đối chứng B1 có đủ mạnh và dùng cùng dữ liệu không?
- Khi độ giống thấp hoặc hai môn gần nhau, hệ thống quyết định thế nào?
- Vì sao WER và khả năng hiểu đúng học phần có thể thay đổi khác nhau?
- Làm sao phân biệt ghi thành công với hoàn thành đúng ý người dùng?
- Phương pháp thất bại ở đâu và chưa thể khái quát điều gì?

## 21. Hướng mở rộng sau phạm vi chính

### 21.1. Hỏi đáp quy chế bằng RAG

RAG là hướng kết hợp truy xuất nguồn tri thức với sinh câu trả lời [R12]. Khi mở rộng, nạp tài liệu quy chế đã xác minh, ghi phiên bản/ngày hiệu lực, truy xuất đoạn liên quan và hiển thị nguồn cùng câu trả lời. Nếu không có nguồn đủ phù hợp thì đề nghị tra cứu trực tiếp hoặc hỏi bộ phận phụ trách.

Thông tin động như số chỗ, kết quả đăng ký và giới hạn đang áp dụng vẫn lấy từ dữ liệu/cấu hình của ứng dụng. Tài liệu cũ hoặc câu trả lời sinh ra không được ghi đè quy tắc máy chủ. Đánh giá RAG bằng bộ câu hỏi riêng, độ tìm được đoạn đúng, độ đúng câu trả lời và tính đúng của dẫn nguồn; không gộp vào điểm của thí nghiệm ASR–NLP chính.

### 21.2. Gợi ý học phần cá nhân hóa

Bổ sung mô tả môn, sở thích và dữ liệu hoàn thành môn; so sánh phương pháp từ khóa, embedding và lựa chọn có ràng buộc. Hướng này cần nhãn đánh giá phù hợp riêng, nên tách thành giai đoạn tiếp theo thay vì mở thêm một bài toán trong 12 tuần.

### 21.3. Đọc phản hồi và hội thoại bằng giọng nói

Có thể đọc phản hồi mẫu và tên môn bằng TTS. Nếu hỗ trợ xác nhận bằng giọng nói, phải đánh giá riêng các câu phủ định, hủy, sửa ý và âm thanh nền. Không sử dụng một phép tìm chuỗi “đồng ý” để quyết định ghi.

### 21.4. Quản lý nhiều kỳ, lịch học và tiên quyết

Tách học phần khỏi lớp mở theo kỳ; thêm lịch học, kết quả hoàn thành và tiên quyết. Chỉ khi có các dữ liệu đó mới tuyên bố hỗ trợ tránh trùng lịch hoặc kiểm tra điều kiện học trước. Cần kế hoạch migration và kiểm thử riêng.

## 22. Danh sách việc cần làm và điều kiện hoàn thành

### 22.1. Danh sách bắt đầu triển khai

- [ ] Thống nhất tên đề tài và RQ1 là câu hỏi chính.
- [ ] Xác minh quy tắc tín chỉ, số môn, giờ đăng ký; ghi rõ thực tế hay mô phỏng.
- [ ] Chạy dự án gốc trên môi trường cô lập và lưu commit nền tảng.
- [ ] Chọn CSDL dùng cho kiểm thử transaction và tranh chỗ.
- [ ] Có danh mục 30–40 môn với nguồn tên/mã và phiên bản bí danh.
- [ ] Chốt hướng dẫn nhãn, đồng ý tham gia và kế hoạch thu.
- [ ] Chia người nói và nguồn câu trước khi thu chính.
- [ ] Thu pilot, chọn mô hình ASR phù hợp thiết bị.
- [ ] Xây B1 trước khi tối ưu P.
- [ ] Hoàn thiện API và các bất biến đăng ký trước khi thử với người dùng.

### 22.2. Danh sách khóa nghiên cứu

- [ ] Không trùng người nói giữa train/dev/test.
- [ ] Không rò rỉ nguồn paraphrase và âm thanh tăng cường.
- [ ] TF-IDF và mô hình chỉ được học trên dữ liệu được phép.
- [ ] Danh mục, bí danh và ngưỡng không chỉnh theo lỗi test.
- [ ] Có định nghĩa metric và mẫu số rõ ràng.
- [ ] Có cấu hình B0, B1, P và tối thiểu một ablation.
- [ ] Có commit, manifest, checksum và checkpoint để tái lập.

### 22.3. Điều kiện hoàn thành toàn bộ đề tài

- [ ] Chức năng bắt buộc chạy được và vượt qua các ca kiểm thử quan trọng.
- [ ] Có dữ liệu nghiên cứu thực được thu theo phạm vi đồng ý.
- [ ] Có so sánh P–B1 và phân tích theo người nói trên test độc lập.
- [ ] Có kết quả cả đúng, sai, hỏi lại và lỗi kỹ thuật; không loại bất lợi mà thiếu lý do.
- [ ] Có báo cáo quyền sử dụng dữ liệu và hạn chế khái quát.
- [ ] Có báo cáo, slide, demo và hướng dẫn chạy phù hợp biểu mẫu đơn vị.
- [ ] Các số liệu trong báo cáo khớp tệp kết quả; không còn chỗ điền số giả định.

## 23. Tài liệu tham khảo

Các nguồn dưới đây là tài liệu nền tảng và tài liệu chính thức để bắt đầu triển khai, không phải tổng quan hệ thống đầy đủ. Nguồn đã được tra cứu trong quá trình lập kế hoạch ngày 06/12/2026; khi triển khai cần ghi phiên bản thực dùng.

- **[R1]** Nguyễn Huy Huấn / huyitcode. *codephanmem*, mã nguồn dự án. [Repository](https://github.com/huyitcode/codephanmem), [commit khảo sát](https://github.com/huyitcode/codephanmem/tree/2e102ee1f0a276e7b592491720bba0daf316ca11).
- **[R2]** Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., và Sutskever, I. (2022). *Robust Speech Recognition via Large-Scale Weak Supervision*. [arXiv:2212.04356](https://arxiv.org/abs/2212.04356).
- **[R3]** OpenAI. *Whisper: mã nguồn, mô hình và hướng dẫn*. [GitHub chính thức](https://github.com/openai/whisper).
- **[R4]** SYSTRAN. *faster-whisper: Whisper inference với CTranslate2*. [GitHub chính thức](https://github.com/SYSTRAN/faster-whisper).
- **[R5]** Nguyen, D. Q., và Nguyen, A. T. (2020). *PhoBERT: Pre-trained language models for Vietnamese*. Findings of EMNLP 2020, 1037–1042. [ACL Anthology](https://aclanthology.org/2020.findings-emnlp.92/).
- **[R6]** scikit-learn. *Text feature extraction; LogisticRegression; classification metrics*. [Đặc trưng văn bản](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction), [LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html). Dùng phần metric tương ứng phiên bản thư viện đã khóa khi triển khai.
- **[R7]** scikit-learn. *StratifiedGroupKFold*. [Tài liệu chính thức](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html).
- **[R8]** Laravel. *Database transactions; pessimistic locking*, tài liệu PHP 12.x tương ứng dự án. [Transaction](https://laravel.com/docs/12.x/database#database-transactions), [khóa dữ liệu](https://laravel.com/docs/12.x/queries#pessimistic-locking).
- **[R9]** FastAPI. *Request Files*. [Tài liệu chính thức](https://fastapi.tiangolo.com/tutorial/request-files/).
- **[R10]** MDN Web Docs. *MediaDevices: getUserMedia()*. [Tài liệu Web API](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).
- **[R11]** Jitsi / JiWER contributors. *JiWER: đánh giá speech-to-text*. [GitHub](https://github.com/jitsi/jiwer).
- **[R12]** Lewis, P., và cộng sự (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. [arXiv:2005.11401](https://arxiv.org/abs/2005.11401).

## 24. Phụ lục

### 24.1. Ví dụ nhãn và hành vi

Các câu sau minh họa cách gán nhãn. Chúng không phải dữ liệu đã thu và không được tự điền vào tập test như bản ghi âm thực.

| Câu | Ý định | Học phần/kết quả chuẩn | Hành vi |
|---|---|---|---|
| “Đăng ký cho tôi Cơ sở dữ liệu.” | `register_courses` | `INT201` | Xem trước |
| “Đăng ký cho tôi Cơ sở dữ liệu và Mạng máy tính.” | `register_courses` | `INT201`, `INT401` | Xem trước |
| “Đăng ký môn lập trình.” | `register_courses` | Có thể nhiều ứng viên | Hỏi lại |
| “Đăng ký cho mình mã XYZ999.” | `register_courses` | Mã ngoài danh mục | Hỏi lại, không ép ánh xạ |
| “Cơ sở dữ liệu còn chỗ không?” | `check_availability` | `INT201` | Truy vấn chỗ |
| “Không đăng ký, chỉ xem Mạng máy tính còn chỗ không.” | `check_availability` | `INT401` | Chỉ đọc |
| “Cho xem những môn tôi đã đăng ký.” | `list_my_enrollments` | Không có thực thể môn đầu vào | Truy vấn hồ sơ đang đăng nhập |
| “Tôi được đăng ký tối đa mấy tín chỉ?” | `ask_credit_limit` | Cấu hình theo hồ sơ | Trả lời từ quy tắc |
| “Mỗi lần chọn được tối đa mấy môn?” | `ask_credit_limit` | Giới hạn số môn mỗi lần | Trả lời từ quy tắc |
| “Hệ thống mở đăng ký từ mấy giờ?” | `ask_registration_window` | Lịch và múi giờ đang cấu hình | Trả lời |
| “Tìm giúp tôi nhà trọ.” | `out_of_scope` | Không áp dụng | Nêu khả năng hỗ trợ |
| “Tôi không muốn đăng ký môn nào.” | `out_of_scope` trong trạng thái đầu; hủy nếu đang xem trước | Không áp dụng | Không tạo đăng ký |

Câu có nghĩa phụ thuộc ngữ cảnh phải kèm ngữ cảnh trong nhãn hoặc được thay bằng câu độc lập rõ ràng. Không đưa hai đáp án tùy ý vào cùng một mẫu đánh giá.

### 24.2. Ví dụ một dòng dữ liệu nghiên cứu

```json
{
  "utterance_id": "spk001_001",
  "speaker_id": "spk001",
  "prompt_family_id": "train_register_polite_a",
  "split": "train",
  "audio_path": "audio/clean/spk001_001.wav",
  "duration_seconds": 4.8,
  "transcript_ref": "Đăng ký cho tôi Cơ sở dữ liệu và Mạng máy tính",
  "intent": "register_courses",
  "course_codes": ["INT201", "INT401"],
  "resolution_status": "resolved",
  "expected_behavior": "preview",
  "catalog_version": "catalog_v1",
  "condition": "clean",
  "parent_utterance_id": null,
  "consent_scope": "research_only"
}
```

Giá trị thời lượng và mã bản ghi trong JSON là minh họa schema. Tệp dữ liệu thực có thể dùng JSONL để mỗi dòng là một mẫu.

### 24.3. Ví dụ đầu ra dịch vụ hiểu yêu cầu

```json
{
  "request_id": "demo-request-001",
  "transcript_raw": "đăng ký cơ sở dữ liệu và mạng máy tính",
  "transcript_normalized": "đăng ký cơ sở dữ liệu và mạng máy tính",
  "intent": "register_courses",
  "course_codes": ["INT201", "INT401"],
  "resolution_status": "resolved",
  "requires_clarification": false,
  "candidates": [],
  "catalog_version": "catalog_v1",
  "pipeline_version": "proposal_p_v1",
  "timing_ms": {
    "asr": null,
    "nlu": null
  }
}
```

`null` ở thời gian nghĩa là chưa đo trong ví dụ. `request_id` minh họa không phải khóa xác nhận dùng trong triển khai. Đầu ra Python chưa đồng nghĩa đủ điều kiện đăng ký; Laravel còn kiểm tra hồ sơ và nghiệp vụ trước khi tạo bản xem trước.

### 24.4. Mẫu bảng kết quả cần điền sau thí nghiệm

| Cấu hình | Intent Macro-F1 | Course Set EM | Semantic EM | Auto precision | Coverage | p95 |
|---|---|---|---|---|---|---|
| B0 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| B1 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P-N | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P-M | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

Lập bảng riêng cho âm thanh sạch và nhiễu. T0 được trình bày trong phân tích ảnh hưởng ASR. Cần ghi mẫu số, số người nói, khoảng tin cậy và cách tính p95. Bảng này không phải kết quả dự báo.

### 24.5. Mẫu nhật ký nghiên cứu hàng tuần

| Trường | Nội dung cần ghi |
|---|---|
| Tuần và ngày | Thời gian thực hiện thực tế |
| Mục tiêu | Đầu ra dự kiến của tuần |
| Việc hoàn thành | Tệp, commit, số mẫu hoặc kết quả kiểm tra |
| Quyết định | Thay đổi phương pháp và lý do; dữ liệu nào được dùng để ra quyết định |
| Vấn đề | Lỗi, dữ liệu thiếu, bất đồng nhãn hoặc rủi ro tiến độ |
| Kiểm chứng | Cấu hình đã chạy, ca kiểm thử và kết quả |
| Kế hoạch tiếp | Công việc còn lại và phụ thuộc |

### 24.6. Tóm tắt dùng khi trao đổi với giảng viên

Đề tài kế thừa ứng dụng đăng ký học phần Laravel và bổ sung giao tiếp bằng giọng nói tiếng Việt. Trọng tâm là hiểu đúng ý định và tên/mã môn trong điều kiện dữ liệu hạn chế. Phương pháp đề xuất kết hợp chuẩn hóa mã theo ngữ cảnh, ánh xạ danh mục và hỏi lại khi mơ hồ. Dữ liệu mục tiêu gồm 720 câu từ 30 người, chia độc lập người nói và nguồn diễn đạt. Đánh giá chính so sánh phương pháp đề xuất với fuzzy matching có ngưỡng trên cùng kết quả ASR và mô hình ý định; đo Semantic Exact Match, độ chính xác–bao phủ và thời gian xử lý. Ứng dụng có bước xem trước, xác nhận và kiểm tra nghiệp vụ dùng chung. Kế hoạch thực hiện 12 tuần, bàn giao demo, dữ liệu trong phạm vi được phép, mã thí nghiệm và báo cáo trung thực về kết quả cũng như giới hạn.



