FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt backend/requirements-agent.txt ./
RUN pip install --no-cache-dir -r requirements-agent.txt
COPY backend/app ./app
COPY samples /samples
ENV SAMPLE_VIDEO_PATH=/samples/gajar_halwa_sample.mp4 \
    MOCK_TRANSCRIPT_PATH=/samples/gajar_halwa_transcript.json \
    DATA_DIR=/tmp/data
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
