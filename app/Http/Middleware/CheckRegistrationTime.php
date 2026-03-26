<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

class CheckRegistrationTime
{
    /**
     * Chỉ cho phép đăng ký học phần trong giờ hành chính: 07:00 – 17:00.
     */
    public function handle(Request $request, Closure $next): Response
    {
        $hour = now()->hour; // 0 - 23

        if ($hour < 7 || $hour >= 17) {
            $message = 'Hệ thống chỉ mở đăng ký học phần trong giờ hành chính từ 07:00 đến 17:00. '
                     . 'Thời điểm hiện tại: ' . now()->format('H:i') . '.';

            if ($request->expectsJson()) {
                return response()->json(['message' => $message], 403);
            }

            return redirect()->route('enrollments.index')
                             ->with('time_error', $message);
        }

        return $next($request);
    }
}
