<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class CourseAlias extends Model
{
    protected $fillable = [
        'course_id',
        'alias',
        'normalized_alias',
        'alias_type',
        'catalog_version',
    ];

    public function course(): BelongsTo
    {
        return $this->belongsTo(Course::class);
    }
}
