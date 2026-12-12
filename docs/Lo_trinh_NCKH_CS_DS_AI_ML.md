# Kế hoạch phát triển trợ lý học vụ tiếng Việt

**Computer Science, Data Science, AI & Machine Learning**<br>
Đề xuất ngày 12/12/2026 · 12 tuần kể từ khi bắt đầu · 1 sinh viên, 18–20 giờ/tuần

**Mục tiêu** là đo xem trợ lý có hiểu đúng yêu cầu đăng ký của người nói mới hay không, xác định lúc nào cần hỏi lại và kiểm chứng hệ thống chỉ ghi đúng gói môn mà sinh viên xác nhận.

Kế hoạch này tiếp nối [đề cương NCKH](../Ke_hoach_NCKH_Tro_ly_dang_ky_hoc_phan_giong_noi.md) từ trạng thái mã hiện tại. Các mốc dưới đây là đề xuất triển khai. Kết quả sẽ được điền vào [mẫu báo cáo](Bao_cao_NCKH_Template.md) sau khi đo.

## Tiến độ kỹ thuật ngày 12/12/2026

| Hạng mục | Bằng chứng | Còn cần xác minh |
|---|---|---|
| Phân quyền và xác nhận | PHPUnit đạt 17 ca với 66 kiểm tra, bao gồm chặn đăng ký thay, đổi ý định và hủy sau xác nhận | Thử giao diện với người sử dụng |
| Giao dịch | MySQL 8.0.46, READ COMMITTED, hai tiến trình Laravel. Đạt 50 lượt tranh chỗ và một lượt mỗi ca xác nhận lặp, hủy đồng thời, vượt tín chỉ | Chưa đánh giá tải trên hệ thống triển khai |
| Thu và duyệt | 19 kiểm thử Python đạt, gồm lưu WAV thử, chặn mã sai, duyệt, xuất, kiểm tra ASR trống và T0 | Chưa thử micro của người tham gia |
| Nhận dạng | Whisper base đọc đúng INT201 trên một tệp TTS minh họa. Bộ thử văn bản có 6 câu đánh giá × 6 chế độ, xuất 36 dự đoán | Chưa có kết quả trên người nói độc lập |

