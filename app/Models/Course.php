<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsToMany;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Course extends Model
{
    protected $fillable = ['course_code', 'course_name', 'max_seats', 'credits', 'schedule_slot'];

    public function enrollments(): HasMany
    {
        return $this->hasMany(Enrollment::class, 'course_id');
    }

    public function sinhViens(): BelongsToMany
    {
        return $this->belongsToMany(SinhVien::class, 'enrollments', 'course_id', 'student_id')
                    ->withPivot('registered_at')
                    ->withTimestamps();
    }

    public function aliases(): HasMany
    {
        return $this->hasMany(CourseAlias::class);
    }

    public function prerequisites(): BelongsToMany
    {
        return $this->belongsToMany(Course::class, 'course_prerequisites', 'course_id', 'prerequisite_course_id');
    }

    public function enrolledCount(): int
    {
        return $this->enrollments_count ?? $this->enrollments()->count();
    }

    public function hasSeatsAvailable(): bool
    {
        return $this->enrolledCount() < $this->max_seats;
    }
}
