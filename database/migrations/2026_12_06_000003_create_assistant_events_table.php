<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('assistant_events', function (Blueprint $table) {
            $table->uuid('id')->primary();
            $table->string('session_id', 100)->nullable()->index();
            $table->foreignId('user_id')
                  ->nullable()
                  ->constrained('users')
                  ->onDelete('set null');
            $table->string('input_mode', 20)->default('text'); // text, audio
            $table->string('intent', 50)->nullable()->index();
            $table->string('resolution_status', 30)->nullable();
            $table->string('conversation_state', 30);
            $table->unsignedInteger('asr_ms')->nullable();
            $table->unsignedInteger('nlu_ms')->nullable();
            $table->unsignedInteger('total_ms')->nullable();
            $table->string('pipeline_version', 60)->nullable();
            $table->string('catalog_version', 40)->nullable();
            $table->json('metadata')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('assistant_events');
    }
};
