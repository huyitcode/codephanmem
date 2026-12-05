<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('assistant_action_requests', function (Blueprint $table) {
            $table->uuid('id')->primary();
            $table->foreignId('user_id')
                  ->constrained('users')
                  ->onDelete('cascade');
            $table->foreignId('student_id')
                  ->constrained('sinh_viens')
                  ->onDelete('cascade');
            $table->string('action_type', 50)->default('register_courses');
            $table->json('course_codes');
            $table->json('course_ids');
            $table->string('payload_hash', 64)->index();
            $table->string('status', 30)->default('preview_ready')->index(); // preview_ready, committing, completed, cancelled, expired, failed
            $table->timestamp('expires_at');
            $table->json('result_payload')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('assistant_action_requests');
    }
};
