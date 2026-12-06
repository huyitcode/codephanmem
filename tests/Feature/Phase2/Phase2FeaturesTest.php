<?php

namespace Tests\Feature\Phase2;

use App\Models\Course;
use App\Models\CourseSection;
use App\Models\Enrollment;
use App\Models\Semester;
use App\Models\SinhVien;
use App\Models\User;
use App\Services\EnrollmentService;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class Phase2FeaturesTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public function test_rbac_blocks_student_and_allows_admin_on_semester_routes(): void
    {
        $student = User::factory()->create(['role' => 'student']);
        $admin = User::factory()->create(['role' => 'admin']);

        $this->actingAs($student)
            ->postJson(route('admin.semesters.store'), ['code' => '2026_HK1', 'name' => 'Học kỳ 1'])
            ->assertStatus(403);

        $this->actingAs($admin)
            ->postJson(route('admin.semesters.store'), ['code' => '2026_HK1', 'name' => 'Học kỳ 1', 'is_active' => true])
            ->assertStatus(201)
            ->assertJsonPath('semester.code', '2026_HK1');
    }

    public function test_drop_course_automatically_promotes_waitlisted_student(): void
    {
        $sv1 = SinhVien::create(['student_code' => 'SV001', 'full_name' => 'SV Một', 'email' => 'sv1@example.com']);
        $sv2 = SinhVien::create(['student_code' => 'SV002', 'full_name' => 'SV Hai', 'email' => 'sv2@example.com']);

        $sem = Semester::create(['code' => '2026_HK1', 'name' => 'HK1', 'is_active' => true, 'registration_open' => true]);
        $course = Course::create(['course_code' => 'INT201', 'course_name' => 'CSDL', 'max_seats' => 1, 'credits' => 3]);
        $section = CourseSection::create([
            'semester_id' => $sem->id,
            'course_id' => $course->id,
            'section_code' => 'INT201-01',
            'max_seats' => 1,
        ]);

        Enrollment::create(['student_id' => $sv1->id, 'course_id' => $course->id, 'registered_at' => now()]);

        $service = app(EnrollmentService::class);
        $wait = $service->joinWaitlist($sv2, $section);
        $this->assertEquals(1, $wait->position);

        $dropRes = $service->dropCourseAndPromoteWaitlist($sv1, $course->id);
        $this->assertTrue($dropRes['ok']);
        $this->assertEquals($sv2->id, $dropRes['promoted_student_id']);

        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv1->id, 'course_id' => $course->id]);
        $this->assertDatabaseHas('enrollments', ['student_id' => $sv2->id, 'course_id' => $course->id]);
        $this->assertDatabaseHas('waitlists', ['id' => $wait->id, 'status' => 'promoted']);
    }

    public function test_atomic_swap_course_replaces_enrollment(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 10, 0, 0, 'Asia/Ho_Chi_Minh'));
        $sv = SinhVien::create(['student_code' => 'SV202667', 'full_name' => 'SV Demo', 'email' => 'sv@example.com']);
        $c1 = Course::create(['course_code' => 'INT101', 'course_name' => 'LTCB', 'max_seats' => 20, 'credits' => 3]);
        $c2 = Course::create(['course_code' => 'INT201', 'course_name' => 'CSDL', 'max_seats' => 20, 'credits' => 3]);

        Enrollment::create(['student_id' => $sv->id, 'course_id' => $c1->id, 'registered_at' => now()]);

        $service = app(EnrollmentService::class);
        $swap = $service->swapCourse($sv, $c1->id, $c2->id);
        $this->assertTrue($swap['ok']);
        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv->id, 'course_id' => $c1->id]);
        $this->assertDatabaseHas('enrollments', ['student_id' => $sv->id, 'course_id' => $c2->id]);
    }
}
