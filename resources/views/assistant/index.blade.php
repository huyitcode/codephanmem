@extends('layouts.app')

@section('title', 'Trợ Lý Học Vụ Tiếng Việt')

@section('content')
<div class="row g-4">
    <div class="col-lg-8">
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h4 class="mb-0 fw-bold text-dark">
                <i class="bi bi-mic-fill me-2 text-primary"></i>Trợ Lý Đăng Ký Học Phần
            </h4>
            <div class="d-flex gap-2">
                <a href="{{ route('enrollments.create') }}" class="btn btn-outline-primary btn-sm">
                    <i class="bi bi-ui-checks me-1"></i>Form đăng ký thường
                </a>
                <a href="{{ route('enrollments.index') }}" class="btn btn-outline-secondary btn-sm">
                    <i class="bi bi-list-ul me-1"></i>Danh sách
                </a>
            </div>
        </div>

        <div class="card">
            <div class="card-header py-3 d-flex justify-content-between align-items-center" style="background:#1a3c5e;">
                <h6 class="mb-0 text-white">
                    <i class="bi bi-chat-dots me-2"></i>Hội thoại trợ lý (Giọng nói &amp; Văn bản)
                </h6>
                <div class="d-flex align-items-center gap-2">
                    <select id="modeSelect" class="form-select form-select-sm" style="width:auto;" title="Chế độ đối chứng NCKH">
                        <option value="P+Hybrid" selected>P+Hybrid (Đề xuất)</option>
                        <option value="P">P (Chuẩn hóa + Mơ hồ)</option>
                        <option value="B1">B1 (Đối chứng Fuzzy)</option>
                    </select>
                    <button type="button" id="resetBtn" class="btn btn-sm btn-outline-light">
                        <i class="bi bi-arrow-counterclockwise me-1"></i>Làm mới
                    </button>
                </div>
            </div>
            <div class="card-body p-4">
                <div id="chatLog" aria-live="polite" role="log" class="border rounded p-3 mb-3 bg-light" style="min-height:240px; max-height:420px; overflow-y:auto;">
                    <div class="text-muted small">
                        <i class="bi bi-info-circle me-1"></i>
                        Ví dụ: <em>"Đăng ký cho tôi Cơ sở dữ liệu và Mạng máy tính"</em>,
                        <em>"Mạng máy tính còn chỗ không?"</em>,
                        <em>"Tôi đã đăng ký những môn nào?"</em>
                    </div>
                </div>

                {{-- Khu vực ứng viên làm rõ --}}
                <div id="clarifyBox" class="alert alert-warning d-none mb-3">
                    <div class="fw-semibold mb-2"><i class="bi bi-question-circle me-1"></i>Chọn học phần bạn muốn:</div>
                    <div id="candidateButtons" class="d-flex flex-wrap gap-2"></div>
                </div>

                {{-- Khu vực bản xem trước đăng ký --}}
                <div id="previewBox" class="card border-primary d-none mb-3">
                    <div class="card-header bg-primary text-white py-2">
                        <i class="bi bi-clipboard-check me-1"></i>Bản xem trước đăng ký (hiệu lực 5 phút)
                    </div>
                    <div class="card-body">
                        <ul id="previewCourses" class="mb-2"></ul>
                        <p class="mb-3 small text-secondary" id="previewCredits"></p>
                        <div class="d-flex gap-2">
                            <button type="button" id="confirmBtn" class="btn btn-success">
                                <i class="bi bi-check2-circle me-1"></i>Xác nhận đăng ký
                            </button>
                            <button type="button" id="cancelPreviewBtn" class="btn btn-outline-secondary">Hủy</button>
                        </div>
                    </div>
                </div>

                {{-- Điều khiển ghi âm & Accessibility --}}
                <div class="border rounded p-3 mb-3 bg-white">
                    <div class="d-flex flex-wrap align-items-center justify-content-between gap-2">
                        <div class="d-flex flex-wrap align-items-center gap-2">
                            <button type="button" id="recordBtn" class="btn btn-danger" aria-label="Bắt đầu thu âm bằng giọng nói">
                                <i class="bi bi-mic-fill me-1"></i>Bắt đầu nói (Space)
                            </button>
                            <button type="button" id="stopBtn" class="btn btn-secondary d-none" aria-label="Dừng thu âm">
                                <i class="bi bi-stop-fill me-1"></i>Dừng ghi
                            </button>
                            <span id="recordStatus" class="small text-muted">Sẵn sàng ghi âm (tối đa 15 giây)</span>
                        </div>
                        <div class="form-check form-switch mb-0">
                            <input class="form-check-input" type="checkbox" id="ttsToggle">
                            <label class="form-check-label small" for="ttsToggle">Đọc phản hồi (TTS)</label>
                        </div>
                    </div>
                    <div id="audioPreviewWrap" class="mt-2 d-none">
                        <audio id="audioPlayback" controls class="w-100" style="height:36px;"></audio>
                        <button type="button" id="sendAudioBtn" class="btn btn-primary btn-sm mt-2">
                            <i class="bi bi-send me-1"></i>Gửi đoạn ghi âm
                        </button>
                    </div>
                </div>

                {{-- Nhập văn bản / sửa bản chép --}}
                <form id="textForm" class="d-flex gap-2">
                    <input type="text" id="textInput" class="form-control"
                           placeholder="Nhập yêu cầu hoặc chỉnh sửa bản chép trước khi gửi...">
                    <button type="submit" id="sendTextBtn" class="btn btn-primary px-4">
                        <i class="bi bi-send-fill me-1"></i>Gửi
                    </button>
                </form>
            </div>
        </div>
    </div>

    <div class="col-lg-4">
        <div class="card mb-3">
            <div class="card-header py-2" style="background:#1a3c5e;">
                <h6 class="mb-0 text-white"><i class="bi bi-person-badge me-2"></i>Thông tin sinh viên</h6>
            </div>
            <div class="card-body small">
                @if($sinhVien)
                    <div><strong>Họ tên:</strong> {{ $sinhVien->full_name }}</div>
                    <div><strong>MSSV:</strong> {{ $sinhVien->student_code }}</div>
                    @if($limits)
                        <div class="mt-2"><strong>Giới hạn tín chỉ:</strong> {{ $limits['max_credits'] }} TC</div>
                        <div><strong>Tối đa mỗi lần:</strong> {{ $limits['max_courses_per_reg'] }} học phần</div>
                    @endif
                @else
                    <div class="text-danger">Tài khoản chưa liên kết hồ sơ sinh viên.</div>
                @endif
                <hr>
                <div>
                    <strong>Trạng thái giờ mở:</strong>
                    <span class="badge {{ $window['allowed'] ? 'bg-success' : 'bg-danger' }}">
                        {{ $window['allowed'] ? 'Đang mở' : 'Ngoài giờ' }}
                    </span>
                    <div class="text-muted mt-1">{{ $window['start_label'] }} – {{ $window['end_label'] }} ({{ $window['timezone'] }})</div>
                </div>
            </div>
        </div>

        <div class="card">
            <div class="card-header py-2" style="background:#1a3c5e;">
                <h6 class="mb-0 text-white"><i class="bi bi-book me-2"></i>Danh mục học phần ({{ $courses->count() }})</h6>
            </div>
            <div class="card-body p-2" style="max-height:360px; overflow-y:auto;">
                <ul class="list-group list-group-flush small">
                    @foreach($courses as $c)
                        <li class="list-group-item d-flex justify-content-between align-items-center py-1">
                            <div>
                                <strong>{{ $c->course_code }}</strong> — {{ $c->course_name }}
                            </div>
                            <span class="badge bg-secondary">{{ $c->credits }} TC</span>
                        </li>
                    @endforeach
                </ul>
            </div>
        </div>
    </div>
