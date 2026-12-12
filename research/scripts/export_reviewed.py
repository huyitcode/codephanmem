"""Export reviewed recordings without copying unfinished tasks into evaluation."""
import argparse
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.scripts.validate_manifest import validate_manifest


def export(source, dest):
    rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    approved = [r for r in rows if r.get("review_status") == "approved"]
    print(f"{len(approved)}/{len(rows)} đã duyệt")
    for split in ("train", "dev", "test"):
        subset = [r for r in approved if r["split"] == split]
        print(split, len({r["speaker_id"] for r in subset}), "người", len(subset), "câu",
              sum(r["duration_seconds"] for r in subset), "giây",
              dict(Counter(r["intent"] for r in subset)), dict(Counter(r["resolution_status"] for r in subset)))
    if not approved:
        raise ValueError("Chưa có bản đã duyệt")
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_suffix(".pending")
    with temp.open("x", encoding="utf-8") as f:
        for rec in approved:
            f.write(json.dumps(rec, ensure_ascii=False)+"\n")
    try:
        errors = validate_manifest(temp, collected=True)
        if errors:
            raise ValueError("\n".join(errors[:10]))
        with dest.open("x", encoding="utf-8") as out:
            out.write(temp.read_text(encoding="utf-8"))
    finally:
        temp.unlink()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("output", type=Path)
    export(ROOT/"research/private/recordings.jsonl", cli.parse_args().output)
