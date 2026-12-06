"""Cấu hình và bộ nạp dữ liệu cho Whisper LoRA Domain Adaptation (huấn luyện trên GPU/Colab)."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class WhisperLoRAConfig:
    base_model: str = "openai/whisper-small"
    language: str = "vi"
    task: str = "transcribe"
    lora_r: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.05
    target_modules: tuple[str, ...] = ("q_proj", "v_proj")
    learning_rate: float = 1e-4
    num_train_epochs: int = 5
    per_device_train_batch_size: int = 8


def load_whisper_training_pairs(manifest_path: Path, split: str = "train") -> list[dict[str, Any]]:
    pairs = []
    with open(manifest_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("split") == split and rec.get("transcript_ref"):
                pairs.append({
                    "utterance_id": rec["utterance_id"],
                    "audio_path": rec["audio_path"],
                    "text": rec["transcript_ref"],
                })
    return pairs


def prepare_lora_peft_model(cfg: WhisperLoRAConfig):
    """Khởi tạo Whisper + LoRA (yêu cầu `transformers` và `peft`)."""
    try:
        from peft import LoraConfig, get_peft_model
        from transformers import WhisperForConditionalGeneration
    except ImportError as exc:
        raise RuntimeError("Cần cài `transformers` và `peft` để huấn luyện Whisper LoRA.") from exc

    model = WhisperForConditionalGeneration.from_pretrained(cfg.base_model)
    lora_cfg = LoraConfig(
        r=cfg.lora_r,
        lora_alpha=cfg.lora_alpha,
        target_modules=list(cfg.target_modules),
        lora_dropout=cfg.lora_dropout,
        bias="none",
    )
    return get_peft_model(model, lora_cfg)


def export_lora_config(cfg: WhisperLoRAConfig, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(asdict(cfg), ensure_ascii=False, indent=2), encoding="utf-8")
