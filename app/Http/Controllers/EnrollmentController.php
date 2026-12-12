<?php

namespace App\Http\Controllers;

use App\Models\Course;
use App\Services\EnrollmentService;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class EnrollmentController extends Controller
{
    public function __construct(private readonly EnrollmentService $enrollmentService)
    {
    }

    public function index()
    {
        $sinhViens = Auth::user()->sinhVien()->with('courses')->get();
        return view('enrollments.index', compact('sinhViens'));
    }

    public function create()
    {
        $student = Auth::user()->sinhVien;
        $limits = $student ? $this->enrollmentService->getLimitsForStudent($student) : null;
        $courses   = Course::withCount('enrollments')->orderBy('course_code')->get();
        return view('enrollments.create', compact('student', 'limits', 'courses'));
    }

    public function store(Request $request)
    {
        $request->validate([
            'course_ids'   => ['required', 'array', 'min:1'],
            'course_ids.*' => ['exists:courses,id'],
        ], [
            'course_ids.required' => 'Vui lòng chọn ít nhất một học phần.',
            'course_ids.min'      => 'Vui lòng chọn ít nhất một học phần.',
        ]);

        $sinhVien = Auth::user()->sinhVien;
        if (!$sinhVien) {
            return back()->withErrors(['student_id' => 'Tài khoản chưa liên kết hồ sơ sinh viên.']);
        }
        abort_if($request->filled('student_id') && $request->input('student_id') !== $sinhVien->id
            && $request->input('student_id') !== (string) $sinhVien->id, 403);

        $result = $this->enrollmentService->registerAllOrNothing($sinhVien, $request->course_ids);

        if (!$result['ok']) {
            return back()
                ->withInput()
                ->with('errors_list', $result['errors']);
        }

        return redirect()->route('enrollments.index')
                         ->with('success', 'Đăng ký thành công ' . count($result['enrolled']) . ' học phần cho sinh viên ' . $sinhVien->full_name . '.');
    }
}
