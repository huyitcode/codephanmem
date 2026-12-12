<?php

namespace Tests\Feature\Assistant;

use App\Models\AssistantActionRequest;
use App\Models\Course;
use App\Models\Enrollment;
use App\Models\SinhVien;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class AssistantFlowTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    private function setupStudentAndCourses(): array
    {
        $user = User::factory()->create(['email' => '0170667@st.huce.edu.vn']);
        $sv = SinhVien::create([
            'user_id' => $user->id,
            'student_code' => '0170667',
            'full_name' => 'Nguyễn Huy Huấn',
            'email' => '0170667@st.huce.edu.vn',
        ]);
        $c1 = Course::create(['course_code' => 'INT201', 'course_name' => 'Cơ sở dữ liệu', 'max_seats' => 35, 'credits' => 3]);
        $c2 = Course::create(['course_code' => 'INT401', 'course_name' => 'Mạng máy tính', 'max_seats' => 1, 'credits' => 3]);

        return [$user, $sv, $c1, $c2];
    }

    public function test_preview_and_idempotent_confirm_registers_courses(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv, $c1, $c2] = $this->setupStudentAndCourses();

        Http::fake([
            '*/v1/understand/text' => Http::response([
                'transcript_raw' => 'Đăng ký Cơ sở dữ liệu và Mạng máy tính',
                'transcript_normalized' => 'đăng ký cơ sở dữ liệu và mạng máy tính',
                'intent' => 'register_courses',
                'course_codes' => ['INT201', 'INT401'],
                'resolution_status' => 'resolved',
                'requires_clarification' => false,
                'candidates' => [],
                'catalog_version' => 'catalog_v1',
                'pipeline_version' => 'proposal_p_v1',
                'timing_ms' => ['asr' => 0, 'nlu' => 12],
            ], 200),
        ]);

        // Bước 1: Gửi tin nhắn -> chỉ tạo preview, chưa ghi enrollments
        $msgRes = $this->actingAs($user)->postJson(route('assistant.message'), [
            'text' => 'Đăng ký Cơ sở dữ liệu và Mạng máy tính',
        ]);
        $msgRes->assertOk()->assertJsonPath('state', 'preview_ready');
        $actionId = $msgRes->json('action_request_id');
        $this->assertDatabaseCount('enrollments', 0);

        // Bước 2: Xác nhận lần 1 -> ghi DB
        $confirm1 = $this->actingAs($user)->postJson(route('assistant.confirm', $actionId));
        $confirm1->assertOk()->assertJsonPath('state', 'responded');
        $this->assertDatabaseCount('enrollments', 2);

        // Bước 3: Bấm xác nhận lần 2 (TC13) -> idempotent, không ghi trùng
        $confirm2 = $this->actingAs($user)->postJson(route('assistant.confirm', $actionId));
        $confirm2->assertOk()->assertJsonPath('state', 'responded');
        $this->assertDatabaseCount('enrollments', 2);
        $this->postJson(route('assistant.cancel', $actionId))->assertConflict();
        $this->assertDatabaseHas('assistant_action_requests', ['id'=>$actionId, 'status'=>'completed']);
    }

    public function test_other_user_cannot_confirm_action_request(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv, $c1] = $this->setupStudentAndCourses();
        $otherUser = User::factory()->create();

        $action = AssistantActionRequest::create([
            'user_id' => $user->id,
            'student_id' => $sv->id,
            'action_type' => 'register_courses',
            'course_codes' => ['INT201'],
            'course_ids' => [$c1->id],
            'payload_hash' => 'abc',
            'status' => 'preview_ready',
            'expires_at' => now()->addMinutes(5),
        ]);

        $res = $this->actingAs($otherUser)->postJson(route('assistant.confirm', $action->id));
        $res->assertStatus(403);
        $this->assertDatabaseCount('enrollments', 0);
    }

    public function test_expired_preview_cannot_be_confirmed(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv, $c1] = $this->setupStudentAndCourses();

        $action = AssistantActionRequest::create([
            'user_id' => $user->id,
            'student_id' => $sv->id,
            'action_type' => 'register_courses',
            'course_codes' => ['INT201'],
            'course_ids' => [$c1->id],
            'payload_hash' => 'abc',
            'status' => 'preview_ready',
            'expires_at' => now()->subMinute(),
        ]);

        $res = $this->actingAs($user)->postJson(route('assistant.confirm', $action->id));
        $res->assertStatus(410);
        $this->assertDatabaseCount('enrollments', 0);
    }

    public function test_seat_taken_after_preview_rolls_back_confirm(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user, $sv, $c1, $c2] = $this->setupStudentAndCourses();
        $otherSv = SinhVien::create([
            'student_code' => '0170668',
            'full_name' => 'Sinh Viên B',
            'email' => '0170668@st.huce.edu.vn',
        ]);

        $action = AssistantActionRequest::create([
            'user_id' => $user->id,
            'student_id' => $sv->id,
            'action_type' => 'register_courses',
            'course_codes' => ['INT201', 'INT401'],
            'course_ids' => [$c1->id, $c2->id],
            'payload_hash' => 'abc',
            'status' => 'preview_ready',
            'expires_at' => now()->addMinutes(5),
        ]);

        // Người khác lấy mất chỗ cuối của INT401 (max_seats = 1)
        Enrollment::create(['student_id' => $otherSv->id, 'course_id' => $c2->id, 'registered_at' => now()]);

        $res = $this->actingAs($user)->postJson(route('assistant.confirm', $action->id));
        $res->assertStatus(422);
        $this->assertDatabaseMissing('enrollments', ['student_id' => $sv->id]);
    }

    public function test_ai_service_unavailable_returns_graceful_fallback(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user] = $this->setupStudentAndCourses();

        Http::fake([
            '*/v1/understand/text' => Http::response(null, 500),
        ]);

        $res = $this->actingAs($user)->postJson(route('assistant.message'), [
            'text' => 'Đăng ký Cơ sở dữ liệu',
        ]);

        $res->assertStatus(503)
            ->assertJsonPath('state', 'failed')
            ->assertJsonStructure(['fallback_url']);
    }

    public function test_out_of_scope_queries_rag_and_returns_citations(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 12, 6, 9, 30, 0, 'Asia/Ho_Chi_Minh'));
        [$user] = $this->setupStudentAndCourses();

        Http::fake([
            '*/v1/understand/text' => Http::response([
                'transcript_raw' => 'Chính sách xem trước có hiệu lực bao lâu?',
                'transcript_normalized' => 'chính sách xem trước có hiệu lực bao lâu',
                'intent' => 'out_of_scope',
                'course_codes' => [],
                'resolution_status' => 'not_applicable',
                'requires_clarification' => false,
                'candidates' => [],
                'catalog_version' => 'catalog_v1',
                'pipeline_version' => 'proposal_p+hybrid_v1',
                'timing_ms' => ['asr' => 0, 'nlu' => 5],
            ], 200),
            '*/v1/rag/query' => Http::response([
                'abstained' => false,
                'answer' => 'Theo Điều 3. Xác nhận và chính sách toàn bộ gói: hiệu lực 5 phút.',
                'citations' => [['source' => 'Điều 3. Xác nhận và chính sách toàn bộ gói', 'score' => 0.5]],
            ], 200),
        ]);

        $res = $this->actingAs($user)->postJson(route('assistant.message'), [
            'text' => 'Chính sách xem trước có hiệu lực bao lâu?',
            'mode' => 'P+Hybrid',
        ]);

        $res->assertOk()
            ->assertJsonPath('state', 'responded')
            ->assertJsonCount(1, 'citations');
    }

    public function test_switching_intent_discards_previous_courses(): void
    {
        [$user] = $this->setupStudentAndCourses();
        Http::fake(['*/v1/understand/text' => Http::response([
            'intent'=>'check_availability', 'course_codes'=>['INT401'],
        ])]);
        $this->actingAs($user)->withSession(['assistant_context'=>[
            'pending_intent'=>'register_courses', 'resolved_codes'=>['INT201'], 'turns'=>1,
        ]])->postJson(route('assistant.message'), ['text'=>'INT401 còn chỗ không?'])
            ->assertOk()->assertSee('INT401')->assertDontSee('INT201')->assertSessionMissing('assistant_context');
    }
}
