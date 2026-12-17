# Andaaz Se 🥕

> *"Thoda sa ghee daalo, aisa rang aane tak bhuno…"*

Record your dadi making her winter **gajar ka halwa**. Andaaz Se turns her running commentary into a recipe
a first-timer can follow. It keeps the cues that matter, like how the carrots should look before the milk goes in.

**The hard part:** lining up what she *says* with what she *does*. When she says "thoda sa" and gestures,
the microphone hears only "thoda sa". We use the word timestamps from Amazon Transcribe to grab the video
frame at that moment, so the recipe can show it.

## How it works
```
Upload video ─► S3 ─► Amazon Transcribe (hi-IN + en-IN, word timestamps)
                          │
                          ▼
              Cue detector ("thoda sa", "aisa", "rang", "jab tak", ghee, gajar…)
                          │
                          ▼
              FFmpeg grabs keyframes at those timestamps ─► S3
                          │
                          ▼
              Strands Agent (Bedrock) looks at the frames and writes a structured Recipe JSON
                          │
                          ▼
              DynamoDB ─► Next.js recipe page (steps + frames + "watch 5s clip" + share link)
```
Every AWS piece can be swapped for a free local stand-in, so the whole app runs offline (see `backend/.env.example`).

## Quick start (local, free, offline)
```bash
# backend
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/make_sample_assets.py     # only if samples/ is empty
.venv/bin/python -m pytest -q                      # all tests should pass
.venv/bin/uvicorn app.main:app --reload --port 8000

# frontend (new terminal)
cd frontend
npm install && cp .env.local.example .env.local
npm run dev                                         # open http://localhost:3000
```
Click **"Try the sample Gajar ka Halwa video"**. For the full guide see [docs/guides/LOCAL_SETUP.md](docs/guides/LOCAL_SETUP.md).

## Docs
| Doc | What |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data flow, API |
| [docs/PROGRESS.md](docs/PROGRESS.md) | What's done and what's pending |
| [docs/aws/AWS_SETUP_GUIDE.md](docs/aws/AWS_SETUP_GUIDE.md) | Step-by-step AWS setup and deployment |
| [docs/guides/TESTING.md](docs/guides/TESTING.md) | Test strategy and commands |
| [docs/IMPLEMENTATION_RULES.md](docs/IMPLEMENTATION_RULES.md) | Coding rules |
| [docs/GIT_COMMIT_GUIDE.md](docs/GIT_COMMIT_GUIDE.md) | Commit message conventions |

## Tech
Next.js · Tailwind · FastAPI · FFmpeg · **Amazon S3 · Amazon Transcribe · Strands Agents + Amazon Bedrock · DynamoDB · Amplify**
