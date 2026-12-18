# Run & check locally

## Prerequisites
- Python 3.12+ (3.14 tested) · Node 20+ · no ffmpeg install needed (bundled through `imageio-ffmpeg`)

## 1. Backend
```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env                # defaults: local + mock + rules (free, offline)
.venv/bin/python scripts/make_sample_assets.py   # creates samples/*.mp4 + transcript (if missing)
.venv/bin/python -m pytest -q       # expect: 38 passed
.venv/bin/uvicorn app.main:app --reload --port 8000
```
Check: http://localhost:8000/health and http://localhost:8000/docs (Swagger UI; you can call `/api/jobs/sample` from there).

## 2. Frontend
```bash
cd frontend
npm install
cp .env.local.example .env.local    # NEXT_PUBLIC_API_URL=http://localhost:8000
npm test                            # expect: 5 passed
npm run dev                         # http://localhost:3000
```

## 3. What to check by hand
1. Home page → **Try the sample Gajar ka Halwa video** → the tracker shows the 4 steps → the recipe appears.
2. Ingredients: "Sugar ~1/2 cup" has an **andaaz se** badge and a note saying it was estimated from "andaaz se".
3. Each step has a keyframe (colour blocks change from orange to brown as the halwa "cooks"). **Watch 5s clip** plays that part of the video.
4. **Share with family** copies the URL. Open it in another tab and the same recipe loads.
5. Drag in any .mp4: it uploads, and you get a recipe (the transcript is still the sample, because the transcriber is mocked).

## 3b. Real speech, free (Whisper)
```bash
cd backend && .venv/bin/pip install -r requirements-whisper.txt
# .env: TRANSCRIBER=whisper
```
Restart the backend and upload a real Hinglish cooking .mp4.

## 4. API from the terminal (optional)
```bash
curl -X POST localhost:8000/api/jobs/sample | python3 -m json.tool | head -40
```

## Troubleshooting
| Problem | Fix |
|---|---|
| "Upload failed (network/CORS)" | Is the backend running on 8000? Is `CORS_ORIGINS` set to the frontend URL? |
| Job FAILED "ffmpeg not found" | Run `pip install imageio-ffmpeg` or set `FFMPEG_BINARY` |
| "Sample video missing" | Run `python scripts/make_sample_assets.py` |
| Stale data | Delete `backend/data/` |
