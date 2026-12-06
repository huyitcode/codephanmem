import json
import os
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from .asr import AsrEngine
from .catalog import load_catalog
from .course_resolver import resolve_courses
from .intent import IntentClassifier
from .rag import RegulationRagEngine
from .recorder import router as recorder_router

MODEL_PATH = Path(os.getenv("INTENT_MODEL_PATH", Path(__file__).resolve().parents[2] / "research" / "results" / "intent_model.joblib"))
ASR_MODEL_SIZE = os.getenv("ASR_MODEL_SIZE", "base")
PIPELINE_MODE = os.getenv("PIPELINE_MODE", "P")

app = FastAPI(title="Vietnamese Course Registration AI Service", version="1.0.0")
app.include_router(recorder_router)

catalog_data = load_catalog()
intent_clf = IntentClassifier(MODEL_PATH if MODEL_PATH.exists() else None)
asr_engine = AsrEngine(model_size=ASR_MODEL_SIZE)
rag_engine = RegulationRagEngine()


class RagQueryRequest(BaseModel):
    question: str
    top_k: int = 2


class UnderstandTextRequest(BaseModel):
    text: str
    catalog_version: str = "catalog_v1"
    context: dict[str, Any] | None = None
    mode: str | None = None


def _build_response(transcript_raw: str, asr_ms: int | None, mode_override: str | None = None) -> dict[str, Any]:
    active_mode = mode_override if mode_override in ("B0", "B1", "P", "P+Hybrid", "P-N", "P-M") else PIPELINE_MODE
    t0 = time.perf_counter()
    intent_res = intent_clf.predict(transcript_raw)
    intent = intent_res["intent"]

    if intent in ("register_courses", "check_availability"):
        resolved = resolve_courses(transcript_raw, catalog_data, mode=active_mode)
    else:
        resolved = {
            "transcript_normalized": transcript_raw.strip().lower(),
            "course_codes": [],
            "resolution_status": "not_applicable",
            "requires_clarification": False,
            "candidates": [],
        }

    nlu_ms = int(round((time.perf_counter() - t0) * 1000))
    return {
        "transcript_raw": transcript_raw,
        "transcript_normalized": resolved["transcript_normalized"],
        "intent": intent,
        "intent_confidence": round(intent_res["confidence"], 4),
        "course_codes": resolved["course_codes"],
        "resolution_status": resolved["resolution_status"],
        "requires_clarification": resolved["requires_clarification"],
        "candidates": resolved["candidates"],
        "catalog_version": catalog_data.get("catalog_version", "catalog_v1"),
        "pipeline_version": f"proposal_{active_mode.lower()}_v1",
        "timing_ms": {
            "asr": asr_ms,
            "nlu": nlu_ms,
        },
    }


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "catalog_version": catalog_data.get("catalog_version", "catalog_v1"),
        "courses_count": len(catalog_data.get("courses", [])),
        "pipeline_mode": PIPELINE_MODE,
        "asr_model": ASR_MODEL_SIZE,
    }


@app.post("/v1/understand/text")
def understand_text(req: UnderstandTextRequest) -> dict[str, Any]:
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=422, detail="Văn bản đầu vào rỗng.")
    return _build_response(req.text, asr_ms=0, mode_override=req.mode)


@app.post("/v1/rag/query")
def query_regulation(req: RagQueryRequest) -> dict[str, Any]:
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=422, detail="Câu hỏi rỗng.")
    return rag_engine.query(req.question, top_k=req.top_k)


@app.post("/v1/understand/audio")
async def understand_audio(
    audio: UploadFile = File(...),
    catalog_version: str = Form("catalog_v1"),
    context_json: str = Form("{}"),
    mode: str | None = Form(None),
) -> dict[str, Any]:
    _ = (catalog_version, json.loads(context_json or "{}"))
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=422, detail="Tệp âm thanh rỗng.")

    suffix = Path(audio.filename or "recording.webm").suffix or ".webm"
    try:
        asr_res = asr_engine.transcribe_bytes(audio_bytes, suffix=suffix)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not asr_res["text"]:
        return {
            "transcript_raw": "",
            "transcript_normalized": "",
            "intent": "out_of_scope",
            "course_codes": [],
            "resolution_status": "missing",
            "requires_clarification": True,
            "candidates": [],
            "catalog_version": catalog_data.get("catalog_version", "catalog_v1"),
            "pipeline_version": f"proposal_{(mode or PIPELINE_MODE).lower()}_v1",
            "timing_ms": {"asr": asr_res["asr_ms"], "nlu": 0},
        }

    return _build_response(asr_res["text"], asr_ms=asr_res["asr_ms"], mode_override=mode)
