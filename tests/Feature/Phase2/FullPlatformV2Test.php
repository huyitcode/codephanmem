<?php

namespace Tests\Feature\Phase2;

use App\Models\Course;
use App\Models\Enrollment;
use App\Models\SinhVien;
use App\Models\StudentTranscript;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class FullPlatformV2Test extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public function test_assistant_drop_course_preview_and_confirm(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 10, 0, 0, 'Asia/Ho_Chi_Minh'));
        $user = User::factory()->create();
        $sv = SinhVien::create([
            'user_id' => $user->id,
            'student_code' => 'SV202667',
            'full_name' => 'SV Demo',
            'email' => 'sv@example.com',
        ]);
        $c1 = Course::create(['course_code' => 'INT201', 'course_name' => 'CSDL', 'max_seats' => 20, 'credits' => 3]);
        Enrollment::create(['student_id' => $sv->id, 'course_id' => $c1->id, 'registered_at' => now()]);

        Http::fake([
            '*/v1/understand/text' => Http::response([
                'transcript_raw' => 'Hủy môn Cơ sở dữ liệu',
                'transcript_normalized' => 'hủy môn cơ sở dữ liệu',
                'intent' => 'out_of_scope',
                'course_codes' => ['INT201'],
                'resolution_status' => 'resolved',
                'requires_clarification' => false,
                'candidates' => [],
                'timing_ms' => ['asr' => 0, 'nlu' => 5],
            ], 200),
        ]);

        $msg = $this->actingAs($user)->postJson(route('assistant.message'), ['text' => 'Hủy môn Cơ sở dữ liệu']);
        $msg->assertOk()->assertJsonPath('state', 'preview_ready');
        $actionId = $msg->json('action_request_id');

        $confirm = $this->actingAs($user)->postJson(route('assistant.confirm', $actionId));
        $confirm->assertOk()->assertJsonPath('state', 'responded');
        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv->id, 'course_id' => $c1->id]);
    }

    public function test_assistant_recommend_uses_transcript_and_schedule_solver(): void
    {
        $user = User::factory()->create();
        $sv = SinhVien::create([
            'user_id' => $user->id,
            'student_code' => 'SV202667',
            'full_name' => 'SV Demo',
            'email' => 'sv@example.com',
        ]);
        $c1 = Course::create(['course_code' => 'INT501', 'course_name' => 'TTNT', 'max_seats' => 20, 'credits' => 4]);
        StudentTranscript::create([
            'student_id' => $sv->id,
            'course_id' => $c1->id,
            'semester_code' => '2025_HK2',
            'grade' => 8.5,
            'passed' => true,
        ]);

        Http::fake([
            '*/v1/understand/text' => Http::response([
                'transcript_raw' => 'Gợi ý lộ trình học máy',
                'transcript_normalized' => 'gợi ý lộ trình học máy',
                'intent' => 'out_of_scope',
                'course_codes' => [],
                'resolution_status' => 'not_applicable',
                'requires_clarification' => false,
                'candidates' => [],
                'timing_ms' => ['asr' => 0, 'nlu' => 5],
            ], 200),
            '*/v1/schedule/solve' => Http::response([
                'plans' => [[
                    'objective_score' => 0.92,
                    'total_credits' => 3,
                    'courses' => [['course_code' => 'INT502', 'course_name' => 'Học máy', 'credits' => 3]],
                ]],
            ], 200),
        ]);

        $res = $this->actingAs($user)->postJson(route('assistant.message'), ['text' => 'Gợi ý lộ trình học máy']);
        $res->assertOk()
            ->assertJsonPath('state', 'responded')
            ->assertJsonPath('recommended_plan.courses.0.course_code', 'INT502');
    }

    public function test_admin_dashboard_requires_admin_or_advisor_role(): void
    {
        $student = User::factory()->create(['role' => 'student']);
        $admin = User::factory()->create(['role' => 'admin']);

        $this->actingAs($student)->get(route('admin.dashboard'))->assertStatus(403);
        $this->actingAs($admin)->get(route('admin.dashboard'))->assertStatus(200);
    }
}
