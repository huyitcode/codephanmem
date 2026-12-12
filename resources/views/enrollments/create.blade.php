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
                <strong>Không thể đăng ký gói học phần:</strong>
                <ul class="mb-0 mt-1">
                    @foreach(session('errors_list') as $err)
                        <li>{{ $err }}</li>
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

                    @if($student)
                        <div class="alert alert-info">
                            {{ $student->student_code }} — {{ $student->full_name }}<br>
                            Đã dùng {{ $student->courses->sum('credits') }}/{{ $limits['max_credits'] }} tín chỉ.
                            Tối đa {{ $limits['max_courses_per_reg'] }} môn mỗi lần.
                        </div>
                    @else
                        <div class="alert alert-warning">Tài khoản chưa liên kết hồ sơ sinh viên.</div>
                    @endif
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
                        <button type="submit" @disabled(!$student) class="btn btn-primary px-4 py-2">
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
