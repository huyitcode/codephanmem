<?php

namespace App\Http\Controllers;

use App\Models\AssistantActionRequest;
use App\Models\AssistantEvent;
use App\Models\Course;
use App\Models\StudentTranscript;
use App\Services\EnrollmentService;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;

class AssistantController extends Controller
{
    public function __construct(private readonly EnrollmentService $enrollmentService)
    {
    }

    public function show()
    {
        $sinhVien = Auth::user()->sinhVien;
        $courses = Course::withCount('enrollments')->orderBy('course_code')->get();
        $limits = $sinhVien ? $this->enrollmentService->getLimitsForStudent($sinhVien) : null;
        $window = $this->enrollmentService->isWithinRegistrationWindow();

        return view('assistant.index', compact('sinhVien', 'courses', 'limits', 'window'));
    }

    public function message(Request $request)
    {
        $startedAt = microtime(true);
        $user = Auth::user();
        $sinhVien = $user->sinhVien;

        if (!$sinhVien) {
            return response()->json([
                'state' => 'failed',
                'reply' => 'Tài khoản đăng nhập chưa được liên kết với hồ sơ sinh viên.',
            ], 422);
        }

        $request->validate([
            'text' => ['nullable', 'string', 'max:500'],
            'audio' => ['nullable', 'file', 'max:10240'],
            'selected_course_code' => ['nullable', 'string', 'max:20'],
            'mode' => ['nullable', 'string', 'in:B0,B1,P,P+Hybrid'],
        ]);

        $inputMode = $request->hasFile('audio') ? 'audio' : 'text';
        $context = $request->session()->get('assistant_context', [
            'turns' => 0,
            'resolved_codes' => [],
            'pending_intent' => null,
        ]);

        // Nếu người dùng chọn trực tiếp một ứng viên từ lượt hỏi lại
        if ($request->filled('selected_course_code') && !empty($context['pending_intent'])) {
            $selectedCode = strtoupper(trim($request->input('selected_course_code')));
            $mergedCodes = array_values(array_unique(array_merge($context['resolved_codes'] ?? [], [$selectedCode])));
            $aiResult = [
                'transcript_raw' => $request->input('text', $selectedCode),
                'transcript_normalized' => $request->input('text', $selectedCode),
                'intent' => $context['pending_intent'],
                'course_codes' => $mergedCodes,
                'resolution_status' => 'resolved',
                'requires_clarification' => false,
                'candidates' => [],
                'catalog_version' => config('registration.catalog_version', 'catalog_v1'),
                'pipeline_version' => 'clarification_selection',
                'timing_ms' => ['asr' => 0, 'nlu' => 0],
            ];
        } else {
            if ($inputMode === 'text' && !$request->filled('text')) {
                return response()->json([
                    'state' => 'failed',
                    'reply' => 'Vui lòng nhập câu yêu cầu hoặc ghi âm giọng nói.',
                ], 422);
            }

            $aiResult = $this->callAiService($request, $inputMode, $context);
            if (!$aiResult['ok']) {
                $totalMs = (int) round((microtime(true) - $startedAt) * 1000);
                $this->logEvent($request, $user->id, $inputMode, null, 'service_error', 'failed', null, null, $totalMs, null);

                return response()->json([
                    'state' => 'failed',
                    'reply' => $aiResult['message'],
                    'fallback_url' => route('enrollments.create'),
                ], 503);
            }
            $aiResult = $aiResult['data'];
        }

        $intent = $aiResult['intent'] ?? 'out_of_scope';
        $resolutionStatus = $aiResult['resolution_status'] ?? 'not_applicable';
        $requiresClarification = (bool) ($aiResult['requires_clarification'] ?? false);
        $candidates = array_slice($aiResult['candidates'] ?? [], 0, 3);
        if (($context['pending_intent'] ?? null) !== $intent) {
            $context = [];
        }
        if ($inputMode === 'audio' && trim($aiResult['transcript_raw'] ?? '') === '') {
            $this->logEvent($request, $user->id, 'audio', null, 'missing', 'failed',
                $aiResult['timing_ms']['asr'] ?? null, 0, (int) round((microtime(true) - $startedAt) * 1000),
                $aiResult['pipeline_version'] ?? null);
            return response()->json(['state' => 'failed', 'reply' => 'Chưa nghe rõ lời nói. Hãy ghi âm lại hoặc nhập văn bản.']);
        }
        $courseCodes = array_values(array_unique(array_merge(
            $context['resolved_codes'] ?? [],
            $aiResult['course_codes'] ?? []
        )));

        $asrMs = $aiResult['timing_ms']['asr'] ?? null;
        $nluMs = $aiResult['timing_ms']['nlu'] ?? null;

        // Xử lý trạng thái cần hỏi lại (tối đa 2 lượt theo mục 5.2 / F06)
        if ($requiresClarification && in_array($intent, ['register_courses', 'check_availability'], true)) {
            $turns = ($context['turns'] ?? 0) + 1;
            $maxTurns = (int) config('registration.assistant.max_clarification_turns', 2);

            if ($turns <= $maxTurns) {
                $request->session()->put('assistant_context', [
                    'turns' => $turns,
                    'resolved_codes' => $courseCodes,
                    'pending_intent' => $intent,
                ]);

                $reply = !empty($candidates)
                    ? 'Có nhiều học phần gần giống hoặc chưa rõ. Vui lòng chọn đúng học phần bạn muốn:'
                    : 'Hệ thống chưa xác định được tên/mã học phần trong câu nói. Bạn vui lòng nói rõ lại tên hoặc mã học phần.';

                $totalMs = (int) round((microtime(true) - $startedAt) * 1000);
                $this->logEvent($request, $user->id, $inputMode, $intent, $resolutionStatus, 'clarifying', $asrMs, $nluMs, $totalMs, $aiResult['pipeline_version'] ?? null);

                return response()->json([
                    'state' => 'clarifying',
                    'intent' => $intent,
                    'transcript_raw' => $aiResult['transcript_raw'] ?? null,
                    'transcript_normalized' => $aiResult['transcript_normalized'] ?? null,
                    'reply' => $reply,
                    'candidates' => $candidates,
                    'resolved_codes' => $courseCodes,
                    'clarification_turn' => $turns,
                ]);
            }

            $request->session()->forget('assistant_context');
            $totalMs = (int) round((microtime(true) - $startedAt) * 1000);
            $this->logEvent($request, $user->id, $inputMode, $intent, $resolutionStatus, 'failed', $asrMs, $nluMs, $totalMs, $aiResult['pipeline_version'] ?? null);

            return response()->json([
                'state' => 'failed',
                'intent' => $intent,
                'transcript_raw' => $aiResult['transcript_raw'] ?? null,
                'reply' => 'Đã quá số lượt hỏi lại. Bạn vui lòng chọn trực tiếp học phần từ danh sách đăng ký.',
                'fallback_url' => route('enrollments.create'),
            ]);
        }

        // Xóa ngữ cảnh làm rõ khi đã đủ thông tin hoặc sang ý định khác
        $request->session()->forget('assistant_context');

        $response = $this->dispatchIntent($intent, $courseCodes, $sinhVien, $user->id, $aiResult);
        $totalMs = (int) round((microtime(true) - $startedAt) * 1000);
        $this->logEvent(
            $request,
            $user->id,
            $inputMode,
            $intent,
            $resolutionStatus,
            $response['state'],
            $asrMs,
            $nluMs,
            $totalMs,
            $aiResult['pipeline_version'] ?? null
        );

        return response()->json($response);
    }

