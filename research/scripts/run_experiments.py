"""Chạy đối chứng B0, B1, P, P-N, P-M trên dữ liệu manifest và tính metric + bootstrap CI."""

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.catalog import load_catalog
from ai_service.app.course_resolver import resolve_courses
from ai_service.app.intent import IntentClassifier


def evaluate_predictions(records: list[dict], preds: list[dict]) -> dict[str, float]:
    # 1. Intent Macro-F1
    intents = sorted({r["intent"] for r in records})
    f1s = []
    for intent in intents:
        tp = sum(1 for r, p in zip(records, preds) if r["intent"] == intent and p["intent"] == intent)
        fp = sum(1 for r, p in zip(records, preds) if r["intent"] != intent and p["intent"] == intent)
        fn = sum(1 for r, p in zip(records, preds) if r["intent"] == intent and p["intent"] != intent)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1s.append((2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0)
    intent_macro_f1 = sum(f1s) / len(f1s) if f1s else 0.0

    # 2. Course Set Exact Match & Semantic Exact Match (trên câu có môn xác định duy nhất)
    resolved_items = [
        (r, p) for r, p in zip(records, preds)
        if r["intent"] in ("register_courses", "check_availability") and r["resolution_status"] == "resolved"
    ]
    course_em = (
        sum(1 for r, p in resolved_items if set(r["course_codes"]) == set(p["course_codes"]) and not p["requires_clarification"])
        / len(resolved_items)
        if resolved_items else 0.0
    )
    semantic_em = (
        sum(
            1 for r, p in resolved_items
            if r["intent"] == p["intent"]
            and set(r["course_codes"]) == set(p["course_codes"])
            and not p["requires_clarification"]
        )
        / len(resolved_items)
        if resolved_items else 0.0
    )

    # 3. Auto-resolution precision & coverage
    entity_items = [
        (r, p) for r, p in zip(records, preds)
        if r["intent"] in ("register_courses", "check_availability")
    ]
    auto_resolved = [(r, p) for r, p in entity_items if not p["requires_clarification"]]
    auto_correct = sum(
        1 for r, p in auto_resolved
        if r["resolution_status"] == "resolved" and set(r["course_codes"]) == set(p["course_codes"])
    )
    auto_precision = auto_correct / len(auto_resolved) if auto_resolved else 0.0
    auto_coverage = len(auto_resolved) / len(entity_items) if entity_items else 0.0

    return {
        "intent_macro_f1": round(intent_macro_f1, 4),
        "course_set_em": round(course_em, 4),
        "semantic_em": round(semantic_em, 4),
        "auto_precision": round(auto_precision, 4),
        "auto_coverage": round(auto_coverage, 4),
    }


def cluster_bootstrap_diff(
    records: list[dict],
    preds_p: list[dict],
    preds_b1: list[dict],
    metric_key: str = "semantic_em",
    n_iter: int = 2000,
    seed: int = 42,
) -> tuple[float, float, float]:
    by_speaker_idx: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(records):
        by_speaker_idx[r["speaker_id"]].append(i)

    speakers = list(by_speaker_idx.keys())
    if not speakers:
        return 0.0, 0.0, 0.0

    rng = random.Random(seed)
    diffs = []
    for _ in range(n_iter):
        sampled_speakers = rng.choices(speakers, k=len(speakers))
        indices = [idx for spk in sampled_speakers for idx in by_speaker_idx[spk]]
        sub_r = [records[i] for i in indices]
        sub_p = [preds_p[i] for i in indices]
        sub_b1 = [preds_b1[i] for i in indices]
        diffs.append(evaluate_predictions(sub_p and sub_r, sub_p)[metric_key] - evaluate_predictions(sub_r, sub_b1)[metric_key])

    diffs.sort()
    mean_diff = sum(diffs) / len(diffs)
    ci_low = diffs[int(0.025 * len(diffs))]
    ci_high = diffs[int(0.975 * len(diffs))]
    return round(mean_diff * 100, 2), round(ci_low * 100, 2), round(ci_high * 100, 2)


def run(manifest_path: Path, config_path: Path) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    catalog = load_catalog(ROOT_DIR / "research" / f"{cfg['catalog_version']}.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        all_records = [json.loads(line) for line in f if line.strip()]

    train_records = [r for r in all_records if r["split"] == "train"]
    test_records = [r for r in all_records if r["split"] == "test"]
    if not test_records:
        raise ValueError("Manifest không có bản ghi tập test.")

    clf = IntentClassifier()
    if train_records:
        clf.fit([r["transcript_ref"] for r in train_records], [r["intent"] for r in train_records])

    results = {}
    all_preds = {}
    for mode in cfg["modes"]:
        preds = []
        for rec in test_records:
            text_input = rec.get("transcript_asr") or rec["transcript_ref"]
            intent_res = clf.predict(text_input)
            if intent_res["intent"] in ("register_courses", "check_availability"):
                res = resolve_courses(
                    text_input,
                    catalog,
                    mode=mode,
                    fuzzy_threshold=cfg["fuzzy_threshold"],
                    margin_threshold=cfg["margin_threshold"],
                )
            else:
                res = {"course_codes": [], "requires_clarification": False}
            preds.append({
                "intent": intent_res["intent"],
                "course_codes": res["course_codes"],
                "requires_clarification": res["requires_clarification"],
            })
        all_preds[mode] = preds
        results[mode] = evaluate_predictions(test_records, preds)

    if "P" in all_preds and "B1" in all_preds:
        diff, lo, hi = cluster_bootstrap_diff(
            test_records,
            all_preds["P"],
            all_preds["B1"],
            metric_key="semantic_em",
            n_iter=cfg.get("bootstrap_iterations", 2000),
            seed=cfg.get("random_seed", 42),
        )
        results["P_minus_B1_semantic_em_pp"] = {
            "mean_pp": diff,
            "ci95_low_pp": lo,
            "ci95_high_pp": hi,
        }

    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Cách dùng: python run_experiments.py <manifest.jsonl>")
        sys.exit(1)

    out = run(Path(sys.argv[1]), ROOT_DIR / "research" / "configs" / "experiments.json")
    print(json.dumps(out, ensure_ascii=False, indent=2))
