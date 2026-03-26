@extends('layouts.app')

@section('title', 'Đăng Ký Học Phần')

@section('content')
<div class="row justify-content-center">
    <div class="col-lg-8">

        <div class="d-flex justify-content-between align-items-center mb-3">
            <h4 class="mb-0 fw-bold text-dark">
                <i class="bi bi-journal-plus me-2 text-primary"></i>Đăng Ký Học Phần
            </h4>
            <a href="{{ route('enrollments.index') }}" class="btn btn-outline-secondary btn-sm">
                <i class="bi bi-list-ul me-1"></i>Danh sách đăng ký
            </a>
        </div>

        {{-- Lỗi ngoài giờ hành chính --}}
        @if(session('time_error'))
            <div class="alert alert-danger d-flex align-items-center gap-2">
                <i class="bi bi-clock-fill fs-4"></i>
                <div>
                    <strong>Ngoài giờ đăng ký!</strong><br>
                    {{ session('time_error') }}
                </div>
            </div>
        @endif

        {{-- Kết quả đăng ký từng phần --}}
        @if(session('success_list') && count(session('success_list')) > 0)
            <div class="alert alert-success">
                <i class="bi bi-check-circle-fill me-2"></i>
                <strong>Đăng ký thành công:</strong> {{ implode(', ', session('success_list')) }}
            </div>
        @endif
        @if(session('errors_list') && count(session('errors_list')) > 0)
            <div class="alert alert-warning">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>
                <strong>Một số học phần không được đăng ký:</strong>
                <ul class="mb-0 mt-1">
                    @foreach(session('errors_list') as $err)
                        <li>{!! $err !!}</li>
                    @endforeach
                </ul>
            </div>
        @endif

        {{-- Lỗi validation --}}
        @if($errors->has('course_ids'))
            <div class="alert alert-danger">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>{!! $errors->first('course_ids') !!}
            </div>
        @endif
        @if($errors->has('student_id'))
            <div class="alert alert-danger">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ $errors->first('student_id') }}
            </div>
        @endif

        <div class="card">
            <div class="card-header py-3" style="background:#1a3c5e;">
                <h6 class="mb-0 text-white"><i class="bi bi-pencil-square me-2"></i>Thông tin đăng ký</h6>
            </div>
            <div class="card-body p-4">
                <form method="POST" action="{{ route('enrollments.store') }}" id="enrollForm">
                    @csrf

                    {{-- Chọn sinh viên --}}
                    <div class="mb-4">
                        <label class="form-label fw-semibold">
                            <i class="bi bi-person me-1 text-primary"></i>Sinh viên
                            <span class="text-muted fw-normal small">(để trống = sinh viên đang đăng nhập)</span>
                        </label>
                        <select name="student_id" id="studentSelect" class="form-select">
                            <option value="">-- Sinh viên đang đăng nhập ({{ Auth::user()->name }}) --</option>
                            @foreach($sinhViens as $sv)
                                @php
                                    $khoa = (int) substr($sv->student_code, -2);
                                    $maxCr = (int) floor($khoa / 10) + 15;
                                    $maxCo = ($khoa % 3) + 2;
                                    $usedCr = $sv->courses->sum('credits');
                                @endphp
                                <option value="{{ $sv->id }}"
                                        data-max-credits="{{ $maxCr }}"
                                        data-max-courses="{{ $maxCo }}"
                                        data-used-credits="{{ $usedCr }}"
                                        data-khoa="{{ $khoa }}"
                                        {{ old('student_id') == $sv->id ? 'selected' : '' }}>
                                    {{ $sv->student_code }} — {{ $sv->full_name }}
                                </option>
                            @endforeach
                        </select>
                    </div>

                    {{-- Thông tin giới hạn --}}
                    <div id="limitInfo" class="alert alert-info py-2 mb-3" style="display:none;">
                        <i class="bi bi-info-circle me-1"></i>
                        <span id="limitText"></span>
                    </div>

                    {{-- Giờ đăng ký --}}
                    <div class="alert alert-light border py-2 mb-3">
                        <i class="bi bi-clock me-1 text-primary"></i>
                        <strong>Giờ đăng ký:</strong> 07:00 – 17:00 &nbsp;|&nbsp;
                        <strong>Hiện tại:</strong> <span id="currentTime">{{ now()->format('H:i:s') }}</span>
                    </div>

                    {{-- Chọn học phần --}}
                    <div class="mb-4">
                        <label class="form-label fw-semibold">
                            <i class="bi bi-book me-1 text-primary"></i>Học phần muốn đăng ký
                            <span class="text-danger">*</span>
                            <span class="text-muted fw-normal small" id="selectedCount"></span>
                        </label>
                        <div class="row g-2 mt-1">
                            @foreach($courses as $course)
                                @php
                                    $enrolledCount = $course->enrolledCount();
                                    $full = $enrolledCount >= $course->max_seats;
                                @endphp
                                <div class="col-md-6">
                                    <div class="form-check border rounded p-3 {{ $full ? 'bg-light text-muted' : 'bg-white' }}">
                                        <input class="form-check-input course-cb" type="checkbox"
                                               name="course_ids[]"
                                               value="{{ $course->id }}"
                                               id="course_{{ $course->id }}"
                                               data-credits="{{ $course->credits }}"
                                               {{ $full ? 'disabled' : '' }}
                                               {{ in_array($course->id, old('course_ids', [])) ? 'checked' : '' }}>
                                        <label class="form-check-label w-100" for="course_{{ $course->id }}"
                                               style="{{ !$full ? 'cursor:pointer;' : '' }}">
                                            <div class="d-flex justify-content-between align-items-start">
                                                <div>
                                                    <strong class="d-block">{{ $course->course_name }}</strong>
                                                    <small class="text-muted">{{ $course->course_code }}</small>
                                                </div>
                                                <div class="text-end ms-2">
                                                    <span class="badge {{ $full ? 'bg-danger' : 'bg-success' }} d-block" style="font-size:.75rem;">
                                                        {{ $enrolledCount }}/{{ $course->max_seats }} SV
                                                    </span>
                                                    <span class="badge bg-secondary d-block mt-1" style="font-size:.75rem;">
                                                        {{ $course->credits }} TC
                                                    </span>
                                                </div>
                                            </div>
                                            @if($full)
                                                <small class="text-danger"><i class="bi bi-x-circle me-1"></i>Đã đủ số lượng</small>
                                            @endif
                                        </label>
                                    </div>
                                </div>
                            @endforeach
                        </div>
                    </div>

                    {{-- Tổng tín chỉ sẽ thêm --}}
                    <div id="creditSummary" class="alert alert-secondary py-2 mb-3" style="display:none;">
                        <i class="bi bi-calculator me-1"></i>
                        Tín chỉ đợt này: <strong id="newCreditsVal">0</strong> TC
                    </div>

                    <div class="d-flex gap-2">
                        <button type="submit" class="btn btn-primary px-4 py-2">
                            <i class="bi bi-check-circle me-2"></i>Đăng ký học phần
                        </button>
                        <a href="{{ route('enrollments.index') }}" class="btn btn-outline-secondary px-4 py-2">Hủy</a>
                    </div>
                </form>
            </div>
        </div>

    </div>
