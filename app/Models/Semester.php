<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Semester extends Model
{
    protected $fillable = ['code', 'name', 'is_active', 'registration_open'];

    protected $casts = [
        'is_active' => 'boolean',
        'registration_open' => 'boolean',
    ];

    public function sections(): HasMany
    {
        return $this->hasMany(CourseSection::class);
    }
}
