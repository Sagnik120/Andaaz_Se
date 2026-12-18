# Architecture

## Pipeline (backend/app/pipeline/orchestrator.py)
| # | Job status | What happens | Local impl | AWS impl |
|---|---|---|---|---|
| 0 | `PENDING_UPLOAD` | Browser PUTs the video to an upload URL | `PUT /uploads/{key}` on the backend | S3 presigned PUT |
| 1 | `UPLOADED` → `TRANSCRIBING` | Speech to text with word timestamps | `MockTranscriber` (fixture JSON) | `AwsTranscriber` (Amazon Transcribe, multi-language hi-IN + en-IN). Free-plan option: `WhisperTranscriber` (local open-source faster-whisper) |
| 2 | (in memory) | Cue detection: quantity, visual, ingredient and action phrases | `services/cues` (lexicon, romanised + Devanagari) | same |
| 3 | `EXTRACTING_FRAMES` | Pick timestamps (cue time + 0.5s, plus segment midpoints), grab JPEGs with FFmpeg | local disk | S3 |
| 4 | `BUILDING_RECIPE` | Turn transcript, cues and frames into a `Recipe` | `RuleBasedRecipeEngine` | `StrandsRecipeEngine` (Bedrock, `look_at_frame` tool + structured output; falls back to rules) |
| 5 | `DONE` / `FAILED` | Final recipe saved | JSON file per job | DynamoDB item (`job_id` PK, `payload` JSON) |

## Switches (env vars)
`STORAGE_BACKEND=local|s3`, `TRANSCRIBER=mock|whisper|aws`, `RECIPE_ENGINE=rules|strands`, `REPOSITORY=local|dynamodb`.
Note: `TRANSCRIBER=aws` needs `STORAGE_BACKEND=s3`, because Transcribe reads its input from S3.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Shows which implementations are active |
| POST | `/api/jobs` `{filename, content_type}` | Create a job and get `{job_id, upload:{url,method,headers}}` |
| POST | `/api/jobs/{id}/start` | Start the pipeline (background task) |
| GET | `/api/jobs/{id}` | Poll status and the final `recipe` (the frontend polls every 3s) |
| POST | `/api/jobs/sample` | Copy the bundled sample video and start a job |
| PUT/GET | `/uploads/{key}`, `/files/{key}` | Local mode only: stand-ins for S3 |

Interactive docs: http://localhost:8000/docs

## Frontend
- `/`: dropzone and a "Try sample" button
- `/recipe/[jobId]`: progress tracker → recipe (ingredients with confidence badges, step cards with keyframe,
  visual cue, the cook's original quote and a "Watch 5s clip" modal). Sharing it is just sharing the URL.

## Why these choices
- **Presigned uploads**: the video goes straight from the browser to S3 and never passes through the backend.
- **One parser for mock and real Transcribe**: the fixture is in Transcribe's own JSON format, so local runs
  go through the same code path as production.
- **Rule engine kept as a fallback**: if Bedrock access or quota fails during the demo, the app still returns a recipe.
- **FFmpeg via imageio-ffmpeg**: works without `brew install` and inside a Docker container.
- **Backend on one EC2 server behind CloudFront (HTTPS) instead of Lambda**: ffmpeg and long Transcribe polling are awkward in Lambda, and App Runner isn't offered to new sign-ups.