**Mốc tiếp theo là G1.** Dùng [phiếu và quy trình pilot](Pilot_va_kiem_chung.md) với 2–3 người tự nguyện. Các lệnh tái chạy nằm trong [README](../README.md#kiểm-thử). Chưa đủ dữ liệu để khóa mô hình, chọn ngưỡng hoặc kết luận P tốt hơn B1.

## 1. Ba hướng cùng giải quyết một bài toán

Giả sử sinh viên nói “Đăng ký i en tê hai không một và Mạng máy tính”. Đáp án là đăng ký cả INT201 và INT401. Nếu hệ thống chỉ hiểu INT201 rồi ghi môn đó thành công, giao dịch hợp lệ về mặt kỹ thuật nhưng tác vụ vẫn sai.

| Hướng | Câu hỏi sẽ kiểm chứng | Sản phẩm để đánh giá |
|---|---|---|
| Computer Science | Khi hai người tranh chỗ cuối, yêu cầu bị gửi lại hoặc một môn chưa rõ, hệ thống có giữ đúng cam kết với sinh viên? | Bộ kiểm thử giao dịch, phân quyền và hội thoại trên Laravel – FastAPI |
| Data Science | Dữ liệu có đại diện cho các cách nói cần kiểm tra? Nhóm lỗi nào kéo giảm kết quả? | Bộ ghi âm có nhãn, báo cáo chất lượng dữ liệu và phân tích theo người nói |
| AI & Machine Learning | Chuẩn hóa mã, điểm ngữ âm và quyết định hỏi lại giúp ích bao nhiêu trên cùng bản chép? | Bảng đối chứng, dự đoán từng câu và đường cong sai số theo tỷ lệ tự xử lý |

**Ưu tiên khoa học** là so sánh P với B1 theo RQ1 của đề cương. P+Hybrid là thí nghiệm bổ sung dù đang được chọn mặc định trên giao diện. Chênh lệch P với B1 phản ánh cả chuẩn hóa và xử lý mơ hồ. Muốn tách tác dụng của từng phần phải so thêm P với P-N và P-M.

## 2. Việc cần làm trước khi thu đại trà

| Thứ tự | Việc cần làm và nơi bắt đầu | Điều kiện hoàn thành |
|---|---|---|
| 1 | Sửa [mã đánh giá](../research/scripts/run_experiments.py) để chọn rõ đầu vào ASR hoặc bản chép chuẩn | ASR rỗng được ghi là lỗi nhận dạng. Thiếu trường ASR thì dừng lượt đánh giá giọng nói và báo mã mẫu. Chỉ T0 dùng bản chuẩn khi đánh giá. |
| 2 | Tách dữ liệu minh họa khỏi tập nghiên cứu. Bổ sung chế độ kiểm tra dữ liệu đã thu trong [validate_manifest.py](../research/scripts/validate_manifest.py) | Từ chối mẫu tổng hợp, tệp thiếu, bản chép trống, nhãn mâu thuẫn và mã ngoài danh mục trong tập môn đúng. Kế hoạch chưa thu vẫn kiểm tra được riêng. |
| 3 | Bổ sung nhãn trong [recorder.py](../ai_service/app/recorder.py) và trạng thái chờ duyệt | Người rà soát sửa được ý định, tập mã, trạng thái và hành vi mong đợi. Câu “môn lập trình” có thể gắn nhãn cần hỏi lại. Không mặc định mọi câu đăng ký đều đủ rõ. |
| 4 | Giới hạn hồ sơ theo tài khoản trong [EnrollmentController](../app/Http/Controllers/EnrollmentController.php) và hai trang danh sách, tạo đăng ký | Sinh viên chỉ thấy và đăng ký cho bản thân. Yêu cầu thay người khác bị từ chối và không thay đổi dữ liệu. |
| 5 | Kiểm tra câu nhiều môn trong [course_resolver.py](../ai_service/app/course_resolver.py) và ngữ cảnh trong [AssistantController](../app/Http/Controllers/AssistantController.php) | Khi một môn chưa rõ, giữ môn đã hiểu và hỏi lại. Đổi ý định không mang theo môn cũ. Không tách sai tên chính thức có chữ “và”, ví dụ INT104. |

Có thể tuyển người tham gia ngay từ tuần 1. Chỉ bắt đầu thu đại trà sau khi một bản ghi pilot đã đi được từ micro qua gán nhãn, kiểm tra dữ liệu, nhận dạng và xuất dự đoán.

## 3. Lịch thực hiện

Mỗi tuần dự trù 18 giờ làm việc chính và tối đa 2 giờ dự phòng. Tổng thời gian chính là 216 giờ. Vai trò kiểm tra nhãn độc lập cần thêm một người hỗ trợ nếu có thể.

| Tuần | Trọng tâm | Đầu ra và quyết định cuối tuần |
|---|---|---|
| 1 | Chốt thiết kế nghiên cứu, sửa cách chấm ASR và phân quyền | Lưu phiên bản mã gốc, bộ ca hồi quy, phiếu đồng ý và lịch pilot. Chọn MySQL/InnoDB cho thử đồng thời. |
| 2 | Hoàn thiện thu và duyệt nhãn. Thử với 2–3 người | **G1**. Đo thời gian thu mỗi người, thử Whisper base và small nếu máy cho phép, chọn một cấu hình. Nếu còn mất bản ghi, sửa trước khi thu tiếp. |
| 3 | Thu dữ liệu theo nhóm đã chia trước | **G2**. Báo cáo số người, số câu hợp lệ, câu phải thu lại và thiếu hụt từng nhóm. Dời phần thử nghiệm phụ nếu chưa đủ mẫu. |
| 4 | Hoàn tất thu bù, duyệt nhãn và chạy ASR | Lưu danh sách mẫu được dùng, mã kiểm tra tệp, WER/CER trên dev và nhật ký loại mẫu. Giữ kín kết quả test. |
| 5 | Huấn luyện mô hình ý định và dựng B0, B1 | Chọn tham số trên dev. Lưu mô hình, cấu hình và dự đoán dev. Kiểm tra khả năng tái chạy. |
| 6 | Đánh giá P, P-N, P-M và P+Hybrid trên dev | **G3**. So sánh theo nhóm mã đọc, tên gần giống và nhiều môn. Nếu P kém B1, phân tích lỗi trước khi thêm mô hình. |
| 7 | Kiểm tra giao dịch và hội thoại | Chạy hai kết nối DB độc lập, thử chỗ cuối và xác nhận lặp. Kiểm tra giao diện với API thật, ghi độ trễ từng bước. |
| 8 | Chạy thử toàn quy trình trên dev và đóng băng cấu hình | **G4**. Khóa danh mục, mô hình, ngưỡng, phiên bản thư viện, mã đánh giá và danh sách mẫu. Chưa đạt kiểm thử quan trọng thì hoãn đánh giá test. |
| 9 | Đánh giá test sạch và nhiễu với cấu hình đã khóa | Lưu dự đoán từng mẫu, bảng P–B1, khoảng tin cậy và kết quả loại bỏ thành phần. |
| 10 | Phân tích sai số và thử sử dụng nếu đủ người | **G5**. Hoàn thành bảng kết quả, 10–15 ca lỗi nếu có đủ, báo cáo riêng tác vụ người dùng. |
| 11 | Viết báo cáo và chuẩn bị gói tái lập | Đối chiếu từng số liệu với tệp nguồn. Chạy lại từ môi trường sạch hoặc nhờ người khác thực hiện theo hướng dẫn. |
| 12 | Hoàn thiện demo và bảo vệ | Bàn giao báo cáo, slide, video dự phòng, mã nguồn và dữ liệu được phép chia sẻ. |

Nếu lịch thu kéo dài, ưu tiên bỏ thí nghiệm mô hình bổ sung và thu hẹp thử nghiệm sử dụng trước. Nếu chỉ thu được 20–24 người, công bố số thực tế, chốt lại phân chia trước khi xem kết quả test và mô tả giới hạn của mẫu nhỏ.

## 4. Computer Science – Kiểm chứng luồng đăng ký

Phạm vi chính vẫn là đăng ký một kỳ. Hai đường nhập liệu dùng chung [EnrollmentService](../app/Services/EnrollmentService.php). Python trả kết quả hiểu câu, Laravel kiểm tra quyền và nghiệp vụ. Dùng dữ liệu giả lập cho các ca ghi đăng ký.

| Ca thử | Cách thực hiện | Kết quả bắt buộc |
|---|---|---|
| Tranh chỗ cuối | Hai tài khoản cùng xem trước môn còn một chỗ. Cho hai tiến trình xác nhận đồng thời trên cùng MySQL, lặp 50 lần với dữ liệu đặt lại giữa các lượt. | Mỗi lượt có đúng một người nhận chỗ. Không vượt sĩ số. Ghi rõ lỗi khóa và thời gian chờ nếu có. |
| Xác nhận lặp | Gửi đồng thời hai lần xác nhận cùng mã yêu cầu | Chỉ có một gói đăng ký, hai phản hồi thành công trả cùng kết quả. |
| Hủy và xác nhận đồng thời | Gửi hai thao tác trên cùng bản xem trước | Trạng thái cuối khớp với dữ liệu. Không báo hủy thành công khi gói đã được ghi. |
| Một môn vừa hết chỗ | Xem trước hai môn, cho người khác lấy chỗ cuối của môn thứ hai | Không ghi môn nào cho sinh viên đang xác nhận. |
| Thiếu thông tin | Thử một môn rõ cùng một môn mơ hồ, im lặng, đổi ý định và hết hạn xem trước | Không tạo đăng ký ngoài ý muốn. Có hướng dẫn nói lại hoặc chọn môn. |
| Lỗi dịch vụ | Tắt FastAPI trong môi trường thử | Giao diện thông báo lỗi và vẫn mở được form trong giờ đăng ký. |

Kiểm tra thêm giới hạn tín chỉ khi cùng một sinh viên gửi hai gói khác nhau. Bộ test SQLite hiện có phù hợp cho hồi quy nhanh. Kết quả về tranh chỗ phải ghi rõ hệ quản trị, mức cô lập và số lần thử trên MySQL. Mục tiêu là không có vi phạm trong các ca đã chạy.

## 5. Data Science – Xây dựng dữ liệu và đo sai số

[Kế hoạch thu](../research/manifests/recording_plan_30_speakers.jsonl) có 720 vị trí dự kiến. Tệp ASR hiện có một mẫu TTS minh họa. Trước khi thu thật, tách mẫu này khỏi kế hoạch đang dùng và kiểm tra trạng thái đã thu trên trang recorder.

| Tập | Người nói dự kiến | Số câu | Mục đích |
|---|---:|---:|---|
| Train | 16 | 384 | Học đặc trưng, huấn luyện ý định |
| Dev | 6 | 144 | Chọn ngưỡng, mô hình và cách xử lý mơ hồ |
| Test | 8 | 192 | Đánh giá sau khi khóa |
| **Tổng** | **30** | **720** | Mỗi người nói 24 câu |

**Mẫu số cần chú ý.** Mỗi người có 8 câu đăng ký hoặc hỏi chỗ trong 24 câu. Tập test dự kiến chỉ có 64 câu thuộc hai ý định đó. Nếu đúng một câu mỗi người là mơ hồ và các câu còn lại đều rõ thì chỉ có 56 câu cho Semantic Exact Match. Khi ấy, một câu làm thay đổi khoảng 1,79 điểm phần trăm. Cần báo cáo số đúng trên số câu đủ điều kiện, kết quả từng người và khoảng tin cậy. Nếu ưu tiên đo cách đọc mã, cân nhắc bổ sung một tập thử chuyên biệt trước khi thu, báo cáo riêng để giữ nguyên so sánh chính.

**Quy trình dữ liệu**

1. Lấy đồng ý cho mục đích sử dụng, thời hạn lưu, cách rút dữ liệu và quyền trình chiếu. Tách thông tin liên lạc khỏi mã người nói.
2. Chia người nói và nguồn câu trước khi thu. Đối chiếu nội dung gợi ý giữa các tập vì đổi tiền tố mã nhóm không đảm bảo câu thực sự độc lập.
3. Ghi nguyên lời nói, kể cả phủ định và sửa ý. Kiểm tra chéo tối thiểu 20% mẫu và toàn bộ câu mơ hồ, phủ định. Lưu bất đồng và cách giải quyết. Nếu một người tự rà soát hai lần, ghi rõ giới hạn đó.
4. Thống kê theo tập, ý định, cách gọi môn, thời lượng, số môn và tình trạng mơ hồ. Tách số câu dự kiến, đã thu, đã duyệt và bị loại.
5. Tạo bản nhiễu SNR 10 dB sau khi chia tập. Giữ mã liên kết với bản sạch, cùng tập và cùng người. Báo cáo sạch và nhiễu riêng.
6. Lưu dự đoán từng mẫu gồm mã câu, cấu hình, ý định, mã môn, quyết định hỏi lại, điểm hai ứng viên đầu, độ trễ và loại lỗi. Đối chiếu tổng số dòng với số mẫu đầu vào cho mỗi cấu hình.

## 6. AI & Machine Learning – Thiết kế thí nghiệm

Dùng một mô hình Whisper tiếng Việt đã chọn ở pilot. Tạo bản chép một lần cho mỗi điều kiện âm thanh. Dùng chung mô hình ý định TF-IDF từ và ký tự kết hợp Logistic Regression. Sửa script đánh giá để nạp đúng mô hình đã chọn trên dev, thay cho việc huấn luyện lại với tham số mặc định. Nếu thử PhoBERT, tách thành thí nghiệm phụ.

| So sánh | Thành phần thay đổi | Câu hỏi |
|---|---|---|
| T0 với B1 | Bản chép chuẩn và bản chép ASR, cùng bộ ánh xạ B1 | Nhận dạng giọng nói ảnh hưởng đến hiểu yêu cầu bao nhiêu? |
| B0 với B1 | Thêm so khớp gần đúng | Có cứu được các lỗi tên môn nhẹ? |
| **P với B1** | Thêm chuẩn hóa mã và biên mơ hồ | Hệ thống hiểu đúng toàn bộ yêu cầu thường xuyên hơn bao nhiêu? |
| P với P-N | Bật hoặc tắt chuẩn hóa mã | Cách đọc chữ và số có được xử lý tốt hơn? |
| P với P-M | Bật hoặc tắt kiểm tra chênh lệch hai ứng viên | Giảm tự chọn sai phải đổi bằng bao nhiêu lượt hỏi lại? |
| P+Hybrid với P | Thêm điểm ngữ âm và TF-IDF ký tự | Mức cải thiện có đi kèm độ trễ chấp nhận được? |

Bổ sung T0 dưới dạng lựa chọn đầu vào trong script. [Cấu hình hiện tại](../research/configs/experiments.json) có sáu chế độ ánh xạ. Dùng 0,78 và 0,08 làm điểm khởi đầu cho ngưỡng và biên. Chọn trên dev, ghi lại dải đã thử và quy tắc chọn trước khi mở test.

### Cách đọc kết quả

- **RQ1 – Hiểu đúng.** Tính Semantic Exact Match trên câu đăng ký hoặc hỏi chỗ có đáp án rõ. Cần đúng ý định, đúng tập mã và không hỏi lại. ASR rỗng hoặc hỏi lại ở câu rõ được tính sai. Báo cáo thêm WER, CER, Macro-F1 sáu ý định và Course Set Exact Match.
- **RQ2 – Quyết định hỏi lại.** Trên nhóm câu cần xác định môn, chỉ tính tự xử lý khi hệ thống thực sự trả tập mã khác rỗng, đúng loại tác vụ cần môn và không hỏi lại. Không tính dự đoán ngoài phạm vi là tự ánh xạ. Đo tỷ lệ đúng trong số câu tự xử lý, tỷ lệ tự xử lý trên tổng số câu cần môn và tỷ lệ hỏi lại đúng ở nhóm mơ hồ. Nếu không có câu tự xử lý, ghi độ chính xác là không xác định.
- **RQ3 – Hiệu quả sử dụng.** Dự kiến 8 người × 6 tác vụ, mỗi người thử 3 tác vụ B1 và 3 tác vụ P, đảo thứ tự giữa người tham gia. Chấm đúng mục tiêu cuối, số lần sửa, số lượt hỏi lại và thời gian. Dùng hồ sơ demo tương đương và khôi phục trạng thái giữa các tác vụ. Báo cáo riêng 48 phiên thăm dò.

Tính chênh lệch quan sát P trừ B1 theo điểm phần trăm. Lấy mẫu lại theo cụm người nói 2.000 lần, giữ cặp dự đoán cùng câu để ước lượng khoảng tin cậy 95%. Nếu khoảng chứa 0, báo cáo độ bất định và tránh kết luận chắc chắn P tốt hơn. Không chọn lại cấu hình theo kết quả test.

Các mục tiêu tham khảo từ đề cương gồm Macro-F1 ít nhất 0,85, độ chính xác tự ánh xạ ít nhất 0,95 ở mức bao phủ ít nhất 0,70 và p95 thời gian xử lý tối đa 8 giây cho câu 2–8 giây. Đo riêng lần nạp mô hình đầu tiên. Đây là mục tiêu kỹ thuật, không phải số liệu đã đạt.

## 7. Chọn hướng mở rộng sau G5

Chỉ chọn một hướng chính cho đợt tiếp theo dựa trên lỗi quan sát được. [Kế hoạch giai đoạn 2](Ke_hoach_mo_rong_Giai_doan_2.md) mô tả phạm vi dài hạn.

| Bằng chứng quan sát | Hướng ưu tiên | Phép kiểm chứng tiếp theo |
|---|---|---|
| T0 cao hơn B1 rõ rệt, lỗi tập trung ở tên và mã | **AI & ML** – thử gợi ý danh mục cho Whisper, sau đó cân nhắc LoRA nếu đủ dữ liệu và GPU | So cùng âm thanh với Whisper gốc, đo lỗi thực thể, Semantic EM và độ trễ |
| Câu ghép, phủ định và sửa ý gây nhiều lỗi dù bản chép đúng | **AI & ML** – gán nhãn từng hành động và vị trí tên môn, thử mô hình PhoBERT đa ý định | So với bộ tách câu bằng luật hiện tại, đo đúng toàn bộ hành động và Slot F1 |
| Kết quả dao động mạnh giữa người nói hoặc nhóm câu quá ít | **Data Science** – thu bổ sung theo nhóm lỗi và tạo tập đánh giá độc lập mới | So độ ổn định theo người nói và độ rộng khoảng tin cậy trên tập mới |
| Demo cần đăng ký theo lớp, đổi lớp hoặc gợi ý môn | **Computer Science** – nối đăng ký với lớp mở, học kỳ, bảng điểm và hàng đợi | Kiểm tra sĩ số từng lớp, cờ mở học kỳ, tiên quyết đã đạt và đổi lớp thất bại vẫn giữ chỗ cũ |

## 8. Hồ sơ bàn giao

- [ ] Phiên bản mã nguồn, danh mục, cấu hình, mô hình, lệnh tái lập và mô tả phần cứng.
- [ ] Báo cáo dữ liệu với số người thực tế, số mẫu hợp lệ, kiểm tra chia tập và quyền sử dụng.
- [ ] Bảng kết quả sạch và nhiễu, dự đoán từng câu, chênh lệch P–B1 và phân tích lỗi.
- [ ] Biên bản kiểm thử giao dịch, hội thoại và thời gian phản hồi.
- [ ] Báo cáo, slide, video dự phòng và kịch bản demo 5–7 phút gồm tra cứu, hỏi lại, xem trước, xác nhận và xử lý hết chỗ.
