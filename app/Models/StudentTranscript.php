<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class StudentTranscript extends Model
{
    protected $fillable = ['student_id', 'course_id', 'semester_code', 'grade', 'passed'];

    protected $casts = [
        'passed' => 'boolean',
        'grade' => 'float',
    ];

    public function sinhVien(): BelongsTo
    {
        return $this->belongsTo(SinhVien::class, 'student_id');
    }

    public function course(): BelongsTo
    {
        return $this->belongsTo(Course::class);
    }
}
