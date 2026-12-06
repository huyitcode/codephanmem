<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('courses', function (Blueprint $table) {
            $table->string('schedule_slot', 40)->nullable()->after('credits')->index();
        });

        Schema::create('course_prerequisites', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')
                  ->constrained('courses')
                  ->onDelete('cascade');
            $table->foreignId('prerequisite_course_id')
                  ->constrained('courses')
                  ->onDelete('cascade');
            $table->timestamps();

            $table->unique(['course_id', 'prerequisite_course_id'], 'course_prereq_unique');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('course_prerequisites');
        Schema::table('courses', function (Blueprint $table) {
            $table->dropColumn('schedule_slot');
        });
    }
};