    public function confirm(string $id)
    {
        $user = Auth::user();

        $outcome = DB::transaction(function () use ($id, $user) {
            $actionRequest = AssistantActionRequest::whereKey($id)->lockForUpdate()->first();

            if (!$actionRequest || (int) $actionRequest->user_id !== (int) $user->id) {
                return ['http_status' => 403, 'body' => ['state' => 'failed', 'reply' => 'Bạn không có quyền xác nhận yêu cầu này.']];
            }

            // Idempotency: bấm xác nhận nhiều lần trả về cùng kết quả đã lưu
            if ($actionRequest->status === 'completed') {
                return ['http_status' => 200, 'body' => $actionRequest->result_payload];
            }

            if ($actionRequest->status === 'cancelled') {
                return ['http_status' => 409, 'body' => ['state' => 'failed', 'reply' => 'Yêu cầu xem trước này đã bị hủy.']];
            }

            if ($actionRequest->isExpired() || $actionRequest->status === 'expired') {
                $actionRequest->update(['status' => 'expired']);
                return ['http_status' => 410, 'body' => ['state' => 'failed', 'reply' => 'Bản xem trước đã hết hạn (5 phút). Vui lòng thực hiện lại yêu cầu để tạo bản xem trước mới.']];
            }

            if ($actionRequest->status !== 'preview_ready') {
                return ['http_status' => 409, 'body' => ['state' => 'failed', 'reply' => 'Trạng thái yêu cầu không hợp lệ để xác nhận.']];
            }

            $sinhVien = $user->sinhVien;
            if (!$sinhVien || (int) $sinhVien->id !== (int) $actionRequest->student_id) {
                return ['http_status' => 403, 'body' => ['state' => 'failed', 'reply' => 'Hồ sơ sinh viên đã thay đổi.']];
            }

            if ($actionRequest->action_type === 'drop_course') {
                $courseId = $actionRequest->course_ids[0] ?? null;
                $dropRes = $courseId ? $this->enrollmentService->dropCourseAndPromoteWaitlist($sinhVien, (int) $courseId) : ['ok' => false, 'message' => 'Thiếu mã học phần.'];
                if (!$dropRes['ok']) {
                    $body = ['state' => 'failed', 'reply' => $dropRes['message'] ?? 'Không thể hủy học phần.'];
                    $actionRequest->update(['status' => 'failed', 'result_payload' => $body]);
                    return ['http_status' => 422, 'body' => $body];
                }
                $promoMsg = !empty($dropRes['promoted_student_id']) ? ' Sinh viên đầu hàng đợi đã được tự động đôn vào lớp.' : '';
                $body = [
                    'state' => 'responded',
                    'reply' => 'Đã hủy đăng ký học phần thành công.' . $promoMsg,
                    'dropped_course_id' => $courseId,
                ];
                $actionRequest->update(['status' => 'completed', 'result_payload' => $body]);
                return ['http_status' => 200, 'body' => $body];
            }

            $result = $this->enrollmentService->registerAllOrNothing($sinhVien, $actionRequest->course_ids);

            if (!$result['ok']) {
                $body = [
                    'state' => 'failed',
                    'reply' => implode(' ', $result['errors']),
                    'errors' => $result['errors'],
                ];
                $actionRequest->update([
                    'status' => 'failed',
                    'result_payload' => $body,
                ]);
                return ['http_status' => 422, 'body' => $body];
            }

            $names = collect($result['enrolled'])->map(fn($c) => "{$c['course_name']} ({$c['course_code']})")->implode(', ');
            $body = [
                'state' => 'responded',
                'reply' => "Đăng ký thành công " . count($result['enrolled']) . " học phần: {$names}. Tổng tín chỉ hiện tại: {$result['current_credits']} TC.",
                'enrolled' => $result['enrolled'],
                'current_credits' => $result['current_credits'],
            ];

            $actionRequest->update([
                'status' => 'completed',
                'result_payload' => $body,
            ]);

            return ['http_status' => 200, 'body' => $body];
        });

        return response()->json($outcome['body'], $outcome['http_status']);
    }

