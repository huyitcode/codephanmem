<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Concerns\HasUuids;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class AssistantEvent extends Model
{
    use HasUuids;

    protected $fillable = [
        'session_id',
        'user_id',
        'input_mode',
        'intent',
        'resolution_status',
        'conversation_state',
        'asr_ms',
        'nlu_ms',
        'total_ms',
        'pipeline_version',
        'catalog_version',
        'metadata',
    ];

    protected $casts = [
        'metadata' => 'array',
    ];

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
