<?php

namespace Tests\Feature\Enrollment;

use App\Models\Course;
use App\Models\Enrollment;
use App\Models\SinhVien;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class EnrollmentInvariantTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    private function createStudentUser(string $code = '0170667'): array
    {
        $user = User::factory()->create(['email' => "{$code}@st.huce.edu.vn"]);
        $sv = SinhVien::create([
            'user_id' => $user->id,
            'student_code' => $code,
            'full_name' => 'Sinh Viên Test',
            'email' => "{$code}@st.huce.edu.vn",
        ]);
        return [$user, $sv];
    }

    public function test_all_or_nothing_rolls_back_if_one_course_is_full(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 0, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv] = $this->createStudentUser('0170667');
        [$otherUser, $otherSv] = $this->createStudentUser('0170668');

        $c1 = Course::create(['course_code' => 'INT101', 'course_name' => 'Lập trình căn bản', 'max_seats' => 10, 'credits' => 3]);
        $c2 = Course::create(['course_code' => 'INT201', 'course_name' => 'Cơ sở dữ liệu', 'max_seats' => 1, 'credits' => 3]);

        // Làm đầy INT201
        Enrollment::create(['student_id' => $otherSv->id, 'course_id' => $c2->id, 'registered_at' => now()]);

        $response = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => [$c1->id, $c2->id],
        ]);

        $response->assertSessionHas('errors_list');
        // Chính sách all-or-nothing: INT101 cũng không được ghi
        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv->id, 'course_id' => $c1->id]);
        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv->id, 'course_id' => $c2->id]);
    }

    public function test_blocks_registration_outside_configured_window(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 20, 0, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv] = $this->createStudentUser('0170667');
        $c1 = Course::create(['course_code' => 'INT101', 'course_name' => 'Lập trình căn bản', 'max_seats' => 10, 'credits' => 3]);

        $response = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => [$c1->id],
        ]);

        $response->assertRedirect(route('enrollments.index'));
        $response->assertSessionHas('time_error');
        $this->assertDatabaseCount('enrollments', 0);
    }

    public function test_enforces_max_courses_per_reg_and_registers_valid_batch(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 10, 0, 0, 'Asia/Ho_Chi_Minh'));
        // 0170667 -> khoa=67 -> max_courses_per_reg = (67 % 3) + 2 = 3
        [$user, $sv] = $this->createStudentUser('0170667');

        $courses = [];
        for ($i = 1; $i <= 4; $i++) {
            $courses[] = Course::create([
                'course_code' => "INT10{$i}",
                'course_name' => "Môn {$i}",
                'max_seats' => 20,
                'credits' => 3,
            ]);
        }

        // 4 môn -> vượt giới hạn 3 môn/lần
        $resFail = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => array_map(fn($c) => $c->id, $courses),
        ]);
        $resFail->assertSessionHas('errors_list');
        $this->assertDatabaseCount('enrollments', 0);

        // 3 môn -> thành công
        $resOk = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => [$courses[0]->id, $courses[1]->id, $courses[2]->id],
        ]);
        $resOk->assertRedirect(route('enrollments.index'));
        $this->assertDatabaseCount('enrollments', 3);
    }

    public function test_blocks_schedule_conflict_and_missing_prerequisite(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 10, 0, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv] = $this->createStudentUser('0170667');

        $c1 = Course::create(['course_code' => 'INT101', 'course_name' => 'Lập trình căn bản', 'max_seats' => 20, 'credits' => 3, 'schedule_slot' => 'T2_Ca1']);
        $c2 = Course::create(['course_code' => 'INT102', 'course_name' => 'OOP', 'max_seats' => 20, 'credits' => 3, 'schedule_slot' => 'T2_Ca1']);
        $c3 = Course::create(['course_code' => 'INT202', 'course_name' => 'HQTCSDL', 'max_seats' => 20, 'credits' => 3, 'schedule_slot' => 'T3_Ca1']);
        $c4 = Course::create(['course_code' => 'INT201', 'course_name' => 'CSDL', 'max_seats' => 20, 'credits' => 3, 'schedule_slot' => 'T4_Ca1']);
        $c3->prerequisites()->attach($c4->id);

        // Trùng lịch T2_Ca1
        $resConflict = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => [$c1->id, $c2->id],
        ]);
        $resConflict->assertSessionHas('errors_list');
        $this->assertDatabaseCount('enrollments', 0);

        // Thiếu môn tiên quyết INT201
        $resPrereq = $this->actingAs($user)->post(route('enrollments.store'), [
            'course_ids' => [$c3->id],
        ]);
        $resPrereq->assertSessionHas('errors_list');
        $this->assertDatabaseCount('enrollments', 0);
    }

    public function test_students_only_see_and_register_their_own_profile(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 10, 0, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $student] = $this->createStudentUser();
        [, $other] = $this->createStudentUser('0170668');
        $course = Course::create(['course_code'=>'INT101', 'course_name'=>'Python', 'max_seats'=>1, 'credits'=>3]);
        foreach (['index', 'create'] as $page) {
            $this->actingAs($user)->get(route('enrollments.'.$page))->assertOk()
                ->assertSee($student->student_code)->assertDontSee($other->student_code);
        }
        $this->post(route('enrollments.store'), ['student_id'=>$other->id, 'course_ids'=>[$course->id]])->assertForbidden();
        $this->assertDatabaseCount('enrollments', 0);
    }
}