    public function cancel(string $id)
    {
        $user = Auth::user();
        $actionRequest = AssistantActionRequest::whereKey($id)->first();

        if (!$actionRequest || (int) $actionRequest->user_id !== (int) $user->id) {
            return response()->json(['state' => 'failed', 'reply' => 'Không tìm thấy yêu cầu hợp lệ.'], 403);
        }

        $cancelled = AssistantActionRequest::whereKey($id)->where('user_id', $user->id)
            ->where('status', 'preview_ready')->where('expires_at', '>', now())
            ->update(['status' => 'cancelled']);
        if (!$cancelled) {
            return response()->json(['state' => 'failed', 'reply' => 'Không thể hủy. Hãy kiểm tra danh sách đã đăng ký.'], 409);
        }

        return response()->json([
            'state' => 'idle',
            'reply' => 'Đã hủy bản xem trước đăng ký.',
        ]);
    }

    public function reset(Request $request)
    {
        $request->session()->forget('assistant_context');
        return response()->json(['state' => 'idle', 'reply' => 'Đã đặt lại hội thoại.']);
    }

    public function tts(Request $request)
    {
        $data = $request->validate(['text' => ['required', 'string', 'max:600']]);
        $baseUrl = rtrim((string) config('registration.assistant.ai_service_url'), '/');
        try {
            $res = Http::timeout(15)->post("{$baseUrl}/v1/tts", ['text' => $data['text']]);
            if (!$res->successful()) {
                return response()->json(['message' => 'TTS không khả dụng.'], 503);
            }
            return response($res->body(), 200, ['Content-Type' => 'audio/mpeg']);
        } catch (\Throwable $e) {
            return response()->json(['message' => 'TTS không khả dụng.'], 503);
        }
    }

