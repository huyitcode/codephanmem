<?php

namespace App\Services;

use App\Models\Course;
use App\Models\CourseSection;
use App\Models\Enrollment;
use App\Models\SinhVien;
use App\Models\Waitlist;
use Carbon\Carbon;
use Illuminate\Support\Facades\DB;

class EnrollmentService
{
    /**
     * Tính giới hạn tín chỉ và số môn tối đa mỗi lần đăng ký từ cấu hình chung.
     */
    public function getLimitsForStudent(SinhVien $sv): array
    {
        $khoa = (int) substr($sv->student_code, -2);
        $creditBase = (int) config('registration.limits.credit_base', 15);
        $creditDivisor = max(1, (int) config('registration.limits.credit_divisor', 10));
        $coursesBase = (int) config('registration.limits.courses_base', 2);
        $coursesModulo = max(1, (int) config('registration.limits.courses_modulo', 3));

        return [
            'khoa' => $khoa,
            'max_credits' => (int) floor($khoa / $creditDivisor) + $creditBase,
            'max_courses_per_reg' => ($khoa % $coursesModulo) + $coursesBase,
            'rules_version' => config('registration.rules_version', 'rules_v1'),
            'is_simulated_rules' => (bool) config('registration.is_simulated_rules', true),
        ];
    }

    /**
     * Kiểm tra khung giờ mở đăng ký theo cấu hình và múi giờ chuẩn.
     */
    public function isWithinRegistrationWindow(?Carbon $at = null): array
    {
        $timezone = (string) config('registration.timezone', 'Asia/Ho_Chi_Minh');
        $startHour = (int) config('registration.window.start_hour', 7);
        $endHour = (int) config('registration.window.end_hour', 17);

        $now = ($at ? $at->copy() : now())->setTimezone($timezone);
        $allowed = $now->hour >= $startHour && $now->hour < $endHour;

        $startLabel = sprintf('%02d:00', $startHour);
        $endLabel = sprintf('%02d:00', $endHour);

        return [
            'allowed' => $allowed,
            'start_hour' => $startHour,
            'end_hour' => $endHour,
            'start_label' => $startLabel,
            'end_label' => $endLabel,
            'timezone' => $timezone,
            'current_time' => $now->format('H:i'),
            'message' => $allowed
                ? "Hệ thống đang mở đăng ký ({$startLabel}–{$endLabel}, múi giờ {$timezone})."
                : "Hệ thống chỉ mở đăng ký học phần trong giờ hành chính từ {$startLabel} đến {$endLabel} ({$timezone}). Thời điểm hiện tại: {$now->format('H:i')}.",
        ];
    }

    /**
     * Kiểm tra sơ bộ điều kiện đăng ký để tạo bản xem trước (chưa ghi DB).
     */
    public function validatePreview(SinhVien $sv, array $courseIds): array
    {
        $courseIds = array_values(array_unique(array_map('intval', $courseIds)));
        $limits = $this->getLimitsForStudent($sv);
        $window = $this->isWithinRegistrationWindow();

        if (!$window['allowed']) {
            return [
                'ok' => false,
                'reason_code' => 'outside_window',
                'errors' => [$window['message']],
                'limits' => $limits,
                'window' => $window,
            ];
        }

        if (empty($courseIds)) {
            return [
                'ok' => false,
                'reason_code' => 'empty_courses',
                'errors' => ['Vui lòng chọn ít nhất một học phần.'],
                'limits' => $limits,
                'window' => $window,
            ];
        }

        if (count($courseIds) > $limits['max_courses_per_reg']) {
            return [
                'ok' => false,
                'reason_code' => 'max_courses_exceeded',
                'errors' => ["Mỗi lần đăng ký không được chọn quá {$limits['max_courses_per_reg']} học phần."],
                'limits' => $limits,
                'window' => $window,
            ];
        }

        $courses = Course::whereIn('id', $courseIds)->orderBy('id')->get();
        if ($courses->count() !== count($courseIds)) {
            return [
                'ok' => false,
                'reason_code' => 'course_not_found',
                'errors' => ['Một hoặc nhiều học phần không tồn tại trong danh mục.'],
                'limits' => $limits,
                'window' => $window,
            ];
        }

        $currentCredits = (int) $sv->courses()->sum('credits');
        $newCredits = (int) $courses->sum('credits');

        if (($currentCredits + $newCredits) > $limits['max_credits']) {
            return [
                'ok' => false,
                'reason_code' => 'max_credits_exceeded',
                'errors' => [
                    "Tổng tín chỉ vượt giới hạn! Hiện tại: {$currentCredits} TC | Thêm: {$newCredits} TC | Giới hạn tối đa: {$limits['max_credits']} TC.",
                ],
                'limits' => $limits,
                'window' => $window,
            ];
        }

        $errors = $this->checkPerCourseConflicts($sv, $courses);
        if (!empty($errors)) {
            return [
                'ok' => false,
                'reason_code' => 'course_conflict',
                'errors' => $errors,
                'limits' => $limits,
                'window' => $window,
            ];
        }

        return [
            'ok' => true,
            'errors' => [],
            'courses' => $courses,
            'current_credits' => $currentCredits,
            'new_credits' => $newCredits,
            'total_after' => $currentCredits + $newCredits,
            'limits' => $limits,
            'window' => $window,
        ];
    }

