<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Concerns\HasUuids;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class AssistantActionRequest extends Model
{
    use HasUuids;

    protected $fillable = [
        'user_id',
        'student_id',
        'action_type',
        'course_codes',
        'course_ids',
        'payload_hash',
        'status',
        'expires_at',
        'result_payload',
    ];

    protected $casts = [
        'course_codes' => 'array',
        'course_ids' => 'array',
        'result_payload' => 'array',
        'expires_at' => 'datetime',
    ];

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    public function sinhVien(): BelongsTo
    {
        return $this->belongsTo(SinhVien::class, 'student_id');
    }

    public function isExpired(): bool
    {
        return $this->expires_at->isPast();
    }
}
