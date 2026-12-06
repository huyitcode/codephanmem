"""Giao diện và API thu âm dữ liệu nghiên cứu (chuẩn hóa WAV 16kHz mono và cập nhật manifest)."""

import json
import os
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from .asr import AsrEngine

ROOT_DIR = Path(__file__).resolve().parents[2]
PLAN_PATH = ROOT_DIR / "research" / "manifests" / "recording_plan_30_speakers.jsonl"

router = APIRouter(tags=["research-recorder"])


def _load_plan() -> list[dict[str, Any]]:
    if not PLAN_PATH.exists():
        return []
    with open(PLAN_PATH, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _save_plan(records: list[dict[str, Any]]) -> None:
    PLAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(PLAN_PATH, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


@router.get("/recorder", response_class=HTMLResponse)
def recorder_page() -> str:
    return """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Research Voice Recorder</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 820px; margin: 2rem auto; padding: 0 1rem; background: #f6f8fa; }
  .card { background: #fff; border-radius: 10px; padding: 1.5rem; box-shadow: 0 2px 10px rgba(0,0,0,.06); margin-bottom: 1rem; }
  button { padding: .5rem 1rem; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; }
  .btn-rec { background: #dc3545; color: #fff; }
  .btn-stop { background: #6c757d; color: #fff; }
  .btn-save { background: #198754; color: #fff; }
  input, select { padding: .45rem; border: 1px solid #ccc; border-radius: 6px; width: 100%; margin-top: .25rem; }
  .muted { color: #666; font-size: .9rem; }
</style>
</head>
<body>
  <h2>Công cụ Thu âm &amp; Gán nhãn Dữ liệu NCKH (WAV 16kHz Mono)</h2>
  <div class="card">
    <label>Chọn mã người nói (Speaker ID):</label>
    <select id="speakerSelect"></select>
    <div id="progressInfo" class="muted" style="margin-top:.5rem;"></div>
  </div>
  <div class="card">
    <div id="taskMeta" class="muted"></div>
    <h3 id="promptHint" style="margin:.5rem 0;"></h3>
    <div style="display:flex; gap:.5rem; margin:1rem 0;">
      <button id="recBtn" class="btn-rec">Bắt đầu thu</button>
      <button id="stopBtn" class="btn-stop" disabled>Dừng</button>
      <span id="status" class="muted" style="align-self:center;">Sẵn sàng</span>
    </div>
    <audio id="player" controls style="width:100%; margin-bottom:1rem;"></audio>
    <label>Bản chép đúng lời người nói (<code>transcript_ref</code>):</label>
    <input type="text" id="transcriptRef" placeholder="Gõ lại chính xác câu người tham gia đã nói...">
    <div style="margin-top:1rem; display:flex; gap:.5rem;">
      <button id="saveBtn" class="btn-save" disabled>Lưu WAV &amp; Chuyển câu tiếp</button>
    </div>
  </div>
<script>
let tasks = [], idx = 0, recorder = null, chunks = [], blob = null;
const spkSel = document.getElementById('speakerSelect');
const progressInfo = document.getElementById('progressInfo');
const taskMeta = document.getElementById('taskMeta');
const promptHint = document.getElementById('promptHint');
const recBtn = document.getElementById('recBtn');
const stopBtn = document.getElementById('stopBtn');
const saveBtn = document.getElementById('saveBtn');
const statusEl = document.getElementById('status');
const player = document.getElementById('player');
const transcriptRef = document.getElementById('transcriptRef');

for (let i = 1; i <= 30; i++) {
  const id = 'spk' + String(i).padStart(3, '0');
  const opt = document.createElement('option');
  opt.value = id; opt.textContent = id;
  spkSel.appendChild(opt);
}

async function loadSpeaker(id) {
  const res = await fetch(`/v1/recorder/tasks/${id}`);
  tasks = await res.json();
  idx = tasks.findIndex(t => !t.has_audio);
  if (idx < 0) idx = 0;
  renderTask();
}

function renderTask() {
  const done = tasks.filter(t => t.has_audio).length;
  progressInfo.textContent = `Đã thu: ${done}/${tasks.length} câu`;
  const t = tasks[idx];
  if (!t) return;
  taskMeta.textContent = `Mẫu ${idx+1}/${tasks.length} | ${t.utterance_id} | Split: ${t.split} | Intent: ${t.intent}`;
  promptHint.textContent = t.prompt_hint || '(Không có gợi ý)';
  transcriptRef.value = t.transcript_ref || '';
  blob = null; saveBtn.disabled = true; player.src = '';
  statusEl.textContent = t.has_audio ? 'Đã có file (có thể thu lại nếu cần)' : 'Chưa thu';
}

spkSel.onchange = () => loadSpeaker(spkSel.value);
loadSpeaker(spkSel.value);

recBtn.onclick = async () => {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  chunks = []; recorder = new MediaRecorder(stream);
  recorder.ondataavailable = e => { if (e.data.size > 0) chunks.push(e.data); };
  recorder.onstop = () => {
    blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
    player.src = URL.createObjectURL(blob);
    saveBtn.disabled = false;
    stream.getTracks().forEach(t => t.stop());
  };
  recorder.start();
  recBtn.disabled = true; stopBtn.disabled = false;
  statusEl.textContent = 'Đang thu âm...';
};

stopBtn.onclick = () => {
  recorder?.stop();
  recBtn.disabled = false; stopBtn.disabled = true;
  statusEl.textContent = 'Đã ghi xong';
};

saveBtn.onclick = async () => {
  const t = tasks[idx];
  if (!t || !blob) return;
  const fd = new FormData();
  fd.append('utterance_id', t.utterance_id);
  fd.append('transcript_ref', transcriptRef.value.trim());
  fd.append('audio', blob, 'rec.webm');
  statusEl.textContent = 'Đang lưu...';
  const res = await fetch('/v1/recorder/save', { method: 'POST', body: fd });
  if (res.ok) {
    tasks[idx].has_audio = true;
    tasks[idx].transcript_ref = transcriptRef.value.trim();
    if (idx + 1 < tasks.length) idx++;
    renderTask();
  } else {
    statusEl.textContent = 'Lỗi khi lưu file!';
  }
};
</script>
</body>
</html>"""


@router.get("/v1/recorder/tasks/{speaker_id}")
def get_speaker_tasks(speaker_id: str) -> list[dict[str, Any]]:
    records = _load_plan()
    out = []
    for r in records:
        if r["speaker_id"] == speaker_id:
            item = dict(r)
            item["has_audio"] = (ROOT_DIR / r["audio_path"]).exists()
            out.append(item)
    return out


@router.post("/v1/recorder/save")
async def save_recording(
    utterance_id: str = Form(...),
    transcript_ref: str = Form(""),
    audio: UploadFile = File(...),
) -> dict[str, Any]:
    records = _load_plan()
    target = next((r for r in records if r["utterance_id"] == utterance_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy utterance_id trong kế hoạch.")

    raw_bytes = await audio.read()
    if not raw_bytes:
        raise HTTPException(status_code=422, detail="Tệp âm thanh rỗng.")

    suffix = Path(audio.filename or "rec.webm").suffix or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(raw_bytes)
        tmp_path = tmp.name

    try:
        samples = AsrEngine._decode_to_float32_16k(tmp_path, suffix)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    pcm = np.clip(np.round(samples * 32767.0), -32768, 32767).astype(np.int16)
    out_wav = ROOT_DIR / target["audio_path"]
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())

    duration = round(len(pcm) / 16000.0, 2)
    target["duration_seconds"] = duration
    if transcript_ref.strip():
        target["transcript_ref"] = transcript_ref.strip()
    _save_plan(records)

    return {"status": "saved", "utterance_id": utterance_id, "duration_seconds": duration}
