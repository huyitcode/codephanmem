# Trợ lý đăng ký học phần bằng giọng nói tiếng Việt

Sinh viên có thể hỏi số chỗ còn lại, xem môn đã đăng ký và đăng ký nhiều học phần bằng giọng nói hoặc văn bản. Trợ lý hiển thị các môn đã hiểu để sinh viên kiểm tra trước khi xác nhận. Giao diện chọn môn thủ công vẫn dùng được khi dịch vụ AI tắt.

Đây là bản demo phục vụ nghiên cứu khoa học sinh viên. Danh mục gồm 32 học phần mẫu. Giờ đăng ký và giới hạn tín chỉ là quy tắc mô phỏng.

[Khởi chạy](#khởi-chạy) · [Cài lần đầu](#cài-lần-đầu) · [Hướng dẫn sử dụng](#hướng-dẫn-sử-dụng) · [Xử lý sự cố](#xử-lý-sự-cố) · [Thực nghiệm](#thực-nghiệm) · [Kiểm thử](#kiểm-thử)

## Khởi chạy

Nếu vừa tải mã nguồn, hãy [cài lần đầu](#cài-lần-đầu) trước. Nếu đã cài, mở hai cửa sổ PowerShell tại thư mục chứa `artisan` và `ai_service`. Trên máy hiện tại, có thể dùng lệnh sau trong mỗi cửa sổ.

```powershell
Set-Location -LiteralPath 'E:\dự án khoa học\codephanmem'
```

**Cửa sổ 1** chạy dịch vụ AI cho cả văn bản và giọng nói.

```powershell
.\ai_service\.venv\Scripts\python.exe -m uvicorn ai_service.app.main:app --host 127.0.0.1 --port 8001
```

Mở [trang kiểm tra AI](http://127.0.0.1:8001/health). Nếu thấy `"status":"ok"` và `"courses_count":32` thì API đã nạp danh mục. Whisper chỉ được nạp khi gửi âm thanh lần đầu.

**Cửa sổ 2** chạy ứng dụng web. Chỉ cần cửa sổ này nếu dùng form thủ công.

```powershell
php artisan serve --host=127.0.0.1 --port=8000
```

Mở [trang đăng nhập](http://127.0.0.1:8000/login), dùng email **`sinhvien@example.com`** và mật khẩu **`12345678`** của tài khoản demo do seeder tạo. Chọn **Trợ lý giọng nói** và thử hỏi “Tôi đã đăng ký những môn nào?” ngay cả khi ngoài giờ đăng ký.

Giữ hai cửa sổ mở trong lúc dùng. Nhấn `Ctrl+C` ở từng cửa sổ để dừng. Lần sau chỉ cần lặp lại phần này.

## Cài lần đầu

Hướng dẫn dùng Windows PowerShell, PHP 8.2 trở lên với `pdo_sqlite`, Composer và Python 3.11 hoặc 3.12. Chạy các lệnh từ thư mục gốc dự án. Giao diện Blade dùng Bootstrap qua CDN nên cần mạng để tải kiểu hiển thị và biểu tượng.

### Chuẩn bị Laravel và SQLite

```powershell
php -v
php -m | Select-String 'pdo_sqlite|mbstring'
composer --version
python --version
composer install
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    php artisan key:generate
}
```

Với dự án đã có `.env`, kiểm tra `APP_KEY` và chỉ chạy `php artisan key:generate` khi khóa còn trống. Trước khi tạo bảng, kiểm tra `DB_CONNECTION=sqlite` và để `DB_DATABASE` không khai báo để dùng tệp mặc định. Nếu đã cấu hình cơ sở dữ liệu riêng, hãy kiểm tra đúng nơi lưu dữ liệu demo trước khi chạy migrate và seed.

```powershell
if (-not (Test-Path database\database.sqlite)) {
    New-Item -ItemType File -Path database\database.sqlite
}
php artisan config:clear
php artisan migrate
php artisan db:seed
```

Seeder tạo tài khoản demo, hồ sơ sinh viên và danh mục từ [catalog_v1.json](research/catalog_v1.json). Các lệnh trên giữ nguyên tệp SQLite đã có.

### Chuẩn bị dịch vụ AI

```powershell
python -m venv ai_service\.venv
.\ai_service\.venv\Scripts\python.exe -m pip install -r ai_service\requirements.txt
```

Để dùng micro và công cụ thu âm, cài thêm bộ nhận dạng và giải mã âm thanh.

```powershell
.\ai_service\.venv\Scripts\python.exe -m pip install faster-whisper
```

Nếu cần thử riêng API đọc văn bản `/v1/tts`, cài thêm `gTTS` trong cùng môi trường. Giao diện trợ lý hiện trả lời bằng chữ. Quay lại [khởi chạy](#khởi-chạy) để mở ứng dụng.

## Hướng dẫn sử dụng

### Đăng ký bằng văn bản

1. Sau khi đăng nhập, chọn [Trợ lý giọng nói](http://127.0.0.1:8000/assistant). Giữ chế độ **P+Hybrid** mặc định trên giao diện.
2. Nhập “Đăng ký cho tôi Cơ sở dữ liệu và Mạng máy tính” rồi bấm **Gửi**.
3. Nếu trợ lý hỏi lại, chọn đúng môn trong danh sách gợi ý hoặc nhập rõ mã môn. Sau tối đa hai lượt hỏi lại, trợ lý sẽ đề nghị dùng form thường nếu vẫn chưa xác định được môn.
4. Khi đủ điều kiện, bản xem trước sẽ có **INT201 – Cơ sở dữ liệu** và **INT401 – Mạng máy tính**, tổng cộng **6 tín chỉ**. Kiểm tra tên, mã và tổng tín chỉ sau đăng ký.
5. Bấm **Xác nhận đăng ký** trong vòng 5 phút. Nếu cần sửa, bấm **Hủy** rồi gửi lại yêu cầu. Muốn thử mà không ghi đăng ký, dừng ở bước **Hủy**.
6. Khi có thông báo thành công, mở [Danh sách](http://127.0.0.1:8000/enrollments) và tìm mã sinh viên `SV202667`, hoặc hỏi “Tôi đã đăng ký những môn nào?”.

**Bản xem trước không giữ chỗ.** Laravel kiểm tra lại khi xác nhận. Nếu một môn đã hết chỗ, trùng lịch hoặc vi phạm điều kiện, cả gói sẽ bị từ chối. Nút **Hủy** chỉ hủy bản xem trước. Nút **Làm mới** đặt lại ngữ cảnh hỏi đáp.

### Đăng ký bằng giọng nói

1. Trên trang trợ lý, bấm **Bắt đầu nói** và cho phép trình duyệt dùng micro.
2. Nói “Mạng máy tính còn chỗ không?” rồi bấm **Dừng ghi**. Trình duyệt tự dừng sau 15 giây.
3. Nghe lại và bấm **Gửi đoạn ghi âm**. Lần đầu có thể mất thêm thời gian để tải mô hình Whisper.
4. Đọc dòng **Bản chép**. Nếu có lỗi, nhập lại câu đúng vào ô văn bản và bấm **Gửi**. Nếu đã có bản xem trước sai, hãy hủy bản đó trước.
5. Thử nói “Đăng ký i en tê hai không một”. Kiểm tra mã `INT201` rồi xác nhận bằng nút bấm như khi nhập chữ.

### Những câu có thể thử

| Câu nhập hoặc nói | Kết quả mong đợi |
|---|---|
| Mạng máy tính còn chỗ không? | Số chỗ còn lại của INT401 |
| Tôi đã đăng ký những môn nào? | Danh sách môn của tài khoản hiện tại và tổng tín chỉ nếu có |
| Tôi được đăng ký tối đa bao nhiêu tín chỉ? | Hạn mức, số tín chỉ còn lại và giới hạn số môn mỗi lần |
| Mấy giờ thì hệ thống cho đăng ký? | Khung giờ và trạng thái mở cổng |
| Đăng ký mã XYZ999 | Yêu cầu làm rõ vì mã ngoài danh mục |

### Đăng ký bằng form thường

Trong giờ mở cổng, chọn [Đăng ký học phần](http://127.0.0.1:8000/enrollments/create). Kiểm tra hồ sơ của bạn, tích các môn còn chỗ, kiểm tra tổng tín chỉ rồi bấm **Đăng ký học phần**. Form gửi đăng ký ngay khi bấm, không có bước xem trước 5 phút.

Danh sách và form chỉ hiển thị hồ sơ liên kết với tài khoản hiện tại.

## Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Không đăng nhập được bằng tài khoản demo | Kiểm tra cơ sở dữ liệu đang dùng và chạy `php artisan db:seed` nếu chưa tạo dữ liệu mẫu. Seeder giữ mật khẩu của tài khoản đã tồn tại. |
| Laravel báo thiếu bảng hoặc thiếu trình điều khiển SQLite | Dùng `php --ini` để tìm cấu hình PHP dòng lệnh, kiểm tra `pdo_sqlite` rồi chạy `php artisan migrate`. |
| Trợ lý báo không kết nối được AI | Mở [health](http://127.0.0.1:8001/health), kiểm tra cửa sổ 1 và giá trị `AI_SERVICE_URL=http://127.0.0.1:8001` trong cấu hình Laravel. |
| Gửi chữ được nhưng ghi âm lỗi | Kiểm tra quyền micro trên trang localhost hoặc HTTPS, kiểm tra đã cài `faster-whisper` đúng môi trường và xem tiến trình tải mô hình ở cửa sổ 1. |
| Bản xem trước hết hạn hoặc chỗ vừa hết | Gửi lại câu hỏi kiểm tra chỗ, sau đó tạo bản xem trước mới. |
| Không mở được form ngoài giờ | Mặc định hệ thống cho đăng ký từ 07:00 đến trước 17:00 theo giờ Việt Nam. Vẫn có thể dùng trợ lý để tra cứu. |

Để demo ngoài giờ, tạm đặt hai dòng sau trong `.env` của máy cục bộ.

```dotenv
REGISTRATION_START_HOUR=0
REGISTRATION_END_HOUR=24
```

Chạy `php artisan config:clear` rồi khởi động lại Laravel. Kiểm tra **Trạng thái giờ mở** trên trang trợ lý. Sau khi thử, khôi phục giá trị cũ và làm mới cấu hình lần nữa.

## Thực nghiệm

Xem [lộ trình 12 tuần về Computer Science, Data Science và AI & Machine Learning](docs/Lo_trinh_NCKH_CS_DS_AI_ML.md) để theo dõi công việc, tiêu chí kiểm chứng và các mốc bàn giao.

Đề tài đánh giá khả năng hiểu đúng ý định và toàn bộ tập mã môn sau nhận dạng giọng nói. So sánh chính là **P với B1** trên cùng bản chép ASR. Xem [kế hoạch nghiên cứu](Ke_hoach_NCKH_Tro_ly_dang_ky_hoc_phan_giong_noi.md) và [mẫu báo cáo](docs/Bao_cao_NCKH_Template.md).

### Thu âm và gán nhãn

1. Khi FastAPI đang chạy, mở [công cụ thu âm](http://127.0.0.1:8001/recorder). Trang này dùng để tạo dữ liệu nghiên cứu, tách biệt với trang đăng ký.
2. Chọn mã người nói từ `spk001` đến `spk030`. Mỗi người có 24 tình huống. Chỉ thu sau khi người tham gia đồng ý.
3. Xem [quy trình pilot và phiếu đồng ý](docs/Pilot_va_kiem_chung.md). Tích xác nhận đồng ý, đọc gợi ý, bấm **Bắt đầu thu**, diễn đạt bằng lời của mình, bấm **Dừng** và nghe lại.
4. Chép nguyên lời, chọn ý định, điền mã môn cách nhau bằng dấu phẩy, trạng thái và hành vi. Bấm **Lưu bản thu chờ duyệt**. Nghe lại tệp đã lưu rồi bấm **Duyệt nhãn bản đã lưu** sau khi kiểm tra. Thu lại sẽ thay thế tệp và đưa nhãn về trạng thái chờ duyệt.
5. WAV 16 kHz mono nằm trong `research/audio/study/`. Nhãn nằm trong `research/private/recordings.jsonl`. Dùng một tiến trình FastAPI trên máy thu riêng, chỉ mở cho người thực hiện nghiên cứu. Các API thu và nghe lại không yêu cầu đăng nhập.

Kế hoạch có 720 lượt dự kiến, gồm 384 lượt train, 144 lượt dev và 192 lượt test. Tệp `dataset_with_asr.jsonl` đi kèm chỉ có một mẫu giọng tổng hợp để minh họa. Không dùng mẫu đó để báo cáo kết quả trên người nói thật.

### Chạy thử bằng văn bản

Các lệnh dưới đây dùng cùng một cửa sổ PowerShell tại thư mục gốc. Bộ `pilot_smoke_text` giúp kiểm tra mã thực nghiệm khi chưa có bản ghi âm.

```powershell
$pythonAI = '.\ai_service\.venv\Scripts\python.exe'
& $pythonAI -X utf8 research/scripts/validate_manifest.py research/manifests/pilot_smoke_text.jsonl
& $pythonAI research/scripts/run_experiments.py research/manifests/pilot_smoke_text.jsonl --smoke-text --split test
```

### Chạy trên dữ liệu đã thu

Xuất các mẫu đã duyệt vào tệp mới. Chọn tên mới cho mỗi lần xuất và lưu riêng từng đợt để có thể đối chiếu. Dừng nếu bước kiểm tra báo lỗi.

```powershell
$pythonAI = '.\ai_service\.venv\Scripts\python.exe'
$recordings = 'research/private/approved_v1.jsonl'
$asrOutput = 'research/private/asr_v1.jsonl'
& $pythonAI -X utf8 research/scripts/export_reviewed.py $recordings
& $pythonAI -X utf8 research/scripts/validate_manifest.py $recordings --collected
& $pythonAI -X utf8 research/scripts/transcribe_dataset.py $recordings $asrOutput base
```

Bản chép ASR rỗng được tính là lỗi. Thiếu trường ASR sẽ dừng đánh giá. Chỉ T0 dùng bản chép chuẩn để suy luận trong thí nghiệm giọng nói.

Khi có đủ các lớp ý định trong train và có dữ liệu dev, test độc lập, chạy tiếp trong cùng cửa sổ.

```powershell
& $pythonAI -X utf8 research/scripts/train_intent_model.py $asrOutput
& $pythonAI research/scripts/run_experiments.py $asrOutput --model research/results/intent_model.joblib --split dev --output research/results/dev_v1
```

Lệnh huấn luyện lưu mô hình vào `research/results/intent_model.joblib`. Khởi động lại FastAPI để nạp mô hình. Script đánh giá nạp lại mô hình đã lưu. Kết quả gồm `metrics.json` và `predictions.jsonl`. Sau khi khóa cấu hình, đổi `--split dev` thành `--split test` và chọn thư mục đầu ra mới. Đánh giá bản nhiễu riêng, chạy ASR lại trên âm thanh nhiễu.

| Cấu hình | Cách tìm học phần |
|---|---|
| B0 | Khớp chính xác mã, tên hoặc bí danh |
| B1 | Thêm so khớp gần đúng theo ngưỡng |
| P | Bổ sung chuẩn hóa cách đọc mã và hỏi lại khi hai ứng viên có điểm quá gần nhau |
| P+Hybrid | Kết hợp thêm ngữ âm tiếng Việt và TF-IDF ký tự |
| P-N | Bỏ chuẩn hóa mã khỏi P |
| P-M | Bỏ kiểm tra chênh lệch điểm khỏi P |

Giao diện cho chọn P+Hybrid, P và B1. [Cấu hình thực nghiệm](research/configs/experiments.json) chạy cả sáu phương án. Chỉ số `semantic_em` đo tỷ lệ đúng ý định và đúng toàn bộ tập môn mà không hỏi lại trên các câu có môn xác định rõ. Chênh lệch P với B1 được ước lượng bằng 2.000 lần lấy mẫu lại theo người nói.

## Kiểm thử

Chạy tại thư mục gốc. PHPUnit dùng SQLite trong bộ nhớ theo [phpunit.xml](phpunit.xml).

```powershell
.\ai_service\.venv\Scripts\python.exe -m unittest discover -s ai_service/tests -v
php vendor/bin/phpunit
```

Trên Windows có MySQL Server 8.0 và PHP pdo_mysql, chạy `& .\ai_service\.venv\Scripts\python.exe research/scripts/mysql_race.py` để kiểm thử hai tiến trình trên máy chủ tạm riêng. Có thể đặt `MYSQL_BIN` trỏ đến thư mục chứa mysqld.exe và mysqladmin.exe.

## Cấu trúc dự án

| Thành phần | Vai trò |
|---|---|
| [Giao diện trợ lý](resources/views/assistant/index.blade.php) | Thu âm, hiển thị bản chép, ứng viên và bản xem trước |
| [AssistantController](app/Http/Controllers/AssistantController.php) | Quản lý hội thoại, gọi FastAPI, kiểm tra chủ sở hữu và hạn xác nhận |
| [EnrollmentService](app/Services/EnrollmentService.php) | Kiểm tra điều kiện và lưu cả gói trong một giao dịch dùng chung với form |
| [Cấu hình đăng ký](config/registration.php) | Khung giờ, giới hạn, thời hạn xem trước và kết nối AI |
| [FastAPI](ai_service/app/main.py) | Nhận dạng tiếng Việt, phân loại sáu ý định và [ánh xạ học phần](ai_service/app/course_resolver.py) |
| [Công cụ nghiên cứu](research/scripts/) | Thu thập, tạo nhiễu, huấn luyện và đánh giá |

Luồng đăng ký hiện lưu theo học phần. Học kỳ, lớp mở, hàng đợi, đổi môn và gợi ý lộ trình mới được triển khai một phần. Xem [kế hoạch giai đoạn 2](docs/Ke_hoach_mo_rong_Giai_doan_2.md) để biết phạm vi mở rộng.

[Docker Compose](docker-compose.yml) có cấu hình MySQL, Redis, Laravel và FastAPI. Nếu thử bằng `docker compose up --build`, cần chuẩn bị `.env`, thư mục `vendor/`, trình điều khiển `pdo_mysql` trong container web và chạy migrate, seed cho MySQL. Cấu hình hiện tại chưa tự thực hiện các bước này.
