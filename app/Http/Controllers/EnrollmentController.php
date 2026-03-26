<?php

namespace App\Http\Controllers;

use App\Models\Course;
use App\Models\Enrollment;
use App\Models\SinhVien;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;

class EnrollmentController extends Controller
{
    /**
     * Tính giới hạn tín chỉ tối đa dựa vào MSSV.
     * Khóa = 2 số cuối MSSV, vd: "0170667" → khóa = 67
     * Giới hạn tín chỉ = floor(khóa / 10) + 15
     */
    private function maxCredits(SinhVien $sv): int
    {
        $khoa = (int) substr($sv->student_code, -2);
        return (int) floor($khoa / 10) + 15;
    }

    /**
     * Tính giới hạn số môn tối đa mỗi lần đăng ký.
     * Giới hạn môn = khóa % 3 + 2
     */
    private function maxCoursesPerReg(SinhVien $sv): int
    {
        $khoa = (int) substr($sv->student_code, -2);
        return ($khoa % 3) + 2;
    }

    public function index()
    {
        $sinhViens = SinhVien::with(['courses'])->get();
        return view('enrollments.index', compact('sinhViens'));
    }

    public function create()
    {
        $sinhViens = SinhVien::orderBy('student_code')->get();
        $courses   = Course::orderBy('course_code')->get();
        return view('enrollments.create', compact('sinhViens', 'courses'));
    }

    public function store(Request $request)
    {
        // Ràng buộc 5: Phải chọn ít nhất 1 học phần
        $request->validate([
            'course_ids'   => ['required', 'array', 'min:1'],
            'course_ids.*' => ['exists:courses,id'],
        ], [
            'course_ids.required' => 'Vui lòng chọn ít nhất một học phần.',
            'course_ids.min'      => 'Vui lòng chọn ít nhất một học phần.',
        ]);

        // Xác định sinh viên
        if ($request->filled('student_id')) {
            $sinhVien = SinhVien::findOrFail($request->student_id);
        } else {
            $sinhVien = Auth::user()->sinhVien;
            if (!$sinhVien) {
                return back()->withErrors(['student_id' => 'Tài khoản đăng nhập chưa được liên kết với hồ sơ sinh viên.']);
            }
        }

        $selectedCourseIds = $request->course_ids;
        $maxCredits        = $this->maxCredits($sinhVien);
        $maxCoursesPerReg  = $this->maxCoursesPerReg($sinhVien);

        // Ràng buộc 4: Số môn đăng ký trong 1 lần không vượt quá giới hạn
        if (count($selectedCourseIds) > $maxCoursesPerReg) {
            $khoa = (int) substr($sinhVien->student_code, -2);
            return back()->withInput()->withErrors([
                'course_ids' => "Mỗi lần đăng ký không được chọn quá {$maxCoursesPerReg} học phần.",
            ]);
        }

        // Tổng tín chỉ hiện tại của sinh viên
        $currentCredits = $sinhVien->courses()->sum('credits');

        // Tính tổng tín chỉ của các môn định đăng ký
        $newCourses     = Course::whereIn('id', $selectedCourseIds)->get();
        $newCreditsSum  = $newCourses->sum('credits');

        // Ràng buộc 3: Tổng tín chỉ không vượt quá giới hạn
        if (($currentCredits + $newCreditsSum) > $maxCredits) {
            $khoa = (int) substr($sinhVien->student_code, -2);
            return back()->withInput()->withErrors([
                'course_ids' => "Tổng tín chỉ vượt giới hạn! "
                              . "Hiện tại: {$currentCredits} TC | Thêm: {$newCreditsSum} TC | "
                              . "Giới hạn tối đa: {$maxCredits} TC.",
            ]);
        }

        $errors   = [];
        $enrolled = [];
        $now      = now();

        foreach ($newCourses as $course) {
            // Ràng buộc 1: Kiểm tra đăng ký trùng
            $alreadyEnrolled = Enrollment::where('student_id', $sinhVien->id)
                                         ->where('course_id', $course->id)
                                         ->exists();
            if ($alreadyEnrolled) {
                $errors[] = [
                    'type'    => 'duplicate',
                    'message' => "Sinh viên <strong>{$sinhVien->full_name}</strong> đã đăng ký học phần <strong>{$course->course_name}</strong> trước đó.",
                ];
                continue;
            }

            // Ràng buộc 2: Kiểm tra còn chỗ
            if (!$course->hasSeatsAvailable()) {
                $errors[] = [
                    'type'    => 'full',
                    'message' => "Học phần <strong>{$course->course_name}</strong> đã đủ số lượng ({$course->max_seats}/{$course->max_seats} sinh viên).",
                ];
                continue;
            }

            Enrollment::create([
                'student_id'    => $sinhVien->id,
                'course_id'     => $course->id,
                'registered_at' => $now,
            ]);
            $enrolled[] = "{$course->course_name} ({$course->credits} TC)";
        }

        if (!empty($errors)) {
            return back()
                ->withInput()
                ->with('errors_list', array_column($errors, 'message'))
                ->with('success_list', $enrolled);
        }

        return redirect()->route('enrollments.index')
                         ->with('success', 'Đăng ký thành công ' . count($enrolled) . ' học phần cho sinh viên ' . $sinhVien->full_name . '.');
    }
}
