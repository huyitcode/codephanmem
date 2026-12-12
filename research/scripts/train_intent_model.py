"""Huấn luyện, hiệu chuẩn và lưu bộ phân loại ý định (TF-IDF + LogisticRegression) kèm ECE."""

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.intent import IntentClassifier, INTENT_LABELS
from research.scripts.validate_manifest import validate_manifest


def expected_calibration_error(confidences: list[float], correct: list[bool], n_bins: int = 10) -> float:
    if not confidences:
        return 0.0
    ece = 0.0
    n = len(confidences)
    for b in range(n_bins):
        lo, hi = b / n_bins, (b + 1) / n_bins
        idx = [i for i, c in enumerate(confidences) if (lo <= c < hi) or (b == n_bins - 1 and c == 1.0)]
        if not idx:
            continue
        acc = sum(1 for i in idx if correct[i]) / len(idx)
        avg_conf = sum(confidences[i] for i in idx) / len(idx)
        ece += (len(idx) / n) * abs(acc - avg_conf)
    return round(ece, 4)


def main() -> None:
    if len(sys.argv) < 2:
        print("Cách dùng: python train_intent_model.py <manifest.jsonl> [out_model.joblib]")
        sys.exit(1)

    manifest_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT_DIR / "research" / "results" / "intent_model.joblib"

    errors = validate_manifest(manifest_path, collected=True)
    if errors:
        raise ValueError("\n".join(errors[:10]))
    with open(manifest_path, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]

    train_recs = [r for r in records if r["split"] == "train"]
    dev_recs = [r for r in records if r["split"] == "dev"]
    if not dev_recs or {r["intent"] for r in train_recs} != set(INTENT_LABELS):
        raise ValueError("Cần đủ sáu ý định train và tập dev độc lập")

    best_c = 2.0
    best_acc = -1.0
    for c_val in (0.5, 1.0, 2.0, 5.0):
        clf = IntentClassifier()
        clf.fit([r["transcript_ref"] for r in train_recs], [r["intent"] for r in train_recs], c_param=c_val)
        preds = [clf.predict(r["transcript_ref"]) for r in dev_recs]
        acc = sum(1 for r, p in zip(dev_recs, preds) if r["intent"] == p["intent"]) / len(dev_recs)
        if acc > best_acc:
            best_acc = acc
            best_c = c_val

    final_clf = IntentClassifier()
    final_clf.fit([r["transcript_ref"] for r in train_recs], [r["intent"] for r in train_recs], c_param=best_c)
    final_clf.save(out_path)

    dev_preds = [final_clf.predict(r["transcript_ref"]) for r in dev_recs]
    ece = expected_calibration_error(
        [p["confidence"] for p in dev_preds],
        [r["intent"] == p["intent"] for r, p in zip(dev_recs, dev_preds)],
    )
    print(f"Đã lưu mô hình tại {out_path} | Best C={best_c} | Dev Acc={best_acc:.4f} | Dev ECE={ece:.4f}")


if __name__ == "__main__":
    main()
