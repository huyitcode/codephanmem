<?php

use App\Http\Controllers\AuthController;
use App\Http\Controllers\EnrollmentController;
use Illuminate\Support\Facades\Route;

Route::get('/', fn() => redirect()->route('enrollments.index'));

// Auth
Route::get('/login',  [AuthController::class, 'showLogin'])->name('login');
Route::post('/login', [AuthController::class, 'login'])->name('login.post');
Route::post('/logout',[AuthController::class, 'logout'])->name('logout');

// Enrollment (yêu cầu đăng nhập)
Route::middleware('auth')->group(function () {
    Route::get('/enrollments', [EnrollmentController::class, 'index'])->name('enrollments.index');

    // Form đăng ký và lưu đều phải qua kiểm tra giờ hành chính
    Route::middleware('registration.time')->group(function () {
        Route::get('/enrollments/create', [EnrollmentController::class, 'create'])->name('enrollments.create');
        Route::post('/enrollments',       [EnrollmentController::class, 'store'])->name('enrollments.store');
    });
});
