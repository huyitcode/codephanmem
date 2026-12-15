<?php

use App\Http\Controllers\Admin\SemesterAdminController;
use App\Http\Controllers\AssistantController;
use App\Http\Controllers\AuthController;
use App\Http\Controllers\EnrollmentController;
use Illuminate\Support\Facades\Route;

Route::get('/', fn() => redirect()->route('enrollments.index'));

// Auth
Route::get('/login',  [AuthController::class, 'showLogin'])->name('login');
Route::post('/login', [AuthController::class, 'login'])->name('login.post');
Route::post('/logout',[AuthController::class, 'logout'])->name('logout');

// Enrollment & Assistant (yêu cầu đăng nhập)
Route::middleware('auth')->group(function () {
    Route::get('/enrollments', [EnrollmentController::class, 'index'])->name('enrollments.index');

    // Form đăng ký và lưu đều phải qua kiểm tra giờ hành chính
    Route::middleware('registration.time')->group(function () {
        Route::get('/enrollments/create', [EnrollmentController::class, 'create'])->name('enrollments.create');
        Route::post('/enrollments',       [EnrollmentController::class, 'store'])->name('enrollments.store');
    });

    // Trợ lý đăng ký học phần bằng giọng nói / văn bản
    Route::get('/assistant', [AssistantController::class, 'show'])->name('assistant.show');
    Route::post('/assistant/messages', [AssistantController::class, 'message'])->name('assistant.message');
    Route::post('/assistant/actions/{id}/confirm', [AssistantController::class, 'confirm'])->name('assistant.confirm');
    Route::post('/assistant/actions/{id}/cancel', [AssistantController::class, 'cancel'])->name('assistant.cancel');
    Route::post('/assistant/reset', [AssistantController::class, 'reset'])->name('assistant.reset');
    Route::post('/assistant/tts', [AssistantController::class, 'tts'])->name('assistant.tts');
    Route::post('/assistant/correction', [AssistantController::class, 'logCorrection'])->name('assistant.correction');

    // Quản trị & Cố vấn học tập (RBAC)
    Route::middleware('role:advisor,admin')->prefix('admin')->name('admin.')->group(function () {
        Route::get('/dashboard', [SemesterAdminController::class, 'dashboard'])->name('dashboard');
        Route::get('/semesters', [SemesterAdminController::class, 'index'])->name('semesters.index');
        Route::post('/semesters', [SemesterAdminController::class, 'storeSemester'])->name('semesters.store');
        Route::post('/semesters/{semester}/toggle', [SemesterAdminController::class, 'toggleRegistration'])->name('semesters.toggle');
        Route::post('/courses/import', [SemesterAdminController::class, 'importCourses'])->name('courses.import');
    });
});
