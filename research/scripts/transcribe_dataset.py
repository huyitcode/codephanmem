"""Chạy Whisper ASR hàng loạt trên manifest đã thu âm, tính WER/CER và lưu transcript_asr."""

import argparse
import json
import sys
from pathlib import Path

from jiwer import cer, wer

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from ai_service.app.asr import AsrEngine
from ai_service.app.catalog import normalize_text


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy Whisper ASR trên manifest")
    parser.add_argument("manifest_in", type=Path)
    parser.add_argument("manifest_out", type=Path)
    parser.add_argument("model_size", nargs="?", default="base")
    parser.add_argument("--skip-missing", action="store_true", help="Bỏ qua các mẫu chưa có file âm thanh")
    args = parser.parse_args()

    engine = AsrEngine(model_size=args.model_size)
    records = []
    refs, hyps = [], []
    skipped = 0

    with open(args.manifest_in, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            audio_path = Path(rec["audio_path"])
            if not audio_path.exists():
                if args.skip_missing:
                    skipped += 1
                    continue
                raise FileNotFoundError(f"Không tìm thấy file âm thanh: {audio_path}")

            res = engine.transcribe_bytes(audio_path.read_bytes(), suffix=audio_path.suffix or ".wav")
            rec["transcript_asr"] = res["text"]
            rec["asr_ms"] = res["asr_ms"]
            rec["asr_model"] = args.model_size
            records.append(rec)

            if rec.get("transcript_ref"):
                refs.append(normalize_text(rec["transcript_ref"]))
                hyps.append(normalize_text(res["text"]))

    args.manifest_out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.manifest_out, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    msg = f"Đã nhận dạng {len(records)} mẫu (model={args.model_size}, bỏ qua {skipped} mẫu chưa có file)"
    if refs:
        msg += f" | WER={wer(refs, hyps):.4f} | CER={cer(refs, hyps):.4f}"
    print(msg)


if __name__ == "__main__":
    main()
