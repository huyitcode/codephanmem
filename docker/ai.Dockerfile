FROM python:3.12-slim

WORKDIR /app
COPY ai_service/requirements.txt /app/ai_service/requirements.txt
RUN pip install --no-cache-dir -r /app/ai_service/requirements.txt faster-whisper gTTS

COPY ai_service /app/ai_service
COPY research /app/research

EXPOSE 8001
CMD ["uvicorn", "ai_service.app.main:app", "--host", "0.0.0.0", "--port", "8001"]