</div>
@endsection

@section('scripts')
<script>
(() => {
    const csrf = '{{ csrf_token() }}';
    const chatLog = document.getElementById('chatLog');
    const textForm = document.getElementById('textForm');
    const textInput = document.getElementById('textInput');
    const clarifyBox = document.getElementById('clarifyBox');
    const candidateButtons = document.getElementById('candidateButtons');
    const previewBox = document.getElementById('previewBox');
    const previewCourses = document.getElementById('previewCourses');
    const previewCredits = document.getElementById('previewCredits');
    const confirmBtn = document.getElementById('confirmBtn');
    const cancelPreviewBtn = document.getElementById('cancelPreviewBtn');
    const resetBtn = document.getElementById('resetBtn');

    const recordBtn = document.getElementById('recordBtn');
    const stopBtn = document.getElementById('stopBtn');
    const recordStatus = document.getElementById('recordStatus');
    const audioPreviewWrap = document.getElementById('audioPreviewWrap');
    const audioPlayback = document.getElementById('audioPlayback');
    const sendAudioBtn = document.getElementById('sendAudioBtn');

    let currentActionId = null;
    let lastAsrTranscript = null;
    let mediaRecorder = null;
    let audioChunks = [];
    let recordedBlob = null;
    let recordTimer = null;

    function appendMessage(role, text, extraHtml = '') {
        const div = document.createElement('div');
        div.className = `mb-2 p-2 rounded ${role === 'user' ? 'bg-primary text-white ms-4' : 'bg-white border me-4'}`;
        const label = role === 'user' ? 'Bạn' : 'Trợ lý';
        div.innerHTML = `<div class="fw-semibold small">${label}</div><div>${escapeHtml(text)}</div>${extraHtml}`;
        chatLog.appendChild(div);
        chatLog.scrollTop = chatLog.scrollHeight;
    }

    function escapeHtml(str) {
        return String(str ?? '').replace(/[&<>"']/g, s => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[s]));
    }

    function hidePanels() {
        clarifyBox.classList.add('d-none');
        candidateButtons.innerHTML = '';
        previewBox.classList.add('d-none');
        currentActionId = null;
    }

    function handleResponse(data) {
        hidePanels();
        if (data.transcript_raw && !textInput.value) {
            textInput.value = data.transcript_raw;
            lastAsrTranscript = data.transcript_raw;
        }
        let extra = '';
        if (data.transcript_raw) {
            extra += `<div class="small text-muted mt-1">Bản chép: <em>${escapeHtml(data.transcript_raw)}</em></div>`;
        }
        if (Array.isArray(data.citations) && data.citations.length > 0) {
            const cits = data.citations.map(c => `<span class="badge bg-info text-dark me-1">${escapeHtml(c.source)}</span>`).join('');
            extra += `<div class="small mt-1">Nguồn quy chế: ${cits}</div>`;
        }
        if (data.fallback_url) {
            extra += `<div class="mt-1"><a href="${data.fallback_url}" class="btn btn-sm btn-outline-primary">Mở form đăng ký thường</a></div>`;
        }
        appendMessage('assistant', data.reply || 'Không có phản hồi.', extra);

        const ttsToggle = document.getElementById('ttsToggle');
        if (ttsToggle && ttsToggle.checked && data.reply) {
            playTts(data.reply);
        }

        if (data.state === 'clarifying' && Array.isArray(data.candidates) && data.candidates.length > 0) {
            clarifyBox.classList.remove('d-none');
            data.candidates.forEach(c => {
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'btn btn-sm btn-outline-dark';
                btn.textContent = `${c.course_code} — ${c.course_name} (${c.credits ?? ''} TC)`;
                btn.onclick = () => sendMessage({ selected_course_code: c.course_code, text: c.course_name });
                candidateButtons.appendChild(btn);
            });
        }

        if (data.state === 'preview_ready' && data.preview) {
            currentActionId = data.action_request_id;
            previewCourses.innerHTML = '';
            data.preview.courses.forEach(c => {
                const li = document.createElement('li');
                li.textContent = `${c.course_code} — ${c.course_name} (${c.credits} TC)`;
                previewCourses.appendChild(li);
            });
            previewCredits.textContent =
                `Thêm: ${data.preview.new_credits} TC | Hiện có: ${data.preview.current_credits} TC | Sau đăng ký: ${data.preview.total_after}/${data.preview.max_credits} TC`;
            previewBox.classList.remove('d-none');
        }
    }

    async function sendMessage(payload) {
        const formData = new FormData();
        formData.append('_token', csrf);
        const modeSelect = document.getElementById('modeSelect');
        if (modeSelect && modeSelect.value) formData.append('mode', modeSelect.value);
        if (payload.text) formData.append('text', payload.text);
        if (payload.selected_course_code) formData.append('selected_course_code', payload.selected_course_code);
        if (payload.audio) formData.append('audio', payload.audio, 'recording.webm');

        try {
            const res = await fetch('{{ route("assistant.message") }}', {
                method: 'POST',
                headers: { 'Accept': 'application/json' },
                body: formData,
            });
            const data = await res.json();
            handleResponse(data);
        } catch (err) {
            appendMessage('assistant', 'Lỗi kết nối tới máy chủ Laravel.');
        }
    }

    async function playTts(text) {
        try {
            const res = await fetch('{{ route("assistant.tts") }}', {
                method: 'POST',
                headers: { 'X-CSRF-TOKEN': csrf, 'Content-Type': 'application/json' },
                body: JSON.stringify({ text }),
            });
            if (!res.ok) return;
            const blob = await res.blob();
            new Audio(URL.createObjectURL(blob)).play().catch(() => {});
        } catch {}
    }

    textForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = textInput.value.trim();
        if (!text) return;
        if (lastAsrTranscript && lastAsrTranscript !== text) {
            fetch('{{ route("assistant.correction") }}', {
                method: 'POST',
                headers: { 'X-CSRF-TOKEN': csrf, 'Content-Type': 'application/json' },
                body: JSON.stringify({ transcript_raw: lastAsrTranscript, transcript_corrected: text }),
            }).catch(() => {});
        }
        lastAsrTranscript = null;
        appendMessage('user', text);
        textInput.value = '';
        sendMessage({ text });
    });

    document.addEventListener('keydown', (e) => {
        if (e.code === 'Space' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) {
            e.preventDefault();
            if (mediaRecorder?.state === 'recording') stopBtn.click();
            else recordBtn.click();
        }
    });

    confirmBtn.addEventListener('click', async () => {
        if (!currentActionId) return;
        confirmBtn.disabled = true;
        try {
            const res = await fetch(`/assistant/actions/${currentActionId}/confirm`, {
                method: 'POST',
                headers: { 'X-CSRF-TOKEN': csrf, 'Accept': 'application/json' },
            });
            const data = await res.json();
            hidePanels();
            appendMessage('assistant', data.reply || 'Hoàn tất.');
        } catch (err) {
            appendMessage('assistant', 'Không thể xác nhận đăng ký.');
        } finally {
            confirmBtn.disabled = false;
        }
    });

    cancelPreviewBtn.addEventListener('click', async () => {
        if (!currentActionId) return;
        const response = await fetch(`/assistant/actions/${currentActionId}/cancel`, {
            method: 'POST',
            headers: { 'X-CSRF-TOKEN': csrf, 'Accept': 'application/json' },
        });
        hidePanels();
        appendMessage('assistant', (await response.json()).reply);
    });

    resetBtn.addEventListener('click', async () => {
        await fetch('{{ route("assistant.reset") }}', {
            method: 'POST',
            headers: { 'X-CSRF-TOKEN': csrf, 'Accept': 'application/json' },
        });
        hidePanels();
        appendMessage('assistant', 'Đã đặt lại phiên hội thoại.');
    });

    recordBtn.addEventListener('click', async () => {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            recordStatus.textContent = 'Trình duyệt không hỗ trợ ghi âm. Vui lòng nhập văn bản.';
            return;
        }
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            audioChunks = [];
            recordedBlob = null;
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.ondataavailable = e => { if (e.data.size > 0) audioChunks.push(e.data); };
            mediaRecorder.onstop = () => {
                recordedBlob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' });
                audioPlayback.src = URL.createObjectURL(recordedBlob);
                audioPreviewWrap.classList.remove('d-none');
                stream.getTracks().forEach(t => t.stop());
            };
            mediaRecorder.start();
            recordBtn.classList.add('d-none');
            stopBtn.classList.remove('d-none');
            recordStatus.textContent = 'Đang ghi âm... (tự dừng sau 15 giây)';
            recordTimer = setTimeout(() => { if (mediaRecorder?.state === 'recording') stopBtn.click(); }, 15000);
        } catch (err) {
            recordStatus.textContent = 'Chưa được cấp quyền micro. Bạn vẫn có thể nhập văn bản bên dưới.';
        }
    });

    stopBtn.addEventListener('click', () => {
        clearTimeout(recordTimer);
        if (mediaRecorder && mediaRecorder.state === 'recording') {
            mediaRecorder.stop();
        }
        stopBtn.classList.add('d-none');
        recordBtn.classList.remove('d-none');
        recordStatus.textContent = 'Đã ghi xong. Bạn có thể nghe lại hoặc bấm Gửi đoạn ghi âm.';
    });

    sendAudioBtn.addEventListener('click', () => {
        if (!recordedBlob) return;
        appendMessage('user', '[Đã gửi đoạn ghi âm giọng nói]');
        audioPreviewWrap.classList.add('d-none');
        sendMessage({ audio: recordedBlob });
    });
})();
</script>
@endsection