</div>
@endsection

@section('scripts')
<script>
    // Cập nhật đồng hồ
    function updateClock() {
        const now = new Date();
        const h = String(now.getHours()).padStart(2,'0');
        const m = String(now.getMinutes()).padStart(2,'0');
        const s = String(now.getSeconds()).padStart(2,'0');
        document.getElementById('currentTime').textContent = `${h}:${m}:${s}`;
    }
    setInterval(updateClock, 1000);

    // Lấy thông tin giới hạn theo sinh viên được chọn
    const studentSelect = document.getElementById('studentSelect');
    const limitInfo     = document.getElementById('limitInfo');
    const limitText     = document.getElementById('limitText');

    function updateLimitInfo() {
        const opt = studentSelect.options[studentSelect.selectedIndex];
        if (opt.value) {
            const maxCr   = opt.dataset.maxCredits;
            const maxCo   = opt.dataset.maxCourses;
            const usedCr  = opt.dataset.usedCredits;
            const khoa    = opt.dataset.khoa;
            limitText.innerHTML =
                `<strong>Sinh viên khóa ${khoa}:</strong> ` +
                `Giới hạn tín chỉ tối đa = ${maxCr} TC (đã đăng ký ${usedCr} TC, còn ${maxCr - usedCr} TC) &nbsp;|&nbsp; ` +
                `Giới hạn môn/lần = ${maxCo} môn`;
            limitInfo.style.display = '';
        } else {
            limitInfo.style.display = 'none';
        }
    }

    studentSelect.addEventListener('change', updateLimitInfo);
    updateLimitInfo();

    // Đếm số môn và tín chỉ đã chọn
    const checkboxes     = document.querySelectorAll('.course-cb');
    const selectedCount  = document.getElementById('selectedCount');
    const creditSummary  = document.getElementById('creditSummary');
    const newCreditsVal  = document.getElementById('newCreditsVal');

    function updateSelection() {
        const checked  = [...checkboxes].filter(cb => cb.checked);
        const count    = checked.length;
        const credits  = checked.reduce((sum, cb) => sum + parseInt(cb.dataset.credits), 0);
        selectedCount.textContent = count > 0 ? `(đã chọn ${count} môn, ${credits} TC)` : '';
        if (count > 0) {
            newCreditsVal.textContent = credits;
            creditSummary.style.display = '';
        } else {
            creditSummary.style.display = 'none';
        }
    }

    checkboxes.forEach(cb => cb.addEventListener('change', updateSelection));
    updateSelection();
</script>
@endsection
