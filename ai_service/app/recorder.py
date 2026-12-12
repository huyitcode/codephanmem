"""Giao diện và API thu âm dữ liệu nghiên cứu (chuẩn hóa WAV 16kHz mono và cập nhật manifest)."""

import json
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from .asr import AsrEngine
from research.scripts.validate_manifest import check_labels, VALID_INTENTS, VALID_STATUSES, VALID_BEHAVIORS
from fastapi.responses import FileResponse
from threading import Lock

ROOT_DIR = Path(__file__).resolve().parents[2]
PLAN_PATH = ROOT_DIR / "research" / "manifests" / "recording_plan_30_speakers.jsonl"

PRIVATE = ROOT_DIR/"research/private"
SAVE_LOCK = Lock()

router = APIRouter(tags=["research-recorder"])


def _load_plan() -> list[dict[str, Any]]:
    if not PLAN_PATH.exists():
        return []
    saved = PRIVATE/"recordings.jsonl"
    if saved.exists():
        return [json.loads(line) for line in saved.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [json.loads(line) for line in PLAN_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    for rec in rows:
        if rec["consent_scope"].startswith("synthetic"):
            rec.update(duration_seconds=None, transcript_ref="", course_codes=[], consent_scope="research_only")
        rec.update(audio_path=f"research/audio/study/{rec['utterance_id']}.wav", review_status="pending")
    return rows


def _save_plan(records):
    PRIVATE.mkdir(parents=True, exist_ok=True)
    temp = PRIVATE/"recordings.tmp"
    temp.write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in records), encoding="utf-8")
    temp.replace(PRIVATE/"recordings.jsonl")


@router.get("/v1/recorder/audio/{uid}")
def playback(uid: str):
    target = next((r for r in _load_plan() if r["utterance_id"] == uid), None)
    if not target or not target.get("consent_confirmed") or not (ROOT_DIR/target["audio_path"]).is_file():
        raise HTTPException(404)
    return FileResponse(ROOT_DIR/target["audio_path"], media_type="audio/wav", headers={"Cache-Control": "no-store"})


@router.get("/recorder", response_class=HTMLResponse)
def recorder_page() -> str:
    html = """<!DOCTYPE html>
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
    <label>Câu cần thu hoặc duyệt<select id="task"></select></label>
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
    <label>Ý định<select id="intent">INTENTS</select></label>
    <label>Mã môn đã rõ, cách nhau bằng dấu phẩy<input id="codes" type="text" placeholder="INT201, INT401"></label>
    <label>Trạng thái nhận diện<select id="resolution_status">STATUSES</select></label>
    <label>Hành vi mong đợi<select id="expected_behavior">BEHAVIORS</select></label>
    <label><input type="checkbox" id="consent"> Đã có đồng ý thu âm cho nghiên cứu</label><br>
    <button id="approve">Duyệt nhãn bản đã lưu</button>
    <div style="margin-top:1rem; display:flex; gap:.5rem;">
      <button id="saveBtn" class="btn-save" disabled>Lưu bản thu chờ duyệt</button>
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
  taskSelect.replaceChildren(...tasks.map((t,i)=>new Option(t.utterance_id+' · '+t.review_status,i)));
  renderTask();
}
const taskSelect = document.getElementById('task');
taskSelect.onchange = () => { idx = Number(taskSelect.value); renderTask(); };
const fields = ['intent','resolution_status','expected_behavior'];
const codes = document.getElementById('codes');
const approve = document.getElementById('approve');
const consent = document.getElementById('consent');

function renderTask() {
  const done = tasks.filter(t => t.has_audio).length;
  progressInfo.textContent = `Đã thu: ${done}/${tasks.length} câu`;
  const t = tasks[idx];
  if (!t) return;
  taskMeta.textContent = `Mẫu ${idx+1}/${tasks.length} | ${t.utterance_id} | Split: ${t.split} | Intent: ${t.intent}`;
  promptHint.textContent = t.prompt_hint || '(Không có gợi ý)';
  transcriptRef.value = t.transcript_ref || '';
  taskSelect.value = idx;
  fields.forEach(k=>document.getElementById(k).value=t[k]);
  codes.value=t.course_codes.join(', ');
  consent.checked=false;
  approve.disabled=!t.has_audio;
  blob = null; saveBtn.disabled = true;
  player.src = t.has_audio ? '/v1/recorder/audio/'+t.utterance_id : '';
  statusEl.textContent = t.has_audio ? 'Đã có file (có thể thu lại nếu cần)' : 'Chưa thu';
}

spkSel.onchange = () => loadSpeaker(spkSel.value);
loadSpeaker(spkSel.value);

recBtn.onclick = async () => {
  if (!consent.checked) { statusEl.textContent='Cần xác nhận đồng ý trước khi thu.'; return; }
  spkSel.disabled = taskSelect.disabled = approve.disabled = true;
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
  catch { spkSel.disabled = taskSelect.disabled = false; renderTask(); statusEl.textContent='Không mở được micro.'; return; }
  chunks = []; recorder = new MediaRecorder(stream);
  recorder.ondataavailable = e => { if (e.data.size > 0) chunks.push(e.data); };
  recorder.onstop = () => {
    blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
    player.src = URL.createObjectURL(blob);
    saveBtn.disabled = false;
    spkSel.disabled = taskSelect.disabled = false;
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

async function submitTask(review) {
  const t = tasks[idx];
  if (!review && (!blob || !consent.checked)) return;
  if (!review && t.has_audio && !confirm('Ghi đè bản thu hiện tại?')) return;
  const fd = new FormData();
  fields.forEach(k=>fd.append(k,document.getElementById(k).value));
  fd.append('utterance_id',t.utterance_id);
  fd.append('course_codes',codes.value);
  fd.append('transcript_ref',transcriptRef.value.trim());
  fd.append('consent',consent.checked);
  if (!review) fd.append('audio',blob,'rec.webm');
  const res=await fetch('/v1/recorder/save',{method:'POST',body:fd});
  if (!res.ok) {statusEl.textContent=JSON.stringify((await res.json()).detail); return;}
  await loadSpeaker(spkSel.value);
  if (!review) {idx=tasks.findIndex(x=>x.utterance_id===t.utterance_id);renderTask();}
  statusEl.textContent=review?'Đã duyệt '+t.utterance_id:'Đã lưu. Nghe lại và duyệt nhãn trước khi tiếp tục.';
}
saveBtn.onclick=()=>submitTask(false);
approve.onclick=()=>submitTask(true);
</script>
</body>
</html>"""
    for key, values in [("INTENTS", VALID_INTENTS), ("STATUSES", VALID_STATUSES), ("BEHAVIORS", VALID_BEHAVIORS)]:
        html = html.replace(key, "".join(f"<option>{v}</option>" for v in sorted(values)))
    return html


