<?php

return [
    /*
    |--------------------------------------------------------------------------
    | Quy tắc đăng ký học phần dùng chung (MVP / Mô phỏng nghiên cứu)
    |--------------------------------------------------------------------------
    | Nguồn cấu hình duy nhất cho middleware kiểm tra giờ, EnrollmentService
    | và các câu trả lời hỏi đáp quy tắc của Trợ lý học vụ.
    */

    'rules_version' => env('REGISTRATION_RULES_VERSION', 'rules_v1'),
    'catalog_version' => env('REGISTRATION_CATALOG_VERSION', 'catalog_v1'),
    'is_simulated_rules' => true,

    'timezone' => env('REGISTRATION_TIMEZONE', 'Asia/Ho_Chi_Minh'),

    'window' => [
        'start_hour' => (int) env('REGISTRATION_START_HOUR', 7),
        'end_hour' => (int) env('REGISTRATION_END_HOUR', 17), // Mở từ 07:00 đến trước 17:00
    ],

    'limits' => [
        'credit_base' => 15,
        'credit_divisor' => 10,
        'courses_base' => 2,
        'courses_modulo' => 3,
    ],

    'assistant' => [
        'preview_ttl_minutes' => 5,
        'max_clarification_turns' => 2,
        'max_audio_seconds' => 15,
        'ai_service_url' => env('AI_SERVICE_URL', 'http://127.0.0.1:8001'),
        'ai_service_timeout' => (int) env('AI_SERVICE_TIMEOUT', 30),
    ],
];
