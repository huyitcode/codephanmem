"""Bộ phân loại ý định dựa trên PhoBERT (vinai/phobert-base-v2) cho thí nghiệm đối chứng Deep Learning."""

from pathlib import Path
from typing import Any

from .catalog import normalize_text
from .intent import INTENT_LABELS


class PhoBertIntentClassifier:
    """
    Wrapper huấn luyện và suy luận PhoBERT cho 6 ý định SLU.
    Yêu cầu thư viện `transformers` và `torch` (tùy chọn cho Phase B).
    """

    def __init__(self, model_name_or_path: str = "vinai/phobert-base-v2"):
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
        except ImportError as exc:
            raise RuntimeError(
                "PhoBertIntentClassifier yêu cầu cài đặt `transformers` và `torch`."
            ) from exc

        self._torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name_or_path)
        self.label2id = {lbl: i for i, lbl in enumerate(INTENT_LABELS)}
        self.id2label = {i: lbl for i, lbl in enumerate(INTENT_LABELS)}
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name_or_path,
            num_labels=len(INTENT_LABELS),
            id2label=self.id2label,
            label2id=self.label2id,
        ).to(self.device)

    def fit(self, texts: list[str], labels: list[str], epochs: int = 5, lr: float = 3e-5, batch_size: int = 16) -> None:
        torch = self._torch
        self.model.train()
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=0.01)
        norm_texts = [normalize_text(t) for t in texts]
        y_ids = [self.label2id[y] for y in labels]

        for _ in range(epochs):
            for start in range(0, len(norm_texts), batch_size):
                batch_x = norm_texts[start : start + batch_size]
                batch_y = torch.tensor(y_ids[start : start + batch_size], device=self.device)
                enc = self.tokenizer(batch_x, padding=True, truncation=True, max_length=64, return_tensors="pt").to(self.device)
                optimizer.zero_grad()
                out = self.model(**enc, labels=batch_y)
                out.loss.backward()
                optimizer.step()

    def save(self, out_dir: Path) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        self.model.save_pretrained(out_dir)
        self.tokenizer.save_pretrained(out_dir)

    def predict(self, text: str) -> dict[str, Any]:
        torch = self._torch
        self.model.eval()
        norm = normalize_text(text)
        enc = self.tokenizer([norm], padding=True, truncation=True, max_length=64, return_tensors="pt").to(self.device)
        with torch.no_grad():
            logits = self.model(**enc).logits
            probs = torch.softmax(logits, dim=-1)[0]
            best_idx = int(torch.argmax(probs).item())
            conf = float(probs[best_idx].item())
        return {
            "intent": self.id2label[best_idx],
            "confidence": round(conf, 4),
        }
