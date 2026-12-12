# Thu thử và kiểm chứng trợ lý học vụ

Đợt thử đầu dùng 2–3 người tự nguyện. Dành riêng spk001–spk003 trong nhóm train nếu dự kiến giữ mẫu. Nếu chỉ thử thiết bị, dùng bản sao dự án riêng và không gộp vào tập chính. Không chọn người thuộc dev hoặc test để chỉnh giao diện và câu gợi ý.

## Trước khi ghi âm

Người phụ trách điền các ô còn trống, trao đổi với người tham gia và lưu phiếu riêng khỏi dữ liệu phân tích. Mã người nói giúp tách thông tin liên hệ nhưng giọng nói vẫn có thể nhận diện người nói.

> Tôi được mời thực hiện 24 tình huống đăng ký học phần bằng lời của mình. Nhóm nghiên cứu sử dụng giọng nói, bản chép và nhãn để huấn luyện và đánh giá trợ lý tiếng Việt. Tôi có thể bỏ qua câu hỏi hoặc dừng bất cứ lúc nào. Tôi sẽ dùng tên học phần mẫu và không đọc thông tin cá nhân.
>
> Người phụ trách và cách liên hệ ______<br>
> Người được truy cập dữ liệu ______<br>
> Nơi lưu và ngày xóa dữ liệu ______<br>
> Cách yêu cầu rút dữ liệu và hạn xử lý ______<br>
> Mã người tham gia ______ Ngày ______
>
> - [ ] Tôi đồng ý thu và sử dụng dữ liệu trong nghiên cứu nội bộ.
> - [ ] Tôi đồng ý riêng cho phát đoạn đã chọn tại buổi bảo vệ. Mã đoạn ______
>
> Xác nhận của người tham gia ______

Không dùng bản thu để công bố công khai theo phiếu này. Hộp xác nhận trên trang thu chỉ ghi nhận việc người vận hành đã có đồng ý. Dùng thư mục lưu trữ được giới hạn quyền truy cập, không đưa dữ liệu riêng lên Git.

## Thao tác và nhãn

Mở [hướng dẫn chạy](../README.md#khởi-chạy), sau đó [trang thu](http://127.0.0.1:8001/recorder). Mỗi người dùng một mã xuyên suốt. Ghi âm một câu, nghe lại, chép nguyên văn, lưu bản chờ duyệt. Nếu cần thu lại, ghi lý do trước khi thay thế. Người kiểm tra nghe lại WAV rồi sửa nhãn và bấm duyệt. Khi đã duyệt, dùng danh sách câu để mở lại từng bản.

| Lời nói ví dụ | Ý định | Mã môn | Trạng thái | Hành vi |
|---|---|---|---|---|
| Đăng ký Cơ sở dữ liệu | register_courses | INT201 | resolved | preview |
| Đăng ký INT201 và môn lập trình | register_courses | INT201 | ambiguous | clarify |
| Đăng ký giúp mình | register_courses | trống | missing | clarify |
| XYZ999 còn chỗ không | check_availability | trống | unknown_course | clarify |
| Đừng đăng ký, chỉ xem INT401 còn chỗ không | check_availability | INT401 | resolved | answer |
| Tôi đã đăng ký môn nào | list_my_enrollments | trống | not_applicable | answer |
| Tối đa mấy tín chỉ | ask_credit_limit | trống | not_applicable | answer |
| Mấy giờ mở cổng | ask_registration_window | trống | not_applicable | answer |
| Tìm phòng trọ | out_of_scope | trống | not_applicable | reject |

“trống” nghĩa là để trống ô mã. Chỉ điền các môn đã xác định rõ. Kiểm tra chéo ít nhất 20% mẫu và toàn bộ câu mơ hồ hoặc phủ định. Ghi mã mẫu, nhãn trước và sau, lý do sửa, mã người duyệt và ngày vào nhật ký riêng. Không căn cứ dự đoán của hệ thống để đổi đáp án.

## Nhật ký và quyết định sau pilot

| Mã người | Thiết bị, môi trường | Phút thu | Số đã duyệt / 24 | Số thu lại và lý do | Lỗi chưa xử lý |
|---|---|---:|---:|---|---|
| | | | | | |

- Xuất bằng [hướng dẫn thực nghiệm](../README.md#thực-nghiệm). So sánh số dòng với số bản đã duyệt. Kiểm tra không có người nói hoặc nhóm câu xuất hiện ở hai tập.
- Đo Whisper base và small trên cùng bản thu nếu có đủ tài nguyên. Ghi thời gian nạp lần đầu riêng, WER, CER, thời gian từng câu và tỷ lệ bản chép rỗng. Chọn mô hình trước khi mở test.
- Nếu một mẫu bị mất hoặc sai người nói, tạm dừng thu đại trà và kiểm tra lại quy trình. Ghi phiên bản mã, danh mục và mô hình khi chốt.
- Chỉ sau khi khóa cấu hình mới đánh giá test sạch và nhiễu. Lưu riêng từng thư mục kết quả. Không gộp bản sạch và bản nhiễu thành người nói mới.

## Thử nghiệm sử dụng sau khi khóa

Dùng hồ sơ demo mới cho từng tác vụ. Chuẩn bị sáu tình huống gồm đăng ký tên đầy đủ, đọc mã, đăng ký hai môn, tra cứu chỗ, làm rõ tên mơ hồ và phủ định đăng ký. Với người số lẻ dùng thứ tự B1, P, B1, P, B1, P. Đảo lại với người số chẵn. Đổi thứ tự tình huống theo cặp người tham gia để hạn chế hiệu ứng học.

| Mã người | Mã tác vụ | Chế độ | Mục tiêu đúng | Kết quả quan sát | Thành công | Lượt sửa / hỏi lại | Giây |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Chấm thành công khi kết quả cuối khớp mục tiêu, kể cả việc không ghi dữ liệu trong tác vụ chỉ đọc. Báo cáo theo người tham gia và ghi rõ số phiên thực tế.
