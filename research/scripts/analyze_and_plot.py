"""Phân tích thống kê nâng cao: McNemar's test, Risk-Coverage (AURC), Confusion Matrix và Error Taxonomy."""

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))


def mcnemar_test(correct_a: list[bool], correct_b: list[bool]) -> dict[str, float]:
    """
    Kiểm định McNemar (với hiệu chỉnh liên tục Edwards) trên cặp dự đoán đúng/sai của 2 mô hình.
    b: A đúng, B sai; c: A sai, B đúng.
    """
    b = sum(1 for a, bb in zip(correct_a, correct_b) if a and not bb)
    c = sum(1 for a, bb in zip(correct_a, correct_b) if not a and bb)
    if (b + c) == 0:
        return {"b": 0, "c": 0, "chi2": 0.0, "p_value": 1.0}

    chi2 = ((abs(b - c) - 1) ** 2) / (b + c) if abs(b - c) > 0 else 0.0
    # Xấp xỉ p-value từ phân phối chi-squared (df=1): erfc(sqrt(chi2 / 2))
    p_value = math.erfc(math.sqrt(chi2 / 2.0))
    return {"b": b, "c": c, "chi2": round(chi2, 4), "p_value": round(p_value, 6)}


def compute_risk_coverage(scores: list[float], correct: list[bool]) -> dict[str, Any]:
    """
    Tính đường cong Risk-Coverage và chỉ số AURC (Area Under Risk-Coverage Curve).
    scores: độ tin cậy / điểm xếp hạng của mô hình; càng cao càng tự tin.
    """
    if not scores:
        return {"aurc": 0.0, "points": []}

    paired = sorted(zip(scores, correct), key=lambda x: x[0], reverse=True)
    n = len(paired)
    points = []
    cum_errors = 0
    for k, (_, is_ok) in enumerate(paired, start=1):
        if not is_ok:
            cum_errors += 1
        coverage = k / n
        risk = cum_errors / k
        points.append({"coverage": round(coverage, 4), "risk": round(risk, 4)})

    # Tích phân hình thang cho AURC
    aurc = 0.0
    for i in range(1, len(points)):
        dx = points[i]["coverage"] - points[i - 1]["coverage"]
        aurc += 0.5 * (points[i]["risk"] + points[i - 1]["risk"]) * dx

    return {"aurc": round(aurc, 4), "points": points}


def build_confusion_matrix(y_true: list[str], y_pred: list[str], labels: list[str]) -> dict[str, dict[str, int]]:
    matrix = {lbl: {lbl2: 0 for lbl2 in labels} for lbl in labels}
    for yt, yp in zip(y_true, y_pred):
        if yt in matrix and yp in matrix[yt]:
            matrix[yt][yp] += 1
    return matrix


def classify_error_taxonomy(record: dict[str, Any], pred: dict[str, Any]) -> str | None:
    """Phân loại nguyên nhân lỗi cho từng mẫu dự đoán sai."""
    if pred["intent"] != record["intent"]:
        return "intent_error"

    if record["intent"] not in ("register_courses", "check_availability"):
        return None

    true_codes = set(record.get("course_codes", []))
    pred_codes = set(pred.get("course_codes", []))

    if record.get("resolution_status") in ("ambiguous", "missing"):
        return None if pred.get("requires_clarification") else "ambiguity_error"

    if record.get("resolution_status") == "unknown_course":
        return None if pred.get("requires_clarification") else "unknown_course_error"

    if true_codes == pred_codes and not pred.get("requires_clarification"):
        return None

    if len(true_codes) > 1:
        return "multi_course_error"
    if any(ch.isdigit() for code in true_codes for ch in code) and "transcript_asr" in record:
        return "asr_or_code_error"
    return "course_mapping_error"


def summarize_errors(records: list[dict[str, Any]], preds: list[dict[str, Any]]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for r, p in zip(records, preds):
        err = classify_error_taxonomy(r, p)
        if err:
            counts[err] += 1
    return dict(counts)


def try_save_plots(risk_curves: dict[str, list[dict[str, float]]], out_dir: Path) -> list[str]:
    saved = []
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return saved

    out_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(7, 4.5))
    for name, pts in risk_curves.items():
        if not pts:
            continue
        xs = [p["coverage"] for p in pts]
        ys = [p["risk"] for p in pts]
        plt.plot(xs, ys, label=name)
    plt.xlabel("Coverage")
    plt.ylabel("Risk (Error Rate)")
    plt.title("Risk-Coverage Curve")
    plt.legend()
    plt.grid(True, alpha=0.3)
    out_file = out_dir / "risk_coverage_curve.png"
    plt.tight_layout()
    plt.savefig(out_file, dpi=150)
    plt.close()
    saved.append(str(out_file))
    return saved
