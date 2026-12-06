<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->string('role', 30)->default('student')->after('password')->index(); // student, advisor, admin
        });

        Schema::create('semesters', function (Blueprint $table) {
            $table->id();
            $table->string('code', 20)->unique();
            $table->string('name', 100);
            $table->boolean('is_active')->default(false)->index();
            $table->boolean('registration_open')->default(true);
            $table->timestamps();
        });

        Schema::create('course_sections', function (Blueprint $table) {
            $table->id();
            $table->foreignId('semester_id')->constrained('semesters')->onDelete('cascade');
            $table->foreignId('course_id')->constrained('courses')->onDelete('cascade');
            $table->string('section_code', 30);
            $table->string('instructor', 100)->nullable();
            $table->string('room', 50)->nullable();
            $table->string('schedule_slot', 40)->nullable()->index();
            $table->unsignedInteger('max_seats')->default(35);
            $table->timestamps();

            $table->unique(['semester_id', 'section_code'], 'semester_section_unique');
        });

        Schema::create('waitlists', function (Blueprint $table) {
            $table->id();
            $table->foreignId('semester_id')->constrained('semesters')->onDelete('cascade');
            $table->foreignId('course_section_id')->constrained('course_sections')->onDelete('cascade');
            $table->foreignId('student_id')->constrained('sinh_viens')->onDelete('cascade');
            $table->unsignedInteger('position');
            $table->string('status', 20)->default('waiting')->index(); // waiting, promoted, cancelled
            $table->timestamps();

            $table->unique(['course_section_id', 'student_id', 'status'], 'waitlist_student_active_unique');
        });

        Schema::create('student_transcripts', function (Blueprint $table) {
            $table->id();
            $table->foreignId('student_id')->constrained('sinh_viens')->onDelete('cascade');
            $table->foreignId('course_id')->constrained('courses')->onDelete('cascade');
            $table->string('semester_code', 20);
            $table->decimal('grade', 4, 2)->nullable();
            $table->boolean('passed')->default(true);
            $table->timestamps();

            $table->unique(['student_id', 'course_id', 'semester_code'], 'transcript_unique');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('student_transcripts');
        Schema::dropIfExists('waitlists');
        Schema::dropIfExists('course_sections');
        Schema::dropIfExists('semesters');
        Schema::table('users', function (Blueprint $table) {
            $table->dropColumn('role');
        });
    }
};
