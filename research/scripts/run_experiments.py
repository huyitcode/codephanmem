"""Đánh giá T0 và các bộ ánh xạ trên cùng dữ liệu, mô hình và danh mục."""

import json
import random
import argparse
import time
from collections import Counter
import numpy as np
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from research.scripts.analyze_and_plot import classify_error_taxonomy
from research.scripts.validate_manifest import validate_manifest
from ai_service.app.catalog import load_catalog
from ai_service.app.course_resolver import resolve_courses
from ai_service.app.intent import IntentClassifier


def evaluate_predictions(records: list[dict], preds: list[dict]) -> dict[str, float]:
    # 1. Intent Macro-F1
    if len(records) != len(preds):
        raise ValueError("Sai số lượng dự đoán")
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
    auto_resolved = [(r, p) for r, p in entity_items if p["intent"] == r["intent"] and p["course_codes"] and not p["requires_clarification"]]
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
        "resolved_n": len(resolved_items),
        "entity_n": len(entity_items),
        "auto_n": len(auto_resolved),
        "auto_correct": auto_correct,
        "auto_precision": round(auto_precision, 4) if auto_resolved else None,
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
        diffs.append(evaluate_predictions(sub_r, sub_p)[metric_key] - evaluate_predictions(sub_r, sub_b1)[metric_key])

    diffs.sort()
    mean_diff = sum(diffs) / len(diffs)
    ci_low = diffs[int(0.025 * len(diffs))]
    ci_high = diffs[int(0.975 * len(diffs))]
    return round(mean_diff * 100, 2), round(ci_low * 100, 2), round(ci_high * 100, 2)


def run(manifest_path: Path, config_path: Path, *, model=None, split="dev", smoke=False, output=None):
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    catalog = load_catalog(ROOT_DIR / "research" / f"{cfg['catalog_version']}.json")
    errors = validate_manifest(manifest_path, collected=not smoke)
    if errors:
        raise ValueError("\n".join(errors[:10]))
    rows = [json.loads(line) for line in manifest_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    records = [r for r in rows if r["split"] == split]
    if not records or len({r["condition"] for r in records}) != 1:
        raise ValueError("Cần một tập đánh giá không rỗng, chỉ một điều kiện âm thanh.")
    if smoke:
        if any(r["consent_scope"] != "synthetic_smoke_test" for r in rows):
            raise ValueError("Smoke chỉ dùng dữ liệu thử tổng hợp")
        train = [r for r in rows if r["split"] == "train"]
        clf = IntentClassifier()
        clf.fit([r["transcript_ref"] for r in train], [r["intent"] for r in train])
    else:
        if not model or not model.is_file():
            raise ValueError("Cần --model trỏ tới mô hình đã khóa")
        clf = IntentClassifier(model)

    inputs = [evaluation_text(r, smoke) for r in records]
    modes = list(cfg["modes"]) if smoke else ["T0", *cfg["modes"]]
    results, predictions, details = {}, {}, []
    for mode in modes:
        preds = []
        start_index = len(details)
        for rec, asr in zip(records, inputs):
            text = rec["transcript_ref"] if mode == "T0" else asr
            started = time.perf_counter()
            intent = clf.predict(text)["intent"] if text else "asr_empty"
            res = {}
            if intent in ("register_courses", "check_availability"):
                res = resolve_courses(text, catalog, mode="B1" if mode == "T0" else mode,
                                      fuzzy_threshold=cfg["fuzzy_threshold"], margin_threshold=cfg["margin_threshold"])
            pred = dict(intent=intent, course_codes=res.get("course_codes", []),
                        requires_clarification=res.get("requires_clarification", not text))
            preds.append(pred)
            details.append(dict(utterance_id=rec["utterance_id"], speaker_id=rec["speaker_id"],
                                mode=mode, **pred,
                                error="asr_empty" if not text else classify_error_taxonomy(rec, pred),
                                fuzzy_scores=res.get("fuzzy_scores", []),
                                nlu_ms=round((time.perf_counter()-started)*1000, 3),
                                asr_ms=None if mode == "T0" or smoke else rec.get("asr_ms")))
        predictions[mode] = preds
        results[mode] = evaluate_predictions(records, preds)
        batch = details[start_index:]
        unclear = [p for r,p in zip(records, preds) if r["expected_behavior"] == "clarify"]
        results[mode].update(
            errors=dict(Counter(d["error"] for d in batch if d["error"])),
            clarification_n=len(unclear),
            clarification_hits=sum(p["requires_clarification"] for p in unclear),
            nlu_p95_ms=round(float(np.percentile([d["nlu_ms"] for d in batch],95)),3),
            by_speaker={speaker: evaluate_predictions(
                [r for r in records if r["speaker_id"] == speaker],
                [p for r,p in zip(records,preds) if r["speaker_id"] == speaker])
                for speaker in sorted({r["speaker_id"] for r in records})})

    if results["P"]["resolved_n"]:
        _, lo, hi = cluster_bootstrap_diff(records, predictions["P"], predictions["B1"],
            n_iter=cfg["bootstrap_iterations"], seed=cfg["random_seed"])
        results["P_minus_B1_semantic_em_pp"] = dict(
            observed_pp=round(100*(results["P"]["semantic_em"]-results["B1"]["semantic_em"]), 2),
            ci95_low_pp=lo, ci95_high_pp=hi)
    results["run"] = dict(split=split, smoke_text=smoke, n=len(records),
        speakers=len({r["speaker_id"] for r in records}), condition=records[0]["condition"],
        asr_empty=sum(not text for text in inputs), config=cfg,
        hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                [manifest_path, config_path, ROOT_DIR/"research"/f"{cfg['catalog_version']}.json"]
                + ([] if smoke else [model])})
    if output:
        output.mkdir(parents=True, exist_ok=False)
        (output/"predictions.jsonl").write_text("".join(json.dumps(d)+"\n" for d in details), encoding="utf-8")
        (output/"metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def evaluation_text(record, smoke=False):
    if smoke:
        return record["transcript_ref"]
    if not isinstance(record.get("transcript_asr"), str):
        raise ValueError(f"Thiếu transcript_asr: {record['utterance_id']}")
    return record["transcript_asr"].strip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--smoke-text", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.manifest, ROOT_DIR/"research/configs/experiments.json",
        model=args.model, split=args.split, smoke=args.smoke_text, output=args.output), indent=2))
