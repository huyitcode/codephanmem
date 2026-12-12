@extends('layouts.app')

@section('title', 'Danh Sách Đăng Ký Học Phần')

@section('content')
@if(session('success'))
    <div class="alert alert-success">{{ session('success') }}</div>
@endif
@if(session('time_error'))
    <div class="alert alert-danger d-flex align-items-center gap-2 mb-3">
        <i class="bi bi-clock-fill fs-4"></i>
        <div>
            <strong>Ngoài giờ đăng ký!</strong><br>
            {{ session('time_error') }}
        </div>
    </div>
@endif

<div class="d-flex justify-content-between align-items-center mb-3">
    <h4 class="mb-0 fw-bold text-dark">
        <i class="bi bi-list-check me-2 text-primary"></i>Danh Sách Đăng Ký Học Phần
    </h4>
    <div class="d-flex gap-2">
        <a href="{{ route('assistant.show') }}" class="btn btn-outline-primary">
            <i class="bi bi-mic-fill me-1"></i>Trợ lý giọng nói
        </a>
        <a href="{{ route('enrollments.create') }}" class="btn btn-primary">
            <i class="bi bi-plus-circle me-1"></i>Đăng ký học phần
        </a>
    </div>
</div>

<div class="card">
    <div class="card-header py-3" style="background:#1a3c5e;">
        <h6 class="mb-0 text-white">
            <i class="bi bi-table me-2"></i>Tổng hợp đăng ký &mdash;
            <span class="fw-normal opacity-75">{{ $sinhViens->count() }} sinh viên</span>
        </h6>
    </div>

    <div class="card-body p-0">
        @if($sinhViens->isEmpty())
            <div class="text-center py-5 text-muted">
                <i class="bi bi-inbox fs-1"></i>
                <p class="mt-2">Chưa có dữ liệu. <a href="{{ route('enrollments.create') }}">Đăng ký ngay</a></p>
            </div>
        @else
            <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                    <thead>
                        <tr>
                            <th class="ps-4" style="width:50px;">#</th>
                            <th style="width:120px;">Mã SV</th>
                            <th style="width:200px;">Họ và tên</th>
                            <th>Học phần đã đăng ký</th>
                            <th class="text-center" style="width:160px;">Tổng tín chỉ</th>
                        </tr>
                    </thead>
                    <tbody>
                        @foreach($sinhViens as $i => $sv)
                            @php
                                $courses      = $sv->courses;
                                $totalCredits = $courses->sum('credits');
                                $limits = app(\App\Services\EnrollmentService::class)->getLimitsForStudent($sv);
                                $maxCredits = $limits['max_credits'];
                                $maxCourses = $limits['max_courses_per_reg'];
                            @endphp
                            <tr>
                                <td class="ps-4 text-muted">{{ $i + 1 }}</td>
                                <td>
                                    <span class="badge bg-primary px-2 py-1" style="font-size:.85rem;">
                                        {{ $sv->student_code }}
                                    </span>
                                </td>
                                <td>
                                    <div class="fw-semibold">{{ $sv->full_name }}</div>
                                    <small class="text-muted">{{ $sv->email }}</small>
                                    <div class="mt-1">
                                        <small class="text-secondary">
                                            <i class="bi bi-shield-check me-1"></i>
                                            Giới hạn: {{ $maxCredits }} TC &nbsp;|&nbsp; {{ $maxCourses }} môn/lần
                                        </small>
                                    </div>
                                </td>
                                <td>
                                    @if($courses->isEmpty())
                                        <span class="text-muted fst-italic small">
                                            <i class="bi bi-dash-circle me-1"></i>Chưa đăng ký học phần nào
                                        </span>
                                    @else
                                        <div class="d-flex flex-wrap gap-1">
                                            @foreach($courses as $course)
                                                <span class="badge rounded-pill"
                                                      style="background:#1a3c5e; font-size:.75rem;"
                                                      title="{{ $course->course_name }} — {{ $course->credits }} TC — Đăng ký: {{ $course->pivot->registered_at ? \Carbon\Carbon::parse($course->pivot->registered_at)->format('d/m/Y H:i') : '' }}">
                                                    {{ $course->course_code }}
                                                    <span class="opacity-75">{{ $course->credits }}TC</span>
                                                </span>
                                            @endforeach
                                        </div>
                                        <small class="text-muted d-block mt-1">
                                            {{ $courses->count() }} học phần:
                                            {{ $courses->pluck('course_name')->implode(', ') }}
                                        </small>
                                    @endif
                                </td>
                                <td class="text-center">
                                    @if($totalCredits > 0)
                                        @php
                                            $pct = min(100, round($totalCredits / $maxCredits * 100));
                                            $color = $pct >= 90 ? 'danger' : ($pct >= 60 ? 'warning' : 'success');
                                        @endphp
                                        <span class="badge fs-6 px-3 py-2 bg-{{ $color }}">
                                            {{ $totalCredits }} / {{ $maxCredits }} TC
                                        </span>
                                        <div class="progress mt-1" style="height:4px;">
                                            <div class="progress-bar bg-{{ $color }}" style="width:{{ $pct }}%"></div>
                                        </div>
                                    @else
                                        <span class="text-muted">— / {{ $maxCredits }} TC</span>
                                    @endif
                                </td>
                            </tr>
                        @endforeach
                    </tbody>
                    <tfoot class="table-light">
                        <tr>
                            <td colspan="4" class="ps-4 fw-semibold text-end pe-3">
                                Sinh viên đã đăng ký ít nhất 1 học phần:
                            </td>
                            <td class="text-center fw-bold text-primary">
                                {{ $sinhViens->filter(fn($sv) => $sv->courses->isNotEmpty())->count() }}
                                / {{ $sinhViens->count() }}
                            </td>
                        </tr>
                    </tfoot>
                </table>
            </div>
        @endif
    </div>
</div>

<p class="text-muted small mt-2">
    <i class="bi bi-info-circle me-1"></i>
    Di chuột vào badge học phần để xem tên đầy đủ và thời gian đăng ký.
    Thanh màu thể hiện % tín chỉ đã dùng so với giới hạn.
</p>
@endsection
