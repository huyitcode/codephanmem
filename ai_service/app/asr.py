import os
import tempfile
import time
from typing import Any


class AsrEngine:
    """Wrapper cho Whisper / faster-whisper. Tự động nạp khi cần xử lý âm thanh."""

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._engine = None
        self._backend = None

    def _ensure_loaded(self) -> None:
        if self._engine is not None:
            return
        try:
            from faster_whisper import WhisperModel
            self._engine = WhisperModel(self.model_size, device="cpu", compute_type="int8")
            self._backend = "faster-whisper"
            return
        except ImportError:
            pass

        try:
            import whisper
            self._engine = whisper.load_model(self.model_size)
            self._backend = "openai-whisper"
            return
        except ImportError:
            self._backend = None

    def transcribe_bytes(self, audio_bytes: bytes, suffix: str = ".webm") -> dict[str, Any]:
        t0 = time.perf_counter()
        self._ensure_loaded()
        if self._engine is None:
            raise RuntimeError(
                "Chưa cài đặt engine ASR (faster-whisper hoặc openai-whisper). "
                "Vui lòng cài đặt trong môi trường Python hoặc sử dụng nhập văn bản."
            )

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            if self._backend == "faster-whisper":
                segments, _ = self._engine.transcribe(tmp_path, language="vi")
                text = " ".join(seg.text.strip() for seg in segments).strip()
            else:
                result = self._engine.transcribe(tmp_path, language="vi")
                text = (result.get("text") or "").strip()
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        elapsed_ms = int(round((time.perf_counter() - t0) * 1000))
        return {
            "text": text,
            "asr_ms": elapsed_ms,
            "backend": self._backend,
            "model_size": self.model_size,
        }
