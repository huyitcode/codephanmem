"""Tạo bản âm thanh nhiễu SNR = 10 dB từ tệp WAV gốc (sau khi đã chia train/dev/test)."""

import json
import sys
import wave
from pathlib import Path

import numpy as np


def read_wav_int16(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1, "Yêu cầu WAV mono"
        assert wf.getsampwidth() == 2, "Yêu cầu WAV PCM 16-bit"
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64), sr


def write_wav_int16(path: Path, data: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(np.round(data), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(clipped.tobytes())


def mix_snr(clean: np.ndarray, noise: np.ndarray, snr_db: float = 10.0, rng: np.random.Generator | None = None) -> np.ndarray:
    if len(noise) < len(clean):
        repeats = int(np.ceil(len(clean) / len(noise)))
        noise = np.tile(noise, repeats)
    start = int(rng.integers(0, max(1, len(noise) - len(clean) + 1))) if rng is not None else 0
    noise_seg = noise[start : start + len(clean)]

    p_clean = np.mean(clean ** 2) + 1e-12
    p_noise = np.mean(noise_seg ** 2) + 1e-12
    scale = np.sqrt(p_clean / (p_noise * (10 ** (snr_db / 10.0))))
    return clean + scale * noise_seg


def main() -> None:
    if len(sys.argv) < 4:
        print("Cách dùng: python add_noise_snr10.py <manifest_clean.jsonl> <noise.wav> <manifest_noise_out.jsonl>")
        sys.exit(1)

    manifest_in = Path(sys.argv[1])
    noise_wav = Path(sys.argv[2])
    manifest_out = Path(sys.argv[3])

    noise, noise_sr = read_wav_int16(noise_wav)
    rng = np.random.default_rng(42)

    out_records = []
    with open(manifest_in, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            clean_path = Path(rec["audio_path"])
            if not clean_path.exists():
                raise FileNotFoundError(clean_path)
            clean, sr = read_wav_int16(clean_path)
            if sr != noise_sr:
                raise ValueError(f"Sample rate không khớp ({sr} != {noise_sr}): {clean_path}")

            noisy = mix_snr(clean, noise, snr_db=10.0, rng=rng)
            noisy_path = Path("research/audio/noise_10db") / clean_path.name
            write_wav_int16(noisy_path, noisy, sr)

            noisy_rec = dict(rec)
            for field in ("transcript_asr", "asr_ms", "asr_model"):
                noisy_rec.pop(field, None)
            noisy_rec["utterance_id"] = f"{rec['utterance_id']}_n10"
            noisy_rec["audio_path"] = str(noisy_path).replace("\\", "/")
            noisy_rec["condition"] = "noise_10db"
            noisy_rec["parent_utterance_id"] = rec["utterance_id"]
            out_records.append(noisy_rec)

    with open(manifest_out, "w", encoding="utf-8") as f:
        for r in out_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Đã tạo {len(out_records)} bản nhiễu SNR 10 dB -> {manifest_out}")


if __name__ == "__main__":
    main()
