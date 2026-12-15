<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\Course;
use App\Models\Semester;
use App\Models\Waitlist;
use Illuminate\Http\Request;

class SemesterAdminController extends Controller
{
    public function dashboard()
    {
        $semesters = Semester::withCount('sections')->orderByDesc('id')->get();
        $courses = Course::withCount('enrollments')->orderBy('course_code')->get();
        $waitlistCount = Waitlist::where('status', 'waiting')->count();

        return view('admin.dashboard', compact('semesters', 'courses', 'waitlistCount'));
    }

    public function index()
    {
        $semesters = Semester::withCount('sections')->orderByDesc('id')->get();
        return response()->json(['semesters' => $semesters]);
    }

    public function storeSemester(Request $request)
    {
        $data = $request->validate([
            'code' => ['required', 'string', 'max:20', 'unique:semesters,code'],
            'name' => ['required', 'string', 'max:100'],
            'is_active' => ['boolean'],
        ]);

        if (!empty($data['is_active'])) {
            Semester::where('is_active', true)->update(['is_active' => false]);
        }

        $semester = Semester::create([
            'code' => $data['code'],
            'name' => $data['name'],
            'is_active' => (bool) ($data['is_active'] ?? false),
            'registration_open' => true,
        ]);

        return response()->json(['semester' => $semester], 201);
    }

    public function toggleRegistration(Semester $semester)
    {
        $semester->update(['registration_open' => !$semester->registration_open]);
        return response()->json(['semester' => $semester]);
    }

    public function importCourses(Request $request)
    {
        $request->validate([
            'courses' => ['required', 'array', 'min:1'],
            'courses.*.course_code' => ['required', 'string', 'max:20'],
            'courses.*.course_name' => ['required', 'string', 'max:150'],
            'courses.*.credits' => ['required', 'integer', 'min:1', 'max:10'],
            'courses.*.max_seats' => ['required', 'integer', 'min:1', 'max:500'],
            'courses.*.schedule_slot' => ['nullable', 'string', 'max:40'],
        ]);

        $count = 0;
        foreach ($request->input('courses') as $row) {
            Course::updateOrCreate(
                ['course_code' => $row['course_code']],
                [
                    'course_name' => $row['course_name'],
                    'credits' => $row['credits'],
                    'max_seats' => $row['max_seats'],
                    'schedule_slot' => $row['schedule_slot'] ?? null,
                ]
            );
            $count++;
        }

        return response()->json(['imported' => $count]);
    }
}