    public function logCorrection(Request $request)
    {
        $data = $request->validate([
            'transcript_raw' => ['required', 'string', 'max:500'],
            'transcript_corrected' => ['required', 'string', 'max:500'],
            'intent' => ['nullable', 'string', 'max:50'],
            'course_codes' => ['nullable', 'array'],
        ]);
        $baseUrl = rtrim((string) config('registration.assistant.ai_service_url'), '/');
        try {
            $res = Http::timeout(10)->post("{$baseUrl}/v1/active-learning/correction", $data);
            return response()->json($res->successful() ? $res->json() : ['status' => 'queued_locally']);
        } catch (\Throwable $e) {
            return response()->json(['status' => 'skipped']);
        }
    }

    private function dispatchIntent(string $intent, array $courseCodes, $sinhVien, int $userId, array $aiResult): array
    {
        $base = [
            'intent' => $intent,
            'transcript_raw' => $aiResult['transcript_raw'] ?? null,
            'transcript_normalized' => $aiResult['transcript_normalized'] ?? null,
        ];

        switch ($intent) {
            case 'register_courses':
                $courses = Course::whereIn('course_code', $courseCodes)->orderBy('id')->get();
                if ($courses->isEmpty() || $courses->count() !== count($courseCodes)) {
                    return $base + [
                        'state' => 'failed',
                        'reply' => 'Không tìm thấy học phần hợp lệ trong danh mục ứng dụng.',
                    ];
                }

                $preview = $this->enrollmentService->validatePreview($sinhVien, $courses->pluck('id')->all());
                if (!$preview['ok']) {
                    return $base + [
                        'state' => 'failed',
                        'reply' => implode(' ', $preview['errors']),
                        'errors' => $preview['errors'],
                    ];
                }

                $ttl = (int) config('registration.assistant.preview_ttl_minutes', 5);
                $expiresAt = now()->addMinutes($ttl);
                $courseIds = $preview['courses']->pluck('id')->values()->all();
                $codes = $preview['courses']->pluck('course_code')->values()->all();
                $payloadHash = hash('sha256', json_encode(['u' => $userId, 's' => $sinhVien->id, 'c' => $courseIds]));

                $actionRequest = AssistantActionRequest::create([
                    'user_id' => $userId,
                    'student_id' => $sinhVien->id,
                    'action_type' => 'register_courses',
                    'course_codes' => $codes,
                    'course_ids' => $courseIds,
                    'payload_hash' => $payloadHash,
                    'status' => 'preview_ready',
                    'expires_at' => $expiresAt,
                ]);

                return $base + [
                    'state' => 'preview_ready',
                    'reply' => "Đã hiểu yêu cầu đăng ký {$preview['courses']->count()} học phần ({$preview['new_credits']} TC). Vui lòng kiểm tra và bấm Xác nhận đăng ký.",
                    'action_request_id' => $actionRequest->id,
                    'expires_at' => $expiresAt->toIso8601String(),
                    'preview' => [
                        'courses' => $preview['courses']->map(fn($c) => [
                            'id' => $c->id,
                            'course_code' => $c->course_code,
                            'course_name' => $c->course_name,
                            'credits' => $c->credits,
                        ])->values()->all(),
                        'current_credits' => $preview['current_credits'],
                        'new_credits' => $preview['new_credits'],
                        'total_after' => $preview['total_after'],
                        'max_credits' => $preview['limits']['max_credits'],
                    ],
                ];

            case 'check_availability':
                $courses = Course::withCount('enrollments')->whereIn('course_code', $courseCodes)->get();
                if ($courses->isEmpty()) {
                    return $base + [
                        'state' => 'failed',
                        'reply' => 'Không tìm thấy học phần bạn cần kiểm tra chỗ trong danh mục.',
                    ];
                }

                $lines = $courses->map(function ($c) {
                    $remaining = max(0, $c->max_seats - $c->enrolledCount());
                    return "{$c->course_name} ({$c->course_code}): còn {$remaining}/{$c->max_seats} chỗ";
                })->implode('; ');

                return $base + [
                    'state' => 'responded',
                    'reply' => "Thông tin chỗ hiện tại: {$lines}.",
                ];

            case 'list_my_enrollments':
                $enrolled = $sinhVien->courses()->orderBy('course_code')->get();
                if ($enrolled->isEmpty()) {
                    return $base + [
                        'state' => 'responded',
                        'reply' => "Sinh viên {$sinhVien->full_name} hiện chưa đăng ký học phần nào.",
                    ];
                }
                $totalCredits = $enrolled->sum('credits');
                $list = $enrolled->map(fn($c) => "{$c->course_name} ({$c->course_code}, {$c->credits} TC)")->implode(', ');

                return $base + [
                    'state' => 'responded',
                    'reply' => "Bạn đã đăng ký {$enrolled->count()} học phần (tổng {$totalCredits} TC): {$list}.",
                ];

            case 'ask_credit_limit':
                $limits = $this->enrollmentService->getLimitsForStudent($sinhVien);
                $current = (int) $sinhVien->courses()->sum('credits');
                $remaining = max(0, $limits['max_credits'] - $current);

                return $base + [
                    'state' => 'responded',
                    'reply' => "Theo quy tắc áp dụng ({$limits['rules_version']}), sinh viên khóa {$limits['khoa']} được đăng ký tối đa {$limits['max_credits']} tín chỉ (đã dùng {$current} TC, còn {$remaining} TC) và tối đa {$limits['max_courses_per_reg']} học phần mỗi lần đăng ký.",
                ];

            case 'ask_registration_window':
                $window = $this->enrollmentService->isWithinRegistrationWindow();
                return $base + [
                    'state' => 'responded',
                    'reply' => $window['message'],
                ];

            case 'drop_course':
                $courses = Course::whereIn('course_code', $courseCodes)->get();
                if ($courses->isEmpty()) {
                    return $base + ['state' => 'failed', 'reply' => 'Vui lòng nêu rõ tên hoặc mã học phần bạn muốn hủy.'];
                }
                $targetCourse = $courses->first();
                $ttl = (int) config('registration.assistant.preview_ttl_minutes', 5);
                $expiresAt = now()->addMinutes($ttl);
                $actionRequest = AssistantActionRequest::create([
                    'user_id' => $userId,
                    'student_id' => $sinhVien->id,
                    'action_type' => 'drop_course',
                    'course_codes' => [$targetCourse->course_code],
                    'course_ids' => [$targetCourse->id],
                    'payload_hash' => hash('sha256', "drop:{$userId}:{$targetCourse->id}"),
                    'status' => 'preview_ready',
                    'expires_at' => $expiresAt,
                ]);
                return $base + [
                    'state' => 'preview_ready',
                    'reply' => "Bạn muốn hủy học phần {$targetCourse->course_name} ({$targetCourse->course_code})? Vui lòng bấm Xác nhận.",
                    'action_request_id' => $actionRequest->id,
                    'expires_at' => $expiresAt->toIso8601String(),
                    'preview' => [
                        'courses' => [[
                            'id' => $targetCourse->id,
                            'course_code' => $targetCourse->course_code,
                            'course_name' => $targetCourse->course_name,
                            'credits' => $targetCourse->credits,
                        ]],
                        'current_credits' => (int) $sinhVien->courses()->sum('credits'),
                        'new_credits' => -$targetCourse->credits,
                        'total_after' => max(0, (int) $sinhVien->courses()->sum('credits') - $targetCourse->credits),
                        'max_credits' => $this->enrollmentService->getLimitsForStudent($sinhVien)['max_credits'],
                    ],
                ];

            case 'recommend_courses':
                $passedCodes = StudentTranscript::where('student_id', $sinhVien->id)
                    ->where('passed', true)
                    ->with('course')
                    ->get()
                    ->pluck('course.course_code')
                    ->filter()
                    ->values()
                    ->all();
                $enrolledCodes = $sinhVien->courses()->pluck('course_code')->all();
                $prereqs = Course::with('prerequisites')->get()
                    ->filter(fn($c) => $c->prerequisites->isNotEmpty())
                    ->mapWithKeys(fn($c) => [$c->course_code => $c->prerequisites->pluck('course_code')->all()])
                    ->all();

                $limits = $this->enrollmentService->getLimitsForStudent($sinhVien);
                $solveRes = $this->callScheduleSolver([
                    'passed_codes' => $passedCodes,
                    'enrolled_codes' => $enrolledCodes,
                    'focus_query' => $aiResult['transcript_raw'] ?? '',
                    'max_credits' => max(3, $limits['max_credits'] - (int) $sinhVien->courses()->sum('credits')),
                    'max_courses' => $limits['max_courses_per_reg'],
                    'prerequisites' => $prereqs,
                ]);
                $plan = $solveRes['plans'][0] ?? null;
                if (!$plan || empty($plan['courses'])) {
                    return $base + ['state' => 'responded', 'reply' => 'Hiện chưa có tổ hợp môn phù hợp với điều kiện tiên quyết và tín chỉ còn lại.'];
                }
                $list = collect($plan['courses'])->map(fn($c) => "{$c['course_code']} ({$c['course_name']}, {$c['credits']} TC)")->implode(', ');
                return $base + [
                    'state' => 'responded',
                    'reply' => "Gợi ý lộ trình phù hợp ({$plan['total_credits']} TC, không trùng lịch & đủ tiên quyết): {$list}.",
                    'recommended_plan' => $plan,
                ];

            default:
                $queryText = $aiResult['transcript_raw'] ?? '';
                if (preg_match('/(gợi ý|nên học|lộ trình)/iu', $queryText)) {
                    return $this->dispatchIntent('recommend_courses', $courseCodes, $sinhVien, $userId, $aiResult);
                }
                if (preg_match('/(hủy môn|bỏ môn|rút môn)/iu', $queryText) && !empty($courseCodes)) {
                    return $this->dispatchIntent('drop_course', $courseCodes, $sinhVien, $userId, $aiResult);
                }
                $ragRes = $this->callRagService($queryText);
                if ($ragRes && empty($ragRes['abstained'])) {
                    return $base + [
                        'state' => 'responded',
                        'reply' => $ragRes['answer'],
                        'citations' => $ragRes['citations'] ?? [],
                        'pipeline_version' => $aiResult['pipeline_version'] ?? null,
                    ];
                }

                return $base + [
                    'state' => 'responded',
                    'reply' => 'Yêu cầu nằm ngoài phạm vi hỗ trợ. Trợ lý hiện hỗ trợ: đăng ký học phần, kiểm tra chỗ trống, xem danh sách đã đăng ký, hỏi giới hạn tín chỉ, giờ mở đăng ký và quy chế mẫu.',
                    'pipeline_version' => $aiResult['pipeline_version'] ?? null,
                ];
        }
    }

