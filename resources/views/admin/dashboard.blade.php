@extends('layouts.app')

@section('title', 'Quản Trị Học Kỳ & Cảnh Báo Sớm')

@section('content')
<div class="d-flex justify-content-between align-items-center mb-3">
    <h4 class="mb-0 fw-bold text-dark">
        <i class="bi bi-speedometer2 me-2 text-primary"></i>Quản Trị Học Vụ &amp; Cảnh Báo Sớm
    </h4>
    <a href="{{ route('enrollments.index') }}" class="btn btn-outline-secondary btn-sm">Quay lại danh sách</a>
</div>

<div class="row g-3 mb-4">
    <div class="col-md-4">
        <div class="card p-3">
            <div class="text-muted small">Số học kỳ</div>
            <div class="fs-3 fw-bold">{{ $semesters->count() }}</div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card p-3">
            <div class="text-muted small">Tổng học phần danh mục</div>
            <div class="fs-3 fw-bold">{{ $courses->count() }}</div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card p-3">
            <div class="text-muted small">Sinh viên đang chờ Waitlist</div>
            <div class="fs-3 fw-bold text-warning">{{ $waitlistCount }}</div>
        </div>
    </div>
</div>

<div class="card mb-4">
    <div class="card-header text-white" style="background:#1a3c5e;">
        <h6 class="mb-0">Tình trạng sĩ số &amp; Cảnh báo tắc nghẽn học phần</h6>
    </div>
    <div class="card-body p-0">
        <table class="table table-hover mb-0 align-middle">
            <thead>
                <tr>
                    <th class="ps-3">Mã môn</th>
                    <th>Tên học phần</th>
                    <th>Ca học</th>
                    <th class="text-center">Sĩ số</th>
                    <th class="text-center">Cảnh báo</th>
                </tr>
            </thead>
            <tbody>
                @foreach($courses as $c)
                    @php
                        $pct = $c->max_seats > 0 ? round($c->enrollments_count / $c->max_seats * 100) : 0;
                    @endphp
                    <tr>
                        <td class="ps-3 fw-semibold">{{ $c->course_code }}</td>
                        <td>{{ $c->course_name }}</td>
                        <td>{{ $c->schedule_slot ?? '—' }}</td>
                        <td class="text-center">{{ $c->enrollments_count }} / {{ $c->max_seats }}</td>
                        <td class="text-center">
                            @if($pct >= 90)
                                <span class="badge bg-danger">Sắp đầy ({{ $pct }}%)</span>
                            @elseif($pct >= 70)
                                <span class="badge bg-warning text-dark">Cao ({{ $pct }}%)</span>
                            @else
                                <span class="badge bg-success">Ổn định ({{ $pct }}%)</span>
                            @endif
                        </td>
                    </tr>
                @endforeach
            </tbody>
        </table>
    </div>
</div>
@endsection