    /**
     * Đăng ký theo chính sách "toàn bộ hoặc không môn nào" (all-or-nothing) trong transaction có khóa.
     */
    public function registerAllOrNothing(SinhVien $sv, array $courseIds): array
    {
        $courseIds = array_values(array_unique(array_map('intval', $courseIds)));
        sort($courseIds);

        $window = $this->isWithinRegistrationWindow();
        if (!$window['allowed']) {
            return [
                'ok' => false,
                'reason_code' => 'outside_window',
                'errors' => [$window['message']],
            ];
        }

        if (empty($courseIds)) {
            return [
                'ok' => false,
                'reason_code' => 'empty_courses',
                'errors' => ['Vui lòng chọn ít nhất một học phần.'],
            ];
        }

        return DB::transaction(function () use ($sv, $courseIds, $window) {
            // Khóa bản ghi sinh viên để tuần tự hóa thay đổi tín chỉ của cùng sinh viên
            $lockedStudent = SinhVien::whereKey($sv->id)->lockForUpdate()->firstOrFail();
            $limits = $this->getLimitsForStudent($lockedStudent);

            if (count($courseIds) > $limits['max_courses_per_reg']) {
                return [
                    'ok' => false,
                    'reason_code' => 'max_courses_exceeded',
                    'errors' => ["Mỗi lần đăng ký không được chọn quá {$limits['max_courses_per_reg']} học phần."],
                ];
            }

            // Khóa các học phần theo thứ tự ID tăng dần để tránh deadlock
            $courses = Course::whereIn('id', $courseIds)
                ->orderBy('id')
                ->lockForUpdate()
                ->get();

            if ($courses->count() !== count($courseIds)) {
                return [
                    'ok' => false,
                    'reason_code' => 'course_not_found',
                    'errors' => ['Một hoặc nhiều học phần không tồn tại trong danh mục.'],
                ];
            }

            $currentCredits = (int) $lockedStudent->courses()->sum('credits');
            $newCredits = (int) $courses->sum('credits');

            if (($currentCredits + $newCredits) > $limits['max_credits']) {
                return [
                    'ok' => false,
                    'reason_code' => 'max_credits_exceeded',
                    'errors' => [
                        "Tổng tín chỉ vượt giới hạn! Hiện tại: {$currentCredits} TC | Thêm: {$newCredits} TC | Giới hạn tối đa: {$limits['max_credits']} TC.",
                    ],
                ];
            }

            $errors = $this->checkPerCourseConflicts($lockedStudent, $courses);
            if (!empty($errors)) {
                return [
                    'ok' => false,
                    'reason_code' => 'course_conflict',
                    'errors' => $errors,
                ];
            }

            $now = now();
            $enrolled = [];
            foreach ($courses as $course) {
                Enrollment::create([
                    'student_id' => $lockedStudent->id,
                    'course_id' => $course->id,
                    'registered_at' => $now,
                ]);
                $enrolled[] = [
                    'id' => $course->id,
                    'course_code' => $course->course_code,
                    'course_name' => $course->course_name,
                    'credits' => $course->credits,
                ];
            }

            return [
                'ok' => true,
                'enrolled' => $enrolled,
                'total_credits_added' => $newCredits,
                'current_credits' => $currentCredits + $newCredits,
                'window' => $window,
            ];
        });
    }