    private function callAiService(Request $request, string $inputMode, array $context): array
    {
        $baseUrl = rtrim((string) config('registration.assistant.ai_service_url'), '/');
        $timeout = (int) config('registration.assistant.ai_service_timeout', 30);
        $catalogVersion = (string) config('registration.catalog_version', 'catalog_v1');
        $mode = $request->input('mode');

        try {
            if ($inputMode === 'audio') {
                $file = $request->file('audio');
                $multipart = [
                    'catalog_version' => $catalogVersion,
                    'context_json' => json_encode($context),
                ];
                if ($mode) {
                    $multipart['mode'] = $mode;
                }
                $response = Http::timeout($timeout)
                    ->attach('audio', file_get_contents($file->getRealPath()), $file->getClientOriginalName() ?: 'recording.webm')
                    ->post("{$baseUrl}/v1/understand/audio", $multipart);
            } else {
                $payload = [
                    'text' => $request->input('text'),
                    'catalog_version' => $catalogVersion,
                    'context' => $context,
                ];
                if ($mode) {
                    $payload['mode'] = $mode;
                }
                $response = Http::timeout($timeout)->post("{$baseUrl}/v1/understand/text", $payload);
            }

            if (!$response->successful()) {
                return ['ok' => false, 'message' => 'Dịch vụ AI tạm thời không phản hồi hợp lệ. Bạn vẫn có thể sử dụng form đăng ký thông thường.'];
            }

            $data = $response->json();
            if (!is_array($data) || !isset($data['intent'])) {
                return ['ok' => false, 'message' => 'Dữ liệu trả về từ dịch vụ AI không hợp lệ.'];
            }

            return ['ok' => true, 'data' => $data];
        } catch (\Throwable $e) {
            return ['ok' => false, 'message' => 'Không kết nối được dịch vụ AI. Bạn vẫn có thể sử dụng form đăng ký thông thường.'];
        }
    }

