import os
import tempfile
import time
import wave
from typing import Any

import numpy as np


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

    @staticmethod
    def _decode_to_float32_16k(file_path: str, suffix: str) -> np.ndarray:
        if suffix.lower() == ".wav":
            with wave.open(file_path, "rb") as wf:
                channels = wf.getnchannels()
                sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
            samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            if channels > 1:
                samples = samples.reshape(-1, channels).mean(axis=1)
            if sr == 16000:
                return samples

        import av
        resampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
        chunks = []
        with av.open(file_path, mode="r") as container:
            for frame in container.decode(audio=0):
                for resampled in resampler.resample(frame):
                    chunks.append(resampled.to_ndarray()[0])
        if not chunks:
            return np.zeros(0, dtype=np.float32)
        return np.concatenate(chunks).astype(np.float32)

    def transcribe_bytes(
        self,
        audio_bytes: bytes,
        suffix: str = ".webm",
        initial_prompt: str | None = None,
    ) -> dict[str, Any]:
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
            audio_input = self._decode_to_float32_16k(tmp_path, suffix)
            if self._backend == "faster-whisper":
                kwargs = {"language": "vi"}
                if initial_prompt:
                    kwargs["initial_prompt"] = initial_prompt
                segments, _ = self._engine.transcribe(audio_input, **kwargs)
                text = " ".join(seg.text.strip() for seg in segments).strip()
            else:
                kwargs = {"language": "vi"}
                if initial_prompt:
                    kwargs["initial_prompt"] = initial_prompt
                result = self._engine.transcribe(audio_input, **kwargs)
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