@router.get("/v1/recorder/tasks/{speaker_id}")
def get_speaker_tasks(speaker_id: str) -> list[dict[str, Any]]:
    records = _load_plan()
    out = []
    for r in records:
        if r["speaker_id"] == speaker_id:
            item = dict(r)
            item["has_audio"] = bool(r.get("consent_confirmed")) and (ROOT_DIR / r["audio_path"]).exists()
            out.append(item)
    return out


@router.post("/v1/recorder/save")
def save_recording(
    utterance_id: str = Form(...), transcript_ref: str = Form(...),
    intent: str = Form(...), course_codes: str = Form(""),
    resolution_status: str = Form(...), expected_behavior: str = Form(...),
    consent: bool = Form(False), audio: UploadFile | None = File(None),
):
    with SAVE_LOCK:
        records = _load_plan()
        target = next((r for r in records if r["utterance_id"] == utterance_id), None)
        if not target or not transcript_ref.strip():
            raise HTTPException(422, "Cần mã mẫu và bản chép.")
        path = ROOT_DIR/target["audio_path"]
        target.update(intent=intent, transcript_ref=transcript_ref.strip(),
                      course_codes=[c.strip().upper() for c in course_codes.split(",") if c.strip()],
                      resolution_status=resolution_status, expected_behavior=expected_behavior)
        if audio is None:
            if not path.is_file() or not target.get("consent_confirmed"):
                raise HTTPException(422, "Chưa có bản thu được đồng ý.")
            try:
                check_labels(target)
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            target.update(review_status="approved")
        else:
            if not consent:
                raise HTTPException(422, "Cần sự đồng ý thu âm.")
            with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as temp:
                temp.write(audio.file.read())
                raw = Path(temp.name)
            try:
                samples = AsrEngine._decode_to_float32_16k(str(raw), ".webm")
            except (ValueError, OSError) as exc:
                raise HTTPException(422, "Không giải mã được âm thanh.") from exc
            finally:
                raw.unlink(missing_ok=True)
            if not samples.size:
                raise HTTPException(422, "Đoạn ghi âm rỗng.")
            pcm = np.clip(np.round(samples*32767), -32768, 32767).astype(np.int16)
            path.parent.mkdir(parents=True, exist_ok=True)
            with wave.open(str(path), "wb") as wf:
                wf.setparams((1, 2, 16000, 0, "NONE", ""))
                wf.writeframes(pcm.tobytes())
            target.update(duration_seconds=round(len(pcm)/16000, 2), review_status="pending", consent_confirmed=True)
        _save_plan(records)
        return {"status": target["review_status"], "utterance_id": utterance_id}