    private function callScheduleSolver(array $payload): ?array
    {
        $baseUrl = rtrim((string) config('registration.assistant.ai_service_url'), '/');
        $timeout = (int) config('registration.assistant.ai_service_timeout', 30);
        try {
            $res = Http::timeout($timeout)->post("{$baseUrl}/v1/schedule/solve", $payload);
            return $res->successful() ? $res->json() : null;
        } catch (\Throwable $e) {
            return null;
        }
    }

    private function callRagService(string $question): ?array
    {
        if (trim($question) === '') {
            return null;
        }
        $baseUrl = rtrim((string) config('registration.assistant.ai_service_url'), '/');
        $timeout = (int) config('registration.assistant.ai_service_timeout', 30);
        try {
            $res = Http::timeout($timeout)->post("{$baseUrl}/v1/rag/query", [
                'question' => $question,
                'top_k' => 2,
            ]);
            return $res->successful() ? $res->json() : null;
        } catch (\Throwable $e) {
            return null;
        }
    }

    private function logEvent(
        Request $request,
        ?int $userId,
        string $inputMode,
        ?string $intent,
        ?string $resolutionStatus,
        string $state,
        ?int $asrMs,
        ?int $nluMs,
        int $totalMs,
        ?string $pipelineVersion
    ): void {
        AssistantEvent::create([
            'session_id' => $request->session()->getId(),
            'user_id' => $userId,
            'input_mode' => $inputMode,
            'intent' => $intent,
            'resolution_status' => $resolutionStatus,
            'conversation_state' => $state,
            'asr_ms' => $asrMs,
            'nlu_ms' => $nluMs,
            'total_ms' => $totalMs,
            'pipeline_version' => $pipelineVersion,
            'catalog_version' => config('registration.catalog_version', 'catalog_v1'),
        ]);
    }
}
