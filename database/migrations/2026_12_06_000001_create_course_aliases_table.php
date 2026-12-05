<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('course_aliases', function (Blueprint $table) {
            $table->id();
            $table->foreignId('course_id')
                  ->constrained('courses')
                  ->onDelete('cascade');
            $table->string('alias', 150);
            $table->string('normalized_alias', 150)->index();
            $table->string('alias_type', 40)->default('abbreviation'); // full_name, abbreviation, code_reading, informal
            $table->string('catalog_version', 40)->default('catalog_v1')->index();
            $table->timestamps();

            $table->unique(['course_id', 'normalized_alias', 'catalog_version'], 'course_alias_unique');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('course_aliases');
    }
};