    /**
     * Kiểm tra xung đột từng môn (trùng đăng ký, hết chỗ, trùng lịch học, thiếu tiên quyết).
     */
    private function checkPerCourseConflicts(SinhVien $sv, $courses): array
    {
        $errors = [];
        $existingCourses = $sv->courses()->get();
        $existingIds = $existingCourses->pluck('id')->all();
        $usedSlots = $existingCourses
            ->whereNotNull('schedule_slot')
            ->mapWithKeys(fn($c) => [$c->schedule_slot => $c])
            ->all();

        $batchIds = $courses->pluck('id')->all();

        foreach ($courses as $course) {
            if (in_array($course->id, $existingIds, true)) {
                $errors[] = "Sinh viên {$sv->full_name} đã đăng ký học phần {$course->course_name} ({$course->course_code}) trước đó.";
                continue;
            }

            $enrolledCount = Enrollment::where('course_id', $course->id)->count();
            if ($enrolledCount >= $course->max_seats) {
                $errors[] = "Học phần {$course->course_name} ({$course->course_code}) đã đủ số lượng ({$enrolledCount}/{$course->max_seats} sinh viên).";
                continue;
            }

            if ($course->schedule_slot) {
                if (isset($usedSlots[$course->schedule_slot])) {
                    $conflict = $usedSlots[$course->schedule_slot];
                    $errors[] = "Học phần {$course->course_name} ({$course->course_code}) bị trùng lịch ({$course->schedule_slot}) với {$conflict->course_name} ({$conflict->course_code}).";
                    continue;
                }
                $usedSlots[$course->schedule_slot] = $course;
            }

            $prereqs = $course->prerequisites()->get();
            foreach ($prereqs as $prereq) {
                if (!in_array($prereq->id, $existingIds, true) && !in_array($prereq->id, $batchIds, true)) {
                    $errors[] = "Học phần {$course->course_name} ({$course->course_code}) yêu cầu môn tiên quyết {$prereq->course_name} ({$prereq->course_code}).";
                }
            }
        }

        return $errors;
    }

    /**
     * Hủy học phần và tự động đôn sinh viên đầu hàng đợi (Waitlist) nếu có lớp mở tương ứng.
     */
    public function dropCourseAndPromoteWaitlist(SinhVien $sv, int $courseId): array
    {
        return DB::transaction(function () use ($sv, $courseId) {
            $enrollment = Enrollment::where('student_id', $sv->id)
                ->where('course_id', $courseId)
                ->lockForUpdate()
                ->first();

            if (!$enrollment) {
                return ['ok' => false, 'message' => 'Sinh viên chưa đăng ký học phần này.'];
            }

            $enrollment->delete();

            // Kiểm tra hàng đợi cho lớp học phần tương ứng
            $promotedStudentId = null;
            $sectionIds = CourseSection::where('course_id', $courseId)->pluck('id');
            if ($sectionIds->isNotEmpty()) {
                $nextWait = Waitlist::whereIn('course_section_id', $sectionIds)
                    ->where('status', 'waiting')
                    ->orderBy('position')
                    ->lockForUpdate()
                    ->first();

                if ($nextWait) {
                    $already = Enrollment::where('student_id', $nextWait->student_id)
                        ->where('course_id', $courseId)
                        ->exists();
                    if (!$already) {
                        Enrollment::create([
                            'student_id' => $nextWait->student_id,
                            'course_id' => $courseId,
                            'registered_at' => now(),
                        ]);
                        $nextWait->update(['status' => 'promoted']);
                        $promotedStudentId = $nextWait->student_id;
                    }
                }
            }

            return [
                'ok' => true,
                'dropped_course_id' => $courseId,
                'promoted_student_id' => $promotedStudentId,
            ];
        });
    }

    /**
     * Đổi học phần nguyên tử (atomic swap) trong transaction.
     */
    public function swapCourse(SinhVien $sv, int $fromCourseId, int $toCourseId): array
    {
        return DB::transaction(function () use ($sv, $fromCourseId, $toCourseId) {
            $drop = $this->dropCourseAndPromoteWaitlist($sv, $fromCourseId);
            if (!$drop['ok']) {
                return ['ok' => false, 'errors' => [$drop['message']]];
            }

            $reg = $this->registerAllOrNothing($sv, [$toCourseId]);
            if (!$reg['ok']) {
                throw new \RuntimeException(implode(' ', $reg['errors']));
            }

            return [
                'ok' => true,
                'dropped_course_id' => $fromCourseId,
                'enrolled' => $reg['enrolled'],
            ];
        });
    }

    /**
     * Tham gia hàng đợi khi lớp học phần đã đầy.
     */
    public function joinWaitlist(SinhVien $sv, CourseSection $section): Waitlist
    {
        return DB::transaction(function () use ($sv, $section) {
            $maxPos = (int) Waitlist::where('course_section_id', $section->id)
                ->where('status', 'waiting')
                ->max('position');

            return Waitlist::create([
                'semester_id' => $section->semester_id,
                'course_section_id' => $section->id,
                'student_id' => $sv->id,
                'position' => $maxPos + 1,
                'status' => 'waiting',
            ]);
        });
    }
}
