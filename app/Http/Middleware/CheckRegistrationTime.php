<?php

namespace App\Http\Middleware;

use App\Services\EnrollmentService;
use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

class CheckRegistrationTime
{
    public function __construct(private readonly EnrollmentService $enrollmentService)
    {
    }

    /**
     * Chỉ cho phép đăng ký học phần trong giờ hành chính theo cấu hình chung.
     */
    public function handle(Request $request, Closure $next): Response
    {
        $window = $this->enrollmentService->isWithinRegistrationWindow();

        if (!$window['allowed']) {
            if ($request->expectsJson()) {
                return response()->json(['message' => $window['message']], 403);
            }

            return redirect()->route('enrollments.index')
                             ->with('time_error', $window['message']);
        }

        return $next($request);
    }
}
