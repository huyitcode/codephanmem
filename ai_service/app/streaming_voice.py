"""VAD (Voice Activity Detection) và TTS (Text-to-Speech) cho hội thoại giọng nói 2 chiều."""

import io
from typing import Any

import numpy as np


def has_speech_activity(samples: np.ndarray, rms_threshold: float = 0.008) -> bool:
    """Kiểm tra mức năng lượng RMS để lọc đoạn im lặng trước khi gọi ASR."""
    if samples.size == 0:
        return False
    rms = float(np.sqrt(np.mean(samples.astype(np.float64) ** 2)))
    return rms >= rms_threshold


def build_voice_confirmation_text(courses: list[dict[str, Any]], total_credits: int) -> str:
    names = ", ".join(c["course_name"] for c in courses)
    return f"Bạn muốn đăng ký {len(courses)} học phần gồm {names}, tổng {total_credits} tín chỉ. Vui lòng xác nhận để hoàn tất."


def synthesize_vietnamese_mp3(text: str) -> bytes:
    """Sinh âm thanh MP3 tiếng Việt bằng gTTS (nếu đã cài đặt)."""
    try:
        from gtts import gTTS
    except ImportError as exc:
        raise RuntimeError("Chưa cài đặt gTTS cho tính năng đọc phản hồi.") from exc

    buf = io.BytesIO()
    gTTS(text=text, lang="vi").write_to_fp(buf)
    return buf.getvalue()
